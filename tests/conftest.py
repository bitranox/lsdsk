"""Shared pytest fixtures for CLI and module-entry tests.

Centralizes test infrastructure following clean architecture principles:
- All shared fixtures live here
- Tests import fixtures implicitly via pytest's conftest discovery
- Fixtures use descriptive names that read as plain English
"""

from __future__ import annotations

import contextlib
import io
import json
import logging
import os
import re
import sys
from dataclasses import fields, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import lib_cli_exit_tools
import lib_log_rich.runtime
import pytest
import rich_click.rich_click as rich_click_globals
from click.testing import CliRunner
from lib_layered_config import Config
from rich_click.rich_help_configuration import force_terminal_default, terminal_width_default

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Mapping
    from types import ModuleType

    from lib_layered_config.domain.config import SourceInfo

    from lsdsk.domain.deployment import DeployRequest


from lsdsk.adapters.cli import safe_console

# The service fixtures below log through the testing composition's quiet runtime:
# production init_logging queues INFO lines onto standard error from a worker
# thread, so a test reading what a command printed would depend on timing.
from lsdsk.adapters.memory import init_logging_in_memory
from lsdsk.composition import AppServices, build_production

# Which platforms each os_* marker declares its test valid on. A marker that is
# only registered in pyproject silences the unknown-marker warning and skips
# NOTHING, so a test reads as guarded while running everywhere - which is how
# three POSIX-only tests came to be selected on the Windows runner.
PLATFORM_MARKERS: dict[str, Callable[[str], bool]] = {
    "os_posix": lambda platform: platform != "win32",
    "os_linux": lambda platform: platform.startswith("linux"),
    "os_macos": lambda platform: platform == "darwin",
    "os_windows": lambda platform: platform == "win32",
}


def pytest_runtest_setup(item: pytest.Item) -> None:
    """Skip a test whose platform marker does not match this machine.

    Wired for the whole marker family rather than for the one test that was
    failing, because the next marker added would otherwise be decorative too.
    ``os_agnostic`` is deliberately absent: it asserts the test runs everywhere,
    so it has nothing to skip on.

    Args:
        item: The test about to run.
    """
    # sys.platform is read at call time rather than captured at import time, so
    # a test monkeypatching it cannot change which tests are selected.
    for marker, is_supported in PLATFORM_MARKERS.items():
        if marker in item.keywords and not is_supported(sys.platform):
            pytest.skip(f"{marker}: not applicable on {sys.platform}")


