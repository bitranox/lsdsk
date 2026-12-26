# Checklist - one place that installs lsdsk or runs it once, plain `lsdsk` everywhere else

## The change this documents

`skills/lsdsk/SKILL.md` has a section "Install it, or run it once without installing" before
"Running it": the full install line with a reason per option, the run-once line, how to recognise an
old release and what to do, and the root form. Every example after it is plain `lsdsk ...`; the
snapshot into `/var/lib/lsdsk` uses the root form. The privilege section names the root command, and
the shortcut paragraph names uv's own Python 3.15. `.claude-plugin/plugin.json` describes the same two
routes.

Decisions: none - the lines are the ones INSTALL.md and `uvx_launch_args` already carry

## Ground truth (uv 0.14.0, a local index serving a 3.15-only build beside the PyPI release)

- [x] `uvx --python 3.12 lsdsk --version` printed the old release, exit 0, no warning.
- [x] The run-once line printed the new release.
- [x] An install made on Python 3.12: `uv tool upgrade lsdsk` answered "Nothing to upgrade" and the
      version stayed; the install line then replaced it with the new release on Python 3.15.
- [x] `sudo -H "$(command -v uvx)" ...` with the run-once options printed the report as root.
- [x] The PyPI version lines (curl and `irm`) both printed the current release number, and the `uvx`
      line ran unchanged in PowerShell 7 on Linux. Windows itself: not run.
- [x] The new test `test_the_skill_installs_and_runs_lsdsk_with_the_options_the_shortcut_uses` failed on
      the old text ("expected one install line, found 0") and on the new text with one plain
      `uvx lsdsk trend` put back, and passes on the new text.

## RED (old text, text-only, opus and haiku, 6 situations each)

- [x] Permanent install on a machine with only Python 3.12: both tiers guessed `uv tool install lsdsk`,
      the line that takes an old release.
- [x] Show the report once: both ran plain `uvx lsdsk report`, the same trap.
- [x] Old release with "Nothing to upgrade": both answered NOT STATED for the remedy.
- [x] Root without an install: both guessed (`sudo uvx lsdsk report`, `sudo "$(command -v uvx)" ...`).
- [x] Root with an install: both wrote `sudo "$(command -v lsdsk)" report`, which the old text does not
      hold, so that answer came from other context and is no evidence.

## GREEN (new text, opus and haiku, 9 situations each)

- [x] 18 of 18 cells right, each with a quote from the new text. Two controls included: an installed and
      current lsdsk is left alone, and an installed lsdsk is run as `lsdsk trend`, not through uvx.
- [x] Re-run after the gap fixes, 5 situations on both tiers: 10 of 10 right; the two gaps it added are
      declined below. Only line breaks changed after it.

## Skill gaps from GREEN, and their decision

- CLOSED: whether another command may take the place of `report` in the root line; Windows as
  Administrator without an install; which lines work unchanged in PowerShell.
- DECLINED, which readings need root: covered by the table under "Five things need root or
  Administrator" in the same file, outside the excerpt.
- DECLINED, whether `trend` needs earlier readings: covered by "A count is not a rate" in the same file.
- DECLINED, the uv install and the "Permission denied" repair in full: INSTALL.md owns both, linked by
  an absolute URL.
- DECLINED, no connection to PyPI, and an lsdsk installed by pip or pipx: uv is the route INSTALL.md
  documents.
- DECLINED, whether an Administrator terminal of another account finds `uvx`: a property of that
  account's PATH, not measured on Windows.
- DECLINED, whether `--compile-bytecode` matters on Windows: the reason given names root, and the
  option does no harm there, so one line serves every system.
- DECLINED, a forced reinstall of a current release: nothing to gain.
