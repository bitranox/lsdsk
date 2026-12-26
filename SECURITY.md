# Security Policy

**English** | [Deutsch](de/SECURITY.md)

## Supported Versions

| Version | Supported |
|---------|-----------|
| latest  | Yes       |

## Reporting a Vulnerability

If you discover a security vulnerability in this project, please report it
responsibly:

1. **Do not** open a public GitHub issue for security vulnerabilities.
2. Report it privately on GitHub:
   [open a private report](https://github.com/bitranox/lsdsk/security/advisories/new).
   If you have no GitHub account, email the maintainer at `bitranox@gmail.com`.
3. Include a description of the vulnerability, steps to reproduce, and any
   relevant logs or screenshots.

You can expect an initial response within 72 hours.

## Subprocess and network surface

lsdsk starts no subprocess and makes no network request, with three narrow
exceptions:

- **The Graylog log sink** is off by default. When you enable it, it opens a
  connection to the Graylog host you configure, and does nothing else.
- **Installing uv on your consent.** If you accept the offer to create a desktop
  shortcut on a machine that has no `uvx`, lsdsk can install uv for you by
  running the official astral.sh installer. It runs only after you confirm, the
  installer is pinned to a known uv version, it is confined to the single module
  `adapters/uv_bootstrap.py`, and `tests/test_no_subprocess_or_network.py` fails
  the tests if any other module shells out or opens a socket.
- **The elevation relaunch** starts lsdsk's own elevated copy: a UAC prompt on
  Windows, `sudo` on Linux and macOS. It starts no other program, and
  `--no-elevate` turns it off.

## Security Tooling

CI runs every night and by hand. It checks the code with:

- **Bandit**: static analysis for common Python security issues
- **pip-audit**: known vulnerabilities in the dependencies, from the PyPI advisory
  service. A finding there is a warning and does not fail the run
- **Ruff security rules**: the S (flake8-bandit) and B (flake8-bugbear) rulesets

**CodeQL**, GitHub's code scanning, runs every week in a workflow of its own.

`make test`, the check before every push, runs Bandit, pip-audit and Ruff too.

## Dependency Policy

- Production dependencies use minimum version constraints (`>=`). `pip-audit` checks
  them on every CI run.
- Where a transitive dependency had a known CVE, `pyproject.toml` requires at least
  the fixed version, with the CVE named in a comment.
- The [install line](INSTALL.md#install-lsdsk) uses a cooldown, so uv skips releases
  younger than 7 days.