# Windows caps an environment variable at 32767 characters, and pytest writes
# "<node id> (<phase>)" into PYTEST_CURRENT_TEST before every phase. A parameter
# id pytest spells out from a large bytes value passes on Linux and macOS and
# errors at setup on every Windows cell, so the length is refused here, at
# collection, on whichever machine runs the suite first.
WINDOWS_ENVIRONMENT_VALUE_LIMIT = 32767
LONGEST_PHASE_SUFFIX = " (teardown)"


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Refuse a node id too long for Windows to hold in ``PYTEST_CURRENT_TEST``.

    Args:
        items: Every collected test.

    Raises:
        pytest.UsageError: Naming each test whose id is too long; give its
            parameters an explicit short ``id``.
    """
    room = WINDOWS_ENVIRONMENT_VALUE_LIMIT - len(LONGEST_PHASE_SUFFIX)
    too_long = [item.nodeid for item in items if len(item.nodeid) > room]
    if too_long:
        named = "\n".join(f"  {nodeid[:120]}... ({len(nodeid)} characters)" for nodeid in too_long)
        message = f"node ids longer than {room} characters fail every Windows run; give them an explicit id:\n{named}"
        raise pytest.UsageError(message)


@pytest.fixture(autouse=True)
def this_machine_cannot_reach_into_the_suite(
    tmp_path_factory: pytest.TempPathFactory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Give every test its own state and config, and a colour answer of its own.

    Without this the suite reads - and an ordinary run WRITES - the developer's
    own ``~/.local/state/lsdsk/history.json``, so what a test sees depends on
    which machine it runs on and on what earlier runs left behind. It surfaced
    when the fixtures were renamed: the real store still held the previous
    hostname, the tool correctly refused to mix two machines, and the terminal
    width tests failed on the length of that warning rather than on anything
    they were testing.

    The first three environment variables are redirected because
    ``default_history_path`` reads exactly those and nothing else. Setting the
    ``[history] path`` key or its environment variable instead would isolate the
    store equally well and outrank the configuration under test in every test
    that sets one, which is the layer several of them exist to check. A test
    that redirects any of these itself still wins, because its own monkeypatch
    runs after this fixture - which is what keeps ``seed_user_config`` working,
    and every test that sets a value the layered configuration is under test
    for.
    """
    state = tmp_path_factory.mktemp("state")
    monkeypatch.setenv("XDG_STATE_HOME", str(state))  # Linux
    monkeypatch.setenv("LOCALAPPDATA", str(state))  # Windows
    monkeypatch.setenv("HOME", str(state))  # macOS, and the fallback on both others
    # The user CONFIG layer, which the three above do not cover. On Linux it is
    # only transitively covered - XDG_CONFIG_HOME defaults to $HOME/.config - so
    # a developer or an image that exports it is unprotected; on Windows the user
    # layer is %APPDATA%\\<vendor>\\<app>\\config.toml and APPDATA was never
    # redirected at all, so a runner carrying a per-user lsdsk config read it.
    # Measured with a plausible one: 11 failed across 8 files.
    monkeypatch.setenv("XDG_CONFIG_HOME", str(state / "config"))
    _point_appdata_at(state / "roaming", monkeypatch)
    # And the colour answer, which is an INPUT to a third of these tests rather
    # than a preference. Rich and click honour FORCE_COLOR even off a terminal,
    # so `CliRunner(color=False)` does not stop ANSI reaching the captured
    # output: measured, FORCE_COLOR=1 gives 22 failures across 11 files, and the
    # sharpest is the control-character test, whose premise is that no escape
    # byte appears - a premise that cannot tell a leaked payload from Rich
    # colouring its own table. NO_COLOR is the same fault from the other side:
    # it silences the palette the interactive gate requires to be DRAWN, leaving
    # that gate's negative half passing vacuously. COLUMNS and LINES go too,
    # because a layout measured against the developer's terminal is not one the
    # suite chose.
    # TTY_COMPATIBLE is the same decision reached by a different door, and it is
    # the one the runner walks through: rich reads it in `Console.is_terminal`
    # ahead of any isatty call, and a GitHub runner is a terminal by that test
    # while a developer's pytest run is not. So the suite rendered one way here
    # and another way in CI, and two tests that read rendered text failed there
    # and nowhere else - the refusal-wrapping control, whose panel gained the
    # escapes its helper strips no border for, and the structured-mode sweep,
    # which shells out for `--help` and then finds no `--format` in any of the
    # fourteen commands that have one. Measured 2026-09-21: GITHUB_ACTIONS=true
    # alone reproduces both on this machine, TTY_COMPATIBLE=1 alone does too,
    # and CI=true alone does neither.
    for chosen_elsewhere in (
        "FORCE_COLOR",
        "NO_COLOR",
        "CLICOLOR",
        "CLICOLOR_FORCE",
        "COLUMNS",
        "LINES",
        "TTY_COMPATIBLE",
        "GITHUB_ACTIONS",
        "CI",
        # The rest of what rich and rich-click read, taken from their sources
        # rather than from what has failed so far: PY_COLORS forces colour the way
        # FORCE_COLOR does and reproduced the structured-mode failure alone.
        "PY_COLORS",
        "TTY_INTERACTIVE",
        "TERMINAL_WIDTH",
        "JUPYTER_COLUMNS",
        "JUPYTER_LINES",
        "RICH_CLICK_THEME",
    ):
        monkeypatch.delenv(chosen_elsewhere, raising=False)
    # Deleting a variable reaches only what reads it from now on, and rich-click
    # read three of them at IMPORT: `FORCE_TERMINAL` from GITHUB_ACTIONS,
    # FORCE_COLOR and PY_COLORS, `WIDTH` and `MAX_WIDTH` from TERMINAL_WIDTH.
    # Every run's help and error configuration is copied from those globals, so
    # on a GitHub runner the usage-error panel stayed coloured whatever this
    # fixture deleted - five tests reading a refusal's text failed in CI and
    # nowhere else. Re-deriving them through rich-click's own defaults keeps its
    # rule and applies it to the environment this test runs in.
    monkeypatch.setattr(rich_click_globals, "FORCE_TERMINAL", force_terminal_default())
    monkeypatch.setattr(rich_click_globals, "WIDTH", terminal_width_default())
    monkeypatch.setattr(rich_click_globals, "MAX_WIDTH", terminal_width_default())
    _no_configuration_layer_reaches_in(state, monkeypatch)


