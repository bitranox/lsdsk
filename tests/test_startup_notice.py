"""The line an interactive start shows while lsdsk imports and reads the machine.

Measured on a slow Windows guest: after uvx prints its install line, the CLI
import takes about 1.8 s, the interactive view's import up to 1.5 s more and the
scan 1.3 s, with nothing on the screen. These tests hold what fills that gap and
that it never reaches a run somebody is not sitting at.
"""

from __future__ import annotations

import io
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from rich.console import Console

from lsdsk.adapters import startup_notice
from lsdsk.adapters.cli import safe_console
from lsdsk.adapters.startup_notice import NoStartupNotice, StartupNotice, notice_for_this_start, spinner_for

if TYPE_CHECKING:
    from typing import TextIO

LINE = "Scanning Drives ..."

#: A capture that exists, for the root options that must name a readable file.
FIXTURE = Path(__file__).parent / "fixtures" / "hw" / "linux-minimal.json"

#: The control sequence that erases the line the cursor is on.
ERASE_LINE = "\x1b[2K"


def a_terminal() -> tuple[Console, io.StringIO]:
    """A console that believes it draws on a terminal, writing into a buffer the test reads."""
    buffer = io.StringIO()
    return Console(file=buffer, force_terminal=True, width=80, color_system="standard"), buffer


def nothing_is_redirected() -> list[str]:
    """The stream answer of a start where every stream the view needs is a terminal."""
    return []


def test_a_started_notice_draws_the_line_in_bold_green() -> None:
    console, buffer = a_terminal()
    notice = StartupNotice(console)

    notice.start()
    try:
        drawn = buffer.getvalue()
    finally:
        notice.stop()

    assert LINE in drawn
    # Bold (1) and green (32) as one SGR sequence, in front of the text.
    assert "\x1b[1;32m" in drawn


def test_a_stopped_notice_hands_the_standard_streams_back() -> None:
    console, _ = a_terminal()
    before = (sys.stdout, sys.stderr)
    notice = StartupNotice(console)

    notice.start()
    # While it runs, anything printed goes above the line rather than through it.
    assert (sys.stdout, sys.stderr) != before
    notice.stop()

    assert (sys.stdout, sys.stderr) == before


def test_a_paused_notice_draws_again_on_resume_and_hands_the_streams_back_between() -> None:
    console, buffer = a_terminal()
    before = (sys.stdout, sys.stderr)
    notice = StartupNotice(console)

    notice.start()
    notice.pause()
    paused_streams = (sys.stdout, sys.stderr)
    drawn_before_resume = buffer.getvalue().count(LINE)
    notice.resume()
    drawn_after_resume = buffer.getvalue().count(LINE)
    notice.stop()

    assert paused_streams == before
    assert drawn_after_resume > drawn_before_resume


def test_every_step_may_be_taken_twice_and_in_any_order() -> None:
    console, _ = a_terminal()
    before = (sys.stdout, sys.stderr)
    notice = StartupNotice(console)

    notice.pause()
    notice.resume()
    notice.resume()
    notice.pause()
    notice.pause()
    notice.stop()
    notice.stop()
    notice.resume()

    assert (sys.stdout, sys.stderr) == before


def test_a_stream_that_cannot_encode_braille_gets_an_ascii_spinner() -> None:
    assert spinner_for("utf-8") == "dots"
    assert spinner_for("UTF8") == "dots"
    assert spinner_for("cp1252") == "line"
    assert spinner_for("ascii") == "line"


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param([], id="bare"),
        pytest.param(["--no-elevate"], id="a root option"),
        pytest.param(["--replay", str(FIXTURE)], id="a root option with a value"),
        pytest.param(["tui"], id="the view by name"),
    ],
)
def test_an_interactive_start_shows_the_notice(argv: list[str]) -> None:
    console, _ = a_terminal()

    notice = notice_for_this_start(argv, not_terminals=nothing_is_redirected, console=lambda: console)

    assert isinstance(notice, StartupNotice)


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["disks"], id="a subcommand"),
        pytest.param(["--no-elevate", "findings"], id="a subcommand after a root option"),
        pytest.param(["--help"], id="help"),
        pytest.param(["-h"], id="short help"),
        pytest.param(["--version"], id="version"),
    ],
)
def test_a_start_that_is_not_the_interactive_view_shows_nothing(argv: list[str]) -> None:
    console, _ = a_terminal()

    notice = notice_for_this_start(argv, not_terminals=nothing_is_redirected, console=lambda: console)

    assert isinstance(notice, NoStartupNotice)


