# Developing lsdsk

**English** | [Deutsch](de/DEVELOPMENT.md)

How to set up a checkout, run the tests and release. Back to the [README](README.md).

## Setting up

[Install or update uv](INSTALL.md#install-or-update-uv) first, then:

```bash
git clone https://github.com/bitranox/lsdsk.git
cd lsdsk
uv sync --extra dev          # creates .venv with the dev tools
.venv/bin/lsdsk --version    # .venv\Scripts\lsdsk.exe on Windows
```

lsdsk needs Python 3.15, and `uv sync` fetches it if it is missing. `dev` is an extra, so a plain
`uv sync` installs lsdsk without the test and lint tools.

The project targets Linux and Windows. The test suite also runs on macOS, and committed captures
exercise each platform's reader on the other platforms.

### The lock file

`uv.lock` pins every dependency, transitive ones included, to an exact version and to the hashes of
its files. The `exclude-newer` setting under `[tool.uv]` in `pyproject.toml` keeps releases younger
than 7 days out of it. To run exactly the locked tree:

```bash
uv sync --locked
.venv/bin/lsdsk --version
```

The published package declares only lower bounds, so the lock does not protect an installation. The
cooldown in the [install line](INSTALL.md#install-lsdsk) does.

### Installing a checkout or a wheel

To put an unreleased version on your PATH, run this in the checkout:

```bash
uv tool install --managed-python --python 3.15 --compile-bytecode --exclude-newer "7 days" --exclude-newer-package "lsdsk=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" --exclude-newer-package "pwshpy=false" --exclude-newer-package "fake-winreg=false" --exclude-newer-package "lib-registry=false" .
```

For a machine without a checkout, build a wheel, copy it there and give its path in place of the
dot:

```bash
make build                   # writes dist/lsdsk-<version>-py3-none-any.whl
```

## The build system

Everything runs through [bmk](https://github.com/bitranox/bmk), which GENERATES
the `Makefile`. The first line of `Makefile` reads `# BMK MAKEFILE <version>`,
and any bmk-invoking target rewrites it, so a modified `Makefile` in your working
tree after running `make test` is expected and safe to commit.

**`make help` is the authoritative list of targets.** It greps the Makefile's own
target comments, so it cannot disagree with what actually runs. This document
deliberately does not restate it: a hand-copied list goes stale the moment bmk
regenerates the file.

The ones you will use most:

| Command                | What it does                                                           |
|------------------------|------------------------------------------------------------------------|
| `make test`            | The gate: format, lint, type-check, import contracts, security, pytest |
| `make testintegration` | Only the tests marked `integration`, which need real machines          |
| `make test-all`        | pytest and pyright on every declared Python version, not the full gate |
| `make run`             | Run the CLI through bmk                                                |
| `make build`           | Build the wheel and sdist into `dist/`                                 |
| `make push`            | Run the gate, then commit and push                                     |
| `make release`         | Tag and publish                                                        |

Run `make help` for the rest, and `bmk <command> --help` for a command's own
options.

## Tests

```bash
make test                    # the gate
.venv/bin/python -m pytest tests/ -q          # pytest alone, faster while iterating
.venv/bin/python -m pytest tests/ -q -k trend # one area
```

`make test` is the pre-push gate. It is a strict superset of any subset you might
run by hand, so a green `ruff` plus a green `pytest` is not the same signal.

### Markers

| Marker                                              | Meaning                                            |
|-----------------------------------------------------|----------------------------------------------------|
| `os_agnostic`                                       | Runs everywhere                                    |
| `os_posix` / `os_linux` / `os_macos` / `os_windows` | Skipped elsewhere, wired in `tests/conftest.py`    |
| `integration`                                       | Needs external machines; excluded from `make test` |
| `local_only`                                        | Needs this developer's fleet; never runs in CI     |

A marker only skips because `tests/conftest.py` wires it. Registering one in
`pyproject.toml` silences the unknown-marker warning and skips nothing.

### Real-hardware tests

`tests/e2e/` ships a probe to real machines over ssh and asserts the contract
there. A replayed capture proves the decoders and the builders; it cannot prove
the platform reader, because a capture already holds whatever the reader
managed to get.

They need a fleet, so the host list lives in `.env`, which is never committed:

```bash
LSDSK_E2E_HOSTS="server-a:root:linux,workstation-b:admin:windows"
```

See `.env.example` for the format. Unset, the tests skip and say so. Each run
reports what it touched, both in the terminal summary and in `e2e-coverage.json`,
because `make testintegration` prints only bmk's own result envelope and a sweep
of no machines would otherwise look identical to a full one.

### Fixtures

`tests/fixtures/hw/*.json` are captures from real machines, produced by the
production reader, with the drive serial numbers and the machine names replaced
by synthetic ones so the repository does not publish which physical units these
are. Models, firmware revisions and every measurement are as captured.

Each is named for what it holds rather than where it came from, so a test
naming one says what it is testing: `linux-sas-hba`, `linux-nvme-board`,
`linux-minimal`, `linux-usb-ehci`, `linux-zfs-filesystems`, `linux-ext4-xfs-filesystems`,
`linux-btrfs-raid1-zoned-xfs`, `windows-ahci`, `windows-usb-uas`, `windows-chipset-switch`,
`windows-storage-spaces`. `linux-sas-hba-later` is the same capture taken later, and the two deliberately share a hostname because the history
tests need it - the store refuses to mix two machines.

Refresh or add one with:

```bash
lsdsk snapshot -o /tmp/capture.json
```

then rename it, rewrite its `hostname` field, and replace the serials before
committing. A capture records the same serial in up to eleven places, including
two that hide it from any text search: the NVMe subsystem NQN embeds it in a
name string, and the sysfs `wwid` embeds it as hex. Scrubbing only the JSON
field, or only the locations you can see, leaves the real one embedded and makes
the fixture disagree with itself.

Rather than work from a list, run `pytest tests/test_fixture_serials.py`: it
decodes every location and fails naming each one whose serial differs from what
the tool reports for that drive. That is the check to satisfy before committing
a capture.

A drive's WWN identifies it as surely as its serial. On a Windows capture, keep the
NAA nibble and the OUI of the IDENTIFY WWN (words 108-111) and zero its
vendor-specific bits, in every place that carries it; the same test refuses a
Windows fixture that still publishes a real one.

Assert on bounded ranges rather than exact values for anything that changes on
its own: power-on hours and wear only climb, and an exact assertion breaks the
next time a fixture is recaptured.

## Code quality

Layer boundaries are enforced by import-linter contracts in `pyproject.toml`;
`lint-imports` checks them. Typing is pyright strict, and third-party typing gaps
are closed with typed facades rather than suppressions: see
`adapters/cli/typed_click.py` and `adapters/tui/typed_table.py`.

`make test` runs `pip-audit`. A finding is addressed by raising the floor of the
affected dependency in `pyproject.toml`, in `[project].dependencies` or in the
dev extra depending on where it lives, with the CVE noted inline.

## CI and releasing

Workflows live in `.github/workflows/` and are managed by an external template.
**Do not edit them in this repository**; change them in the template and
redistribute.

| Workflow                     | When                              |
|------------------------------|-----------------------------------|
| `default_cicd_public.yml`    | Every night, and by hand          |
| `default_release_public.yml` | A push of a `v*` tag, and by hand |
| `codeql.yml`                 | Every week, and by hand           |

A push or a pull request starts no CI run, so `make test` on your machine is what decides. The
release workflow only builds and publishes. It runs no tests.

Releasing goes through bmk (`make release` / `make ship`), which tags `vX.Y.Z`
at the version already in `pyproject.toml` and pushes the tag. The tag starts the release workflow, which publishes to
PyPI. Neither command bumps the version: `make bump-patch`, `make bump-minor`
and `make bump-major` do that. Do not bump when the version in `pyproject.toml`
is not released yet, or that version is skipped.

The workflow authenticates only through a PyPI Trusted Publisher, using its OIDC
identity. It stops before uploading if a `PYPI_API_TOKEN` secret exists.

The version lives in `pyproject.toml` and is mirrored in `__init__conf__.py` and
`.claude-plugin/plugin.json`; `tests/test_metadata_sync.py` fails when either
copy disagrees with it.

## This repository is also a Claude Code marketplace

It ships the skill at `skills/lsdsk/`. Bump `version` in
`.claude-plugin/plugin.json` on every shipped change, or existing installs never
re-fetch. `skills/lsdsk/SKILL.md` is edited only through the
`bitranox:meta-skill-writer` procedure; a guard enforces it.