def _no_configuration_layer_reaches_in(state: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Close the configuration layers the user-config redirect above leaves open.

    The app and host layers read fixed system directories - ``/etc/xdg/lsdsk``
    and ``/etc/lsdsk``, ``%ProgramData%``, ``/Library/Application Support`` -
    which exist on any machine where ``config-deploy --target app`` has run. The
    library's ``LIB_LAYERED_CONFIG_*`` variables move those roots and outrank the
    ``HOME`` and ``APPDATA`` redirected above, and the ``LSDSK___`` environment
    layer outranks every file. Measured: either
    ``LSDSK___THRESHOLDS__WEAR_WARNING_PERCENT=1`` or an ``ETC`` root holding the
    same key failed three threshold tests. The system roots are pointed at an
    empty directory rather than removed, because unset they fall back to the
    real ones; a test that deploys to one sets its own, which still wins.

    Args:
        state: This test's own directory.
        monkeypatch: Used to move the roots and clear the variables.
    """
    from lsdsk import __init__conf__

    empty = state / "system"
    for root in ("LIB_LAYERED_CONFIG_ETC", "LIB_LAYERED_CONFIG_PROGRAMDATA", "LIB_LAYERED_CONFIG_MAC_APP_ROOT"):
        monkeypatch.setenv(root, str(empty))
    user_roots = ("LIB_LAYERED_CONFIG_APPDATA", "LIB_LAYERED_CONFIG_LOCALAPPDATA", "LIB_LAYERED_CONFIG_MAC_HOME_ROOT")
    for user_root in user_roots:
        monkeypatch.delenv(user_root, raising=False)
    prefix = f"{__init__conf__.LAYEREDCONF_SLUG.upper()}___"
    for name in [name for name in os.environ if name.startswith(prefix)]:
        monkeypatch.delenv(name)


@pytest.fixture(autouse=True)
def no_logging_runtime_outlives_its_test() -> Iterator[Callable[[], None]]:
    """Put the process-wide logging runtime back down after every test.

    ``init_logging`` initialises lib_log_rich once per process and then keeps it,
    and attaches stdlib logging to it, so whichever test first initialises it
    decides the console level for every test after. A test that sets
    ``lib_log_rich.console_level=DEBUG`` then left DEBUG in force, and from
    lib_layered_config 5.7.0 - which logs its load at DEBUG - that printed into
    the next test's stderr ahead of the refusal it asserts on. Measured with a
    probe: the malformed-configuration test failed on every POSIX CI cell, the
    runtime at level 10 set by the DEBUG test, and passed wherever an earlier
    test happened to take the runtime down first - so it passed under
    ``make test`` and failed under CI's marker expression.

    The root logger is put back too, because ``runtime.shutdown()`` leaves the
    stdlib handler and the INFO level that ``attach_std_logging`` gave it: a later
    test's stdlib records then went to a handler whose runtime was gone.

    Yields:
        The same restore step, so a test can apply it mid-test and assert its effect.
    """
    root = logging.getLogger()
    handlers, level, propagate = list(root.handlers), root.level, root.propagate

    def _restore() -> None:
        if lib_log_rich.runtime.is_initialised():
            lib_log_rich.runtime.shutdown()
        root.handlers[:] = handlers
        root.setLevel(level)
        root.propagate = propagate

    yield _restore
    _restore()


@pytest.fixture(autouse=True)
def no_stream_answer_outlives_its_test() -> Iterator[None]:
    """Put back what ``safe_console`` keeps per run, after every test.

    ``main`` does this on its way out, and a test driving ``flush_streams_or_leave``
    or ``say_standard_output_failed`` directly never reaches that. The sentence
    saying stdout refused is said once per run, so a test that said it and left
    silenced the next test's sentence, and a recorded failure it left would be
    answered in the next test's flush.
    """
    yield
    safe_console.restore_original_streams()


@pytest.fixture
def seed_user_config(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Callable[[str], Path]:
    r"""Write a user-level config file where THIS platform's loader looks for it.

    A test that seeds `XDG_CONFIG_HOME` and asserts the file was read is a Linux
    test wearing an os_agnostic marker: macOS reads
    ``~/Library/Application Support/<vendor>/<app>`` and Windows reads
    ``%APPDATA%\<vendor>\<app>``, so on those runners the file is never found,
    the command renders nothing, and the assertion passes or fails for a reason
    that has nothing to do with what it meant to test.

    The identifiers come from the application's own metadata rather than being
    written out here, so a rename cannot leave the tests seeding a directory
    nothing reads.
    """

    def _seed(text: str) -> Path:
        path = _user_config_dir(tmp_path, monkeypatch) / "config.toml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    return _seed


def _point_appdata_at(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    r"""Point ``%APPDATA%`` at ``root`` and create it, as every real Windows profile has it.

    lib_layered_config deploys a user file under ``%LOCALAPPDATA%`` instead when the
    ``%APPDATA%`` directory does not exist. Pointed at a directory nobody made, a
    Windows deploy therefore wrote somewhere other than where the test looked: the
    accepted-mode control failed on finding no file, and every "the refused deploy
    wrote nothing" assertion passed whatever the deploy did.

    Args:
        root: The directory that stands in for ``%APPDATA%``.
        monkeypatch: Used to set the variable for this test only.
    """
    root.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("APPDATA", str(root))


def _user_config_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    r"""The directory THIS platform's loader reads a user-level config from.

    One decider with two readers, because the split was written out once and a
    second test wrote its own copy that only knew about XDG. That copy seeded
    a directory macOS does not read, so ten profile tests asserted against the
    shipped defaults there and failed for a reason with nothing to do with
    profiles - on the runner only, and only once the failures above them were
    cleared away.

    The identifiers come from the application's own metadata rather than being
    written out here, so a rename cannot leave a test seeding a directory
    nothing reads.

    Args:
        tmp_path: The test's own directory, which the root is built under.
        monkeypatch: Used to point the platform's variable at that root.

    Returns:
        The directory holding ``config.toml``, and under it ``profile/<name>/``.
    """
    from lsdsk import __init__conf__

    if sys.platform == "darwin":
        root = tmp_path / "home"
        monkeypatch.setenv("HOME", str(root))
        support = root / "Library" / "Application Support"
        return support / __init__conf__.LAYEREDCONF_VENDOR / __init__conf__.LAYEREDCONF_APP
    if sys.platform == "win32":
        root = tmp_path / "appdata"
        _point_appdata_at(root, monkeypatch)
        return root / __init__conf__.LAYEREDCONF_VENDOR / __init__conf__.LAYEREDCONF_APP
    root = tmp_path / "xdg"
    monkeypatch.setenv("XDG_CONFIG_HOME", str(root))
    return root / __init__conf__.LAYEREDCONF_SLUG


@pytest.fixture
def user_config_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Where this platform reads a user-level config from, as a fixture."""
    return _user_config_dir(tmp_path, monkeypatch)


@pytest.fixture
def user_config_dir_under(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], Path]:
    """The same directory, under a root whose NAME the test chooses.

    For a test about the path itself - brackets, spaces, characters a renderer
    could misread - which still has to seed the directory this platform reads.
    """

    def _under(name: str) -> Path:
        return _user_config_dir(tmp_path / name, monkeypatch)

    return _under