def test_a_redirected_stream_shows_nothing() -> None:
    console, _ = a_terminal()

    notice = notice_for_this_start([], not_terminals=lambda: ["standard output"], console=lambda: console)

    assert isinstance(notice, NoStartupNotice)


def test_only_tui_among_the_commands_opens_the_view() -> None:
    from lsdsk.adapters.cli import cli  # the CLI is the slow import this module exists to run ahead of

    assert [name for name in sorted(cli.commands) if startup_notice.opens_the_view(name)] == ["tui"]
    assert startup_notice.opens_the_view(None)


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["dsiks"], id="a mistyped command"),
        pytest.param(["--no-elevate", "dsiks"], id="a mistyped command after a root option"),
        pytest.param(["--replay", "capture.json", "dsiks"], id="a mistyped command after a root option's value"),
        pytest.param(["--", "dsiks"], id="a mistyped command after the end of the options"),
    ],
)
def test_a_mistyped_command_shows_nothing(argv: list[str]) -> None:
    """Click refuses the word with a usage error, which the line would only flash around."""
    console, _ = a_terminal()

    notice = notice_for_this_start(argv, not_terminals=nothing_is_redirected, console=lambda: console)

    assert isinstance(notice, NoStartupNotice)


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["--profile", "disks"], id="a root option's value that happens to name a command"),
        pytest.param(["--set=display.piped_width=90", "tui"], id="a root option written with its value attached"),
        pytest.param(["--tree-density", "full", "tui", "--expand-virtual"], id="the view, with an option of its own"),
    ],
)
def test_a_value_is_not_read_as_the_command(argv: list[str]) -> None:
    console, _ = a_terminal()

    notice = notice_for_this_start(argv, not_terminals=nothing_is_redirected, console=lambda: console)

    assert isinstance(notice, StartupNotice)


def test_the_root_options_the_start_rule_skips_a_value_for_are_the_ones_the_cli_has() -> None:
    import click

    from lsdsk.adapters.cli import cli  # the CLI is the slow import this module exists to run ahead of

    taking_a_value = {
        name
        for param in cli.params
        if isinstance(param, click.Option) and not param.is_flag and not param.count
        for name in (*param.opts, *param.secondary_opts)
    }

    assert frozenset(taking_a_value) == startup_notice.ROOT_OPTIONS_TAKING_A_VALUE


#: Stands for the test's own temporary directory in a parametrised argument list.
TMP = "<tmp>"


def _under(tmp_path: Path, argv: list[str]) -> list[str]:
    """`argv` with :data:`TMP` replaced by `tmp_path`."""
    return [word.replace(TMP, str(tmp_path)) for word in argv]


def test_the_root_flags_the_start_rule_knows_are_the_ones_the_cli_has() -> None:
    """Every root option the CLI parses, help included, is a flag or an option taking a value here."""
    import click

    from lsdsk.adapters.cli import cli  # the CLI is the slow import this module exists to run ahead of

    # The help option comes from the context settings, which a bare Context would not apply.
    context = click.Context(cli, info_name="lsdsk", **cli.context_settings)
    flags = {
        name
        for param in cli.get_params(context)
        if isinstance(param, click.Option) and (param.is_flag or param.count)
        for name in (*param.opts, *param.secondary_opts)
    }

    assert frozenset(flags) == startup_notice.ROOT_FLAGS