@pytest.fixture
def linux_config_home_set_to(monkeypatch: pytest.MonkeyPatch) -> Callable[[str], str]:
    """Set the Linux config home to exactly the value a test names, relative or not.

    Not a way to seed a configuration file - ``user_config_dir`` does that on
    every platform. This is for an ``os_linux`` test whose subject is the
    variable itself, such as a relative value the XDG spec calls invalid, which
    no directory fixture can produce. It lives here so the variable is still
    named in one file only, and it returns that name, so a test can assert that
    a message names the variable without naming it a second time.
    """

    def _set(value: str) -> str:
        monkeypatch.setenv("XDG_CONFIG_HOME", value)
        return "XDG_CONFIG_HOME"

    return _set


class _SysWithPlatform:
    """The real ``sys`` module, answering ``platform`` with another value and every other name truly."""

    def __init__(self, platform: str) -> None:
        self.platform = platform

    def __getattr__(self, name: str) -> object:
        return getattr(sys, name)


@pytest.fixture
def platform_seen_by(monkeypatch: pytest.MonkeyPatch) -> Callable[[ModuleType, str], None]:
    """Make ONE module read another ``sys.platform`` while every other reader keeps the real one.

    For a test that runs the whole CLI to reach one platform decision. Patching
    ``sys.platform`` itself reaches every library such a run loads: on a Windows
    host a faked ``"linux"`` sent lib_layered_config's dotenv loader to
    ``os.geteuid``, which Windows does not have, and the run died before the
    decision under test. The module keeps running its own code; only its
    ``sys`` answers the platform differently.
    """

    def _seen_by(module: ModuleType, platform: str) -> None:
        assert getattr(module, "sys", None) is sys, f"{module.__name__} reads no module-level sys to fake"
        monkeypatch.setattr(module, "sys", _SysWithPlatform(platform))

    return _seen_by


def _load_dotenv() -> None:
    """Load .env file when it exists for integration test configuration."""
    try:
        from dotenv import load_dotenv

        env_file = Path(__file__).parent.parent / ".env"
        if env_file.exists():
            load_dotenv(env_file)
    except ImportError:
        pass


_load_dotenv()

ANSI_ESCAPE_PATTERN = re.compile(r"\x1B\[[0-?]*[ -/]*[@-~]")
CONFIG_FIELDS: tuple[str, ...] = tuple(field.name for field in fields(type(lib_cli_exit_tools.config)))


def _remove_ansi_codes(text: str) -> str:
    """Return *text* stripped of ANSI escape sequences."""
    return ANSI_ESCAPE_PATTERN.sub("", text)


def _snapshot_cli_config() -> dict[str, object]:
    """Capture every attribute from ``lib_cli_exit_tools.config``."""
    return {name: getattr(lib_cli_exit_tools.config, name) for name in CONFIG_FIELDS}


def _restore_cli_config(snapshot: dict[str, object]) -> None:
    """Reapply a configuration snapshot captured by ``_snapshot_cli_config``."""
    for name, value in snapshot.items():
        setattr(lib_cli_exit_tools.config, name, value)


@pytest.fixture
def cli_runner() -> CliRunner:
    """Provide a fresh CliRunner per test.

    Click 8.x provides separate result.stdout and result.stderr attributes.
    Use result.stdout for clean output (e.g., JSON parsing) to avoid
    async log messages from stderr contaminating the output.

    Returns:
        CliRunner: A fresh Click test runner instance.

    Example:
        def test_help(cli_runner: CliRunner) -> None:
            result = cli_runner.invoke(cli, ["--help"])
            assert result.exit_code == 0
    """
    return CliRunner()


@pytest.fixture
def production_factory() -> Callable[[], AppServices]:
    """Provide the production services factory for tests.

    Use this when invoking CLI commands that don't need custom injection.
    Returns the ``build_production`` factory which wires real adapters.

    Returns:
        Callable[[], AppServices]: Factory returning production-wired AppServices.

    Example:
        def test_info(cli_runner: CliRunner, production_factory: Callable[[], AppServices]) -> None:
            result = cli_runner.invoke(cli, ["info"], obj=production_factory)
            assert result.exit_code == 0
    """
    return build_production


@pytest.fixture
def strip_ansi() -> Callable[[str], str]:
    """Return a helper that strips ANSI escape sequences from a string.

    Useful for comparing CLI output that may contain rich formatting
    (colors, bold, etc.) against expected plain text.

    Returns:
        Callable[[str], str]: Function that removes ANSI codes from input.

    Example:
        def test_output(cli_runner: CliRunner, strip_ansi: Callable[[str], str]) -> None:
            result = cli_runner.invoke(cli, ["info"])
            plain = strip_ansi(result.output)
            assert "version" in plain
    """

    def _strip(value: str) -> str:
        return _remove_ansi_codes(value)

    return _strip


@pytest.fixture
def managed_traceback_state() -> Iterator[None]:
    """Reset traceback flags to a known baseline and restore after the test.

    Combines the responsibilities of the former ``isolated_traceback_config``
    (reset to clean state) and ``preserve_traceback_state`` (snapshot/restore)
    into a single fixture.  Use this whenever a test reads or mutates the
    global ``lib_cli_exit_tools.config`` traceback flags.

    Yields:
        None: Test runs with isolated traceback state.

    Example:
        def test_traceback_flag(managed_traceback_state: None) -> None:
            lib_cli_exit_tools.config.traceback = True
            # State automatically restored after test
    """
    lib_cli_exit_tools.reset_config()
    lib_cli_exit_tools.config.traceback = False
    lib_cli_exit_tools.config.traceback_force_color = False
    snapshot = _snapshot_cli_config()
    try:
        yield
    finally:
        _restore_cli_config(snapshot)


@pytest.fixture(autouse=True)
def clear_config_cache() -> Iterator[None]:
    """Clear the get_config lru_cache before AND after every test.

    Every test reads its configuration layers from its own directories, so a
    Config cached by one test describes layers the next test does not have.
    Clearing only before, and only in tests that asked, let a test that seeded a
    user config leave it cached for the next test on the same worker, which
    then reported that file as the source of a value it never set.

    The function is captured before the test runs, so the clear afterwards still
    reaches the real cache when a test has monkeypatched ``get_config`` away.

    Yields:
        None: Test runs with cleared config cache.

    Example:
        def test_config_reload(clear_config_cache: None) -> None:
            config1 = get_config()
            # Cache was cleared, so this is a fresh load
    """
    from lsdsk.adapters.config import loader as config_mod

    get_config = config_mod.get_config
    get_config.cache_clear()
    yield
    get_config.cache_clear()


@pytest.fixture
def inject_config(
    clear_config_cache: None,
) -> Callable[[Mapping[str, Any]], Callable[[], AppServices]]:
    """Return a factory that provides test services with injected Config.

    Creates a services factory with the injected config loader,
    avoiding filesystem I/O while exercising the real Config API.
    Only replaces the I/O boundary (``get_config``), not the Config object itself.

    The layers are given as plain data and WRAPPED here, because every caller
    had been handing this fixture a bare ``dict`` while its annotation claimed a
    ``Config``: the double's return type is the port's contract, and a dict
    satisfies the parts of it a renderer happens to touch while failing the
    first call to a real ``Config`` method. Nothing noticed until one arrived -
    the tests annotate the fixture as ``Callable[..., Callable[[], Any]]``, which
    erases the parameter, so the type checker never saw the mismatch either.
    Wrapping at the seam keeps the call sites reading as data and makes the
    double honest.

    Args:
        clear_config_cache: Implicit fixture dependency ensuring cache is cleared.

    Returns:
        Callable[[Mapping[str, Any]], Callable[[], AppServices]]: Function that
            accepts the config layers as plain data and returns a services
            factory callable suitable for ``cli_runner.invoke(obj=...)``.

    Example:
        def test_config_display(
            cli_runner: CliRunner,
            inject_config: Callable[[Mapping[str, Any]], Callable[[], AppServices]],
        ) -> None:
            factory = inject_config({"section": {"key": "value"}})
            result = cli_runner.invoke(cli, ["config"], obj=factory)
            assert "key" in result.output
    """

    def _inject(data: Mapping[str, Any]) -> Callable[[], AppServices]:
        config = data if isinstance(data, Config) else Config(dict(data), {})

        def _fake_get_config(**_kwargs: Any) -> Config:
            return config

        prod = build_production()
        test_services = replace(prod, get_config=_fake_get_config, init_logging=init_logging_in_memory)
        return lambda: test_services

    return _inject