def test_the_densities_the_start_rule_accepts_are_the_ones_the_cli_offers() -> None:
    import click

    from lsdsk.adapters.cli import cli  # the CLI is the slow import this module exists to run ahead of

    (density,) = [param for param in cli.params if "--tree-density" in param.opts]
    assert isinstance(density.type, click.Choice)

    assert frozenset(str(choice) for choice in density.type.choices) == startup_notice.TREE_DENSITIES


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["--bogus"], id="a mistyped root option"),
        pytest.param(["-x"], id="a short option the root has not"),
        pytest.param(["-"], id="a lone dash"),
        pytest.param(["--no-elevate", "--bogus", "tui"], id="a mistyped root option before the view"),
        pytest.param(["--profile"], id="a value option as the last word"),
        pytest.param(["--no-elevate", "--replay"], id="a value option as the last word after a flag"),
        pytest.param(["--no-elevate=yes"], id="a flag given a value"),
        pytest.param(["--tree-density", "dense"], id="a density the option does not take"),
        pytest.param(["--tree-density=dense"], id="a density the option does not take, attached"),
        pytest.param(["--profile", "../x"], id="a profile name the library refuses"),
        pytest.param(["--profile="], id="an empty profile name"),
        pytest.param(["--replay", ""], id="an empty capture path"),
    ],
)
def test_a_root_option_click_refuses_shows_nothing(argv: list[str]) -> None:
    """Click refuses these with a usage error, which the line would only flash around."""
    console, _ = a_terminal()

    notice = notice_for_this_start(argv, not_terminals=nothing_is_redirected, console=lambda: console)

    assert isinstance(notice, NoStartupNotice)


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["--replay", f"{TMP}/missing.json"], id="a capture that does not exist"),
        pytest.param(["--replay", TMP], id="a capture path that is a directory"),
        pytest.param(["--env-file", f"{TMP}/missing.env"], id="an env file that does not exist"),
        pytest.param(["--history-file", TMP], id="a history file that is a directory"),
    ],
)
def test_a_root_path_click_refuses_shows_nothing(argv: list[str], tmp_path: Path) -> None:
    console, _ = a_terminal()

    notice = notice_for_this_start(_under(tmp_path, argv), not_terminals=nothing_is_redirected, console=lambda: console)

    assert isinstance(notice, NoStartupNotice)


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["--tree-density", "FULL"], id="a density in another case"),
        pytest.param(["--profile", "production"], id="a profile name the library takes"),
        pytest.param(["--profile", "../x", "--profile", "production"], id="the last of two values"),
        pytest.param(["--history-file", ""], id="an empty history file, the default"),
        pytest.param(["--history-file", f"{TMP}/new.json"], id="a history file not yet written"),
        pytest.param(["--env-file", str(FIXTURE)], id="an env file that exists"),
        pytest.param(["--set", "display.piped_width=90"], id="a setting"),
        pytest.param(["--no-traceback", "--expand-virtual", "--no-record"], id="flags"),
    ],
)
def test_a_root_option_click_accepts_still_shows_the_notice(argv: list[str], tmp_path: Path) -> None:
    console, _ = a_terminal()

    notice = notice_for_this_start(_under(tmp_path, argv), not_terminals=nothing_is_redirected, console=lambda: console)

    assert isinstance(notice, StartupNotice)


def _paths_to_try(tmp_path: Path) -> list[str]:
    """Paths worth asking both judges about: empty, a file, a directory, nothing, a file nobody may read."""
    unreadable = tmp_path / "unreadable"
    unreadable.write_text("x", encoding="utf-8")
    unreadable.chmod(0)
    return ["", str(FIXTURE), str(tmp_path), str(tmp_path / "missing"), str(unreadable)]


#: ``--set`` values worth asking both judges about: one of every shape the root group refuses, and some it takes.
_SETTINGS_TO_TRY = [
    "display.piped_width=90",
    "lib_log_rich.console_level=DEBUG",
    "somebody_elses.section.key=1",
    "history.enabled=false",
    "thresholds.wear_warning_percent=5",
    "",
    "=",
    "no-equals-sign",
    "nonsense",
    "display=1",
    ".piped_width=1",
    "display.=1",
    "display..piped_width=1",
    "display.nonexistent=1",
    "display.piped_width.deeper=1",
    "dispaly.piped_width=90",
    "Display.piped_width=90",
    "lib_log_rich.x=" + "[" * 93 + "]" * 93,
    "lib_log_rich.x=" + "[" * 94 + "]" * 94,
    "lib_log_rich.x=[[[",
    "lib_log_rich.x=" + "[" * 300 + "]" * 300,
    "lib_log_rich.x=1e400",
    "lib_log_rich.x=99999999999999999999999",
    "lib_log_rich.x=a" + chr(0xDCFF) + "b",
]


def _values_to_try(option: str, paths: list[str]) -> list[str]:
    """Values worth asking both judges about, for one root option that takes a value."""
    by_option = {
        "--profile": ["production", "staging-v2", "../x", "", "bad name!", "a" * 65, "-x", "CON"],
        "--tree-density": [*sorted(startup_notice.TREE_DENSITIES), "FULL", "Storage-Only", "dense", ""],
        "--set": _SETTINGS_TO_TRY,
    }
    return by_option.get(option, paths)


def test_the_start_rule_and_the_cli_agree_on_every_root_option_value(tmp_path: Path) -> None:
    """The start rule judges each value as the root group does.

    Click's own conversion, then the checks the root group's callback makes: the
    profile name, and every ``--set`` applied as the run applies it.
    """
    import click
    from lib_layered_config import Config

    from lsdsk.adapters.cli import cli  # the CLI is the slow import this module exists to run ahead of
    from lsdsk.adapters.config.loader import invalid_profile_message
    from lsdsk.adapters.config.overrides import apply_overrides

    context = click.Context(cli, info_name="lsdsk", **cli.context_settings)
    by_name = {name: param for param in cli.params for name in param.opts}

    def the_cli_accepts(option: str, value: str) -> bool:
        try:
            by_name[option].type.convert(value, by_name[option], context)
        except click.BadParameter:
            return False
        if option == "--set":
            try:
                apply_overrides(Config({}, {}), (value,))
            except ValueError:
                return False
        return option != "--profile" or invalid_profile_message(value) is None

    paths = _paths_to_try(tmp_path)
    disagreements = [
        (option, value)
        for option in sorted(startup_notice.ROOT_OPTIONS_TAKING_A_VALUE)
        for value in _values_to_try(option, paths)
        if startup_notice.root_value_accepted(option, value) != the_cli_accepts(option, value)
    ]

    assert disagreements == []


def _a_terminal_file(path: Path) -> tuple[Console, TextIO]:
    """A console drawing into a real buffered text file, which is what a terminal stream is.

    A ``StringIO`` cannot stand in here: click resolves its default stream by
    the object's ``buffer``, which a ``StringIO`` has none of, and that is the
    path a warning took around rich's proxy.
    """
    stream = path.open("w", encoding="utf-8", newline="")
    console = Console(file=stream, force_terminal=True, width=80, color_system="standard", legacy_windows=False)
    return console, stream


@pytest.mark.parametrize("err", [True, False], ids=["stderr", "stdout"])
def test_a_line_printed_while_the_notice_runs_lands_above_it_rather_than_glued_to_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, err: bool
) -> None:
    console, stream = _a_terminal_file(tmp_path / "terminal")
    # One terminal behind both streams, as at a shell prompt.
    monkeypatch.setattr(sys, "stdout", stream)
    monkeypatch.setattr(sys, "stderr", stream)
    notice = StartupNotice(console)

    notice.start()
    safe_console.echo("Warning: a value fell back", err=err)
    notice.stop()
    stream.close()
    drawn = (tmp_path / "terminal").read_text(encoding="utf-8")

    # rich's proxy erases the line before it writes what was printed; a write
    # that went around the proxy follows the spinner's text on the same line.
    assert f"{ERASE_LINE}Warning: a value fell back\n" in drawn, repr(drawn)


def test_an_encoding_python_does_not_know_gets_the_ascii_spinner() -> None:
    assert spinner_for("no-such-encoding") == "line"


def test_a_stopped_notice_leaves_no_line_behind(tmp_path: Path) -> None:
    console, stream = _a_terminal_file(tmp_path / "terminal")
    notice = StartupNotice(console)

    notice.start()
    notice.stop()
    stream.close()
    drawn = (tmp_path / "terminal").read_text(encoding="utf-8")

    # Erased: the last thing written is the erase of the line it was drawn on,
    # not the line drawn once more for good.
    assert drawn.endswith(ERASE_LINE), repr(drawn)