@pytest.fixture
def inject_config_with_profile_capture(
    clear_config_cache: None,
) -> Callable[[Config, list[str | None]], Callable[[], AppServices]]:
    """Return a factory that captures profile arguments during get_config.

    Creates a services factory with a get_config that records profile
    arguments for assertion in tests verifying --profile propagation.

    Args:
        clear_config_cache: Implicit fixture dependency ensuring cache is cleared.

    Returns:
        Callable[[Config, list[str | None]], Callable[[], AppServices]]: Function
            that accepts (Config, capture_list) and returns a services factory.
            Profile values passed to get_config are appended to capture_list.

    Example:
        def test_profile_passed(
            cli_runner: CliRunner,
            config_factory: Callable[[dict[str, Any]], Config],
            inject_config_with_profile_capture: Callable[..., Callable[[], AppServices]],
        ) -> None:
            captured: list[str | None] = []
            config = config_factory({})
            factory = inject_config_with_profile_capture(config, captured)
            cli_runner.invoke(cli, ["--profile", "staging", "config"], obj=factory)
            assert captured == ["staging"]
    """

    def _inject(config: Config, captured_profiles: list[str | None]) -> Callable[[], AppServices]:
        def _capturing_get_config(*, profile: str | None = None, **_kwargs: Any) -> Config:
            captured_profiles.append(profile)
            return config

        prod = build_production()
        test_services = replace(prod, get_config=_capturing_get_config, init_logging=init_logging_in_memory)
        return lambda: test_services

    return _inject


@pytest.fixture
def inject_deploy_with_profile_capture(
    clear_config_cache: None,
) -> Callable[[Path, list[str | None]], Callable[[], AppServices]]:
    """Return a factory with deploy_configuration that captures profile arguments.

    Creates a services factory with a deploy_configuration that records
    profile arguments for assertion in tests verifying --profile propagation
    to deployment operations.

    Args:
        clear_config_cache: Implicit fixture dependency ensuring cache is cleared.

    Returns:
        Callable[[Path, list[str | None]], Callable[[], AppServices]]: Function
            that accepts (deployed_path, capture_list) and returns a services factory.
            The fake deploy always returns [deployed_path] and appends profile to capture_list.

    Example:
        def test_deploy_profile(
            cli_runner: CliRunner,
            tmp_path: Path,
            inject_deploy_with_profile_capture: Callable[..., Callable[[], AppServices]],
        ) -> None:
            captured: list[str | None] = []
            factory = inject_deploy_with_profile_capture(tmp_path / "config.toml", captured)
            cli_runner.invoke(cli, ["--profile", "prod", "config-deploy", ...], obj=factory)
            assert captured == ["prod"]
    """

    def _inject(deployed_path: Path, captured_profiles: list[str | None]) -> Callable[[], AppServices]:
        def _capturing_deploy(request: DeployRequest) -> list[Path]:
            captured_profiles.append(request.profile)
            return [deployed_path]

        prod = build_production()
        test_services = replace(prod, deploy_configuration=_capturing_deploy, init_logging=init_logging_in_memory)
        return lambda: test_services

    return _inject


@pytest.fixture
def inject_generate_examples() -> Callable[[Callable[..., list[Path]]], Callable[[], AppServices]]:
    """Return a factory with a custom generate_examples function.

    The seam the config-generate-examples tests were missing. Six of them
    replaced ``lsdsk.adapters.cli.commands.config.generate_examples`` - the
    command module's own attribute - so what they proved was that the command
    forwards a flag to a function the test had installed, and nothing about the
    one the command really calls. This injects at the container instead, which
    is where every sibling adapter call already arrives.

    Returns:
        A function that takes the stand-in and returns a services factory.

    Example:
        def test_force_is_forwarded(
            cli_runner: CliRunner,
            inject_generate_examples: Callable[..., Callable[[], AppServices]],
        ) -> None:
            seen = []
            def spy(destination, **kwargs) -> list[Path]:
                seen.append(kwargs)
                return []
            factory = inject_generate_examples(spy)
            cli_runner.invoke(cli, ["config-generate-examples", "--destination", "/tmp", "--force"], obj=factory)
            assert seen[0]["force"] is True
    """

    def _inject(generate_fn: Callable[..., list[Path]]) -> Callable[[], AppServices]:
        prod = build_production()
        test_services = replace(prod, generate_examples=generate_fn, init_logging=init_logging_in_memory)
        return lambda: test_services

    return _inject