class _TerminalBuffer(io.StringIO):
    """A buffer rich takes for a terminal, so a notice drawn on it is seen."""

    def isatty(self) -> bool:
        return True


@pytest.mark.parametrize(
    ("platform", "drawn_on"),
    [
        pytest.param("linux", "__stderr__", id="off Windows, the stream the view draws on"),
        pytest.param("win32", "stdout", id="on Windows, stdout"),
    ],
)
def test_the_notice_is_drawn_on_the_stream_the_view_will_draw_on(
    monkeypatch: pytest.MonkeyPatch, platform: str, drawn_on: str
) -> None:
    streams = {name: _TerminalBuffer() for name in ("stdout", "stderr", "__stderr__")}
    for name, buffer in streams.items():
        monkeypatch.setattr(sys, name, buffer)
    monkeypatch.setattr(sys, "platform", platform)
    # rich draws no live display on a dumb terminal, so the line would be on no stream.
    monkeypatch.delenv("TERM", raising=False)

    notice = notice_for_this_start([], not_terminals=nothing_is_redirected)
    notice.start()
    notice.stop()

    assert [name for name, buffer in streams.items() if LINE in buffer.getvalue()] == [drawn_on]


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["--set", "nonsense"], id="a setting with no equals sign"),
        pytest.param(["--set", "display.nonexistent=1"], id="a key the display section does not have"),
        pytest.param(["--set="], id="an empty setting, attached"),
        pytest.param(["--set", ""], id="an empty setting"),
        pytest.param(["--set", "dispaly.piped_width=90"], id="a section one typo from an owned one"),
        pytest.param(["--set", "lib_log_rich.a=1", "--set", "lib_log_rich.a.b=2"], id="two settings no table can hold"),
        pytest.param(["--set", "display.piped_width=90", "--set", "nonsense"], id="a bad setting after a good one"),
    ],
)
def test_a_setting_the_root_group_refuses_shows_nothing(argv: list[str]) -> None:
    """The root group refuses these with a usage error, which the line would only flash around."""
    console, _ = a_terminal()

    notice = notice_for_this_start(argv, not_terminals=nothing_is_redirected, console=lambda: console)

    assert isinstance(notice, NoStartupNotice)


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["tui", "--bogus"], id="an option the view does not have"),
        pytest.param(["tui", "extra"], id="an argument the view takes none of"),
        pytest.param(["tui", "--replay", f"{TMP}/missing.json"], id="a capture that does not exist"),
        pytest.param(["tui", "--replay"], id="a capture option with no value"),
        pytest.param(["tui", "--replay="], id="an empty capture, attached"),
        pytest.param(["tui", "--expand-virtual=yes"], id="a flag given a value"),
        pytest.param(["tui", "--format", "json"], id="a format the view refuses"),
        pytest.param(["tui", "--", "extra"], id="an argument after the end of the options"),
        pytest.param(["--no-elevate", "tui", "--expand-virtual", "--bogus"], id="a bad option after a good one"),
    ],
)
def test_a_view_option_click_refuses_shows_nothing(argv: list[str], tmp_path: Path) -> None:
    """``tui``'s own options are judged as the root's are: a refusal the line would only flash around."""
    console, _ = a_terminal()

    notice = notice_for_this_start(_under(tmp_path, argv), not_terminals=nothing_is_redirected, console=lambda: console)

    assert isinstance(notice, NoStartupNotice)


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["tui", "--expand-virtual"], id="the view's own flag"),
        pytest.param(["tui", "--replay", str(FIXTURE)], id="the view's own capture"),
        pytest.param(["tui", f"--replay={FIXTURE}"], id="the view's own capture, attached"),
        pytest.param(["tui", "--"], id="the end of the options and nothing after"),
        pytest.param(["--set", "display.piped_width=90", "--set", "history.enabled=false"], id="two settings"),
        pytest.param(["--set", "lib_log_rich.console_level=DEBUG", "tui"], id="a setting of a section not owned"),
    ],
)
def test_options_the_cli_takes_still_show_the_notice(argv: list[str]) -> None:
    """The control for the two refusal tests above: what the CLI takes is not made quiet."""
    console, _ = a_terminal()

    notice = notice_for_this_start(argv, not_terminals=nothing_is_redirected, console=lambda: console)

    assert isinstance(notice, StartupNotice)