@pytest.fixture
def inject_deploy_configuration() -> Callable[[Callable[..., list[Path]]], Callable[[], AppServices]]:
    """Return a factory with a custom deploy_configuration function.

    Creates a services factory with the provided deploy_configuration
    function while keeping other services as production. Use this for
    testing deploy behavior with custom implementations (mocks, spies).

    Returns:
        Callable[[Callable[..., list[Path]]], Callable[[], AppServices]]: Function
            that accepts a deploy function and returns a services factory.

    Example:
        def test_deploy_called(
            cli_runner: CliRunner,
            inject_deploy_configuration: Callable[..., Callable[[], AppServices]],
        ) -> None:
            calls = []
            def spy_deploy(**kwargs) -> list[Path]:
                calls.append(kwargs)
                return [Path("/fake/path")]
            factory = inject_deploy_configuration(spy_deploy)
            cli_runner.invoke(cli, ["config-deploy", "--target", "user"], obj=factory)
            assert len(calls) == 1
    """

    def _inject(deploy_fn: Callable[..., list[Path]]) -> Callable[[], AppServices]:
        prod = build_production()
        test_services = replace(prod, deploy_configuration=deploy_fn, init_logging=init_logging_in_memory)
        return lambda: test_services

    return _inject


@pytest.fixture
def config_cli_context(
    clear_config_cache: None,
) -> Callable[[dict[str, Any]], Callable[[], AppServices]]:
    """Create CLI test context with injected config.

    Combines config creation and injection into a single fixture.
    Simpler than ``inject_config`` when you don't need a pre-built Config object.

    Args:
        clear_config_cache: Implicit fixture dependency ensuring cache is cleared.

    Returns:
        Callable[[dict[str, Any]], Callable[[], AppServices]]: Function that takes
            a config dict and returns a services factory for CLI invocation.

    Example:
        def test_config_display(
            cli_runner: CliRunner,
            config_cli_context: Callable[[dict[str, Any]], Callable[[], AppServices]],
        ) -> None:
            factory = config_cli_context({"section": {"key": "value"}})
            result = cli_runner.invoke(cli, ["config"], obj=factory)
            assert "key" in result.output
    """

    def _create(config_data: dict[str, Any]) -> Callable[[], AppServices]:
        config = Config(config_data, {})
        prod = build_production()

        def _fake_get_config(**_kwargs: Any) -> Config:
            return config

        test_services = replace(prod, get_config=_fake_get_config, init_logging=init_logging_in_memory)
        return lambda: test_services

    return _create


@pytest.fixture
def config_factory() -> Callable[[dict[str, Any]], Config]:
    """Build real Config objects from plain dicts, with no filesystem access.

    Tests use a real Config rather than a mock so they exercise the same
    lookup and provenance behaviour the application does.

    Returns:
        A factory taking the config data and returning a Config.

    Example:
        def test_thresholds(config_factory: Callable[[dict[str, Any]], Config]) -> None:
            config = config_factory({"wear": {"warning_percent": 80}})
            assert config.get("wear.warning_percent") == 80
    """

    def _build(data: dict[str, Any]) -> Config:
        return Config(data, {})

    return _build


@pytest.fixture
def source_info_factory() -> Callable[..., SourceInfo]:
    """Build provenance records without coupling tests to the TypedDict shape.

    Returns:
        A factory taking a key, a layer name and a path, returning SourceInfo.
    """

    def _build(key: str, layer: str, path: str) -> SourceInfo:
        return cast("SourceInfo", {"key": key, "layer": layer, "path": path})

    return _build


@pytest.fixture
def rendered() -> Callable[..., str]:
    """Provide a helper that returns what a Rich renderable prints."""
    return _render_to_text


def _render_to_text(renderable: object, width: int = 200) -> str:
    """Return what a Rich renderable prints, as plain text.

    Renderers return whatever shape suits the content: a bare ``Text`` when
    there is one line, a ``Group`` once caveats or headers join it. Reaching for
    ``.plain`` therefore passes on one machine and raises ``AttributeError`` on
    another, which is a property of the test rather than of the code. Printing
    it is what the user sees, so that is what an assertion should read.

    Args:
        renderable: Anything Rich can print.
        width: Console width, wide by default so assertions are not defeated by
            a column being dropped to fit.

    Returns:
        The rendered text.
    """
    from rich.console import Console

    console = Console(width=width, record=True, file=io.StringIO(), legacy_windows=False)
    console.print(renderable)
    return console.export_text()


# --------------------------------------------------------------------------
# Real-hardware coverage reporting
# --------------------------------------------------------------------------
#
# Lives here rather than in tests/e2e/conftest.py: tests/ is not a package, so
# pytest imports every conftest as the top-level module `conftest`, and a second
# one shadows this file - which test_platform_markers.py imports by name.
#
# The report itself exists because pytest captures stdout for a PASSING test, so
# a print inside one is visible only when it fails, which is backwards for
# evidence. And a run where no host was reachable skips every test and still
# renders green: `make testintegration` emits five lines ending in a
# "result":"pass" envelope, in which a sweep of six machines and a sweep of none
# look identical. pytest_terminal_summary runs in the reporting phase and is not
# captured, so the numbers appear either way.


#: Filled by the real-hardware tests as they go, one entry per host attempted.
#: They live here rather than beside those tests because `tests/` is not a
#: package: pytest imports every conftest as the top-level module `conftest`, so
#: a second one in `tests/e2e/` shadows this file, and `test_platform_markers.py`
#: imports this one by name.
PROBED: list[dict[str, Any]] = []

#: Hosts that could not be reached, so a green run names the coverage it lost.
SKIPPED: list[str] = []

#: Where the coverage is also WRITTEN, because the terminal is not a reliable
#: channel: `make testintegration` runs pytest inside bmk, which captures the
#: whole run and emits only its own {"result":"pass"} envelope, so the summary
#: below never reaches the operator through the documented entry point. A file
#: survives any capture, and `make test` leaves the previous one alone.
COVERAGE_FILE = Path(__file__).parent.parent / "e2e-coverage.json"


def record_probe(facts: dict[str, Any]) -> None:
    """Record one host's measurements for the end-of-run summary."""
    PROBED.append(facts)


def record_skip(host: str, reason: str) -> None:
    """Record that a host was not probed, and why."""
    SKIPPED.append(f"{host}: {reason}")


def pytest_terminal_summary(terminalreporter: pytest.TerminalReporter) -> None:
    """Report the coverage a hardware run achieved, whatever the outcome."""
    probed, skipped_hosts = PROBED, SKIPPED
    if not probed and not skipped_hosts:
        return

    write = terminalreporter.write_line
    write("")
    write("real-hardware coverage")
    for facts in probed:
        write(
            f"  {facts.get('host', '?'):18s} {facts.get('platform')!s:8s} "
            f"checks={facts.get('checks'):<4} disks={facts.get('disks'):<3} "
            f"buses={facts.get('by_bus')} privileged={facts.get('privileged')} "
            f"healthy={facts.get('healthy_buses')} blind={facts.get('blind_buses')}"
        )
        write(f"    / row: {facts.get('root_row')}")
        pools: list[dict[str, Any]] = facts.get("zfs_pools") or []
        for pool in pools:
            write(
                f"    zfs pool {pool.get('pool')}: lsdsk {pool.get('lsdsk_percent')}% "
                f"({pool.get('lsdsk_used_bytes')}/{pool.get('lsdsk_size_bytes')} bytes) "
                f"zpool cap {pool.get('zpool_cap')}% ({pool.get('zpool_alloc')}/{pool.get('zpool_size')} bytes) "
                f"lsdsk frag {pool.get('lsdsk_frag')} zpool frag {pool.get('zpool_frag')}"
            )
    for skip in skipped_hosts:
        write(f"  SKIPPED {skip}")

    drives = sum(int(facts.get("disks") or 0) for facts in probed)
    checks = sum(int(facts.get("checks") or 0) for facts in probed)
    platforms = sorted({str(facts.get("platform")) for facts in probed})
    write(f"  {len(probed)} host(s) probed, {len(skipped_hosts)} skipped: {checks} checks over {drives} drives")

    # The line that separates a real sweep from a sweep of nothing. Every host
    # being unreachable passes every test by skipping it, and without this the
    # terminal says the same thing either way.
    if not probed:
        write("  NO HOST WAS PROBED - this run proves nothing about real hardware")
    elif "Windows" not in platforms:
        write("  NO WINDOWS HOST WAS PROBED - SetupAPI and DeviceIoControl are untested in this run")

    summary = {
        "hosts_probed": len(probed),
        "hosts_skipped": len(skipped_hosts),
        "checks": checks,
        "drives": drives,
        "platforms": platforms,
        "windows_covered": "Windows" in platforms,
        "hosts": probed,
        "skipped": skipped_hosts,
    }
    with contextlib.suppress(OSError):
        COVERAGE_FILE.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
        write(f"  written to {COVERAGE_FILE}")