def test_the_settings_the_start_rule_knows_are_the_ones_the_configuration_owns() -> None:
    """The start rule cannot import the models without slowing the start, so it carries their keys: held here."""
    from lsdsk.adapters.config.known_keys import owned_sections

    assert dict(startup_notice.OWNED_SETTINGS) == dict(owned_sections())


def test_the_view_options_the_start_rule_knows_are_the_ones_tui_has() -> None:
    import click

    from lsdsk.adapters.cli import cli  # the CLI is the slow import this module exists to run ahead of

    tui = cli.commands["tui"]
    params = tui.get_params(click.Context(tui, info_name="tui", **tui.context_settings))
    names = {
        name: isinstance(param, click.Option) and (param.is_flag or param.count)
        for param in params
        for name in (*param.opts, *param.secondary_opts)
    }

    assert frozenset(name for name, flag in names.items() if flag) == startup_notice.VIEW_FLAGS
    assert frozenset(name for name, flag in names.items() if not flag) == startup_notice.VIEW_OPTIONS_TAKING_A_VALUE


def _view_arguments_to_try(tmp_path: Path) -> list[list[str]]:
    """Whole command lines that name the view, worth asking both the start rule and the CLI about."""
    missing = str(tmp_path / "missing.json")
    tails = [
        [],
        ["--expand-virtual"],
        ["--expand-virtual=yes"],
        ["--replay", str(FIXTURE)],
        [f"--replay={FIXTURE}"],
        ["--replay", missing],
        ["--replay", str(tmp_path)],
        ["--replay", ""],
        ["--replay"],
        ["--format", "json"],
        ["--format", "nope"],
        ["--format"],
        ["--bogus"],
        ["-x"],
        ["extra"],
        ["--"],
        ["--", "extra"],
        ["--expand-virtual", "--replay", str(FIXTURE), "--expand-virtual"],
    ]
    heads = [
        [],
        ["--no-elevate"],
        ["--set", "display.piped_width=90"],
        ["--set", "nonsense"],
        ["--set", "lib_log_rich.a=1", "--set", "lib_log_rich.a.b=2"],
        ["--set", "lib_log_rich.a.b=2", "--set", "lib_log_rich.a=1"],
        ["--set", "display.piped_width=90", "--set", "display.piped_width=80"],
    ]
    return [*([*head, "tui", *tail] for head in heads for tail in tails), *heads]


def test_the_start_rule_and_the_cli_agree_on_every_command_line_that_names_the_view(tmp_path: Path) -> None:
    """The notice is drawn exactly where the CLI parses the run without a usage error.

    The oracle is the CLI itself: the root group's parse, its ``--set`` application,
    then ``tui``'s own parse and its refusal of ``--format``.
    """
    import click
    from lib_layered_config import Config

    from lsdsk.adapters.cli import cli  # the CLI is the slow import this module exists to run ahead of
    from lsdsk.adapters.config.overrides import apply_overrides

    def the_cli_refuses(argv: list[str]) -> bool:
        context = click.Context(cli, info_name="lsdsk", **cli.context_settings)
        try:
            cli.parse_args(context, list(argv))
            apply_overrides(Config({}, {}), tuple(context.params["set_overrides"]))
            # The group's own parser, unlike parse_args, hands back the command's name too.
            _found, rest, _order = cli.make_parser(context).parse_args(list(argv))
            if not rest:
                return False
            _name, command, arguments = cli.resolve_command(context, rest)
            assert command is not None
            view = command.make_context("tui", arguments, parent=context)
        except (click.UsageError, ValueError):
            return True
        return view.params["output_format"] is not None

    console, _ = a_terminal()
    disagreements = [
        argv
        for argv in _view_arguments_to_try(tmp_path)
        if isinstance(
            notice_for_this_start(argv, not_terminals=nothing_is_redirected, console=lambda: console), NoStartupNotice
        )
        != the_cli_refuses(argv)
    ]

    assert disagreements == []
