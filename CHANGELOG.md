# Changelog

All notable changes to this project will be documented in this file following
the [Keep a Changelog](https://keepachangelog.com/) format.

## [Unreleased]

## [1.17.0] - 2026-12-26

### Changed

- lsdsk needs Python 3.15. `uv` brings that Python along when the command asks for it:
  `uv tool install --managed-python --python 3.15 ... lsdsk` (the whole line is in INSTALL.md).
  Without `--python 3.15`, on a machine that only has an older Python, `uv tool install lsdsk`
  and `uvx lsdsk` quietly take the last release for that Python, and `uvx lsdsk@latest` fails.
- The desktop shortcut asks uv for its own Python 3.15. A shortcut an earlier version made does
  not, so on a machine that only has an older Python it stops starting lsdsk: run
  `lsdsk install-shortcut` once from this version to replace it.
- The Claude Code skill installs lsdsk, or runs it once, with uv's own Python 3.15 and the 7-day
  cooldown, and says how to spot and replace an old release. Its other examples are plain `lsdsk`.
- The documentation is reorganised, in English and German: a shorter README that starts with why
  lsdsk exists, one install page for uv only, and the options, exit codes and settings on their own
  pages. The pip and pipx instructions are gone.
- Runtime floors raised: `lib_layered_config>=9.2.1` and `pwshpy>=1.25.0`.

### Fixed

- SECURITY.md said GitHub's private vulnerability reporting was off. It is on, and the page links it.

## [1.16.11] - 2026-12-13

### Changed

- `--set` values are read with pydantic-core instead of orjson, through one reader the override
  parser and the start line share. An integer keeps its typed digits up to 4300 digits (before,
  309 digits and more stayed text), also inside a list, where a wide integer used to become a
  float. A value nested deeper than 1024 levels is refused as too deep, as a shallower one
  already was, instead of being taken as text. `NaN`, `Infinity`, a number too large to be
  finite and a byte that is not valid UTF-8 stay the text given, as before.
- Runtime floors raised: `lib_log_rich>=8.3.1`, `lib_layered_config>=9.1.1` and `pwshpy>=1.17.0`,
  the releases without orjson (`lib_layered_config` 9.1.1 also keeps an environment value holding
  a byte that is not valid UTF-8 as text).

## [1.16.10] - 2026-11-18

### Changed

- `lib_layered_config>=9.0.0`: the user configuration path comes from
  `DefaultPathResolver.destination_for(Layer.USER)` instead of the per-OS deployment classes 9.0.0
  removes; the dotenv loader is handed a `Path` and its `DotEnvLoad` record is read; whether a deploy
  sets file modes follows the library's POSIX-only rule without importing its internal helper.
  `DeployAction` and `DeployResult` are imported from the package root.
- `pwshpy>=1.12.2`.

### Fixed

- lsdsk behaves the same on lib_layered_config 8.0.0 as on 7.7.0. 8.0.0 refuses a relative `HOME`,
  `APPDATA` or `LOCALAPPDATA` while it builds the user configuration path. lsdsk now turns that
  refusal into its own "not an absolute path" message, naming every variable to fix, instead of
  showing the library's error. A relative `XDG_CONFIG_HOME` is still refused, though 8.0.0 would
  ignore it. 8.0.0 also raises a validation error when the target directory of
  `config-generate-examples` cannot be created; lsdsk reports it with exit code 74, as on 7.7.0. 8.0.0 gives
  other Unix platforms (FreeBSD, Solaris) the Linux layout, and the user configuration path follows
  it there.

## [1.16.9] - 2026-11-12

### Fixed

- `display_config` takes its `output_format` as the plain value too (`"json"`), as an untyped caller passes it, instead of failing with `AttributeError: 'str' object has no attribute 'value'`.
- A JSON result nested too deep to write is refused by name again under pydantic-core 2.50.4.
  That release renamed its depth refusal from "Circular reference detected" to "Maximum
  serialization depth exceeded", so on Windows, where the JSON writer stops at 98 levels,
  `config --format json` on a configuration nested that deep failed with pydantic's own
  serialization error instead of the refusal. Both wordings are recognised now.

### Changed

- Dependency floors raised: pydantic 2.14.3, pydantic-core 2.50.4 and lib_log_rich 8.2.0, and for
  development virtualenv 21.15.5 and filelock 4.2.9.

## [1.16.8] - 2026-11-09

### Changed

- The hint for one model running different firmware revisions no longer says "Level them up". lsdsk
  compares only what the drives report and knows no vendor's release list, and hardware batches of
  one model can need different revisions, so it now says to check each drive in the vendor's tool
  and update only where that offers newer firmware. The skill gives the same advice.
- Dependency floors raised: pydantic 2.14.2, pydantic-core 2.50.2 and pwshpy 1.12.0, and for
  development pytest-asyncio 1.4.1.post1, hypothesis 6.170.14, python-multipart 0.0.33,
  virtualenv 21.15.2 and filelock 4.2.6.

## [1.16.7] - 2026-11-04

### Changed

- Text a device reports (a model, serial, firmware or controller name) is cleaned of control and
  format characters faster: plain printable ASCII, which almost all of it is, now skips the
  character-by-character check. What is stripped is unchanged, and a test keeps the shortcut
  agreeing with the full check on every ASCII character.
- The PCI name tables, read once per run and shared by every lookup, are read-only: a write to
  them raises instead of renaming a device for the rest of the run. Nothing wrote to them.
- The hypervisor markers and the `/proc/swaps` field splitter are compiled once instead of on
  every call.
- Development dependency floors raised (pytest 9.2.0, hypothesis 6.170.12, ruff 0.17.3,
  hatchling 1.33.0, virtualenv 21.15.1).

## [1.16.6] - 2026-11-01

### Security

- `install-shortcut --install-uv` and the shortcut offer now start the uv installer's own shell
  (`sh`, or `powershell` on Windows) only from an absolute `PATH` directory. A program of that
  name in the folder lsdsk was started from, or reachable through a relative `PATH` entry such as
  `.`, is never run. When no absolute directory holds it, the install fails with `the uv
  installer could not start: no 'sh' in an absolute PATH directory` instead of running whatever
  was found. The installer itself also runs with only the absolute `PATH` entries, so its `curl`
  cannot come from the current folder either.

### Fixed

- When several `[lib_log_rich]` settings are refused, each is put back on its own with its own
  reason, and a valid setting beside them (such as `console_theme = "classic"`) is kept.
  Previously every warning quoted the first refused setting's reason and every changed setting
  fell back to the shipped value.
- The "Scanning Drives ..." line no longer flashes around a `--set` the root group refuses (no
  `=`, an unknown key of `[display]`, `[thresholds]` or `[history]`, a typo of one of those
  sections, an empty value, two settings that contradict each other) or around a usage error in
  `tui`'s own options (`tui --bogus`, `tui extra`, `tui --replay <missing>`, `tui --replay` with
  no value, `tui --format ...`).
- A crash before logging starts now lays out its report with the `.env` named by `--env-file`,
  rather than one found by searching up from the working directory.
- `install-shortcut --install-uv` no longer installs uv before refusing a relative
  `XDG_CONFIG_HOME` when `XDG_DESKTOP_DIR` is set. The folder the icon is copied to is now named,
  and refused, before anything is installed, as the Desktop and the menu already were. The same
  holds on Windows for a relative `%APPDATA%`/`%LOCALAPPDATA%`.
- A user configuration directory that resolves to a relative path is refused with a message naming
  the variable it came from: `APPDATA`, or `LOCALAPPDATA` where `APPDATA` does not exist, on
  Windows, `HOME` on macOS, and `XDG_CONFIG_HOME` or `HOME` on Linux. Every platform used to be told
  to set `XDG_CONFIG_HOME`, which Windows and macOS never read.
- The PowerShell launch line `install-shortcut` prints on Windows now single-quotes an argument
  that starts with `]`. PowerShell split `]b` into two arguments and refused `]@` as a parse
  error.
- A refused menu copy on Linux, and a refused `.lnk` on Windows (Desktop or Start menu), now name
  the file once. Before, the message read `at X: [Errno 13] Permission denied: 'X'`, and on
  Windows `could not write X: writing the shortcut X failed ...`.
- A launch argument or icon path that is not valid UTF-8, or that holds a control character, is
  now refused by naming that one argument, with an undecodable byte shown as the byte itself
  (`b'/opt/bin\xff/uvx'`). It used to quote the whole Exec line behind `[Errno 22]` with a
  `\udcff` escape. The exit code is still `74`.
- The Quickstart notebook installs from a checkout whose path contains a space. It put the path
  into an IPython shell line unquoted, so uv got it as two arguments and failed with
  'Distribution not found'. Both installs now run as argument lists, still show their output in
  the cell, and still fail the cell when they fail.
- The 1.16.5 entry said the test suite fails on any untracked file a local build would pick up.
  It did not for a build from a `.claude/worktrees/` checkout, where the build applies no ignore
  pattern at all, or for a file re-included by a `!` pattern under an ignored directory. The test
  now asks the build backend's own file walk, so both are caught.

## [1.16.5] - 2026-11-01

### Security

- The desktop shortcut could launch a `uvx` or `lsdsk` planted in the folder lsdsk was started
  from. On Windows, where the shortcut runs as administrator, Python's executable lookup searches
  the current folder before `PATH`, and since 1.16.3 lsdsk turned what it found into the
  shortcut's absolute target, so a `uvx.exe` left in a download folder or a cloned repository ran
  elevated on every double-click. A relative `PATH` entry (`.`, an empty entry, `bin`) had the same
  effect on every platform. lsdsk now looks for the launcher only in the absolute directories on
  `PATH`. A `uvx` or `lsdsk` reachable only through the current folder or a relative entry counts
  as not installed, so `install-shortcut` refuses with `78` and offers `--install-uv`.

### Fixed

- On Linux, a relative `XDG_DESKTOP_DIR` or `XDG_DATA_HOME` made `install-shortcut` write the
  shortcut or its menu copy into the folder lsdsk was started from and report success, and a
  relative `XDG_CONFIG_HOME` made it read the `user-dirs.dirs` in that folder to find the Desktop.
  All three are now refused the way a relative `XDG_CONFIG_HOME` already was for the icon:
  `install-shortcut` exits `78` with a message naming the variable and writes nothing, before it
  would install uv, and the offer at the interactive view says it could not create the shortcut
  and opens the view.
- On Windows, when Windows could not name the Start-menu folder, `install-shortcut` left out the
  Start-menu copy without a word and reported `ok` true. The failed lookup is now named in
  `skipped`, with `ok` false and exit `0`, the way a refused Start-menu write already was. A
  failed Start-menu lookup is also no longer reported later as the reason there was no Desktop.
- On Linux and macOS, a launcher or icon path holding a byte that is not valid UTF-8 made
  `install-shortcut` exit `70` with a `UnicodeEncodeError` traceback and no JSON envelope, and
  stopped the interactive view from opening when the offer hit it. Such a path is now refused the
  way a control character already was: `install-shortcut` exits `74` with an envelope saying the
  path is not valid UTF-8, and the offer says it could not create the shortcut and opens the view.
- A source distribution built from a working checkout could include files that were kept out of
  git only by `.git/info/exclude`, because the build walks `docs/` whole and does not read that
  file. Published releases were not affected: CI builds from a clean clone. The local material
  is now ignored by the root `.gitignore`, and the test suite fails on any untracked file a
  local build would pick up, including one hidden only by a nested `.gitignore`, which the build
  does not read either.
- The "Scanning Drives ..." line no longer flashes around a usage error in the root options: a
  mistyped option, an option missing its value, a `--tree-density` or `--profile` the tool
  refuses, or a `--replay`/`--env-file` that is missing or unreadable.
- A Ctrl+C that lands while the "Scanning Drives ..." line starts or stops now exits with `130`
  and leaves the cursor visible and both standard streams restored, instead of printing a
  traceback.
- When both a `[lib_log_rich]` setting and its `LOG_*` environment variable hold a value the
  logging library refuses, each warning now gives its own value's reason, instead of the
  setting's warning quoting the variable's.
- The default page's own headings, `Topology on` and `Findings on`, and the report banner now
  stay on one line at every width like the section titles, so the hostname is no longer stranded
  on a line of its own. A narrow banner gives up the board, the virtual count and then the disk
  count before it cuts the hostname.
- The interactive SMART page is laid out at the window's width, as `lsdsk smart` is at a
  terminal's, instead of at 120 columns whatever the window: in a narrow window the attribute
  tables no longer keep columns the printed view gives up, and in a wide one nothing is cut that
  fits.
- When the shortcut offer creates a shortcut without its icon because the icon could not be
  copied, it now says so on stderr and names the error; it said only "Shortcut created".
- A refused write (the shortcut, its menu copy, a snapshot, the counter history) now names the
  file asked for, the same on every run; it named a random `.<name>.<random>.tmp` beside it.
- A `config-deploy --force` that replaces a broken configuration file no longer also prints
  `[ERRO] config_file_invalid` from the configuration library after lsdsk's own warning that the
  file is skipped. lsdsk now requires lib_layered_config 7.7.0 or later, which reports a refused
  file at debug level.
- When `curl` is missing, the uv installer's error now names `lsdsk-uv-installer` rather than
  putting the download URL where the failing program goes.
- On Windows, an argument of the `It launches:` line holding `& | < > ^` is now double-quoted, so
  the line also runs pasted into cmd; 1.16.2's note that it is how cmd reads it was wrong for
  those. The line is the CreateProcess form; cmd still expands `%NAME%` in it.
- On Windows, the `In PowerShell:` line now hands the program exactly the arguments it shows:
  non-ASCII spaces, a leading `~`, single-dash words and a bare `--` are written as quoted
  literals, where PowerShell split, expanded or refused them.
- `notebooks/Quickstart.ipynb` installs the checkout it runs in, so CI's "Execute notebooks" job
  tests the commit under test. It used to install `git+https://github.com/...` every time, which is
  the pushed default branch, so a pull request's notebook run tested the code already there.
  Outside a checkout (a downloaded notebook) it still installs from GitHub.

## [1.16.4] - 2026-10-30

### Fixed

- With lib_layered_config 7.5.0 installed, `lsdsk config-deploy --target user --force` crashed
  with exit 70 (`AttributeError: 'str' object has no attribute 'value'`) when a deployed file was
  broken and a `.env` was found. 7.5.0 reads each layer's name as a `Layer` member, and lsdsk
  passed the plain name the configuration's own provenance reports. lsdsk now passes the member,
  which works on every version of the library.

### Changed

- Requires lib_layered_config 7.6.0 or later.

- When `lsdsk install-shortcut` writes the Desktop shortcut but cannot add its copy to the
  application menu (Linux) or the Start menu (Windows), `--format json` now reports `ok` false
  and names that copy and the cause in `skipped`. Before this, the envelope said `ok` true with
  `skipped` empty, and only a stderr warning mentioned the missing copy. The exit code is still
  `0`, because the shortcut itself is in place. Text output prints the same sentence on stderr
  as a `Warning:` line, and the shortcut offer does the same after "Shortcut created at ...".

## [1.16.3] - 2026-10-29

### Fixed

- A uv installer download that failed (no network, a refused download) was still reported as
  "uv was installed but uvx is still not on PATH": `curl ... | sh` exits with the shell's code,
  and an empty script exits 0. The installer is now fetched first and run only when the download
  succeeded, so `install-shortcut --install-uv` and the shortcut offer report "the uv installer
  failed (exit N)" with curl's own exit code.
- `lsdsk install-shortcut` and the shortcut offer wrote a relative launcher (`bin/uvx`,
  `bin/lsdsk`) when `uvx` or `lsdsk` was found through a relative PATH entry, or on Windows in the
  current directory. That runs nothing from the Desktop, and Windows refused the `.lnk`. The
  launcher is now always an absolute path.
- On Windows, `lsdsk install-shortcut` now prints a second line, `In PowerShell: & ...`, below
  `It launches: ...`. The cmd form 1.16.2 printed is a parse error in PowerShell when its program
  is quoted, so 1.16.2's note that the line is how PowerShell reads it was wrong. An argument
  PowerShell would read as syntax (a `$`, a quote, a parenthesis) is written there as a
  single-quoted PowerShell string.
- With a relative `XDG_CONFIG_HOME`, `lsdsk install-shortcut` now exits `78` (`CONFIG_ERROR`)
  naming the configuration directory, rather than `74` (`IO_ERROR`) with "could not write the
  shortcut" and the file named as a directory.
- On Python 3.11-3.13, a Desktop folder behind a parent folder the account cannot enter no longer
  makes `install-shortcut` exit 13 without a JSON envelope, or the shortcut offer raise before the
  interactive view. It is treated as no desktop, as Python 3.14 already did: `install-shortcut`
  refuses with exit 78 and its `CONFIG_ERROR` envelope, and the offer stays silent.
- When `install-shortcut` or the shortcut offer writes the Desktop shortcut but the copy into the
  application menu (Linux) or the Start menu (Windows) fails, the command now succeeds and prints a
  warning naming the menu path and the cause. It exited 74 (or 13) saying the shortcut could not
  be written while the Desktop shortcut was already there.
- The Linux `.desktop` entry declares one main category (`Categories=System;Monitor;`), so
  desktop-file-validate accepts it without a hint and a menu no longer lists lsdsk twice.
- A warning printed while "Scanning Drives ..." is on screen, such as a configuration value that
  fell back, appears on its own line above the spinner instead of glued onto it.
- A mistyped command, such as `lsdsk dsiks` at a terminal, no longer flashes the
  "Scanning Drives ..." line around the usage error.
- Ctrl+C in the first milliseconds of a start no longer prints a traceback: neither the package
  nor the entry point imports anything before the interrupt guard.
- A crash report is laid out by the run's own configuration, so a
  `--set display.traceback_*_limit` applies to it. The elevated copy's crash report no longer
  reads a `.env` from the working directory and no longer prints a stray
  `[INFO]: configuration_merged` line.
- Every section title that names the machine (`Disks on`, `Controllers on`, `Filesystems on`,
  `Disk health on`, `Counter trends on`, `SMART attributes on`) stays on one line at every width.
  Below its own length it is cut with `>` instead of wrapping and leaving the hostname on a line
  of its own, and a table's title no longer wraps at the width of its columns on a console wide
  enough for it.
- The interactive disk page no longer draws a column that `lsdsk disks` has just given up at the
  same width. On a page whose rows carry no severity marker it fitted one cell too generously, so
  at about ten widths per machine it showed one column more than the printed table. 1.15.4 said
  the two keep the same columns at every width; at a few widths the page keeps one FEWER, because
  its table spends a cell on each column's outer edge and on its marker and gives up a column
  rather than cut the device name.
- A capture naming one device in two btrfs member lists no longer makes the disk-usage build take
  time in proportion to the square of the list (a crafted 4.3 MB replay took 23 seconds); each
  list is now joined from its members' own mounts. The kernel lists each filesystem once, so a
  real capture never reached it.
- Folding a pooled drive's hidden interface into the record kept for it no longer compares every
  removal relation with every earlier one, so a drive naming thousands of relations is read in
  linear time, still in first-seen order and once each.
- The README said the uv installer runs through `sh` and `curl`; on Windows it runs through
  PowerShell.

### Changed

- Requires pwshpy 1.11.0 or later (raised in 1.16.1 without a note): a `.lnk` Windows refuses
  for lack of rights is reported as access denied, exit 13, only from that version on.
- Requires lib_layered_config 7.4.2 or later.

## [1.16.2] - 2026-10-29

### Fixed

- `lsdsk install-shortcut` on Windows prints the launch the way cmd and PowerShell read it
  (`"C:\...\uvx.exe" --exclude-newer "7 days" ...`). It printed POSIX single quotes there, so the
  line could not be pasted into a Windows shell. Linux and macOS keep the shell form.
- A Windows `.lnk` that Windows refuses to save for lack of rights now exits `13`
  (`PERMISSION_DENIED`), as a refused icon copy on the same machine does; it exited `74`
  (`IO_ERROR`). Any other refusal still exits `74` with the HRESULT in the message.

## [1.16.1] - 2026-10-29

### Fixed

- The interactive view no longer crashes with `NoMatches` when Textual refreshes the footer while
  the page tabs or the detail panel are not mounted (seen once on a heavily loaded machine). The
  page-gated keys then answer "not offered" instead.

## [1.16.0] - 2026-10-27

### Added

- Windows gets the desktop shortcut too: `lsdsk install-shortcut` and the interactive view's offer
  write `lsdsk.lnk` to the Desktop Windows names for the account (a OneDrive Desktop included) and
  to the Start menu, with the lsdsk icon. The shortcut starts lsdsk as Administrator, so Windows
  asks once through UAC and the view opens in that one window. It is written through pwshpy's
  shortcut API; the module that does it starts no process, and the guard that pins pwshpy's reach
  now names it beside the elevation relaunch.
- An interactive start shows a bold green "Scanning Drives ..." line with a spinner from the moment
  Python starts until the view opens, so the seconds spent importing and reading the machine are no
  longer a blank window. It gives way to the shortcut offer and the elevation prompt, and never
  appears for a subcommand, `--help`, `--version`, a pipe or a redirect.

## [1.15.6] - 2026-10-27

### Fixed

- Every command crashed at start with `TypeError: stream must be a member of ConsoleStream, got
  'custom'` (exit 70) on a fresh install, `uvx lsdsk` and the desktop shortcut included, because
  the resolver picked lib_log_rich 8, which takes its console stream and theme as enum members
  rather than strings. lsdsk now passes the enum members and requires lib_log_rich 8.0.1 or newer.

### Added

- The README shows the lsdsk logo.

### Changed

- Requires pwshpy 1.9.0 or later.

## [1.15.5] - 2026-10-24

### Changed

- The lsdsk skill explains a drive under a "Graphics Port" in `lsdsk topology`: some Intel CPU (or
  older northbridge) root ports carry the PCI ID name of the graphics slot while the board wires
  them to an M.2 socket, so the drive is not misplaced; read the port's full name from the JSON
  form and check the board manual before calling a device misplaced.

## [1.15.4] - 2026-10-24

### Fixed

- `lsdsk install-shortcut` and the shortcut offer work when the user `config.toml` is a symlink, as
  home-manager or stow leave it. The command died with a bare `StopIteration` (exit 70, no
  envelope), and a `y` or `d` answer at the offer took the whole run down. The icon now lands in the
  configuration directory you see, the do-not-ask-again write edits the link's target and keeps the
  link, and where no user configuration path can be named (a relative `XDG_CONFIG_HOME`) the command
  exits `74` with an envelope and the offer warns and carries on.
- A uv installer that failed (no curl, no network, a refused download) was reported as "uv was
  installed but uvx is still not on PATH". Both the command and the offer now say "the uv installer
  failed (exit N)" with the manual install line for the platform, and the command exits `78`.
- `lsdsk install-shortcut --install-uv --format json` printed the installer's progress ahead of the
  envelope, so the output did not parse. The installer's output now goes to standard error.
- The Linux `.desktop` entries quote `Exec` and `Icon` the way the Desktop Entry spec requires:
  double quotes with the spec's escapes and `%` written `%%`, where they used a shell's single quotes
  that `desktop-file-validate` rejected. A control character in a launch argument or the icon path
  is refused (exit `74`, the offer warns) and nothing is written, where a newline used to end the key
  and inject another.
- The launchers are written atomically, replacing a symlink at the destination rather than writing
  through it and making its target executable. A failed write leaves the previous file intact.
- With `XDG_DESKTOP_DIR="$HOME/"` in `user-dirs.dirs`, the spec's way of turning the desktop off,
  `install-shortcut` refused with "no desktop folder at" the home folder, which plainly exists. It
  now says `user-dirs.dirs` turns the desktop off, and keeps "no desktop folder at <path>" for a
  folder that is really missing.
- The do-not-ask-again answer no longer throws away a `display` that is not a table, such as a
  `[[display]]` array: it writes nothing and warns "Could not save the do-not-offer setting".
- Ctrl+D at the shortcut question, or at the uv-install question behind it, ended the whole run with
  `130`. End of input now answers "not now" and "no", and the interactive view opens.
- The elevated copy the interactive view starts, and any run already holding root or Administrator,
  no longer offers the desktop shortcut. The copy asked a second time for one start, and a "never"
  answered there was written by that account into your own configuration directory, as a file every
  later unprivileged run refused with exit `13`.
- The elevated copy reads no `.env` unless `--env-file` names one. It searched the directory you
  typed in and its parents like a plain run, so a `.env` left there chose the copy's history store,
  log levels and Graylog destination.
- Logging takes its `LOG_*` lines from the `.env` the configuration loader read. It ran a search of
  its own that stopped at a `.git` or `pyproject.toml` and never read the per-user `.env`, so one run
  could take its configuration from one file and its logging from another, or from none.
- A subcommand's `--help` and `-h` print their page and exit `0` while a configuration file is
  broken. Every subcommand used to exit `78` before printing anything, `config-deploy --help`
  included, the page of the command that replaces such a file.
- A `config-deploy` without `--force` that names a mode set in a `config.toml` it keeps now says the
  file is kept. The warning gave the reason meant for a replaced file, "config-deploy rewrites that
  file", while the run left it untouched.
- A `config-deploy` without `--force` over an existing `config.toml` keeps that file and creates the
  `config.d` files beside it, which outrank it, so a value such as `wwn_width = 40` silently became
  the shipped `24` while the deploy reported success. It now names each such value with both files
  and both values, followed by a hint on how to keep them.
- A `config-deploy --force` past a configuration file that no longer parses kept the run's `.env`
  for the rest of the run. The reread dropped it, losing its display and threshold values, its
  `LOG_*` lines and an `enabled` set there.
- Ctrl+C in the first moment after starting lsdsk, while it is still importing, exits `130` without
  a traceback. It printed 37 to 64 lines through the import machinery. `python -m lsdsk` gets the
  same guard.
- On Linux, a btrfs whose mountinfo source is a loop or zvol member, with another member on a disk,
  is now stat-ed and walked. The filesystems section drew its row with every figure `-` and no
  refusal saying why.
- On Linux, a btrfs with a long member list no longer costs time and memory quadratic in its
  members: a 100 KB replay naming 8,000 members took 12 s and 4.2 GB.
- On Windows, a pooled drive that backs two Storage Spaces is linked to both. Only the first Space
  its removal relations named got it, so the second kept its `pool-members` refusal and the scan
  reported itself incomplete; which one won depended on the order Windows listed them. The drive's
  `used by` names one use per Space.
- On Windows, a drive published under both the ordinary and the hidden disk class keeps its link to
  the Space it backs. The hidden twin, the only record holding that link, was dropped whole, so the
  drive read `not mounted`. It is still listed once.
- A Storage Spaces drive's use reads `space:PhysicalDrive4 -> D:`, the way the Space's own row
  writes its volume, where it read `-> D:\`.
- The privilege note names "the SATA link (disk and link columns)" only for a SATA drive whose
  IDENTIFY was refused and whose drive and link figures are both missing. A USB bridge refusing
  IDENTIFY, and a non-root Linux run whose links come from sysfs, got a sentence about dashes that
  were not on the page.
- The interactive disk page keeps the columns `lsdsk disks` keeps at the same width. It counted the
  gutter and a gap twice, so for about five columns after each point where `lsdsk disks` took a
  column back, the page still left it off.
- The slots section's board line and each SMART disk heading stay on one line on a narrow console.
  The tail ("3 free", "15 attributes") wrapped onto a line of its own that read as a second heading;
  fields are now given up whole, and the name is cut with the ASCII mark only where nothing else
  fits.
- A counter rate that rounds across a band boundary is written in the band it lands in: 9.96 an hour
  read `10.0` and now reads `10`, 0.0996 read `0.100` and now reads `0.1`, in the trend table and in
  a finding's sentence alike.

## [1.15.3] - 2026-10-24

### Changed

- The usage skill says what blank `disk` and `link` speeds on a Windows SATA drive usually mean:
  lsdsk ran unelevated, since ATA IDENTIFY is their only source there. It names the three signals
  that show it and that an elevated run brings both back, and that `port` is never read directly
  on Windows (`-` unelevated, at most a `>=` floor elevated).

## [1.15.2] - 2026-10-23

### Fixed

- `lsdsk install-shortcut` no longer exits with a raw operating-system error number when the
  shortcut or its icon cannot be written. A directory where the file goes used to leave `21`, and
  a missing path would have left `2`, which is a usage error here. It now exits `13` when the write
  was refused for permission and `74` for any other failure, like `snapshot` and `record`. Under
  `--format json` it now prints an `ok`-false envelope naming the file, where it used to print
  nothing.

### Changed

- The usage skill now covers the desktop shortcut:
  - Windows, which has no shortcut yet, and an account with no desktop folder (both refused with
    `78`);
  - the files written on Linux and macOS, the exit codes and JSON;
  - when the bare-`lsdsk` offer stays silent.

  It also corrects when the uv installer runs, what the "does not go online" section lists, and a
  stale claim that lsdsk cannot tell which pool a disk belongs to.

## [1.15.1] - 2026-10-22

### Fixed

- A start at a terminal on a server with no graphical interface no longer offers a desktop
  shortcut. The offer, and `lsdsk install-shortcut`, now require the account's desktop folder to
  exist and never create it; the command refuses there, naming the folder it looked for. On Linux
  the folder is read from `~/.config/user-dirs.dirs`, so a localised desktop such as
  `~/Schreibtisch` gets the shortcut where it used to land in a `~/Desktop` nobody sees.
- The shortcut question showed its three answers without the letter to type for each: Rich read
  `[y]`, `[n]` and `[d]` as markup and dropped them.
- The startup questions no longer run together: the shortcut offer's follow-up lines and the line
  printed before sudo's or Windows' elevation prompt each start after a blank line.

### Changed

- The CI workflows pin every third-party action to a commit sha.
- `lib_log_rich` floor raised to 6.5.7.

## [1.15.0] - 2026-10-21

### Added

- A desktop-shortcut feature. `lsdsk install-shortcut` writes a desktop launcher for the tool, so
  you need not remember the command; `--install-uv` lets it install uv first when none is present.
  On a qualifying interactive start lsdsk also offers the shortcut once, with a three-way answer:
  create it, not now (asked again next time), or never. The offer fires before the elevation
  relaunch, while there is still a terminal to answer it. Linux gets a `.desktop` entry and macOS a
  `.command` file, each carrying a disk-and-pulse icon. Windows is not supported yet: there the offer
  stays silent and `lsdsk install-shortcut` refuses.
- `display.offer_desktop_shortcut` (default `true`), which turns that interactive offer off when
  set to `false`. Answering "never" at the prompt writes exactly this.
- A consent-gated uv bootstrap: when the shortcut is accepted on a machine with no uv, lsdsk can
  run the official, version-pinned astral.sh installer, only after you confirm.

### Changed

- The "starts no subprocess, makes no network request" posture now carries one consent-gated
  exception, the uv install above. It is confined to the single module `adapters/uv_bootstrap.py`
  and enforced by `tests/test_no_subprocess_or_network.py`.

## [1.14.1] - 2026-10-20

### Tests

- Added an end-to-end test for the RAM-disk arm of the Windows "diskless drive" rule. A RAM disk
  sits on no disk this tool lists, so a failed extents query on one blocks nothing and the disk it
  could name stays `not mounted` rather than `undecided`. The CD-ROM arm has a committed capture;
  no reachable machine reports `DRIVE_RAMDISK` (every RAM-disk driver reports `DRIVE_FIXED`), so the
  RAM-disk arm is pinned by replaying a capture that carries such a volume. No behaviour change.

## [1.14.0] - 2026-10-20

### Added

- On Windows, the drives in a Storage Spaces pool are now read like any other drive: health,
  SMART, wear, link and every finding. Windows takes a pooled drive out of the ordinary disk list
  and keeps it in a list of its own, which lsdsk now reads as well. Each such drive's `used by`
  names the pool's virtual disk it backs, such as `space:PhysicalDrive4 -> F:\`, where it would
  otherwise have read `not mounted`. The JSON `kind` of a use gains the value `space`, and a
  Windows snapshot records each disk's instance identifier and, for a pooled drive, the devices
  Windows lists as removed with it.

### Changed

- On Windows, a Storage Spaces virtual disk no longer carries the `pool-members` refusal once one
  of its drives was read, so a scan of such a machine can now be complete. It keeps the refusal
  when none of its drives could be found and linked to it, which is also how a snapshot taken by
  an earlier version replays.

## [1.13.0] - 2026-10-19

### Changed

- `config-deploy` reads what the deploy reads through lib_layered_config 7.2.0's public
  `read_deploy_config` and `deploy_config_paths`, instead of the library's private
  `core.read_config_for_deploy` and a copy of its destination chooser. What the command does is
  unchanged: a forced deploy still reads past a broken file it rewrites, and the warning about modes
  set in a file the deploy rewrites names the same files. Requires lib_layered_config 7.2.0.
- A configuration file holding an integer outside -2**63 to 2**64-1 (a YAML drop-in can write one
  as a long hex literal) is now refused when it loads, as a configuration error: exit 78, naming
  the file and the key, the same as a file that does not parse. It used to load, and the one
  unusable key was ignored with a warning. Requires lib_layered_config 7.3.0, which refuses such a
  number because JSON cannot carry it.

### Fixed

- On Linux, a CD, DVD or Blu-ray drive is now kind `optical` (`OPTICAL` in the tables) instead of
  `HDD`. The kernel reports such a drive as rotational, and that flag used to decide its kind; the
  SCSI peripheral device type the reader already records now does. The JSON `kind` field gains
  the value `optical`.
- On Windows, a Storage Spaces virtual disk now names the gap it really leaves. Windows hides the
  drives in a pool from the disk list, so none of them is asked for its health, and the scan
  used to report that only as the virtual disk refusing IDENTIFY and SMART, three lines that blamed
  the wrong device. It now carries one `pool-members` refusal saying the pool's drives went unread.
  The scan still reports incomplete, because it is.
- On Linux, every member of a btrfs filesystem spanning several disks now shows its mount under
  `used by`, and the filesystems section lists all of its disks. mountinfo names only one member,
  so the others used to read `-` and were missing from the filesystem's row. The members are read
  from the kernel's list under `/sys/fs/btrfs`; a snapshot records their device numbers, never the
  filesystem's UUID. A btrfs member of no mounted filesystem now reads `not mounted`. A snapshot
  taken by an earlier version replays as before.
- On Linux, a drive that refused an ATA passthrough command with sense data, such as a virtual SCSI
  disk with no ATA translation, was recorded as `SG_IO transport failure: host=0 driver=8`. The
  kernel's DRIVER_SENSE code means the device answered, so the refusal now reads
  `SG_IO SCSI status 0x02: sense key 0x5 ILLEGAL REQUEST, ASC/ASCQ 0x20/0x00`, with the sense key
  and the additional sense code the device returned. A refused SCSI passthrough on Windows names
  them the same way. The scan still reports the reading as refused either way.

## [1.12.0] - 2026-10-19

### Added

- A SATA or SAS drive whose port capability was not read, but whose link runs at the drive's own
  maximum, now shows `>= 6G` under `port` instead of `-`, because the running link proves the port
  supports at least that rate. The disks table, both trees, the interactive disk page and the
  detail panel draw it with the legend `>= at least: proven by the running link`, and the detail
  panel's `achievable` shows the drive's figure, which the bound makes exact. No finding reads
  it: `link.port_max_gbps` stays null in the JSON, and every rule still needs both ends.

### Changed

- The interactive disk page fits its columns to the window as `lsdsk disks` fits them to a terminal,
  through the same fitting code: the link figures' bandwidth goes first, then the identity columns
  by priority, while `device`, `port`, `disk` and `link` stay. It fits again when the window
  changes. Below about 130 columns `disk` and `link` used to sit off the right edge.

### Fixed

- Under `PYTHONUNBUFFERED=1`, which Docker images and CI jobs often set, `lsdsk --help | head`
  exited 1, the code for an actionable finding, and help written to a full disk exited 28 with a raw
  `OSError` line. Every command's help now goes through the same guarded writer as `--version`, so
  these exit 141 and 74 with the usual one-line message. The help text is byte for byte what it was,
  colour included.
- `config-deploy` now names a permission mode set in a file it rewrites, such as a `user_file` in the
  user copy that `--target user` replaces, as it already named a mode from a `.env` file. The deploy
  never reads a file it is about to replace, so such a value decided nothing, while `lsdsk config`
  still reported it as in force and nothing mentioned it - an invalid one like `"nonsense"` included.

### Tests

- A new committed capture, `linux-ext4-xfs-filesystems`, taken by the production reader as root on a
  virtual machine with an ext4 and an xfs disk mounted. Its filesystem figures are held against what
  `df -B1`, `e2freefrag` and `xfs_spaceman -c freesp` reported on that machine, so the Linux
  `statvfs` and `FS_IOC_GETFSMAP` paths are checked against a real kernel's answer rather than only
  against hand-built captures. The capture-wide refusal check now requires every refusal to be one
  the capture recorded, since this guest's virtual disks genuinely reject ATA passthrough.

## [1.11.0] - 2026-10-19

### Added

- On Linux and macOS the interactive view asks for root through sudo before it reads anything, as it
  asks for Administrator on Windows. Every SMART figure needs root there, so a non-elevated start
  says why a password prompt is coming and, if sudo grants root, restarts as root in the same
  terminal and hands back its exit code. If you refuse, mistype the password or are not allowed,
  the view opens unelevated with a bold "NOT ELEVATED" line that says sudo did not grant root (sudo
  answers all three the same way, so the line names all three). It does not ask on a Linux machine
  whose disks have no device node to open, such as a container, where root could not read them
  either. On macOS the root copy still ends at "cannot read hardware on 'darwin'", since lsdsk has
  no macOS reader yet. `--no-elevate` and `display.auto_elevate = false` turn the asking off on
  every platform.

### Security

- The elevated copy no longer imports Python code from the directory lsdsk was started in. It ran
  as `python -m lsdsk`, which puts the working directory first on the module search path, so a
  file such as `rich.py` or a folder named `lsdsk` lying there was imported with Administrator or
  root rights. It now runs as `python -P -m lsdsk`. This applied to the Windows relaunch since 1.10.0.

### Changed

- pwshpy is a dependency on every platform now, with 1.5.0 as the floor: before that release a
  refused sudo password came back as exit code 1, which is lsdsk's own "findings" code, instead of a
  refusal.
- An elevated copy killed by a signal hands back the shell's exit status, 128 plus the signal
  number, instead of a negative code no process can exit with.
- `--replay` refuses a capture whose free-extent summary contradicts itself as a bad file, where it
  used to draw it: a count without its total or largest, figures beside a refusal, a histogram that
  does not add up to the total, or a total the counted extents could not hold. lsdsk never writes
  such a summary, so only an edited capture is affected.
- An ext3 filesystem gets a `frag` figure and the free-space detail, as ext4 does: every ext3 mount
  on a current kernel is served by the ext4 driver, which can list its free extents. ext2 still has
  none, because a kernel built with the separate ext2 driver cannot list them, and asking would
  report a refusal for a filesystem that has nothing to read.
- Windows: reading the fragmentation of a nearly full volume no longer expands every used cluster
  of its bitmap. Long stretches of used clusters are skipped, which measured about 300 times faster
  on an all-used bitmap (0.2 ms instead of 60 ms per MiB, so about 1.8 s per TiB of a full volume
  saved); a bitmap of scattered clusters costs what it did.

### Fixed

- Windows: a volume bitmap answer that cannot be the whole volume is recorded as a refused
  fragmentation reading instead of being scored. That covers an answer reporting success with fewer
  clusters than its own header promised, an answer shorter than its header (which used to read as
  an empty volume), and a driver whose answers describe a volume of a different size from one call
  to the next, which used to keep the walk asking forever.
- The README's animation and screenshots show `lsdsk` in the title bar with no version beside it,
  so they no longer read one release behind after every version bump.
- On a console that cannot print every character, such as cp1252 or cp437 on Windows, lsdsk now
  replaces only the characters that console lacks. Before, one check mark in a line made it rewrite
  every other symbol in that line too, so an ellipsis or a typographic apostrophe the console could
  print became `...` or `'`, and a box rule cp437 can draw became `|`. A character with no ASCII
  form is now spelled out (`\u4e2d`) on standard error, which escapes what it cannot encode, and
  still becomes `?` on a standard output that refuses it.
- A `.env` file no longer changes what `config-deploy` writes behind `lsdsk config`'s back. Logging
  copied every line of the nearest `.env` into the environment, so a line such as
  `LSDSK___LIB_LAYERED_CONFIG__DEFAULT_PERMISSIONS__USER_FILE=0o604` in the directory you ran lsdsk
  from deployed the user configuration with mode 0604, while `lsdsk config` did not show that
  value at all. Logging now takes only the `LOG_*` lines, never over a variable that is already
  set. It also reads them from the file `--env-file` names, which it used to ignore in favour of
  the working directory, and stops looking upward at a project root (a `pyproject.toml` or `.git`).
- `click`, `pydantic-core` and `python-dotenv` are declared dependencies. lsdsk imports each of
  them itself and only received them through other packages.

## [1.10.0] - 2026-10-17

### Added

- On Windows the interactive view asks for Administrator before it reads anything. Windows gives a
  SATA drive's link speed and every SMART figure only to an elevated process and cannot raise a
  running one, so a non-elevated start shows the Administrator prompt; if you allow it, lsdsk opens
  elevated in a new window, and the window you typed in waits and hands back its exit code. If you
  refuse, or the relaunch fails, the view opens unelevated with a bold "NOT ELEVATED" line above
  every page naming why. `--no-elevate` and `display.auto_elevate = false` turn the asking off; it
  never happens off Windows, when already elevated, for `--replay`, or for a printed command. The
  relaunch is pwshpy's `ps.elevate`, a Windows-only dependency, so this is the one process lsdsk
  ever starts: itself.

### Fixed

- A non-elevated Windows run no longer leaves the SATA link unexplained. Windows reads a SATA drive's
  `disk` and `link` figures only through ATA IDENTIFY, which needs Administrator, so both read `-`
  without it and nothing on the page said why. The "Not read" sentence now names the SATA link
  whenever a drive's IDENTIFY was refused, the interactive view shows that sentence above every
  page (it showed it nowhere before), and a drive's detail panel lists its refused readings with the
  reason Windows gave, as a filesystem's already did.

## [1.9.4] - 2026-10-16

### Added

- `uv.lock` is committed, and the `[tool.uv] exclude-newer` cooldown keeps releases younger than it
  out of the lock. CI installs exactly the locked tree on push and pull request; the nightly
  scheduled run still resolves afresh to catch upstream breakage early.

### Changed

- `INSTALL.md` explains why installing with uv protects against supply-chain attacks and why a plain
  `pip install` from PyPI does not, with the commands for a cooldown of your own; the README carries
  a short summary that links to it. Both are in English and German.

## [1.9.3] - 2026-10-16

### Changed

- ruff now enforces the cyclomatic complexity limit of 10 (`C90` in the lint select). The three
  readers over it (`read_pci` and `read_environment` on Linux, the PCI entry builder on Windows)
  are split into helpers with the same output, key order included.

### Fixed

- **On Linux a disk is marked `boot` only where the root pool's own configuration places a member.**
  A VM guest's root pool named like the host's (`rpool`) on a host LVM volume no longer marks the
  host's data disk under that volume as a boot disk. Captures taken before pool layouts were recorded
  keep judging by member labels.
- **A ZFS pool member whose configured path now names a device udev reads as something else**
  (another filesystem, or a member of a different pool, as when a replacement disk took a faulted
  member's `/dev` name) is no longer drawn as part of the pool. The pool is found by its GUID, or
  refused as untraced, instead of being placed on the wrong disk.
- A ZFS pool whose members are loop devices, zram or zvol partitions no longer produces a false
  `zfs-pool-disks` refusal (and `ok: false`) on a live run.
- When the ZFS pool configuration listing cannot be read while the pool listing can, pools are placed
  by their member labels. Before, every pool was refused as untraced.
- A free-space walk that fails partway through the space map (an I/O error, a damaged allocation
  group) is reported once instead of being repeated at every further bind mountpoint of the same
  filesystem. A failed open or a refused first call is still retried at the next mountpoint.
- A FUSE mount in a capture written by an older lsdsk no longer shows on the disk its source text
  names, in `used by` or as a filesystem row, on `--replay`.
- A reading that will be refused as malformed no longer stats and walks every mount first, so a
  hanging NFS mount among them cannot delay the refusal.
- **On Windows a drive whose SMART data names its temperature keeps the storage stack's warning and
  critical thresholds**, so a SATA drive running above the stack's warning threshold is reported. The
  drive's own figures still win wherever it has them.
- **A Windows run whose volume list could not be enumerated says so**: `skipped` carries
  `volume: filesystems - could not list the volumes (Win32 error N)` and `ok` is false. Before, it
  reported a complete run.
- A live Windows run and the replay of its own snapshot name and order volumes identically on a
  machine with eleven or more volumes.
- A Windows volume whose paths could not be read, but whose extents name only disks the scan does not
  list, no longer leaves every disk's used-by undecided or refuses the filesystems section.
- A disk Windows would not number no longer pushes every other column off the disks table, the health
  table or the disk tree. Its long interface path is cut with `>`; the JSON `path` field keeps it whole.
- A Windows disk-interface list that stopped part-way is no longer counted as "1 disk interface not
  read". The human page says "Not every disk interface was listed: <reason>." beside the count of
  interfaces whose path could not be read.
- **`lsdsk config --profile X` and `lsdsk config-deploy --profile X` load profile X once, exactly as
  `lsdsk --profile X ...` does.** They first loaded and judged the configuration without the profile,
  so a broken file outside the profile stopped them with 78 while the global spelling ran, and they
  warned about files the run never used. A refused `[lib_log_rich]` value in X's own files is now
  named, `--profile X config --profile X` says once (not twice) that X named nothing, and a malformed
  file in X together with a `--set` section given as one value exits 78 in every spelling.
- **`config-deploy --force` replaces a broken configuration file it rewrites instead of refusing over
  it.** A file that is not valid TOML and that this deploy writes is skipped while reading, with one
  warning naming it, and the fresh copy replaces it, with or without `--profile`. An unreadable file,
  and a broken file the deploy does not rewrite, still refuse. That one repair run reads no `.env`
  file.
- `config-deploy` no longer names the app and host modes of a user file it deployed itself. A mode is
  named only where the value in force differs from the one the deploy reads, and only after the deploy
  has run, so a refused deploy answers with its refusal alone.
- `config-deploy --force` that finds every file already up to date says so instead of advising
  `--force`.
- A `scrub_patterns` entry with `=` inside a regex cut at a comma that closes later
  (`k=a{1,token=.+,3}`) is no longer announced as ignored; only the cut tail (`3}`) is.
- **`lsdsk trend` keeps every row on one line at any terminal width.** On a narrow terminal it cut a
  seven-digit total short and dropped the verdict column. It now gives up whole columns (rate, then
  span and change, then the counter name) and keeps every total and verdict.
- **The interactive topology page's node panel marks a register-default link `Gen1x1*`**, with its
  legend, as the tree row above it does. It priced that link at 0.25 GB/s.
- The column headings of `lsdsk slots` and `lsdsk smart` sit over their own columns; they sat three
  characters to the right. Both tables keep every row on one line on a narrow terminal, where a
  wrapped SMART row's tail read as a separate row.
- A rising-counter finding states its rate as the trend table does. One error in thirty hours read
  "about 0.0 an hour"; a very slow rate is never written as zero.
- The topology board line no longer wraps when the board name uses double-width (CJK) characters.

## [1.9.2] - 2026-10-16

### Changed

- **statvfs is asked only about filesystems on an inventoried disk**, the same ones the free-space
  walk reads, so a loop image or a network mount is no longer asked. A FUSE mount (`fuse`,
  `fuse.<type>`) no longer counts as sitting on the disk its source names, because that source is
  free text the mounting user chose; `fuseblk` still does.
- **Inside a container no filesystem is stat-ed or walked**, because the filesystems section is never
  shown there.
- **A ZFS pool's disks come from the pool's own configuration.** Captures now record each pool's GUID
  and the type and device number of each member, never its path; a capture taken before this keeps
  the earlier behaviour.
- The refusals for an oversized input file, snapshot or history store state their sizes in MiB, the
  unit they are computed in. They said MB.

### Fixed

- CONFIG.md no longer says Windows ignores every permission setting. A mode configured in a file or
  the environment is not read there, but a mode given on the command line (`--dir-mode`,
  `--file-mode` or a `--set` of a `lib_layered_config.default_permissions` key) is still checked,
  and an unsafe one is refused on Windows as well.
- **A byte that is not valid UTF-8 anywhere in mountinfo no longer ends every command with exit 78.**
  One such byte in a field other than the mountpoint (a FUSE filesystem's subtype is whatever the
  mounting user chose) made the reading unreadable, `snapshot` included. It is now recorded as
  U+FFFD, and a capture that still carries one replays. A mountpoint longer than 4096 characters once
  escaped is no longer refused either: its printable form is cut with a marked `...`, while statvfs
  and the free-extent walk still ask the system at the full path.
- **`lsdsk config --profile X` with a malformed or unreadable file in profile X exits 78 or 13** with
  the JSON error envelope, the same as `lsdsk --profile X config`. It used to exit 70 with an empty
  stdout.
- **`lsdsk config-deploy --profile X` reads its settings from profile X**: the `enabled` switch, the
  startup refusal of an integer mode that could be octal digits (78), and a malformed or unreadable
  file of X (78 or 13). It used to read these from the configuration without the profile, and
  deployed past a damaged profile file at exit 0. Both subcommand forms now also warn when X named
  nothing, and keep an explicit `--env-file`.
- **The warning for a profile that named nothing says what is in force**: the shipped default, for
  every value the environment or `--set` does not give. It said "the one configured without it",
  and no longer suggests the typed name as its own correction.
- **Every row of the controllers, disks, filesystems and health tables stays on one line, with its
  severity marker, at any width.** Below about 41 columns the marker column vanished, so `lsdsk
  disks` at a piped width of 34 showed no `!` or `~` on any row, and cells were cut with an
  ellipsis, so a link figure read `Gen3...`. The tables now give up columns whole, as the topology
  tree does; a link figure is drawn whole or not at all, and the filesystems table keeps `use%` and
  `disks` at every width.
- **The filesystems table no longer cuts a filesystem's name while a column that can be dropped still
  stands**, so two mountpoints sharing a long prefix no longer both read `/mnt/pool>`.
- **A name in CJK or other double-width characters is laid out by the cells it takes on screen.** A
  CJK mountpoint was cut short with room to spare and lost its ` +N` count; a cut never splits a
  double-width character.
- **A VM guest's ZFS label on a host volume no longer joins a host pool of the same name**, and on a
  host without `/dev/zfs` it no longer draws a pool row or a false `zfs-pools` refusal. A pool whose
  members are all files or virtual devices (loop, zram) no longer makes the scan report `ok` false;
  `zfs-pool-disks` now names only a listed pool that a reading which was not taken could have placed.
- **An xfs filesystem whose realtime section lives inside its data device (zoned xfs) gets its
  free-space reading.** It was refused with "none on this filesystem's device", because the kernel
  numbers such a filesystem's sections instead of naming the device.
- **On Windows, a volume that could not give its paths is reported even when it is the machine's only
  volume.** Such a capture read as never taken (`filesystems: null`, `ok` true); it is now a
  `volume: filesystems - ...` line in `skipped`. Captures taken before this release replay as before.
- **On Windows, every volume the filesystems section could not place is named**: one with no readable
  path by its place in the enumeration and the disks it reached (`volume 2 on PhysicalDrive0: ...`),
  so two such volumes no longer print the same line. An EFI system partition whose extents could not
  be read no longer adds a `volume` line at all, since it can never be a row; it still leaves the
  used-by column undecided.
- **On Windows, a disk whose number Windows would not report is the refused reading `device-number`**,
  so `ok` is false; its volumes used to drop out of the filesystems section with no trace. An
  elevated run no longer walks a volume on a disk the scan did not list, and a RAM disk whose extents
  name a real disk is no longer a filesystem row.
- **On Windows, a volume listed by a folder mount before its drive letter is asked at the letter** for
  its drive type, space, filesystem and cluster size, and the used-by column lists the letter first,
  matching the row.
- **On Windows, under a per-user disk quota, the detail panel marks the free-space figures as the whole
  volume's** ("scope whole volume, not the quota"); size, used and free are the quota's. The JSON gains
  `space_is_quota` on every filesystem row.
- **`--dir-mode` and `--file-mode` accept exactly the spellings `--set` and a configuration file
  accept.** `7_50`, `+750`, `-1` or `77777` is now a usage error (exit 2) naming the option; before, it
  was deployed or refused later with 22.
- **`--set lib_layered_config.default_permissions=<value>` that is not a table makes `config-deploy`
  exit 22 before anything is written.** It used to announce the shipped section and deploy with the
  configured modes.
- **A configured number too long to print no longer crashes the run with exit 70.** A huge hex literal
  in a YAML drop-in did; it is now reported as refused, shown as `<int, N bits>`.
- **A scrub pattern cut at a comma that nothing closes no longer announces the entries after it as
  ignored.** In `LOG_SCRUB_PATTERNS=k=a{1,3,token=.+` only `3` is named as lost; `token=.+` is an
  entry lib_log_rich reads and scrubs with.
- The exit-code tables of the skill and the module reference name `config-deploy` refusing a
  permission mode under `22`, and CONFIG.md says a `--set` mode is checked on every `config-deploy`
  run, even one that would not apply it.
- **Output written to a file or a pipe is UTF-8 on every platform**, whatever the console code page or
  locale, as RFC 8259 requires for JSON. On Windows `lsdsk ... --format json > out.json` was written in
  the ANSI code page (cp1252), and on a Linux host with a Latin-1 or C locale in that encoding or
  ASCII, so a UTF-8 reader misread localised device names and a character outside the code page came
  out as `?`. A terminal keeps its own encoding, and an encoding named in `PYTHONIOENCODING` is
  honoured. A usage error quoting a character the terminal cannot encode is printed degraded instead
  of crashing.
- **An unsafe `--dir-mode` or `--file-mode` is refused under the option's own name**
  (`--dir-mode: unsafe directory mode 0o777: ...`); it named the library's `dir_mode`. The exit stays
  22.
- **`config-deploy` names each configured permission value it does not use**: a mode given in a
  `.env` file, which the deploy never reads, and an `app_*` or `host_*` mode in a user configuration
  file, which the deploy takes only from the shipped defaults, the app and host files and the
  environment. A permission section given as a single value in a file no longer draws "Using the
  shipped section" ahead of the deploy refusing the run over that same value.
- **`config --profile X` and `config-deploy --profile X` warn about an unknown key or an unusable
  value in profile X's own files**, as `--profile X config` does; environment and `--set` warnings are
  still printed once.
- **A capture without a `kernel` line replays.** The line is still written into every capture as
  provenance, but no output is built from it.
- **A drive's temperature finding says it is "at or above" its warning threshold**, which is what the
  rule checks; a drive reading exactly its warning or critical limit was described as above it.
- **The register-default mark (`Gen1x1*`) also covers a chipset's own USB functions on a switch whose
  SATA function it already marks.** On a board with two chained chipsets those USB ports no longer
  show `Gen1x1 (0.25 GB/s)` in the slots table, topology tree, slot panel and interactive slots page,
  and the JSON `occupant_link_is_register_default` is true for them.
- **The printed filesystems view draws no column header over "Filesystems were not read." or "No
  filesystem on the inventoried disks."**, and names a refused filesystem reading even when it lists
  no filesystem, as the trend section and the interactive page already did.
- **A capacity that rounds to ten of its unit is written whole** (`10KB`, `10GiB`), as every figure
  from ten on is, instead of `10.0KB` or `10.0GiB`.
- **A host whose PID 1 runs in a unit whose name merely contains a container runtime's letters** (for
  example `associated.service`, which contains "oci") is no longer reported as a container: a runtime
  is recognised only by a whole word of PID 1's `container=` value or control-group path.
- **A disk still carrying the ZFS label of a destroyed or exported pool no longer shows up as a pool
  row of dashes** when an older capture is replayed: a label makes a pool row only for a pool the pool
  listing holds, unless the listing was not read or could not read some pool. `used by` still names
  the label.
- **Inside a chroot into a plain directory, a filesystem mounted on the chroot directory itself is the
  unreachable mount.** Before, the chroot's own mounts were marked hidden and `/` was given the
  figures of the filesystem underneath it.
- **A filesystem whose free-extent walk is refused is walked once**, not again at each of its other
  mountpoints (up to four million records each time): past the free-extent cap or the record budget,
  a walk that does not advance, no `FS_IOC_GETFSMAP`, or a space map naming none of its device. A
  failure to open the mountpoint, or another ioctl error, still tries the next mountpoint.
- **A disk holding a member of a ZFS root pool on dm-crypt/LUKS is marked `boot`** in used by; the
  cell still reads `crypt <name>`.
- **On Windows, a mounted disk-image file (VHD, VHDX or ISO) no longer reads as SSD**: a file has no
  media, so its kind is unknown, as it already was for Linux loop and zvol devices.
- **On Windows, a drive whose first temperature sensor reports nothing shows the first sensor that
  does**, and a drive whose SMART data or NVMe log names no temperature shows the temperature the
  storage stack offered, with its thresholds where SMART had none.
- **On Windows, a device list SetupAPI stopped early with an error is no longer taken for the whole
  list.** A cut-short disk-interface list is reported like an unreadable disk interface
  (`device: disk interface - ...` in `skipped`, and the "disk interface not read" note); a cut-short
  PCI-device, USB-device or USB-hub list appears in `skipped` as `<list>: device list - ...`. Either
  makes `ok` false. The skill names both forms and what each leaves out of `data`.
- CONTRIBUTING.md asks only for the Linux capture of a chipset used as a PCIe switch; the Windows one
  is among the tests.

## [1.9.1] - 2026-10-15

### Changed

- **The free-space walk reads only filesystems the section can show.** On Linux, ext4 and xfs
  filesystems that live on no inventoried disk (a loop image, a network block device) are no longer
  walked, since the filesystems section never shows their rows. On an elevated Windows run, the
  cluster bitmap of an optical drive, a RAM disk, or a volume whose disk extents could not be read or
  named no disk is no longer opened and walked, for the same reason.
- A malformed ZFS pool reply that slips past a decoder bound now costs only that pool's reading
  instead of ending the run. No input known today produces one.

### Fixed

- **A ZFS pool on dm-crypt/LUKS, LVM or md no longer vanishes from the filesystems section.** It now
  appears with the disks beneath it, so its fill is judged; before, such a pool was dropped with no
  refusal and `ok` stayed true. A pool the ZFS listing names that no inventoried disk can be traced to
  is now recorded as the refused reading `zfs-pool-disks` (skipped line `zfs-pool-disks: filesystems -
  pool <name>: no member was traced to a disk this scan inventoried`, `ok` false) instead of being
  dropped in silence.
- **On Windows, a volume that could not be placed no longer disappears silently.** A volume whose
  mount paths could not be read, or that would not open or report its disk extents, is now a
  `volume: filesystems - <reason>` line in `skipped`, naming the volume by its drive letter where it
  has one, so `ok` is false. An optical drive, a RAM disk or a hidden volume with no path still says
  nothing, the same rule the used-by column applies.
- **On Windows, a volume's size, used and free figures are all the ones Windows reports to the user
  running lsdsk.** Under a per-user disk quota, used was the quota's size less the whole volume's
  free space, so a user with a 10 GiB quota on a volume with 200 GiB free read used 0 and a quota at
  its limit raised no fill finding. Without a quota the figures are unchanged.
- **A filesystem mounted under a folder whose name is not valid UTF-8 is now read.** `statvfs` and
  the free-extent walk are asked at the path's own bytes, where a lossy decoding always failed with
  `No such file or directory`. Such a byte is shown as a `\xNN` escape. A non-ASCII mountpoint is
  also read correctly under a locale whose filesystem encoding is not UTF-8.
- **An xfs filesystem with a realtime section no longer has the realtime device's free extents
  counted into its free-space figures.** Only records on the mounted device itself are counted, and
  a free-space map that lists none of that device's records is refused rather than read as no free
  space.
- **A filesystem whose free extents add up past 2^64 - 1 bytes is refused on its own row**
  (`free-extents`) instead of failing the whole run.
- **On Windows, a volume bitmap answer whose starting cluster the filesystem rounded down** - which
  the documentation of `FSCTL_GET_VOLUME_BITMAP` allows - is now folded from the cluster that was
  asked for, instead of losing the volume's fragmentation figure to a refusal.
- **A Windows volume row is named by its drive letter** even when Windows lists a folder mount of the
  volume first.
- **A mount that mountinfo lists as its own parent** no longer makes every mount below it read as
  hidden.
- **The filesystems table no longer cuts a filesystem's disk list (`sda s>`) while a column that can
  be dropped still stands.** `frag`, `inodes%`, `type`, `size`, `used` and `free` go first, and the
  sizes give up their second scale before the list is cut.
- **A filesystem mounted at several places keeps its ` +N` count** in the filesystems table when its
  mountpoint is too long for the column: the name is clipped with `>` before the count
  (`/srv/a mount with spaces and a ve> +1`), rather than the count being cut off.
- **A capacity just under a unit step is written in the next unit** instead of at the step:
  1,048,575 bytes reads `1.0MiB` (was `1024KiB`) and 999,999,999,999 bytes `1.0TB` (was `1000GB`).
- **`config-deploy` judges a permission mode in one place, and a `--set` mode takes effect.** lsdsk
  used to check `[lib_layered_config.default_permissions]` modes with its own rule while the deploy
  decided them, so values such as `-1`, `1_0` or `0o77777777` passed without a word and were then
  refused, and `abc` printed "Using 0o600" on a run that was refused anyway. Now the deploy's refusal
  (exit 22, naming the setting and where it was set) is the only thing said about a mode, and its
  hint names `--dir-mode`/`--file-mode` and `--no-permissions`. A mode given with `--set`, which
  `lsdsk config` already showed as in force, is now applied by `config-deploy` and checked like any
  other value; it used to be dropped and the file written with the shipped mode. A bare integer is
  no longer offered as a mode in the shipped configuration.
- **An all-digit `history.path` is used as the file name.** `LSDSK___HISTORY__PATH=4711` (or an
  unquoted `.env` line) reaches the configuration as a number. It was refused as "not a path" and the
  history went to the per-user state file. It now names the file `4711`, as written.
- **Every piece of a scrub pattern cut at several commas is named as part of the cut.** In
  `LOG_SCRUB_PATTERNS=k=a{1,2,3}`, the third and later pieces were reported as having no `=` instead
  of continuing a cut regex. The entry was dropped either way; now the reason is right.

## [1.9.0] - 2026-10-13

### Added

- **How scattered the free space is.** The filesystems table gains a `frag` column, the detail panel
  a `free space` group (`fragmentation`, `free extents`, `largest`, `average`) and every
  `data.filesystems` entry in `--format json` a `free_space` field (`null`, or
  `{fragmentation_percent, free_extent_count, free_extent_bytes, largest_free_extent_bytes,
  histogram}`). The score is OpenZFS's own free-space fragmentation figure: a ZFS pool reports what
  `zpool list` prints, ext4 and xfs are scored from their free extents, and a Windows volume from
  its volume bitmap, which needs an elevated session (an unelevated Windows run shows `-` in every
  `frag` cell, a sentence under the table says `Not read: fragmentation (needs Administrator).` on
  the printed view, the default page and the interactive page, and the JSON `skipped` list carries
  `fragmentation: filesystems - needs Administrator`). `n/a` marks a filesystem with no such figure
  and `-` one that was not read; `frag` is the first column dropped as the terminal narrows. It is
  shown only: no finding and no threshold. A read stops at a million free extents and, on Linux, at
  four million space-map records of any kind, and says which. See ADR 0006.

## [1.8.0] - 2026-10-13

### Added

- **How full each filesystem is.** A new `filesystems` section, `lsdsk filesystems` and page 9 of
  the interactive view list every mounted filesystem, ZFS pool and Windows volume on an
  inventoried disk the way `df` does: size, used, free, `use%` and, for ext2, ext3 and ext4,
  `inodes%`. The section follows the disks table on the default page. A ZFS pool is one row
  whatever its datasets and is read from ZFS itself, since `statvfs` on a dataset answers for that
  dataset's own data plus the pool's free space; a bind mount or btrfs subvolume of one filesystem
  is one row showing `+N` further mountpoints. A filesystem another mount covers is not read: its
  row shows `-` and a refused `statvfs` reading saying so, never the figures of the mount on top.
  `-` marks a figure nobody read and `n/a` an inode figure for a filesystem that creates inodes on
  demand. A mount or volume rounds `use%` up like `df`; a pool rounds it down like `zpool list`.
  See ADR 0005. The page has a cursor and the detail
  panel under it, like the other cursor pages: it names every other mountpoint the row abbreviates
  as `+N`, the raw inode counts, the read-only flag and each refused reading with its reason.
- **`--format json` carries the filesystems.** Every section's envelope has `data.filesystems`, a
  list of `{kind, name, other_mounts, fs_type, disks, size_bytes, used_bytes, free_bytes,
  inodes_total, inodes_free, read_only, readings_refused}`, or `null` where the filesystems were
  not read (a container, or a capture taken before they were). A refused reading is a `skipped`
  line whose reading is `statvfs`, `zfs-pools`, `volume-space` or `volume-info`, so `ok` is `false` on a scan that missed
  one.
- **A nearly full filesystem or inode table is a finding.** At or above 85 percent is a hint and at
  or above 95 a warning, for space and, on a fixed inode table (ext2, ext3, ext4), for inodes. The
  percentage is computed the way `df`'s `Use%` is, from the space free to an ordinary user. A
  read-only filesystem raises none. The limits are the new `[thresholds]` keys
  `filesystem_full_hint_percent`, `filesystem_full_warning_percent`, `inodes_full_hint_percent` and
  `inodes_full_warning_percent`; a value outside 1 to 100 falls back to its default with a warning.
- **A capture of a machine with ZFS pools**, `linux-zfs-filesystems`, as a committed fixture. Its
  mounts are all ZFS datasets, so no filesystem in it was stat-ed: the Linux `statvfs` path is
  covered by hand-built captures only.

### Changed

- **The interactive view's rescan moved from `f9` to `f10`.** Page 9 takes `f9` like every other
  page takes its function key, so the rescan is now `r` or `f10`. Quit is `q` or `escape` and no
  longer `f10`.
- **The default page and the interactive view have nine sections, not eight**; the documents that
  counted them say so.
- **The fixture scrub documents eleven serial locations, not eight.** `tests/test_fixture_serials.py`
  decodes the platform's own serial field, the two VPD page 0x83 designators separately and the
  `classes/nvme` serial, and the documents now give that count.

## [1.7.7] - 2026-10-12

### Changed

- **An ambiguous integer permission mode now stops the run at startup instead of warning.** An
  integer whose decimal digits are all 0-7 (`755`, `644`, `420`), which is what an unquoted `.env`
  line such as `...DEFAULT_PERMISSIONS__APP_DIRECTORY=755` delivers, is a configuration error (exit
  78) saying `write it as text: 0755 or 0o755`; 1.7.6 warned and kept the shipped default. An
  integer with an 8 or 9 (`493`) stays a numeric mode, and text (`0755`, `755`, `0o755`) is still
  octal. Every other refused value (a boolean, a negative or non-octal mode, any non-mode setting)
  still warns and keeps the default.

## [1.7.6] - 2026-10-12

### Changed

- **An ambiguous integer permission mode is refused, with a warning.** lib_layered_config 7.1 reads
  an unquoted `.env` value such as `...DEFAULT_PERMISSIONS__APP_DIRECTORY=755` as the int 755, which
  was used as the decimal mode 755 (0o1363). An integer whose decimal digits are all 0-7 (`755`,
  `644`, `420`) is now refused: the shipped default stays in force and the warning says
  `write it as text: 0755 or 0o755`. An integer with an 8 or 9 (`493`) stays a numeric mode, and text
  (`0755`, `755`, `0o755`) is still octal. A TOML file that wrote a numeric mode such as `420` must
  now write `"0o644"`. A mode that is neither (a boolean, text that is not octal) is now reported
  the same way instead of falling back silently.

### Fixed

- **A digit-only `.env` value no longer stops logging setup with `Input should be a valid string`.**
  lib_layered_config 7.1 reads an unquoted `.env` or environment value that spells a number
  losslessly as an int, so `LIB_LOG_RICH__SERVICE=4711` reached a text setting as a number and was
  refused. The `[lib_log_rich]` section now turns such a number back into the text that was
  written; numeric settings still read as numbers and a value that is not text is still refused.

## [1.7.5] - 2026-10-12

### Added

- **Python 3.15 is declared and tested.** The classifier puts it into the CI matrix and `make test-all`,
  and `make test` now builds the development venv on 3.15.
- **`--format json` says which links the pages mark as a register default.** Each controller
  carries `link_is_register_default` and each slot `occupant_link_is_register_default`, true exactly
  where the printed and interactive pages draw `Gen1x1*`. The raw link values are unchanged.

### Changed

- The devcontainer image and interpreter path move from Python 3.13 to 3.14.
- Requires `lib_layered_config>=7.1.5` (7.1.4 carries the unreadable-directory fix below).

### Fixed

- **An unreadable configuration directory exits 13, as an unreadable configuration file does.**
  `chmod 000` on the user configuration directory ended with exit 78 and `CONFIG_ERROR`, because
  the configuration library dropped the underlying permission error; lsdsk now requires
  lib_layered_config 7.1.4, which keeps it, so the refusal is `PERMISSION_DENIED`.
- **An ATA temperature attribute reading zero is no longer shown as 0 C.** A drive publishing
  attribute 194 at zero and its real temperature in 190 read as 0 C; the zero now counts as not
  measured and the next temperature attribute is used. Sysfs and NVMe keep 0 C as a reading.
- **An NVMe page that is noise with a few bytes changed is refused.** An Identify Controller page
  whose model, serial or firmware holds a byte outside ASCII, and a SMART log with an available
  spare above 100 percent or a reserved critical-warning bit set, no longer decode into
  replacement-character names, 255 percent spare or an impossible warning.
- **`--format json` no longer ends with exit 70 and an empty stdout on a path or value that is not
  UTF-8**, in `record`, `snapshot`, `config`, `config-deploy` and `config-generate-examples`. The
  bytes are written as `\udcXX` escapes, as error messages already were, and every field a command
  adds later is covered the same way.
- **An empty path is a usage error.** `snapshot -o ""` failed late with a write error naming `.`,
  and `config-generate-examples --destination ""` wrote its examples into the current directory.
  Every path option now refuses an empty string with exit 2. `--history-file ""` still means "not
  given".
- **The interactive view says when a disk interface was not read**, under its banner, in the
  sentence the printed pages use.
- **The interactive Controllers and Slots pages explain the `*` mark** with the legend under the
  table, also with the detail panel hidden or the cursor on an unmarked row.
- **The topology board line stays on one line at every width.** It gives up the root-port figure,
  the root-complex addresses, the complex count and the device count in that order, and cuts the
  board name last with a `>` marker, where it used to wrap and strand `PCI devices` on a line of its
  own at the default piped width.
- **A sysfs device whose directory cannot be searched no longer aborts the scan on Python
  3.11-3.13.** That device reads as having no device directory or driver; every other device is
  read.
- **A SAS controller's ports in use count only its own host phys.** Expander phys the kernel links
  to the HBA port no longer push the count above the port total.
- **Sysfs numbers are read as plain ASCII digits only.** `1_6`, `+8` and digits from other scripts
  are no longer believed as lane counts, USB versions, PCI classes or other attributes.
- **An oversized `container=` value in PID 1's environment reads as not read**, where it made the
  whole capture be refused as not one lsdsk understands.
- **A scrub pattern with an escaped bracket or one inside a character class** (`a=[(],b=c`) no
  longer reports the next, valid entry as dropped, and an entry with no `=` says so instead of
  blaming a cut regex.
- **"1 warning on this machine is not on this page"**, no longer "are".

## [1.7.4] - 2026-10-12

### Changed

- **`lsdsk.get_config` raises `LayerLoadError` for a configuration file it may not read**, with the
  `PermissionError` in its `__cause__` chain (the cause of its cause), no longer the bare
  `PermissionError`. This follows lib_layered_config 7.1.1, which reports every unreadable
  configuration path that way on every Python version; the minimum is now 7.1.2. The CLI still
  refuses such a file with exit 13.

### Fixed

- **A reading refused with an empty reason is reported as refused.** An OS error carrying an
  errno but no text used to be dropped, so `skipped` stayed empty and `ok` stayed true on an
  incomplete scan.
- **A chipset's built-in SATA or USB function is no longer called oversubscribed on a board with two
  chipset chips daisy-chained**, such as the AMD X870E's two Promontory 21. The function publishes
  the PCIe floor (2.5 GT/s x1) as its link, and the warning claimed the uplink could carry 0.25
  GB/s while the drive behind it delivered about 0.5 GB/s. The real links the switch passes on are
  now also found behind its port to the second chip, which Windows reports no link for, so the
  finding is the register-default hint.
- **A chipset function's floor link is no longer shown as worth 0.25 GB/s.** Wherever lsdsk has the
  evidence behind that hint, the controllers and slots tables, the topology tree and the detail
  panel draw the figure as `Gen1x1*` with no bandwidth, under the legend `* = register default, not
  the real link`. The panel no longer claims `uplink carries <= 0.25 GB/s`, and the slots table no
  longer judges such a port `full`. `--format json` keeps the raw register values.
- **A dead bus no longer shows up as a failing drive.** An all-ones NVMe SMART log, NVMe Identify
  Controller page or ATA SMART page (a bus answering with floating lines) is refused like an
  unusable IDENTIFY page, where it used to read as "reports itself as failing" at 255% of its rated
  endurance. Linux also falls back to the hwmon temperature when the health reading carries none.
- **A SAS controller's used ports are the host phys carrying a link, not the drives behind it.**
  Twenty drives behind one expander on one phy use one of eight ports, not all eight, and a wide
  port to an expander uses each of its phys.
- **A Windows drive temperature and its limits are held to the same plausible range as on Linux.**
  A value such as -32768 from the storage stack is unread, rather than a reading or a critical
  finding. The ATA temperature attribute uses the same range.
- **A command-line value that is not valid UTF-8 no longer ends a `--format json` run with exit 70
  and an empty stdout.** `--history-file`, `--profile` and `--section` are carried into the
  envelope with the undecodable bytes escaped.
- **`lsdsk config` reports every table the package ships when a config file gives it as a single
  value**, such as `lib_log_rich = "x"`, not only `thresholds`, `display` and `history`. It lists it
  in `skipped` and answers `ok: false`.
- **A mounted disk-image file on Windows (VHD, VHDX or ISO) no longer makes a complete scan report
  `ok: false`.** It has no SMART to give, so its unanswered requests are not refused readings. A
  hypervisor's virtual disk and a real drive whose controller blocks passthrough are still
  reported.
- **A drive whose IDENTIFY page names no rotation rate keeps the operating system's media kind**
  rather than turning to unknown, on Linux and Windows.
- **IDENTIFY pages that are noise are refused**: non-ASCII text, a sector count wider than its
  field, or a spin speed above 20,000 rpm. They no longer produce a named drive with an absurd
  capacity or turn a SAS disk into SATA.
- **An AHCI capability register that reads all ones, or a ports-implemented bitmap naming more
  ports than the controller declares, no longer yields a port count.** A SAS controller whose host
  phys publish no link rate is no longer counted from libata's ATA ports either.
- **The Linux environment reading takes every file from the tree it was pointed at**: the systemd
  container file, the container marker files and the DMI strings followed the host before. A
  carriage return in a mount point no longer hides the container marker.
- **Digits in sysfs text are read as ASCII only, and a link rate of zero counts as unread.**
- **A Windows capture taken by lsdsk 1.7.2 no longer draws its unread disk interface as a disk**,
  and an elevated run whose only disk records are unread interfaces no longer says the environment
  exposes no device nodes.
- **An NVMe response whose data offset lies inside its own header is refused** instead of decoding
  the header as a SMART log.
- **`config-deploy` and `config-generate-examples` no longer say "Failed to ..." when the files were
  written** and only the report to a full standard output failed. They say standard output could
  not be written, still exit 74.
- **`--history-file ""` is treated as not given**, as an empty `history.path` already was.
- **`--set key= 99999999999999999999999` with blanks around a wide integer keeps its digits.**
- **A refused `LOG_*` variable is reported once per run**, `logdemo` included, and the warning names
  it as an environment variable. A `scrub_patterns` regex cut at a comma is named when it comes from
  `LOG_SCRUB_PATTERNS` as well as from a config file, and when the cut tail holds `=`.
- **`IOCTL_STORAGE_PROTOCOL_COMMAND` in the Windows API declarations holds the SDK's value**
  (0x002DD3C0, not 0x002DD480). lsdsk never issued it, and every storage, disk, SCSI and volume
  control code is now checked against the SDK's own definition.
- **Every page that lists disks says when a disk interface could not be read.** `controllers`,
  `disks`, `health`, `smart`, `slots` and `trend` now print the "N disk interface(s) not read"
  line that `topology`, `findings` and the full page already did; before, the missing interface
  went unmentioned there.
- **A drive whose power-on clock was reset more than once is judged from its newest run.** With
  hours 1000, 5, 50, 3, 13 a quiet span of 10 hours was reported as too soon to say.
- **Only the temporary names `tempfile.mkstemp` makes are reaped** as leftovers of a killed
  history write.
- **A Windows disk with thousands of folder mounts resolves in linear time.**

## [1.7.3] - 2026-10-09

### Changed

- **`lsdsk.get_config` raises `ValueError` for a profile that is not text**, not `TypeError`. The
  global `--profile`, `config` and `config-deploy` now judge a profile name through one function.
  `help(lsdsk.get_config)` documents what it raises: `ValueError`, `LayerLoadError`,
  `PermissionError` and `OSError`.

### Fixed

- **Every JSON command judged against the counter history says when that history could not be
  read.** `findings`, `health`, `smart`, `disks`, `controllers`, `slots` and `topology` now answer
  `ok: false` with a `skipped` entry naming the store when it is corrupt, belongs to another
  machine, or is over the size bound. Before, only `trend` did, so the others reported a
  complete-looking answer judged without the history.
- **A stray backward reading no longer starts a quiet run.** Power-on hours 1000, 5, 1001 with an
  unchanged counter were reported as silent for 996 hours instead of one. The rising and quiet
  verdicts now share one rule for which readings may anchor a span.
- **A recording run removes the temporary files a killed history write left behind**, so they no
  longer pile up beside the counter store. Only that store's own temporary files older than five
  minutes are removed.
- **`lsdsk config --profile <invalid name>` exits 22 with an error envelope**, not 70 with an empty
  stdout.
- **`lsdsk logdemo` no longer exits 70 on a refused `LOG_*` variable** such as
  `LOG_CONSOLE_LEVEL=bogus`. It starts its logging through the same fallback as every other
  command, setting the variable aside and naming it.
- **A `default_permissions.enabled` that is not a boolean falls back to true with a warning**,
  rather than making `config-deploy` exit 70 with an empty stdout.
- **`lsdsk config` says when a section it shows is a single value the tool ignores**
  (`history = false`): the human view prints an "Ignored:" line, and the JSON envelope lists it
  under `skipped`, so `ok` is false.
- **A `scrub_patterns` piece cut off by the comma split is reported.** The environment and `.env`
  form of `lib_log_rich.scrub_patterns` splits on every comma, so `token=\d{1,3}` loses `3}`; that
  piece used to be dropped silently. The shipped `90-logging.toml` now says so.
- **A refused configuration value is quoted with its control characters escaped**, so an ESC or
  OSC sequence in it can no longer act on the terminal.
- **A `--set` integer longer than 64 bits is quoted back as typed**, not as `1e+23`.
- **`config-deploy` and `config-generate-examples` refuse a directory standing where a file
  belongs** (exit 78, naming the path). Before, `config-deploy` reported success with the file
  missing, and the examples were skipped as "already exist".
- **`config-deploy` logs a refused deployment as "Deployment refused" with its real cause**, not
  as "Rejected profile name" for every `ValueError`.
- **The Windows temperature fallback asks for the property the SDK defines** (52, not the
  undefined 24) and reads the full 16-byte `STORAGE_TEMPERATURE_INFO`, so it can produce a
  reading. This is unverified on real hardware: the only Windows disk available here is a QEMU one,
  which refuses the query.
- **An ATA IDENTIFY page that carries no identity is refused.** A page of all zeros or all ones,
  or one with no model, serial or firmware and no LBA count, used to turn a SAS, SCSI or RAID disk
  whose passthrough returned it into a SATA disk of unknown kind; such a disk now keeps the bus
  Windows names and its seek-penalty kind.
- **The SMART page blames privilege only on an unprivileged run.** A privileged user was told a
  missing attribute table needs root or Administrator; a refused read now names the recorded
  refusal.
- **A Windows disk interface whose path could not be read is no longer counted as a disk.** The
  header says how many interfaces were not read and why, and the JSON envelope lists them under
  `skipped`.
- **A Windows PCI slot number outside the 13-bit range reads as unknown**, as on Linux.
- **A Windows capture no longer records the working directory.**
- **A SAS controller counts only its own host phys that report a hardware link rate.** The HBA
  9500-16i in the sample capture showed 21 ports and 11 free; it now shows 16 and 6. Expander phys
  are never counted as the controller's ports. A SAS disk's link is read only from the phy proven
  to carry it, through the kernel's phy-to-port link, which new captures record, so a native SAS
  drive no longer shows a neighbouring phy's speed. On captures that do not record that link, the
  port end shows `-` instead of a borrowed figure.
- **A SATA controller the `ahci` driver runs in firmware RAID mode is counted from its
  ports-implemented register**, like any AHCI controller, not from the ports `libata` declares. A
  libsas HBA with SATA drives no longer counts each port twice.
- **A native SAS drive is no longer sent ATA IDENTIFY and SMART on a privileged Linux run.** It
  cannot answer them, and the refusals marked every run on a SAS machine incomplete (`ok: false`).
- **Linux readings that answered wrong now answer "not read".** A looping symlink under
  `/sys/block` no longer stops the scan on Python 3.11 and 3.12. A mount or swap whose source is a
  character device such as `/dev/null` is no longer recorded as a block device. A PCI vendor or
  device ID wider than 16 bits in a capture is treated as unread. A container marker in a mount
  table larger than 1 MiB is found, and a virtual machine whose `/proc/cpuinfo` is larger than
  1 MiB is no longer reported as bare metal.
- **A Surface laptop, a Chromebook or a ThinkPad Xenon is no longer reported as a virtual
  machine**, which skipped every link, port and fabric rule. DMI strings must now name the
  hypervisor as a whole word.
- **A mount or swap path holding a form feed, carriage return, vertical tab, U+0085, U+2028 or a
  similar character is no longer dropped**, which left its disk reading "not mounted".
  Kernel-published text is now split on the newline only.
- **A replayed capture names a device `pci.ids` knows only by vendor the way the live run did**
  ("Intel Corporation device 7abb"), instead of drawing "Device 8086:7abb".
- **sysfs and udev text is read as UTF-8 whatever the locale.** Under a non-UTF-8 locale a
  filesystem label holding a character outside ASCII came back garbled.
- **Tens of thousands of bind mounts of one device no longer slow `lsdsk disks` to seconds.**
  Mountpoint deduplication is linear.
- **A temperature outside -60..200 C is shown as not measured**, rather than as a figure: a corrupt
  hwmon attribute, or an NVMe log page of all ones that decodes to 65262 C. A hwmon attribute
  longer than the float range no longer raises `OverflowError`.
- **`COMMANDS.md` lists the error types a failure envelope really carries**: `CONFIG_ERROR`,
  `INVALID_ARGUMENT`, `IO_ERROR`, `PERMISSION_DENIED` and `USAGE_ERROR`. It named
  `SOFTWARE_ERROR` and `GENERAL_ERROR`, which no envelope carries, and left out `IO_ERROR`.

## [1.7.2] - 2026-10-09

### Changed

- **`config-deploy` and `config-generate-examples` run twice answer `ok: true`.** With every
  target file already in place they wrote nothing and answered `ok: false` with a `skipped` line
  at exit 0, so `ok` and the exit code disagreed. They now answer `ok: true` with `data.outcome`
  saying `written` or `already present`; a script that needs to know whether anything changed
  reads `outcome`.

### Fixed

- **Ctrl-C leaves exit 130, not 70.** An interrupted run was reported as a bug in the tool.
- **An unreadable configuration file is refused with an envelope.** A user `config.toml` the run
  may not read left exit 13 with an empty stdout under `--format json` and a bare
  `PermissionError` on stderr; it now answers with a `PERMISSION_DENIED` envelope.
- **`trend --format json` says when the counter history could not be read.** It answered
  `ok: true` with an empty `data.trend`, indistinguishable from a quiet machine; it now answers
  `ok: false` with a `skipped` sentence naming the store and why.
- **`trend --format json` judges against the same history as the table.** The table counted this
  run's reading and the JSON did not, so one machine could show a different verdict or rate in
  each.
- **A stray earlier reading no longer dilutes a rising counter's rate.** A sample whose power-on
  hours went backwards, followed by normal ones, could become the base of a later rate, spreading
  a fast rise over hundreds of hours.
- **Loading a large counter history is faster**, by parsing it with Python's cyclic garbage
  collector paused.
- **A section given as a single value is reported.** `history = false` or `thresholds = "x"` was
  silently ignored and shown by `lsdsk config` as if applied; it now warns and the shipped section
  is used.
- **A missing file in the shipped configuration is a damaged installation (exit 78)**, like a
  missing or corrupt one already was, rather than silently dropping its keys.
- **An impossibly large logging queue timeout falls back with a warning.** A value such as `1e18`
  ended the run with exit 1 and a raw `OverflowError`.
- **The documented one-line text forms of four logging settings work.** `graylog_endpoint` as
  `host:port`, `rate_limit`, `console_styles` and `scrub_patterns` were refused by the logging
  library, so the shipped examples were inert.
- **A swap or mount path holding an escaped NUL no longer aborts the Linux reading.**
- **Windows: a SATA drive behind a SAS or RAID adapter keeps its identity and bus.** Its identify
  data was decoded only for drives Windows reported as SATA or USB, so such a drive lost its
  link, kind and bus.
- **Windows: a refused NVMe reading is recorded like an ATA one**, so the run's `ok` is false and
  `skipped` names it instead of reporting a complete answer.
- **Windows: an NVMe query that moved no data is a refusal, not a healthy all-zero reading.**
- **Windows: a disk whose device path cannot be read is reported, not silently dropped.**
- **Windows: one oversized registry string no longer refuses the whole capture.**
- **Windows: a drive reporting one temperature sensor shows its temperature.** The answer was
  required at a padded size the driver does not send.
- **Windows: the explanation for an empty privileged report appears when every disk refused to
  open**, rather than only when no disk was listed.

## [1.7.1] - 2026-10-08

### Added

- **`trend --format json` carries the trend.** The envelope's `data.trend` holds one entry per
  counter the printed table shows a row for: the drive's path, the counter, and the verdict with
  whatever total, delta, span, rate and `were due` figure the evidence supports, taken from the
  same objects the table draws from. A script no longer has to scrape the table for a rate. Every
  other command's envelope carries `"trend": null`.

### Fixed

- **An oversized logging setting no longer crashes lsdsk.** A `[lib_log_rich]` number too large
  for the platform's integers, such as a mistyped `ring_buffer_size` given through an
  `LSDSK___LIB_LOG_RICH__*` environment variable, ended every command with exit 70 and a bare
  `OverflowError`, with no JSON envelope. It now falls back to the shipped value with a warning,
  as a wrong-typed value already did.
- **`--traceback` now covers a crash before any command runs.** The flag took effect only after the
  configuration was loaded and logging had started, so a crash in either printed the same
  one-line summary with and without it.
- **A garbled sector size in a drive's identify data no longer inflates its capacity.** Where the
  kernel's own size could not be read, the capacity came from the drive's identify data, and a
  logical sector size outside anything an ATA drive publishes was multiplied in as it stood: one
  4 TB drive read as 59616 PiB. Such a size now leaves the capacity unknown.
- **A swap device whose path holds a space is no longer shown as unused on Linux.** The kernel
  escapes a space, tab, newline or backslash in `/proc/swaps` as it does in the mount table, and
  the swap list was not unescaped, so such a device never matched its disk.
- **A drive whose power-on clock went backwards is recorded, and reported as reset.** On a machine
  with that one drive the reading was never stored, because nothing had advanced, so `trend` kept
  judging the old pair; beside a second drive that advanced, the same event was stored and read as
  a reset. Both now record it and report the reset.
- **Two first-ever runs at once announce the history store once.** Both looked for the store before
  taking its lock, so two runs starting together against an empty store each printed the
  once-per-machine `Recording disk error counters to ...` line.

- **A mount path that is not valid UTF-8 no longer stops the scan on Linux.** Linux allows any
  bytes in a path, so a share or a removable disk mounted under a folder named in a legacy
  encoding put invalid UTF-8 into `/proc/self/mountinfo`, and every command that reads the disks
  failed with exit 22 and no report for any disk. Such a byte now shows as a replacement character
  in that one mount path; `/proc/swaps` is read the same way.
- **An EFI system partition whose disk cannot be read no longer hides the boot disk on Windows.**
  The partition carries no drive letter, and a failure on a volume without one was ignored, so
  when Windows named the partition as the EFI system partition but refused to say which disk it
  sits on, that disk showed `not mounted` and no boot mark. Such a failure now leaves every disk
  with nothing found as `-`. A letterless volume that is not an EFI system partition is still
  ignored, so a hidden recovery volume does not blank the column.
- **A damaged installation now refuses as a configuration error.** When lsdsk's own shipped
  configuration was missing, every command left `2` - the code for a wrong command line - and
  when it was unreadable, `13`; a monitoring check read the tool's broken files as its own
  mistake. Missing, unreadable or corrupt, it now leaves `78` with one sentence saying the
  installation is damaged.
- **A failed volume enumeration no longer reads as "not mounted" on Windows.** When Windows
  refused to list the volumes, or stopped part-way through with an error rather than at the end
  of the list, the volumes it did return were taken as all of them, so every disk on a volume it
  never named showed `not mounted`. Such a reading now counts as not read, and every disk shows
  `-` in the `used by` column.
- **A crash leaves exit code 70 on every platform, as documented.** An internal error raised as a
  `ValueError` or `TypeError` left 22 - the code for an invalid argument - or 87 on Windows, a
  code lsdsk does not document, so a monitoring check read a bug in the tool as a mistake in its
  own command line. Only an operating-system error, an interrupt or a stated exit still leaves
  its own code.
- **A FIFO swapped in for the history store can no longer hang every command.** The store was
  checked to be a regular file and then opened by name, so a FIFO put at that path in between was
  opened and the read waited for a writer forever. The check is now made on the opened file
  itself, which is opened without waiting, so the swap is refused with the same message as a
  FIFO given outright. `--replay` still reads from a pipe.

## [1.7.0] - 2026-10-08

### Added

- **A `used by` column on the disks table, and a boot mark.** Every disk now reports whether the
  machine boots from it and what it is used for - a mount, a drive letter, swap, or the ZFS pool,
  LVM group, md array or dm-crypt mapping it belongs to. Read with no subprocess and no elevated
  rights on either platform; `-` marks a disk that could not be read and `not mounted` one that
  was read and carries nothing. `not mounted` does not mean a disk is safe to wipe: a disk passed
  through to a virtual machine, a Storage Spaces member or an exported ZFS pool can show it too.
  The full text is also in the disk detail panel and in the JSON envelope's `usage` field. A
  snapshot now also records where each disk is mounted; on Linux it leaves out network shares,
  FUSE mounts, LVM or LUKS UUIDs, and a swap file's path (a swap partition keeps its `/dev/...`
  path); a Fedora/anaconda `luks-<UUID>` mapping name is recorded as `luks`. On Windows a volume's
  machine-unique GUID path never reaches the capture, keyed instead by a per-capture ordinal.

## [1.6.4] - 2026-10-05

### Changed

- **Controllers, slots and the topology tree are listed in PCI-address order on
  every platform.** Windows listed them by device identifier, which is vendor
  order (`02:00.0`, `00:17.0`, `00:0e.0`). Addresses are now compared as
  numbers, so an Intel VMD domain (`10000:`) follows `ffff:` and a second device
  at one address marked `#10` follows `#2`.
- **Drives are listed by drive number.** `PhysicalDrive10` follows
  `PhysicalDrive2`, and `sdaa` follows `sdz`; a Windows machine listed its drives
  as `PhysicalDrive1`, `0`, `2`.

### Fixed

- **Pressing `d` in the interactive view keeps the cursor on the same device.**
  It kept the line number, so after a density change the highlight and the
  detail panel landed on whatever the new density drew there, which read as a
  device sitting under the wrong port. A device the new density does not draw
  hands the cursor to its nearest drawn ancestor.

## [1.6.3] - 2026-10-05

Neither 1.6.1 nor 1.6.2 was published to PyPI, so this is the first release on
PyPI since 1.6.0 and carries both of their changes below as well.

### Changed

- **A `--set` value may nest 95 levels, not 100.** A value at the old limit was
  accepted and then could not be printed by `config --format json` on Windows,
  whose JSON writer stops at 98 levels; at 95 every accepted value prints there.

### Fixed

- **`config --format json` refuses a configuration too deep to write instead of
  crashing on Windows.** A configuration file nested close to the 100 levels the
  configuration library accepts ended with exit `1` and no envelope; it now
  leaves `78` with a sentence naming the nesting and pointing at `--format
  human`, which prints it.
- **`snapshot -o` writes a file this user may write but not read.** It was
  refused with "File '...' is not readable" (exit `2`), because the option asked
  an output path to be readable.

## [1.6.2] - 2026-10-05

### Changed

- **A capped card's advice names the lanes and the generation it needs.** "a
  port of at least PCIe Gen3x16" read as met by the Gen5x8 port the card already
  sat in, since every figure beside it carries a bandwidth and Gen5x8 carries
  more; it now reads "a port with 16 lanes at PCIe Gen3 or faster".
- **A root run on macOS keeps the per-user history store.** `/var/lib/lsdsk` is
  a Linux convention, so only a root run on Linux defaults to it now. A relative
  `XDG_STATE_HOME` is ignored, as the XDG specification requires, so a timer and
  a shell started from different directories no longer keep two stores.
- **A USB 1 rate is written in MB/s.** `USB12M (0.00 GB/s)` said a working
  full-speed link carried nothing; it now reads `USB12M (1.50 MB/s)`, in the
  columns and in a finding's sentence alike.

### Fixed

- **The history lock no longer follows a symlink.** A link planted at the
  store's `.lock` name made `record` create the file it pointed to, which for
  root in a directory others can write is a file anywhere on the machine. A
  link, FIFO or anything else that is not a regular file there is refused, and
  `record` reports it as a write it could not make (exit `74`).
- **A FIFO or device given as the history store is refused instead of hanging
  every command.** Reporting views warn and run without history; `record`
  exits `78`.
- **`snapshot -o` writes through a link to a FIFO or a character device.**
  `-o /dev/stdout` failed with "Too many levels of symbolic links", and as root
  the rename replaced the `/dev/stdout` link itself with a regular file. It now
  behaves exactly like `-o -`; a link to a regular file is still replaced,
  never followed.
- **A malformed link field in a capture is read as not measured.** A speed of
  `.` or `1.2.3`, or a link rate of `6..0`, ended every command with a bare
  `ValueError` and no envelope; a width of four thousand digits ended it with
  exit `70`; and a negative or impossible width was printed as a reading
  (`Gen3x-8`). Widths outside 1 to 32 and speeds that are not a PCIe lane rate
  are now "not measured", which also keeps the free-slot search linear when a
  crafted capture gives every port a different shape.
- **A malformed `[lib_log_rich]` value no longer stops the diagnosis.**
  `--set lib_log_rich.console_level=WARN` ended every command at exit `22`
  with the library's own error. A refused logging value now falls back to the
  shipped setting with one warning naming the key, as a refused threshold
  does; a `--set` value nested deeper than 100 levels is refused at exit `2`.
- **The free-slot search never names a card's own slot.** A bridge card, or one
  function of a two-function bridge, could be told to move into its own slot
  or its sibling's.
- **A free slot behind a narrower uplink is no longer offered as carrying
  more.** A x16 port behind a x8 switch uplink still carries x8, so it is now
  judged by the narrowest link between it and the root complex; an uplink that
  was not read makes the slot no candidate rather than a capable one.
- **Wear is coloured by the configured thresholds on every topology view.** A
  capture with no PCI reading, and the interactive topology page, styled the
  wear cell by the shipped figures while the findings used the configured ones.
- **A Windows USB device never reads below what its SuperSpeedPlus flag
  proves.** A device descriptor whose SuperSpeedPlus sublinks run at 5 Gb/s
  decoded as one Gen 1 lane, below the two lanes the flag alone proves, so
  reading more evidence gave a lower answer. The flag's floor now holds under
  the descriptor.
- **Device text loses every invisible character.** Line and paragraph
  separators, variation selectors and the other default-ignorable code points
  could make two names look identical; they are stripped like the format
  characters before them, and an escaped code point above U+FFFF is written as
  `\U` with eight digits so the text after it cannot be read as part of it.
- **A history store naming one drive many times loads in linear time.** Each
  further copy re-merged everything before it, so 64,000 copies took more than
  three minutes, paid with the store locked; they now take a fraction of a
  second.
- **Grading the PCIe cards stays linear however deeply they nest.** A crafted
  chain of 4,000 capped switch cards took 9 seconds; it takes under one.
- **The lock-timeout error names the store once.**

## [1.6.1] - 2026-10-02

### Changed

- **`lsdsk record --format json` reports a run with nothing new as `ok: true`.**
  A run where no drive's power-on hours had advanced is the store left alone on
  purpose and exits `0`, but its envelope said `ok: false` with the reason in
  `skipped` - the same shape as an unreadable store or a failed write - so a
  timer that reads `ok` first raised an alarm every healthy hour. It now carries
  `ok: true` and an empty `skipped`, and every run's `data` gains `outcome`:
  `recorded`, `nothing new`, `store not readable`, `not permitted` or
  `could not write`.

### Fixed

- **`lsdsk record` no longer reports a run that could read no drive as
  "nothing new".** Without root or Administrator every SMART reading is refused,
  so no drive's power-on hours are known and nothing can be stored - and the run
  above reported that as `ok: true` with `outcome: nothing new`, exit `0`, so an
  unprivileged sampler looked healthy every hour while its store was never even
  created. It now reports `outcome: no drive readable`, `ok: false`, the reason
  in `skipped` and on stderr, and exits `1`.

- **`lsdsk snapshot -o` writes into a FIFO or a character device instead of
  replacing it.** The snapshot is renamed into place from a temporary file,
  and a rename replaces whatever directory entry stood there: `-o <fifo>` left
  a regular 0600 file where the FIFO had been, and as root `-o /dev/null`
  replaced the system's null device. Such a destination is now written into,
  with its mode left alone; a block device or a socket is refused, and so is
  any of them as a `--history-file`, because the counter store is only ever
  replaced whole.

- **Text a device or a capture chose no longer carries format characters to
  the terminal.** The cleaner removed control characters but not Unicode
  format characters, so a right-to-left override in a model or hostname
  reversed the rest of its row on screen, and a zero-width space hid a
  difference between two names that looked identical. They are now removed
  with the controls, and a refusal quoting such text shows them as `\uNNNN`.

- **Two overlapping runs no longer lose each other's counter readings.** Each
  run read the store, added its reading and wrote the whole of it back, so
  when a timer's `record` and an interactive `lsdsk` overlapped, the one that
  wrote second replaced the other's sample with the copy it had read before
  that sample existed. A run now holds a lock beside the store (`.<name>.lock`)
  from reading it to writing it, and re-reads it under that lock; one held for
  over 30 seconds is reported as a failed write rather than waited on forever.

- **A counter store that names one drive twice no longer loses one copy's
  samples.** It was judged by the first series and rewritten from the last,
  writing the last one back under both slots, so the first series' readings
  were discarded for good. A store gets there by being hand-edited or merged;
  the two series are now merged on the way in, every sample kept and ordered by
  the drive's own clock, and the store is written back with one series.

- **Grading the other PCIe cards no longer slows every command on a large
  machine.** Each graded link rebuilt the whole device tree to name what the
  card carries, so the cost grew with links times devices, and every view pays
  for it because the findings decide its exit code. It is now linear in the
  machine, and the carrying clause is built only for a link that raises a hint.

- **An ARI device behind one PCIe port is graded as one link.** A device with
  more than eight functions spans two device numbers, and the hints grouped by
  device number, so it raised two identical hints and the carrying clause
  counted it twice.

- **A switch card is never told to move to one of its own downstream ports.**
  The free-slot search could offer the slot below the card itself, and nothing
  below a card can carry more than the card's own uplink.

- **"Not readable" is decided per port, not across the board.** One read
  connector anywhere on the board turned an unread faster free port into "No
  free slot on this board would carry more". The action now says the port was
  not readable, and names it, exactly where a free port that would carry more
  had its connector unread.

- **The capped-card hint states its figure as a floor.** It said the card "runs
  in full only in a PCIe Gen3x16 port" where any port at least that fast and
  that wide would do; it now says the card needs "a port of at least PCIe
  Gen3x16".

- **A zero-width link reads `none` in a finding, as it does in every column.**
  A sentence spelled it `PCIe Gen1x0`. No current rule writes one, so this
  closes a gap before anything reaches it.

- **A USB finding writes its figures with their bandwidth, as the columns do.**
  `USB10G` is one 10G lane or two 5G lanes, so a fault between them read
  "running at USB10G but both ends support USB10G". Every USB sentence now
  carries the closed form - `USB10G (1.21 GB/s)` for one 10G lane,
  `USB10G (1.00 GB/s)` for two 5G lanes. Finding titles change; a script
  matching the old ones needs updating.

- **On Windows, a USB 2 port whose connector answer is missing is no longer
  graded as a USB 2 socket.** An unread USB-C twin was read as "no twin", so the
  USB 2 half of a USB-C socket was graded USB480M and the finding sent the user
  to another port. Such a socket's capability is now unread, and nothing is
  graded against it.

- **On Windows, the SuperSpeedPlus flag no longer outranks a device's own BOS.**
  It set a Gen2x1 floor above a BOS that listed only 5G lanes, though two 5G
  lanes are SuperSpeedPlus too. The flags are used only when the BOS was not
  read, and the SuperSpeedPlus one claims the slower of its two shapes.

- **The Linux USB capture model names only the fields a builder reads.**
  `bDeviceClass` and `bcdUSB` were typed and read by nothing. A capture still
  records both raw values, and every committed capture loads unchanged.

- **`lsdsk config` shows a configuration path with brackets as it is.** The
  configuration library printed each value's source line through Rich markup,
  so a path like `cfg[red]x[/red]` was drawn without its brackets, naming a file
  that does not exist, and one with an unmatched closing tag crashed the
  command. Fixed in lib_layered_config 7.0.1, which is now the floor.

- **`DomainModel.with_changes` no longer refuses a model whose public cached
  property was read first.** It built the new values from the instance's own
  dictionary, which holds a warmed `cached_property` beside the fields, and the
  model refused the extra key. No shipped model had such a property yet.

## [1.6.0] - 2026-10-02

### Added

- **The USB link of a USB disk, on Linux and Windows.** A USB 3 drive that came
  up at USB 2 speed because of a cable, a hub or a half-seated plug runs at a
  fraction of its speed and showed nowhere. lsdsk now reads the rate a USB disk
  runs at, what the drive and the socket it is plugged into can do, the slowest
  hub between them, and whether it came up on the USB 2 half of a USB 3
  socket, and grades the link with four findings. The figures are in the
  disk's `usb` object in the JSON. On Linux before kernel 6.9 the drive's own
  capability needs root; on Windows the hub queries need no elevation.
- **Hints for the PCIe links no storage rule grades.** A graphics card, a
  network card or a switch carrying either was drawn in the topology and
  judged nowhere. A card whose link runs on fewer lanes than both ends support
  now gets a hint to reseat it, and a card its slot holds below what it can do
  gets a hint naming a free slot that would carry more, where the connector
  bits were read. A bridge or switch at the card end is named by what it
  carries, so a dual-GPU card's PLX switch reads as carrying two Radeon HD
  7990s. A link that only runs slower is not reported: graphics cards lower
  their link speed while idle.

### Fixed

- **The topology tree draws a heading for every root complex.** A second root
  complex used to continue in a column the first one had already closed, so
  its devices read as children of the first.

### Changed

- **A USB disk on Linux reports `bus` as `usb`.** It reported `sata` or
  `unknown` before, while Windows already said `usb`, so a script filtering on
  `bus` sees the change.
- **A USB disk is drawn under its host controller in the topology.** Its
  controller is a known PCI device, but a USB host controller is no storage
  class, so the tree put the disk under "not attached to a known controller" -
  a sentence that was false - and the reduced densities did not draw the host
  controller at all. Every density now keeps a device any drive hangs off,
  with the bridges above it, so a disk held to USB 2 sits beside the EHCI that
  holds it there. The host controller still gets none of the controller rules
  (port count, free sockets).

## [1.5.0] - 2026-09-28

### Changed

- **`lsdsk record` exits `78` when the counter store it would add to cannot be
  read.** It already kept such a store rather than replacing it, but left `0`,
  which is what a run with nothing new to store leaves too - and the human form
  of `record` prints nothing, so a scheduled sampler could stop recording for
  good without a single signal. A store that is malformed, truncated, belongs
  to another machine or is written by a newer version now leaves `78`, the
  code this tool gives any file it cannot use, with the reason on stderr and
  `ok: false` in the JSON envelope. `74` would have been the wrong cause:
  nothing was written. `report` and `health`, which record only incidentally,
  still warn and carry on. If a timer runs `record` and alerts on its exit
  code, a store it cannot read now raises that alert.

### Fixed

- **A SATA drive behind a USB bridge reports its counters on Windows.** The
  storage stack refuses the ATA passthrough ioctl for a drive it reaches as a
  SCSI device, so a USB SSD reported no identity from its own firmware and no
  SMART counters at all - every reading refused with Win32 error 1. Where the
  ATA ioctl refuses, the same command now goes through SAT's ATA PASS-THROUGH
  via `IOCTL_SCSI_PASS_THROUGH`, which the bridge translates; measured on a
  USB SATA SSD that answered IDENTIFY and SMART READ DATA that way. A reading
  refused both ways names both reasons. The Linux reader, which already spoke
  SAT, now builds the command from the same shared code.
- **A passthrough that answers without moving data is a refusal, not a
  reading.** Both readers trusted a clean transport: an ATA or SAT command a
  translator refused with CHECK CONDITION, or answered without moving the
  sector, left the zero-filled buffer to be stored as a real IDENTIFY or SMART
  reading. The Windows reader now requires the whole sector in
  `DataTransferLength` on both ioctls, and the Linux reader SCSI status GOOD and
  no residue from SG_IO; anything else is recorded as a refusal naming how many
  bytes arrived.
- **The counter store's text is bounded like a capture's.** A history file is
  untrusted input, and its drive identity, model, hostname and timestamps had no
  length limit, so one oversized string inside the 64 MB file ceiling cost about
  eleven times its size in memory. They are now refused past 4,096 characters,
  the limit capture text already had, and `record` leaves `78` with the store
  untouched.
- **A log line standard output refuses is reported.** With the log console on
  standard output and its queue off - which is how `logdemo` runs - a full disk
  or a closed standard output left `0` and said nothing, because the logging
  library swallowed the failure. It now leaves `74` with the one sentence every
  other refused write gets, and that sentence is said once per run rather than
  twice.
- **Log lines reach stderr before the diagnostic they lead to.** Queued log
  lines are delivered before any error, hint or warning is written, so
  `config-deploy`'s "Deploying configuration" and "Permission denied" lines no
  longer land after the `Error:` they explain.
- **Two threads silencing one stream no longer leak a descriptor.**
- **`tui`'s refusal on Windows says "both" for the two streams it needs.**
- The ATA PASS-THROUGH block builder refuses a register value a 28-bit command
  cannot carry, and puts LBA bits 27:24 in the DEVICE byte, instead of writing
  bytes a translator ignores.

## [1.4.1] - 2026-09-28

### Changed

- **A machine with thousands of controllers or drives is diagnosed through
  indexes rather than a walk per subject.** Finding a better slot for a capped
  card, the ports beside a function at the PCIe floor, and a faster free port
  for a port-capped drive each walked every port or every controller once per
  subject. Measured on 250 to 2,000 bridge-and-AHCI pairs, `findings` took 0.31
  to 22.2 seconds; it now takes 0.01 to 0.10. Port-capped drives at 250 to
  4,000 took 0.02 to 11.7 seconds and now take 0.01 to 0.13. The findings are
  byte-identical on every committed capture and a 6,000-machine fuzz corpus.
- **The interactive SMART and findings pages are rendered once per width.**
  Textual measured and redrew the whole page five times on opening, three on a
  resize and twice on a rescan. Opening the SMART page of 1,000 drives took 3.4
  seconds and now takes 0.8; a resize there took 2.2 and now takes 0.7. What a
  reader sees is unchanged, cell for cell.
- **The counter history is written as compact JSON.** A full series costs 212 KB
  instead of 295 KB, so a machine can keep about 40 percent more drives before
  the store reaches the size lsdsk reads.
- **The source distribution is an allowlist of the files git tracks.** An sdist
  built inside a git worktree under `.claude/` applied no `.gitignore` pattern
  at all and shipped whatever lay in the checkout, `.env` and the working state
  files included.

- **`snapshot -o -` writes the capture to standard output.** It used to exit 0
  saying `Wrote -` and leave a file literally named `-` in the working
  directory, holding every drive's serial number. A dash now means stdout, as it
  does for every Unix tool, so a remote machine's capture comes home in one
  line: `ssh host lsdsk snapshot -o - > capture.json`, or straight into
  `--replay <(ssh host lsdsk snapshot -o -)`. The capture is validated before
  any of it is written, exactly as a file is, and the identity notice goes to
  stderr. A file that really is called `-` is still reachable as `./-`.
  `-o -` with `--format json` is refused at `22`, because the capture and the
  result envelope would both be standard output.

- **A write that could not happen leaves `74` (EX_IOERR), never `1`.** On a
  reporting command `1` is the verdict that a warning or a critical was found,
  so a monitoring check whose output disk filled up would page somebody about a
  drive fault that does not exist. A `snapshot` or `record` whose destination
  refused for a reason other than permission, a `config-deploy` or
  `config-generate-examples` that could not write its files, and any command
  whose standard output refused its output or was closed now leave `74`; they
  left `1` before. A permission refusal stays `13`, and `74` stands even when
  the reader has also gone, because it is about the destination.
- **Every render grades its rows from one index of the findings.** Each row that
  carries a severity marker - in both trees, the controllers, disks and health
  tables and the interactive pages - walked every finding for the one naming it,
  so a page cost the product of its rows and its findings. Measured on the full
  page with one warning per drive, the lookup took 0.03, 0.17, 0.54 and 2.05
  seconds at 500, 1,000, 2,000 and 4,000 drives, 1.1 to 8.0 percent of the
  render and close to four times the cost on every doubling; it now takes 0.006
  seconds at 4,000, and the findings are walked 6 times per page whatever its
  size, against 12,021 before. The markers drawn are unchanged: the index keeps
  critical over warning over hint for each subject exactly as the per-row search
  did.
- **The PCI fabric draws a deep chain in time proportional to its size.** Each
  drawn row walked from its device to the root for its level, and again for
  every rule drawn beside it, so a replayed capture whose devices form one long
  chain cost the product of its size and its depth: 0.16, 0.52, 2.38 and 7.21
  seconds at 500, 1,000, 2,000 and 4,000 levels. A device's level and rules now
  come from its parent's, remembered once per device, and the same chains take
  0.02, 0.03, 0.07 and 0.18 seconds. Every committed capture draws byte for byte
  what it did, at every density and at every width from 20 to 200.
- **A drive's counter history is found by key, not by a scan.** The diagnosis,
  the health table and the trend section look up each drive's series, five
  lookups per drive on the full page, and each one scanned every series the
  store holds. For a history of 1,000, 2,000 and 4,000 drives those lookups
  took 0.12, 0.36 and 1.53 seconds; they take 0.002 at 4,000 now. A store that
  names one drive twice still answers with the first series, as the scan did.
- **The swap search finds a starved drive's partner without scanning every
  candidate.** Each drive capped by its own port walked every drive holding more
  port than it could use, so the rule cost the product of the two: exactly
  (n/2)^2 candidate reads for n drives split evenly with no swap to find,
  0.010, 0.045, 0.17 and 0.66 seconds at 500, 1,000, 2,000 and 4,000 drives on
  this host. The candidates are grouped by their own speed, which SATA's
  IDENTIFY allows three values of, and each group finds its first port fast
  enough from a tree: the same machines take 0.0005 to 0.006 seconds, and
  4,000 drives read a drive's link 28,000 times against 4,024,000. The
  swaps proposed are identical, partner for partner and in the same order,
  including two drives carrying one name being promised together.

### Fixed

- **A standard error that refuses a write costs only the diagnostic.** With
  stderr on a full disk (`2>/dev/full`, `ENOSPC`, `EIO`) the first warning's
  failure escaped, the run left `120` - a code no document lists - and stdout
  carried nothing; a `findings --format json` report of 160,723 bytes was lost.
  The report and the command's own code now stand.
- **A crash whose stderr reader has gone leaves `70`.** It left `1`, the code
  for a warning found on the machine, because the crash report was printed on
  an unguarded console whose broken-pipe handler exits with `1`.
- **A bare `lsdsk` prints the page, and `lsdsk tui` refuses with `22`, where the
  view would draw into something that is not a terminal.** On Linux and macOS
  the view draws on stderr, so `lsdsk 2>err.log` at a terminal opened a view
  nobody could see - the screen stayed on the shell, 161,934 bytes of escape
  sequences went into the file, and only a blind `q` ended it - and `2>&-`
  hung. On Windows the view draws on stdout, so a redirected stderr keeps it.
- **With the logging console on stdout or both, a departed stdout reader leaves
  `141`.** The failure met the logging library's worker thread, where the
  `141` never reached the exit code: the thread died, every later log line was
  dropped and the shutdown waited out the queue's stop timeout. A full disk
  there now leaves `74`.
- **`lsdsk logdemo` previews logging on the guarded console.** With stderr's
  reader gone it left `141` and an empty stdout.
- **Capture text is always drawn as text.** A hostname carrying Rich markup
  such as `box[/bold]` ended `controllers`, `disks`, `health`, `report`, `trend`
  and the default page with `70`, and `[link=...]` became a terminal hyperlink.
- **A refused capture or counter store quotes its keys inert and lists a bounded
  number of problems.** A crafted key reached the terminal raw, so an OSC
  sequence in it could retitle the window, write the clipboard or plant a
  hyperlink; control characters are now shown as visible `\xNN` escapes, each
  quoted key is cut at 80 characters, and the refusal lists 20 problems and
  then `and N more`, where 100,000 crafted entries made 12 MB of stderr.
- **Captures and counter stores are refused when one collection holds more than
  65,536 entries.** Cost follows the entry count rather than the bytes: 200,000
  empty PCI entries in a 4 MB capture took `findings` 7 seconds and 703 MB.
  The refusal leaves `78` and names the collection.
- **lsdsk never writes a history store or snapshot it could not read back.**
  With a few hundred drives at a full series the store outgrew the read limit; every later run then
  ignored it and `record` went on exiting `0` while nothing was kept. A store
  or snapshot too large is now refused before it is written (`74`) and the old
  one is kept.
- **A history store is held to the sample cap as it is read.** A hand-made or
  foreign store with more samples per drive than `max_samples_per_drive` slowed
  every page (6.6 seconds for two series of 50,000); it is thinned on load as
  `record` would have thinned it.
- **A history save that failed while opening its temporary file closes the
  descriptor.** Each failure leaked one.
- **A copy of a domain value never answers from its original's cached index.**

- **A bad `--profile` or an unreadable configuration file answers in JSON when
  JSON was asked for.** Both are refused before the subcommand parses its own
  options, and both left the right code (`22` and `78`) with nothing at all on
  stdout, so a `--format json` pipeline could not tell them from a command that
  produced no data - the silence the failure envelope exists to end, and which a
  mistyped option at the same point no longer had. They now print the same
  `{"ok": false, "command": ..., "error": {...}}` object, naming the subcommand
  that was about to run. A profile name the library refuses also reads
  `Error: profile contains invalid characters: ...` on stderr instead of
  `ValueError: ...`.
- **A `history.path` that names no location falls back instead of crashing.**
  `~name` for a user the machine does not have made the run die with
  `RuntimeError: Could not determine home directory` and exit `70`; a path
  holding a NUL byte got as far as the file system. Both are now refused like
  any other unusable value: one warning naming the key, and the per-user state
  file (or `--history-file`) is used.
- **`snapshot -o <file>` says the capture landed when standard output refuses
  the line reporting it.** With `> /dev/full` the capture was written but the
  one error line said only that standard output refused, which read as if the
  capture had been lost too. The line now names the file it was written to. The
  exit code stays `74`, because that write did fail; with standard output
  closed (`>&-`) no line is attempted and the run still succeeds.
- **A process started without stderr writes nothing meant for stderr to
  stdout.** With descriptor 2 closed (`2>&-`, a supervisor that wires only
  stdout), `lsdsk config --format json` left `0` with `[INFO]: Displaying
  configuration` appended to its JSON, a usage error printed its help block onto
  stdout, and `fail` wrote its log line there. A missing stderr now swallows what
  is written to it, the way a departed stderr reader already did: the diagnostic
  is lost and the output and exit code stand.
- **`console_stream = "both"` is guarded against a departed reader too.** It was
  left to the logging library, which wrote through the raw streams, so a reader
  closing stderr sent standard output to the null device: `lsdsk config`
  delivered 1 byte of a 15,549-byte report and left `141`. It now keeps the
  report and leaves `0`, as `stdout` and `stderr` already did.
- **`LOG_CONSOLE_STREAM` no longer bypasses the broken-pipe guard.** With that
  variable naming `stderr` or `stdout`, a reader closing stderr made rich send
  standard output to the null device, so `lsdsk config` delivered 1 byte of a
  13,166-byte report. The guard read only the configuration key, which the
  variable overrides. It now decides from the stream the logging library
  actually resolved, whichever setting chose it.
- **The sample page in REPORT.md is the page `report` prints.** Its first line
  left out the build's version, which the banner names, and one line's spacing
  had been widened to line up with its neighbours, so a reader searching their
  own output for it found nothing. Every block of output the documents quote is
  now reproduced by the test suite from a committed capture, and a new one
  cannot be added without saying which command prints it.
- **Standard output that refuses a write is said once, with no traceback.**
  `lsdsk --version > /dev/full`, `lsdsk findings > /dev/full` and
  `snapshot -o - > /dev/full` printed a traceback, then "Exception ignored while
  flushing sys.stdout", and left `120`. They now print one line naming standard
  output and the errno, and leave `74`. `snapshot` no longer calls standard
  output "None" in that message.
- **`snapshot -o -` with standard output closed is refused.** Started with
  `>&-`, under pythonw or detached, it exited `0`, wrote the capture nowhere and
  still printed the notice about the capture on standard output. It now refuses
  before the machine is read.
- **A command whose output is standard output leaves `74` when there is none.**
  Started with descriptor 1 closed (`>&-`, pythonw, a detached launch),
  `findings` and `report` crashed with an `AttributeError` and `70`, and
  `--version` and `--help` exited `0` having printed nothing. They now say
  standard output is closed and leave `74`. `snapshot -o <file>` needs no
  standard output and still succeeds without one.
- **`snapshot -o -` is refused at `22` while the logging console writes to
  standard output.** The log lines landed inside the capture, which `--replay`
  then refused.
- **`snapshot -o ./-` reports `Wrote ./-`,** the spelling that reaches the file,
  rather than `-`, which now means standard output.
- **`lsdsk config | head` leaves `141`, not `1`,** like every other command
  whose reader leaves early.
- **A capture or history file saved with a byte-order mark loads.** PowerShell
  5.1's `>` writes UTF-16 with a BOM and `Out-File -Encoding utf8` writes UTF-8
  with one, so `ssh host lsdsk snapshot -o - > capture.json` run from Windows'
  default shell produced a file `--replay` refused at `78`.
- **A capture's environment evidence is bounded like every other text field.**
  A multi-megabyte cgroup or DMI string was parsed and kept in full. A live run
  now reads each one at the capture's own bound and records an over-long one as
  not read, and a capture file carrying one is refused at `78`.

## [1.3.1] - 2026-09-28

### Fixed

- **The skill and the module reference name every cause of 13, 22 and 78.**
  Only COMMANDS.md had learned the 1.3.0 causes, so the skill told an agent that
  a `78` after editing a configuration file meant a bad snapshot, and a `22` from
  `report --format json` sent it looking for a `--profile` nobody passed. Both
  tables now carry every cause, and a test pins each cause per row so a new one
  cannot reach one document and not the others.

- **A refused true or false is spelled the way it was typed.** `--set
  display.expand_virtual=yes` answered "not true or false. Using False.", two
  spellings of one value in one sentence, and a `true` typed into a number key
  came back as `True`. Both now read `true` and `false`, as the file and
  `--set` write them.

- **A reader leaving on Windows is silent, as it is everywhere else.** Windows
  reports a write to a closed pipe as `EINVAL`, and the exit code already read
  141 for it, but the last-resort handler printed `OSError: [Errno 22] Invalid
  argument` first, so quitting a pager early told the user an argument was wrong.
  The arm that makes Windows leave 141 rather than 22 is now tested on every
  platform; before, deleting it failed nothing.

- **`lsdsk config` names where each value came from again.** From
  lib_layered_config 5.7.0 it named `override` as the source of every value,
  the shipped defaults included, and a `--set` value lost its `cli` label. The
  view redacts secrets before printing and did it through `with_overrides`,
  which that release changed to credit every key it is handed to the override
  layer. The redacted copy now carries each value's original source.

- **A capture cannot make a view take minutes or gigabytes through one name.**
  Every text field a capture carries is bounded now, where only the PCI fields
  were: a resolved device name, a disk's model, serial and firmware, a board
  name, a path, a mapping's keys. `pci_names` was the costly one, because a name
  is looked up once per device that shares its id - 500 devices sharing one id
  named by a 1 MB string took 27 s and 569 MB to draw. Such a capture is refused
  at load with exit `78`, naming the field. The binary pages beside them carry
  their own bound, and both live readers stop at the same limits, so an
  attribute past them is not read rather than ending the scan.

- **`report` and `tui` refuse `--format json` in JSON.** They draw a page for a
  person and refuse `--format` at exit `22`, naming `lsdsk findings --format
  json`. The refusal went to stderr only, so a `--format json` pipeline got an
  empty stdout, which every other refusal already avoids. It now emits the same
  `{"ok": false, ...}` object on stdout.

## [1.3.0] - 2026-09-21

### Added

- **An uplink resting on one reading says so.** A controller's `uplink carries`
  figure is the lower of what the card supports and what the bridge above it
  does, so where only one end was read it is whatever that end said and can only
  be too high. It used to be drawn as a plain figure, indistinguishable from one
  both ends agreed on. It now carries a `<=` ceiling marker, which the panel's
  legend explains alongside the markers it already named, and the skill says the
  same thing in the same words. It is marked rather than dashed because the end
  that WAS read is a real measurement, and it is not a rare case: on Windows
  every PCIe controller is this, the platform publishing a link capability for an
  endpoint and none for a bridge.

- **The interactive view grades by the configured thresholds.** A bare `lsdsk`
  built the app without them, so its findings page and verdict banner judged
  against the shipped 80/95/100 while the panes beside them coloured against the
  file, and the exit code from the same invocation could disagree with the
  screen. `lsdsk tui` was affected too, re-diagnosing twice without them. Both
  entry points now build through a seam that declares the argument with no
  default, so the type checker refuses a call site that forgets it.

- **A run on a worker thread flushes the logging runtime like any other.** `main()`
  skipped the logging shutdown when it was not on the main thread, which read as
  thread safety and was not: the same call restored the original streams and
  `lib_cli_exit_tools`' traceback setting for the whole process regardless, so
  one process-wide act of three behaved differently and nothing said so. Its
  effect was that a caller on a worker thread never flushed the logging runtime
  at all. The guard is gone, both branches of it were untested, and `main()`
  now says in as many words that it owns the process and is called once from the
  main thread.

- **A configuration this tool cannot load leaves `78`, and a refused directory
  leaves `13`.** Two mismatches in the configuration commands, each of which
  made a caller read one kind of failure as another.

  A malformed configuration FILE escaped as the layered library's own exception.
  It reached the top-level handler, printed `LayerLoadError: Invalid TOML in ...`
  with no `Error:` in front of it - the one refusal in the whole program without
  it - and left the code that means lsdsk itself broke. What broke is the file
  the reader wrote, so it gets `78`, `EX_CONFIG`, which a malformed capture
  already gets and which no configuration had ever left. Only the library's own
  error type is caught, so a bug here still reaches the handler that honours
  `--traceback`.

  And `config-generate-examples` caught `OSError` wholesale, so a destination it
  could not write left `1` - the code a caller reads as a failing disk - where
  `config-deploy` and `snapshot` both leave `13` with a sudo hint for the
  identical errno on the identical operation. It now answers the way its
  neighbour does, hint included.

- **A section now accounts for the exit code it leaves.** The code counts every
  warning and critical in the MACHINE; a section shows one part of it. So
  `lsdsk smart` printed 342 lines of clean attribute tables and exited `1`, and
  so did `slots`, `controllers`, `trend`, `disks` and `health`. Driving
  `thresholds.wear_warning_percent=1` sharpened it: four of those commands
  produced byte-identical human output with and without the override while the
  code moved `0` to `1`. A person read a clean page and a failing exit; a
  monitoring wrapper alerted on something the page could not explain.

  Each of those pages now ends with one line naming how many findings it did not
  show and where to read them. What counts as not shown is worked out per page
  from the subjects it drew, so `lsdsk disks`, which marks a row for each drive
  with a problem, reports only the two it had no row for. Nothing about the exit
  code changed, which was the point: scoping the code to each page would have
  silently stopped a check on `lsdsk health` from ever catching a link fault the
  topology rules found. `topology` and the whole-machine page draw the verdict
  block already and `findings` is the list, so those three say nothing extra,
  and the machine-readable form is untouched.

- **`lsdsk --no-record record` is refused rather than quietly obeyed.** On
  every other command the flag means "judge the counters against the store
  without adding this reading to it", which is sensible; on `record`, whose only
  job is to add this reading, it leaves nothing to do. Obeyed quietly it was the
  worst of both - exit `0`, nothing stored, and in the human form, which is the
  one a timer runs, not a word on either stream - so a sampler that inherited
  the flag from a wrapper never recorded and never said so.

  It now exits `22` with a sentence naming what to do instead, the way `snapshot`
  refuses a global `--replay`, and the machine-readable form gets the error
  envelope rather than a result a program could act on.

- **A `--profile` that matched nothing said nothing.** A profile REPLACES the
  configuration directories rather than adding to them, so a name with one
  letter wrong read no file at all and every value fell back to the shipped
  one - at exit `0`, with nothing on stderr, and with `lsdsk config` afterwards
  reporting those fallen-back figures as the values in force. A scheduled
  `lsdsk --profile production findings` would have judged against the default
  thresholds forever. It was the one well-formed identifier on this CLI allowed
  to mean nothing quietly: an unknown `--set` key is refused, an unknown file
  key gets a did-you-mean, and an invalid profile NAME already exits `22`.

  A profile that contributed no layer now says so and names the closest profile
  on this machine when one is close enough, including for a wrong case, which a
  reader is least likely to spot by re-reading their own command. Whether it
  answered is read from provenance rather than from a directory existing,
  because a directory holding nothing readable falls back in exactly the same
  way; the profiles offered as suggestions are read from the directory the
  loader searches, because with a wrong name nothing from it is in the
  provenance to learn from.

- **The Win32 bindings have the layout Windows gives them on every runner.**
  `ctypes.wintypes` takes its integer widths from the machine the interpreter is
  running on, where `DWORD` is `c_ulong`: four bytes under Windows and eight
  under Linux and macOS. So the bindings imported cleanly off Windows, as their
  docstrings promise, while computing a different size for 12 of 13 structures
  and putting `STORAGE_PROPERTY_QUERY.AdditionalParameters` at 16 rather than
  the 8 the reader's own comment records from hardware testing - which is why no
  runner this project has could hold that figure.

  The widths the Windows ABI fixes are now declared fixed, under the SDK's own
  names. Measured on a real Windows machine with the old file and the new one
  loaded in the same run: the two agree there down to the byte, so this changes
  nothing on Windows and corrects the layout everywhere else. The reader was
  then driven end to end on that machine and read its drive's model, size and
  bus unchanged. A test pins the table and sweeps the structure fields for a
  width that follows the running machine, a pointer excepted.

- **A Windows capture is named by the machine that took it.** Resolving a PCI
  vendor and device identifier to a readable name is a lookup in a file, not
  something the hardware says, and only the Linux reader recorded what it
  resolved. So a Windows capture rendered anywhere else was named from the
  rendering machine's `pci.ids` - on this developer box, a Linux distribution's
  hwdata package naming the devices of a Windows machine that never had it.

  The Windows reader records `pci_names` now, as its counterpart already did,
  and both builders take what the capture carries. Verified on a real Windows
  machine, where the reader resolved 20 of its 27 PCI devices. One resolver
  serves both platforms rather than two copies that could only drift, and a
  test sweeps the source for a second one starting. The remaining case is
  stated rather than papered over: a capture taken before the field existed
  carries no names, so that one still falls back on the replaying machine, and
  a test holds that boundary from both sides.

- **A counter store that could not be read no longer reads as a machine nobody
  has ever recorded.** Both produce a trend section with no rows, and they mean
  opposite things: one says nothing has happened yet, the other says the record
  somebody has been keeping is unreachable. The refusal already reached stderr,
  but a caller that archives stdout alone, and a reader on the interactive page
  where there is no stderr at all, were told the reassuring one.

  The refusal is now carried from the store read to the section that draws it
  and quoted whole, so the reader acts on the words the reader of the file
  produced rather than on a paraphrase. It reaches all three views that draw
  that section together - `lsdsk trend`, the whole-machine page and the
  interactive page - because a setting that reaches three of its four consumers
  is the shape this repo has already paid for once, and each of the three is
  held by a test its own consumer's mutation kills.

- **A PCI address in the JSON envelope is cleaned like every other value the
  hardware chose.** `PciNode.address` and `parent_address` already were;
  `children` was not, so a capture carrying control characters in an address put
  them straight into `data.pci_tree[].children[]`. Measured on a salted capture:
  27 addresses carrying ESC, BEL, NUL, DEL, C1 and a newline, across eight of the
  JSON views. The human tree never showed it, because it draws each child by
  looking up that child's own node, whose address was already clean - so the leak
  existed only in the format a program parses, which is the one that acts on it
  without a person looking.

  The guard now covers every committed capture, all nine views and both formats,
  with every string value in the capture salted, and it reads stderr as well as
  stdout. Two surfaces made the old arms read clean when they were not: the JSON
  encoder escapes a control character, so counting bytes in the document reports
  zero whether the value was cleaned or not, and a warning naming the machine
  goes to stderr, which a check of stdout alone never sees.

- **A crash no longer looks like a machine that needs attention: an internal
  error leaves `70`.** Exit `1` meant both "a reporting command found a warning or
  a critical" and "this tool broke", so a monitoring check could not tell a failing
  drive from a bug here, and the only remedy the documents could offer was to read
  the prose on stderr, which a check cannot do. `EX_SOFTWARE` (70) is what an
  exception no command handled leaves now, alongside the 13, 22 and 78 this tool
  already took from sysexits.

  The split is keyed on where the code came from, never on the number. EPERM is
  itself `1`, so an `OSError` carrying it resolves to exactly the value the generic
  fallback produces; keyed on the number, a refusal the kernel gave would be
  reported as a bug in this tool. An `OSError` is therefore taken at its word and
  only an exception the resolver could not place at all becomes `70`.

  `1` is unchanged everywhere else: an actionable finding, and the failed
  `record`, `snapshot` and `config-deploy` writes that already shared it.

  A crash also STANDS when the reader has already closed the pipe, where a
  verdict yields to `141`. The reason a verdict yields is that it was not
  delivered; `70` says nothing about what the output contained, so that reason
  does not reach it, and without this a check piping `lsdsk` into `head` or `jq`
  would read a crash as its own reader leaving - the one hole left in the split.

- **`record` says which of its four outcomes happened, and a write that failed
  now leaves a code.** Measured before this: a run with nothing new to store, a
  store belonging to another machine, a write refused with EACCES, and
  `--no-record` all emitted the identical envelope - `ok: false` and "no drive has
  advanced its power-on hours since the last reading" - and all four left 0. Two
  of them mean the record has stopped growing, and one is the caller being told
  its own instruction failed, so a scheduled job watching `skipped` could not tell
  a healthy run from a broken one. Each outcome carries its own sentence now, and a
  failed write leaves `13` when the filesystem refused permission or `1` for any
  other failure, which is the split `snapshot` already makes for the same event
  rather than a third answer. The human form of `record` prints nothing by design,
  so before this a timer could stop recording for months with no signal on any
  stream.

  `report` and `health` are unchanged: they record because they happen to have
  read the counters, so a store they cannot write stays a warning and never costs
  the diagnosis. That is why the reporting moved out of the recorder and into each
  caller, which now decides what a failed write means to it.

- **A `--history-file` path that cannot exist is treated as absent rather than as
  unreadable.** A path component that is a regular file means nothing can live
  below it, now or ever, and reading that as "a store may be there" made `record`
  report that it had left an existing store alone - a sentence about a file that
  cannot exist - and leave 0, so a timer pointed at such a path recorded nothing
  for as long as it ran. Classified in the reader, which is the one place that
  knows why a read failed: `Path.exists` cannot tell an absent file from one this
  process may not look at, and that distinction is what protects a real store from
  being replaced.

- **A refused command line answers in JSON too, and one refusal now leaves the
  same exit code in both output formats.** Two halves, and the second was a
  defect the first uncovered.

  A usage error - an unknown option or command, a missing required argument, a
  bad `--format` choice - is the one failure click raises before any command
  callback runs, so nothing has processed `--format` and the previous release
  answered it in prose alone: measured, `lsdsk disks --bogus --format json` wrote
  0 bytes to stdout, so a pipeline could not tell a mistyped flag from a command
  with no data. It now emits the same envelope every other failure does, as
  `{"ok": false, "command": ..., "error": {"type": "USAGE_ERROR", ...}}` with the
  usage block unchanged on stderr. The intent is read from the command line
  itself, which is the only place it survives: both spellings click accepts, the
  value case-insensitively, the last one winning as click does, and nothing past
  a bare `--`. Being the one reader of `--format` that can disagree with the
  parser, it resolves every ambiguity to no envelope rather than one nobody asked
  for. Which command failed is not read there at all - it comes from click's own
  context. `2` is named `USAGE_ERROR` in the exit-code enum now, because the
  envelope names the code it leaves with and a code with no name would be a hole
  in that contract; the enum's own note that it never raised 2 was wrong, since
  a malformed `--set` raises `click.UsageError` here.

  The defect: a refusal piped into a reader that walked away left `141` in JSON
  mode and the refusal's own code in human mode. Measured on one identical
  failure, a file that is not a capture: `78` in human mode, `141` in JSON.
  Only JSON mode writes its sentence to stdout, and the writer ends the run for a
  departed stdout reader - right for a command's own output, wrong for a sentence
  about a code already decided. Both now go through the guard that gives up
  quietly, which catches that event in both shapes it arrives in. So `2`, `13`,
  `22` and `78` stand whoever was reading, in either format, and only a run whose
  output the reader never received answers `141`. An exit code that depends on the
  output format is exactly what these codes exist to prevent.

- **A failing `--format json` run now answers in JSON instead of falling silent.**
  Measured before: every error path wrote 0 bytes to stdout, so a `jq` pipeline
  could not tell a command that failed from one that produced no data, and the
  sentence explaining why had gone to stderr, which is not the stream being
  parsed. A failure now emits one object - `{"ok": false, "command": ...,
  "error": {"type": ..., "message": ...}}` - keeping the outer keys the success
  envelope already uses, so one reader branches on `ok` for both. The `type` is
  the exit code's own name rather than a second vocabulary, so the name a caller
  reads and the code it switches on cannot disagree. The exit code itself is
  unchanged on every path, and the human sentence still goes to stderr: the
  envelope is an addition, not a move. Twelve error sites now go through one
  helper, so the sentence a person reads and the `message` a machine reads are
  the same string rather than two that drift.

- **A closed stderr no longer discards a report somebody is reading.** rich's own
  `Console.on_broken_pipe` runs `os.dup2(devnull, sys.stdout.fileno())` - hardcoded
  to STDOUT whichever stream actually broke - and then raises `SystemExit(1)`, this
  tool's code for an actionable finding. The console it fires on is the one
  `lib_log_rich` builds for its stderr output, which this project does not
  construct, so the loss was invisible from here: measured on `lsdsk config` with
  stderr's reader gone and stdout read normally, the report arrived as 1 byte
  instead of 13,166, with nothing on any stream to say the rest had gone to the
  null device. Traced with `os.dup2` instrumented rather than inferred.

  Fixed at the library's own seam rather than by patching anything third-party:
  `console_stream="custom"` with a `console_stream_target` hands rich the same
  guarded writer this project's own output goes through, so a `BrokenPipeError`
  never reaches rich's handler and the failure is answered on the stream that
  really broke. A `console_stream` of `both`, `custom` or `none` is left alone -
  the first two already name a target this does not own, and the third writes
  nowhere.

- **A departed reader silences the stream that actually left, and no longer costs
  the caller the one fact it could act on.** Three defects in one path, each
  measured by spawning a real process against a real pipe. (1) The guard pointed
  STDOUT at the null device whichever stream had broken, so a closed stderr left
  its own failed write to be retried at interpreter shutdown - outside every
  handler - and `lsdsk config 2>&1 | head` answered 120, CPython's shutdown-flush
  code, which is not an `ExitCode` member and appears in no document this tool
  ships. `2>&1 | head` is the shape a monitoring check has. (2) `main()` RETURNS
  its code, so the null device it had pointed fd 1 at outlived the call: a caller
  that imports `main` and carries on got control back with everything it printed
  going nowhere, in silence. (3) The `BrokenPipeError` raised while PRINTING a
  usage error was raised inside the handler doing the printing, so it escaped
  `main` entirely and `lsdsk nosuchcommand 2>&1 | head` reported 120 rather than
  the usage error the caller had actually made.

  The boundary flush now covers stderr as well as stdout and runs AFTER the
  logging shutdown rather than before it, because `lib_log_rich` is queue-based
  and a line logged during the run reaches stderr only when that drain runs.

- **Which exit code wins when the reader left AND something else went wrong is now
  a stated contract** (`outranks_a_departed_reader`), not an accident of which
  handler ran last. A code saying the run could not START stands - 2, 13, 22, 78 -
  because there was never any output for that reader to lose. A code saying what
  the output CONTAINED yields to 141, because it was not delivered: leaving 1 for a
  report cut off after five lines would tell a monitoring check it had received a
  complete verdict. The two streams are ranked the same way at the write itself - a
  departed STDOUT reader stops the run, a departed STDERR reader costs that one
  diagnostic and leaves the verdict standing. Measured across the shapes: `lsdsk
  nosuchcommand 2>&1 | head` went 120 to 2, `lsdsk config-deploy ... 2>&1 | head`
  went 141 to 13, `lsdsk config --section nope 2>&-` went 120 to 22, and `lsdsk
  report | head` on a machine with a finding stays 141.


- **The documentation is available in German.** Thirteen pages under `de/`,
  mirroring the root, with a switcher row under every H1 in both languages and
  English always on the left. The directory is what makes a German page lead to
  German pages: a bare link resolves inside `de/`, and only shared assets and
  the two untranslated documents take a `../` prefix. `CHANGELOG.md` and the
  module reference stay English and are marked as such in the German index.
- **The translation cannot go stale in silence.** `de/TRANSLATIONS.toml` records
  the SHA-256 of the English text each German page was written from, and the
  gate names every document whose English half has moved since.
  `scripts/translation_manifest.py --check` reports it,
  `--refresh <document>` re-records one after its German page has been read
  against the English. Eight guards cover the set: both directions of the file
  list, link resolution, anchors, the switcher rows, no German page linking back
  to an English twin, staleness, and a control that the manifest is not empty.

### Changed

- **`__all__` states the surface other modules actually reach for.** 66 names
  across 17 modules were imported or reached through their own module
  elsewhere and left out of its `__all__` - `theme.NOT_READ` and
  `theme.LEGACY`, every one of `layout`'s tree glyphs, `models.pci_class_name`,
  `diagnostics.refine` and `ports.ReadHistory` among them, three of which this
  project's own CLAUDE.md names as the vocabulary of a documented law. A test
  holds it, and asks what is CONSUMED rather than requiring every public name
  to be exported: a module stays free to keep a name to itself.

- **The two hop cells are named.** `hop_link_cells` and `hop_cells` both
  returned a bare `tuple[Cell, Cell]` carrying `(capable, running)`, the only
  same-typed anonymous pair returns left and exactly the pairing this project
  records as historically crossed. `HopPair` names them, beside `LinkPair`
  rather than merged with it, because the two views disagree about the order
  and one type would silently invert a column in whichever lost.


- **The shipped skill's exit-code table carries `141`, names the flag it blames
  for `22`, and says that the ranking does not move with `--format`.** The table
  stopped at `78`, so a caller consulting it to branch met an undocumented code
  the first time they piped anything into a reader that leaves. The `22` row
  named no flag at all, and `config --section`, the only one that produces it,
  had zero occurrences in the file while `--set SECTION.KEY=VALUE` was documented
  throughout using the same word SECTION - measured on a probe given the old
  text, which answered `--set`, whose own command line exits `0` in silence. The
  `13` row named `config-deploy` alone though `snapshot` and `record` both leave
  it. `2` is the named member `USAGE_ERROR` now, with the envelope a refused
  command line prints. Beside the table, the skill names the callables
  `lsdsk.adapters.hw.snapshot` and `lsdsk.domain.diagnostics` export - including
  `count_by_severity`, which its own example worked around - the seventh
  `[thresholds]` key, and `controller.kind`'s seven values.

- **Rules are now tested on every surface they are claimed to hold for.** The
  one-spelling rule names both trees and only the new one was swept; the
  bandwidth-surrender rule names four tables and only one was swept; the detail
  panel's capacity exclusion was asserted by omission. Each widening was proved
  by mutating the code and requiring the test to fail. One test that compared an
  enum against itself, and so could not fail at all, is deleted; the StrEnum
  string form that moves between Python versions is pinned for all thirteen.
- **The two settings objects are validated values like every other.**
  `HistorySettings` and `DisplaySettings` derive from `DomainModel`, so they
  refuse a field nobody declared and are changed with `with_changes`. Five call
  sites used `model_copy(update=...)`, which writes an unknown key straight into
  the instance, leaves the intended field alone and raises nothing - the exact
  hazard the domain base was written to close, left open one layer up in the
  settings path the TUI edits on every keypress.


- **Every domain value is a validated model.** `Disk`, `Controller`, `Inventory`,
  the link and history types and `Thresholds` derive from `DomainModel`, frozen
  and refusing a field name nobody declared, so a mapping that produces a
  wrong-typed value is refused at the construction that made it rather than
  several layers later in a renderer. A changed copy comes from `with_changes`,
  which revalidates: pydantic's own `model_copy(update=...)` writes an unknown
  key into the instance and leaves the intended field alone, raising nothing.
  Nothing about the output moved - the JSON envelope, the report and the
  interactive view are unchanged.
- **The acting commands' JSON envelope carries a model rather than a dict.**
  Every result derives from `ActionResult` and the payload is nested instead of
  dumped and re-embedded. The wire form is byte-identical, checked against a
  capture of the previous output for all six commands that emit one.
- **Closed vocabularies travel as their own members.** The interactive view
  navigates in `CliCommand` members and asks one method which page is in front,
  the detail panel's twelve group labels are an enum, `Health` is read through a
  typed accessor rather than `getattr` with a field-name string, `logdemo
  --theme` takes a checked choice, and a `--set` override is a parsed model whose
  provenance layer is a member. A page, a group label or a theme that does not
  exist is now an error a type checker or the command line catches.

- **The README is a front page again, and the reference it had grown into is
  five documents.** It had reached 631 lines, so what the tool is, what it
  finds, how it reasons, every command and every page all competed for the same
  scroll. `PAGES.md` holds the eight pages and the keys that reach them,
  `REPORT.md` the one-page report, `COMMANDS.md` the commands, options, JSON
  envelope and exit codes, `FINDINGS.md` what each rule needs before it will
  call something a fault, and `WHY.md` the problem it was written for. The
  README keeps the quickstart, the interactive view, privileges, install and an
  index of the rest.
- **The documentation guards follow the content rather than the filename.** The
  command, option and key checks now read the document that OWNS each claim, and
  the invents-no-option check reads the whole set with a count control, because
  every option left the README in one move and a scan over a file holding none
  can no longer fail.

### Removed

- **Three dead threshold constants, one of them exported.**
  `CRC_ERRORS_SIGNIFICANT` was in `diagnostics.__all__` with no reader at all,
  and `_MIXED_FIRMWARE_THRESHOLD` and `WEAR_PROJECTION_MIN_POINTS` had none
  either, under a comment calling them the documented defaults when nothing
  documented them. `WEAR_WARNING_PERCENT` and `WEAR_CRITICAL_PERCENT` go with
  them: they were read only by a test, which reads `DEFAULT_THRESHOLDS` at the
  call site now. The shipped figures live on `Thresholds`, which is what the
  rules read.

- **Seven inert `py.typed` markers.** PEP 561 needs one at the top-level
  package, and `lsdsk/py.typed` is it; the seven in subpackages did nothing,
  which their arbitrary set showed - five other subpackages never had one and
  nothing was worse off. Measured on the built wheel: with the root marker
  taken out of an installed copy a consumer's strict type check reports the
  package as untyped, and with it the seven make no difference.

### Fixed

- **A refused path is named, not repr'd.** `rendered` gave every non-string its
  repr, so the warning that says which location is in force reported
  `PosixPath('/var/lib/lsdsk/history.json')` - a name no filesystem has. It was
  invisible on POSIX because the assertion checked that `str(path)` appeared in
  the rendered text and a repr contains it; on Windows the separators differ,
  so only that platform ever failed. A path renders as itself now.

- **A reader that leaves during `--help` leaves 141 on Windows too.** Writing to
  a closed pipe reports `EINVAL` there rather than `EPIPE`, click catches only
  `EPIPE` in its own printer, and the errno was then passed through as `22` -
  which legitimately outranks a departed reader, so it stood. `lsdsk --help |
  head -1` left `22` on Windows where every other platform leaves `141`. A
  recognised broken pipe is taken out before the errno is read, using the
  Windows-only acceptance that already existed.

- **A wrong-case profile is only missing where the filesystem says so.** The arm
  asserting that `--profile PROD` finds nothing asserted the platform rather
  than the code: macOS's default volume opens the `prod` directory for it, so
  the profile really did contribute and there was correctly nothing to warn
  about. It probes the volume now rather than the platform name, since either
  can be either.

- **Four test files seeded a configuration home only Linux reads.** They set
  `XDG_CONFIG_HOME` while carrying `os_posix`, which includes macOS, where the
  loader reads `~/Library/Application Support` instead. So the seeded file was
  invisible there and ten cells failed on every macOS runner for a reason with
  nothing to do with what they test: a malformed file that raised nothing and
  left `0` where `78` was asserted, deployment modes read off a directory
  nothing had written, a profile that resolved to the shipped `24` rather than
  the seeded `9`, and a config-file warning that never fired while its own
  silent control passed. The platform split now lives in one place that all of
  them read, and a guard refuses a second copy.

- **A refusal is asserted by the file it names, not by one interpreter's
  sentence.** The deep-nesting arm of the malformed-JSON test matched "Could
  not read the snapshot at", which is what CPython 3.14.5 produces; on 3.14.7
  the same document parses and is refused by validation instead, with a
  different sentence. Both are a `ConfigurationError` naming the file, which is
  the contract the test is about, so that is what it asserts now.

- **The suite renders the same way on a runner as it does here.** Two tests read
  text the tool had rendered and compared it against a plain phrase, which holds
  only while nothing colours the output. A GitHub runner is terminal-compatible
  by rich's own test and a developer's pytest run is not, so both passed locally
  and failed in CI, and the failure named neither cause: the wrapped-refusal
  control could not rejoin a phrase whose halves were separated by a styled
  border, and the structured-mode sweep found no `--format` in any of the
  fourteen commands that have one. The suite now pins the terminal-compatibility
  variables alongside the colour ones it already pinned, and the helper that
  recovers prose from a panel strips the escapes as well as the border.

- **The documents describe the command line the tool actually has.** `lsdsk
  --help` offers eighteen commands and the command reference documented sixteen
  of them while opening with the words "every command, every global option":
  `fail` and `logdemo` appeared in no document at all, and neither did `-h`,
  `snapshot --output` or `logdemo --theme`. All five are documented now, in both
  languages, and a guard keyed on the click tree holds it - the way the exit
  codes have been held since one shipped undocumented, so a command or option
  added later arrives carrying the requirement rather than waiting to be
  remembered.

- **A refusal the documents quote is one the tool can print.** CONFIG.md and its
  German twin both published `not a whole number above zero` after the coercer
  had started saying `not a whole number above zero, or too large to use`, so
  the search that sentence exists to serve returned nothing. The reasons are
  compared against the constants the code defines now.

- **The `lsdsk slots` sample is real output.** FINDINGS.md and its German twin
  named the board `MSI MEG Z690 ACE` and its occupants `Samsung 980 PRO 2TB`,
  `AMD Hawaii XT [Radeon R9 290X]` and `Intel 82599ES 10G SFI/SFP+`. The
  occupant column is the PCI database's own vendor and device string and has
  never been any of those, and every figure beside the invented names was
  correct, which is what made the block read as verified. It is now the tool's
  own output, held against a live run.

- **The pictures show the tool as it is.** All eight screenshots and the
  animation were recorded before the detail panel learned to tell a value that
  cannot exist from a reading nobody took, so every one of them showed an NVMe
  drive's four ATA attributes and its attribute-table summary as `-` rather than
  `n/a` - advertising a reader being sent to look for a fault that was never
  there. Rebuilt from one recorded pass, as the script requires.

- **Looking up a drive's PCIe port no longer costs a scan of every controller.**
  `Inventory.port_link_for` walked the controller list once per drive, and ten
  call sites ask it per drive - including the topology section a bare `lsdsk`
  draws. On NVMe that is the worst case rather than the mild one, because a
  drive is its own controller, so the list it scanned grew with the drives. It
  is a dict lookup now, on an index built once per machine.

- **A descriptor is no longer leaked when the null device cannot be opened.**
  The broken-pipe path took a `dup` and opened `/dev/null` in one `try`, so a
  failure on the second left the first neither closed nor recorded. The one
  realistic trigger is descriptor exhaustion, which is when leaking one more is
  worst.

- **A sysfs attribute is bounded like every other read of foreign data.** The
  two sysfs readers used unbounded reads, with binary attributes then base64
  encoded into the capture. They stop at a megabyte now, and an attribute past
  it is reported as not read rather than refusing the run, so one odd device
  cannot end a scan of the machine.

### Changed

- **A finding's text is cleaned on the field, like every other text a device
  chose.** No output moves - every finding built today already interpolates
  cleaned values - but a finding built from a configuration value, a
  command-line argument or an exception message is now covered too.

- **The capture models declare `frozen` as a class keyword**, which is what
  makes the type checker enforce it; a subclass that omits it is now an error
  rather than quietly mutable.

- **`--format` is declared once** in the shared CLI constants instead of being
  hand-rolled in four commands, so its help text, default and case-sensitivity
  cannot drift apart.

- **`lsdsk.adapters.hw.decode.describe_pci_device` is gone.** It was an alias
  every caller bypassed by reaching `pciids.describe` directly. Call that.

- **Two `--set` flags that disagree on a shape are a usage error, in either
  order.** `--set a.b=DEBUG --set a.b.c=1` asks for one key to be a string and
  to be a mapping, and the two orders failed differently: written that way the
  merge raised `TypeError`, which no handler catches, so the run left exit 22
  and a bare Python type name instead of the exit 2 and the hint every other
  malformed `--set` gets. Reversed, nothing was raised at all and the scalar
  silently replaced the mapping the first flag had built, with `lsdsk config`
  then reporting the survivor as in force. Both are now one refusal naming both
  halves of the pair.

- **A configured number too large to use falls back instead of reaching the
  layout.** `display.wwn_width` and every other `[display]` width and
  `[thresholds]` count accepted any positive value, so a legal 64-bit TOML
  integer reached `str.ljust` and asked for an allocation of that size. This
  module's guarantee is that a value it cannot use falls back rather than
  failing the run; anything above a billion is now reported as ignored, the way
  an unusable one already was.

- **A corrupt history store refuses in this tool's own words.** The refusal
  interpolated pydantic's whole report, so the pinned version's URL, an internal
  model name and a slice of the caller's own file reached stderr from every
  command that reads history. It now names the field and the reason, one line
  each, exactly as the snapshot loader has always done. The full report is still
  reachable through `--traceback`.

- **Diagnosing a large replay no longer costs minutes.** Two searches inside
  `diagnose` were quadratic in disks times controllers. Neither is reachable
  from real hardware, where 500 drives on 20 controllers is sub-millisecond, but
  one `--replay` file under the documented 64 MB ceiling holds several thousand
  drives: 3200 on 200 controllers took 58 seconds and now takes 0.16, with the
  output unchanged on every committed capture. The controller table, the detail
  panel and the fabric tree share the index and get the same improvement.

- **The one place an unread end is filled in says so, and the direction is
  pinned.** `Controller.achievable_bandwidth_gbps` answers from the end that
  WAS read, which every sibling refuses to do and which this project's own rule
  3 forbids. It is allowed there for one reason - the true uplink is the lower
  of the two ends, so a figure from one alone can only be too HIGH, and the
  rule that consumes it reports when demand EXCEEDS it, so an unread end can
  only silence a finding rather than invent one. That reasoning was nowhere and
  nothing held it; it is in the docstring now, with a test that dies if the
  direction ever reverses.

- **The suite answers to its own environment, not the machine it runs on.** The
  autouse fixture isolated the counter store and nothing else. It now redirects
  the user CONFIG layer too - only transitively covered on Linux, and on
  Windows `%APPDATA%` was never redirected at all, so a runner carrying a
  per-user lsdsk config read it: 11 failures across 8 files, measured - and it
  takes `FORCE_COLOR`, `NO_COLOR` and the terminal size out of the environment,
  which are inputs rather than preferences. `FORCE_COLOR=1` reddened 22 tests
  across 11 files, the sharpest being the control-character test, whose premise
  is that no escape byte appears and which therefore could not tell a leaked
  payload from Rich colouring its own table. That test now asserts on stdout
  alone and carries a control proving the premise holds.

- **The palette gate cannot pass on a screen with no colour on it.** Its two
  halves were two tests, so `NO_COLOR=1` reddened the half requiring the
  interactive palette to be drawn while the half requiring the printed palette
  to be absent passed on a page carrying neither - the exact vacuity the pair
  exists to refuse, and reachable by any `-k` selection. Both are asserted on
  one picture now.

- **`report` and `tui` say what to ask instead of `--format`.** Every other
  section offers `--format json`, so a caller reaching for it on these two has
  made a reasonable mistake; click's own "No such option" at exit `2` is
  indistinguishable from a typo and sent them looking for one. The reasoning
  for the omission lived in the source where no caller reads it. Both now
  refuse at `22` naming `lsdsk findings --format json`, the way `snapshot`
  already refuses a global `--replay`.

- **The future-schema refusal is the one a future-schema capture gets.** Its
  test handed the loader a capture missing `hostname` and `kernel`, so the file
  was refused for those and never reached the version check at all; the
  assertion passed because the word "schema" appeared in the validation
  library's own report, which the entry above has now removed. The capture is
  complete apart from its version, and the refusal has to name both the version
  it met and the range it reads.

- **A refused capture is explained in this tool's own words.** The refusal
  interpolated pydantic's whole report, so a reader met
  `tagged-union[LinuxCapture,WindowsCapture]`, a pinned pydantic version in a
  URL they were invited to follow and a truncated slice of their own file -
  four such blocks for an empty object. It is one `<field>: <reason>` line per
  problem now, and the full report is still reachable under `--traceback`.

- **The configured wear thresholds reach the cells that draw wear.**
  `theme.format_wear` took the two figures as defaults bound at definition time
  and every production call site passed neither, so a fleet that lowered
  `wear_warning_percent` got findings at its own figure and a health table
  still coloured at 80. Measured on the committed SAS capture, whose NVMe drive
  reads 59 percent: with the threshold at 50 the finding fired and the cell
  stayed green. It takes the `Thresholds` object now, threaded to the four
  views that draw a wear cell and to the interactive pages of the same names.

- **`lsdsk tui` refuses where nothing can be typed at, instead of hanging.** A
  bare `lsdsk` has always degraded to the printed page off a terminal, and the
  explicit command had no such guard: measured, `lsdsk tui </dev/null` ran
  until it was killed, with nothing on stdout and 48 KB of escape sequences on
  stderr, and it reproduces with `TERM=dumb`, with `TERM` unset and in an
  ordinary pipeline. It leaves `22` and names `lsdsk report`, which is that
  page as text. It refuses rather than degrading because the caller asked for
  the interactive view by name.

- **A device identifier longer than any device publishes is refused.** The
  capture models declared plain `str` for the PCI vendor, device, driver, class
  and link-rate text, so one value inside the 64 MB file ceiling round-tripped
  through an integer parse, a hex re-format and a per-character generator:
  measured at 1, 10, 25 and 50 MB, a consistent 12 to 13x memory multiplier and
  26 million generator calls, which a within-cap field could carry to roughly
  800 MB - against a module whose stated intent is an immediate refusal. The
  base64 payloads beside them keep their own shape, being decoded at fixed
  offsets rather than walked.

- **The counter store's text is cleaned like every other domain field.** A
  drive identity, a model, a machine name and a timestamp read back from the
  store were plain strings while their peers on `Disk` and `Inventory` strip
  control characters, and the store is a file the caller points at. Latent
  rather than live - five views over a seeded store showed no escape - but it
  is the one trust boundary the field-level cleaning exists to make automatic.

- **The envelope's `ok`, `skipped` and `readings_refused` are documented.**
  COMMANDS.md promises to cover the JSON envelope and described none of the
  three, so a caller reading `ok` for monitoring had no documented way to learn
  that `ok: false` can mean a reading was refused rather than a finding fired.

- **CONFIG.md's table of global options lists `--tree-density`.** It was the
  one global missing from the table a reader consults, and CONFIG.md is where
  they go for tree density: it explains the `[display]` key, the three
  spellings and the interactive `d` key at length and never said a flag does
  the same thing for one run. The sentence about options accepted after a
  command names `--tree-density` and `--profile` too, and a test now holds the
  table against the CLI - the completeness direction went unguarded because the
  document is excluded, for a good reason, from the sweep that catches an
  invented option.

- **A reading no replay could load is refused rather than written.** `snapshot`
  parses what it is about to write through the same models `load` reads it back
  with, so a reader bug that shaped one section wrongly leaves `78` and a
  sentence instead of a file that looks exactly like a capture and can never be
  replayed. What is written on success is still the raw reading: the capture
  models declare only the keys a builder reads, and a capture deliberately
  carries more for a bug report - 325 to 818 more fields per committed fixture,
  measured.

- **An unrecognised `rotational` flag reads as "not measured", not as solid
  state.** The kernel's flag is parsed to a bool at the capture boundary, the
  way Windows already carried it, so the pure mapping no longer compares wire
  text: any value other than `"1"` used to fall into the SSD branch, turning a
  reading nobody understood into a specific wrong answer.

- **`snapshot --format json` emits a payload its own model can parse.**
  `SnapshotResult` carried a serialization alias with no matching validation
  alias, so the one result model with a renamed wire key was the one that could
  not be read back. A guard now enumerates the result models rather than listing
  them, so one added later is covered without anyone remembering.

- **The bundled PCI name database is decompressed under a ceiling.** It was read
  in full with no bound while the system copy beside it went through the shared
  byte limit, and compression is where a bound stops being optional.

- **A crafted capture no longer makes the fabric walk quadratic.** Breaking each
  cycle in the PCI tree began from an empty resolved set every time, re-walking
  every node already proven to reach a root, which a replay file with many small
  disjoint cycles supplies for free. The set is carried across the calls.

- **The interactive view no longer raises before its first page is shown.**
  Textual's `TabbedContent.active` is EMPTY until a pane activates, and
  converting it inline raised `ValueError` where the code had fallen through.
  One method answers which page is in front.

- **A severity added later cannot be a `KeyError` out of `refine` or
  `diagnose`.** The two step maps and the report's ranking were each written
  out member by member, so each held the severities that existed when it was
  written and two public entry points indexed them - which pyright cannot see,
  because a `dict[Severity, Severity]` is complete by its type either way. All
  three read `Severity`'s own declaration order now, and the tests parametrize
  over the enum rather than naming the three members.

- **The shipped configuration file and the model it falls back to are held
  together.** Every judgement and layout value is written twice, once on the
  model and once in the shipped TOML a reader edits, and nothing compared them:
  one could be changed alone and the tool would judge by one figure while its
  own configuration file stated another.

- **A snapshot that fails to open its temporary file no longer leaks the
  descriptor.** `mkstemp` and `os.open` hand back a raw descriptor that nothing
  owns until `os.fdopen` has RETURNED, so a failure inside that call left the
  descriptor open while the cleanup unlinked the file and reported the error it
  met. Measured: one refused save moved the next free descriptor up by one, in
  both the atomic path and the in-place fallback. One helper now owns the
  descriptor on every path, and the fallback keeps its own answer about
  `fsync`, which a character device refuses.

- **`lsdsk config --section <unknown>` writes no page before it refuses.** The
  human arm let the configuration library refuse mid-render, so a redirect of a
  failed run held a blank line and the header of a page that does not exist -
  122 bytes - while the json arm of the same command wrote only its error
  envelope. Both arms now resolve the section through one decider before
  anything is written, so they cannot disagree about what a section is either.

- **A second run in one process is told about a counter store it cannot read.**
  The set that keeps `health` from printing the same refusal twice within a run
  was never reset, so only the FIRST `main([...])` in a process ever said
  anything: an embedder calling it again was told nothing at all about an
  unreadable store. It is cleared where a run begins.

- **A span the rules cannot divide by is refused by the value object itself.**
  `Thresholds.min_span_hours` carried no floor although the rule divides by the
  span it gates, and `quiet_expected_min` none either. Every configured path was
  already guarded in the adapter - removing that guard survived the whole suite -
  so a direct construction was the one way to reach the division. Both floors are
  on the model now.

- **The Windows device tree stops rather than looping.** `_child_instances`
  walked the sibling chain under `while True:` with an unbounded list behind it,
  where the ancestor walk two functions above has always been bounded, so a
  driver returning a cycle would hang the scan and grow that list until the
  process died. Children get their own bound rather than the depth one, because
  a single PCI bus allows 32 devices of 8 functions and a depth-sized cap would
  truncate a real machine.

- **A misspelled `--set` SECTION is refused instead of applied to nothing.**
  Measured before this: `--set threshold.wear_warning_percent=1`, one letter
  short, moved the verdict from 16 findings to the shipped 5 at exit 1 with `ok`
  true, an empty `skipped` and nothing on stderr, while the SAME edit distance
  one level down - `thresholds.wear_warnning_percent` - exited 2 with a
  did-you-mean. The asymmetry was structural: `unknown_owned_key` answers `None`
  for every section this tool does not own, which is precisely what a misspelled
  owned section looks like to it, so the key check could not see a wrong section
  at all. `nearest_owned_section` is its section-level twin and is consulted
  first. Only a CLOSE match is refused, so `lib_log_rich` and any other foreign
  namespace still pass through untouched, and a section resembling nothing owned
  passes too - nothing can prove that one is a mistake. The wrong CASE
  (`Thresholds.`) is caught as the near miss it is.


- **Every command answers a departed reader with 141, including the three that
  did not.** Measured with a reader closing the pipe without reading: the eight
  section commands already left 141, while `lsdsk --version` left 1 - this tool's
  code for an actionable finding, and the exact confusion the broken-pipe work
  exists to remove - and `lsdsk --help` and `lsdsk info` left 120 with
  "Exception ignored while flushing sys.stdout" on stderr. 120 is CPython's
  interpreter-shutdown flush code: not an `ExitCode` member and named in no
  document this tool ships. Three different mechanisms, each fixed where it
  actually is. `info` wrote through `sys.stdout` directly and now goes through the
  guarded sink. `--help` needed nothing of its own: its 7,111 bytes never left
  Python's 8 KB block buffer, so `cli.main()` returned normally with both streams
  untouched and only the interpreter's exit flush failed, and one guarded
  `flush_streams_or_leave` at the process boundary now delivers any such buffered
  output while a handler can still see it break - which covers every command whose
  output fits the buffer, not just help. `--version` is printed here now instead of
  by click's `version_option`: click's `main()` catches that `EPIPE` itself and
  calls `sys.exit(1)` regardless of `standalone_mode`, so it fired before anything
  in this tool was reached. The version line is byte-identical and pinned by a
  test, and no part of this reads a click private name.

- **A closed reader leaves 141 on Windows too.** The three guards in
  `safe_console` caught `BrokenPipeError`, which covers `EPIPE` and `ESHUTDOWN`
  and is the whole of it on POSIX. On Windows a broken pipe can arrive as a plain
  `OSError` carrying `EINVAL` (bpo-19612, bpo-30418), which those guards never
  saw. Measured on a real Windows box, Python 3.14.6, two arms from one tree with
  the reader closing the pipe without reading: 120 before, 141 after, each arm's
  control consuming all 78,433 bytes and exiting 0. 120 is CPython's
  interpreter-shutdown flush failure - not an `ExitCode` member and named in no
  document - so a monitoring caller piping the output was told a cause that did
  not happen. The errno is accepted only ON WINDOWS, which is what pip's own
  predicate does: taken everywhere, a genuine `EINVAL` on a POSIX write would be
  reported as a closed pipe and the real error swallowed. The platform is a
  parameter of `is_broken_pipe`, so a Linux cell proves the Windows branch, and
  each guard keeps a bare `raise` so an unrelated `OSError` still reaches the
  caller with its traceback untouched.

- **A configured value the tool cannot use is named on stderr, with the default
  that judged the machine instead.** The fallback itself is deliberate and
  stays - a malformed threshold must never stop somebody diagnosing a failing
  drive - but it was silent, so an inert value read exactly like an applied one:
  `--set thresholds.wear_warning_percent=abc` took the verdict from 16 findings
  to 5, exit 0, zero bytes on any stream, and `lsdsk config --format json` then
  reported `abc` back as the value in force. A config file did the same, and so
  did a known key holding a table. The unknown-KEY half of this shape was closed
  earlier; this is the VALUE half, and the same tool refusing `--tree-density
  bogus` at the Click door is what made one setting carry two opposite
  contracts. Every key of all three owned sections is covered, `[thresholds]`,
  `[display]` and `[history]`, and the line goes to stderr in both output modes
  so `--format json` on stdout stays exactly what a parser expects. Each coercer
  now names the predicate that decides what it accepts and the record reads that
  same predicate, so the value and the warning cannot come from two lists that
  drift; `[history]` also loses its own character-for-character copy of the count
  coercer. Reported once per run from the root group rather than where the values
  are read, because `resolve_tunables` is called again by every view that draws.

- **Every integer a capture carries is bounded by the width of its own source.**
  A value wider than the register or the API it is read from was never read
  from hardware, and unbounded, three reached the output. An AHCI
  ports-implemented bitmap of 14,000 bits was counted into `14000 ports` and
  `13999 free`, exit 0, on a tool whose first rule is never to report what it
  did not measure. A capacity had two failures from one missing bound: a
  40-digit sector count printed `4547473508864641327721086976PiB` as a
  measurement, and a 320-digit one ended `lsdsk disks` in a bare
  `OverflowError: int too large to convert to float` while `controllers`,
  `health` and `findings` all exited 0 on the same capture. And a Windows
  length of 10**300 did not print oddly at all: rendered at 400 columns it
  pushed `serial`, `firmware`, `size` and `kind` off the disks table, so the
  drive's identity disappeared rather than the number looking wrong - the same
  failure the WWN column is width-capped for, arriving through an integer. The
  widths are facts from the specifications rather than policy, so they sit at
  the parse: 32 bits for an AHCI register and for `uid_t`, 4 for the PCIe
  Device/Port Type, 13 for a Physical Slot Number, a `c_short` for each Windows
  temperature and a `LARGE_INTEGER` for a disk length. A capacity is text on
  Linux, so a sector count past what the kernel's own `sector_t` holds is read
  as "not measured" by the builder, the answer a size of `Unknown` already
  gets. The version a capture declares stays unbounded on purpose, so a
  snapshot from a newer lsdsk is still refused as one rather than as malformed.

- **A file that names one key twice is refused rather than half read.** JSON
  says nothing about an object repeating a key and CPython resolves it
  last-writer-wins with no signal, so a value was silently replaced by another
  in both files that reach lsdsk from outside it. Measured on the
  `linux-sas-hba` capture: a graphics device repeating the SAS HBA's address
  leaves the machine reading `4 controllers` where it has 5, moves that HBA's
  ten drives to "not attached to a known controller", drops one finding of
  thirteen and grows a third root complex that does not exist. A repeated
  SECTION key is worse: a second, empty `block` empties the machine, turns 7
  warnings and 6 hints into `1 hint`, and takes `lsdsk health` from exit 1 to
  exit 0 on a host with a drive carrying 99,345 interface CRC errors. It is
  refused rather than resolved, because nothing at the parse can tell which
  value was meant and neither writer can produce a repeat, so a file carrying
  one was not written by lsdsk. The refusal names the key and arrives as the
  same configuration error every other unreadable document gets. Three places
  parsed a document, one of them through Pydantic's own parser, which repeats
  the same resolution; all three read through one function now, and a test
  holds that shape rather than those three instances.

- **The Linux builder's per-disk lookups are built once per capture.** Three of
  them walked a whole capture-controlled map for every disk, so a reading cost
  the PRODUCT of its disks and its class entries: the libata link a SATA drive
  hangs off, and the class entry and the hardware monitor an NVMe one does.
  Measured, close to four times the cost on every doubling rather than twice:
  2,000 against 4,000 crafted disks read 0.18 and 0.69 seconds on the SATA arm
  and 0.16 and 0.60 on the NVMe one, with 93 percent of the first build sitting
  inside the libata scan, over 8,010,000 re-evaluations of one regex group
  inside its own generator, and 85 percent of the second inside the class-entry
  scan over 15,940,134 prefix comparisons. A replay capture is untrusted input
  and the 64 MB input bound admits hundreds of thousands of entries. The three
  lookups are dicts built once for the whole reading now, and every committed
  capture builds to a byte-identical inventory. One deliberate difference: an
  NVMe class entry is taken from the namespace's own path or an ancestor of it,
  though the scan accepted an entry BELOW that path too, and accepted it on a
  raw string prefix that matched `nvme01` against a device path of `nvme0` -
  two different controllers.

- **A capture holding many small parent cycles is cut in one pass.** Breaking a
  cycle restarted the search from the top, so every cycle paid a sort and a scan
  over every node. Measured, quadrupling on every doubling: 16,000 devices
  arranged in 8,000 two-node cycles took 2.45 seconds against 0.12 for the same
  devices in none, and the module's own comment named the shape without bounding
  it. The scan advances now, resuming where it had got to, and the same
  measurement reads 0.08 against 0.07. A replay capture is untrusted input by
  this repo's own topology rules, and the 64 MB input bound admits hundreds of
  thousands of devices.

- **A capture whose devices all claim one address is keyed in one pass.** Every
  duplicate was placed by probing upward from copy 2 until a free key appeared,
  so N devices at one address cost N-squared over 2 probes. Measured here, four
  times the cost on every doubling: 16,000 such devices took 10.1 seconds
  against 0.0012 for the same count at addresses of their own, and the 64 MB
  input bound admits hundreds of thousands of entries. Only a Windows capture
  reaches it, since the Linux builder keys off sysfs dict keys, which are unique
  by construction. The copy number is remembered per address now. The probe
  stays, because a counter alone drops a device whose OWN address already
  carries the mark, and it is bounded because the counter only moves forward.

- **The detail panel no longer calls a value that cannot exist a value nobody
  read.** It printed one legend, `- not read`, whenever any value was a dash,
  and the dash carried three meanings. Measured over the five captures: every
  NVMe drive dashes `realloc`, `pending`, `uncorr`, `crc` and `smart`, which are
  numbered ATA SMART attributes and an attribute-table summary that NVMe has no
  counterpart to at all, and every empty socket dashes its occupant's address,
  name, needs and vendor two lines under `occupied no`. Both then read as
  readings somebody missed, which is the direction that sends a reader looking
  for a fault. There are two markers now - the dash keeps its meaning and `n/a`
  means the thing cannot exist here - each panel names only the markers it drew,
  and a builder chooses between them from the model rather than from the text
  the renderer just formatted. A counter is marked absent only where its value
  is missing as well, so a drive that answers one keeps its figure.

- **The transparency page says again what the Windows path is and is not proven
  on.** `ai-transparency.md` promises "what was verified on real hardware, and
  what was not" while its whole checked list is Linux, and the bullet saying no
  physical Windows machine has been used was dropped as a side effect of a
  translation round trip - the removing commit's own message says it was the
  only place that said so. It is back in both languages, the checked list now
  names the platform it was taken on, and a test holds the section against
  `Platform`, the closed set the capture format and the replay dispatch already
  share, so a reader for a third platform fails it until the page says what was
  done about that one.

- **The shipped skill's slot-verdict table lists every verdict the column
  prints.** It enumerated seven and `report.slot_verdict` returns eight; the
  missing one is `in use`, for an occupied port whose capability or whose
  occupant's need was not read. That vocabulary is closed, so an agent reading
  the table treats an unlisted value as an anomaly, and this one differs from
  `in use (graphics)` by a single parenthetical - the likely failure being a
  graphics card reported where there is a balloon device. It is not an edge
  case on the platform the table omits: Windows publishes no link registers for
  a bridge, so both occupied ports of the `windows-ahci` capture print it and
  none of the 53 ports across the four Linux captures does. The new guard reads
  the expected set off `report.py`'s own AST, following returns into the helper
  it hands off to, so a verdict added later fails until the table follows.

- **A snapshot that cannot be written now exits with a code lsdsk means
  something by.** `save` declares `Raises: OSError` and `cli_snapshot` caught
  `ConfigurationError` alone, so a write failure escaped to the top-level
  handler, which turns an exception into its errno. Measured: `-o /dev/full`
  left 28, which this tool means nothing by, and `-o /proc/lsdskx.json` left 2,
  which is the code Click leaves for a usage error - an unknown option, a
  missing argument, a bad `--format` choice - so an agent branching on it
  rewrote its command line when the real answer was a destination it cannot
  create. Both now leave 1 and name the path and the reason on stderr, and a
  destination refused for permissions leaves 13, which is what `config-deploy`
  already did for the same failure. The comment above that try block always said
  the catch existed so a failure would not fall "through to the top-level
  handler as an unexpected exception", which is exactly what `OSError` did.

- **A counter-history store that cannot be read is no longer taken for one that
  was never written.** `load_history` decided with `path.exists()`, which
  swallows the OSError and answers False for a store this process may not look
  at exactly as it does for an absent one, while the function's own docstring
  promised `ConfigurationError` "if the file is unreadable". Measured behind a
  directory at mode 000: an empty `History` came back with nothing on either
  stream, so every rate verdict degraded to "first sample" and the run went on
  believing it was free to replace the record. Nothing unusual is needed to
  reach it - `save_history` creates the state directory with no mode of its own,
  so a root timer under umask 077 leaves it 0700 and every later unprivileged
  run reads no history. The read answers now: `read_text_bounded` raises the new
  `MissingFileError`, a subclass of `ConfigurationError` so every caller that
  wants neither distinction is unaffected, for a file that is not there and
  nothing else, and `load_history` treats that alone as the first run. Every
  other refusal reaches the stand-down path that was already there, which names
  it on stderr and withholds permission to overwrite the file.

- **A deep PCI parent chain no longer takes the view that draws it down with
  it.** `fabric.assemble` walks parenthood from an explicit stack and carries
  any depth a capture holds, and it hands that tree straight to `Fabric`, which
  walked the same chain with one frame per level. Measured on a hand-built
  chain: depth 950 drew, depth 2000 raised `RecursionError` inside
  `Fabric.__init__` - before a row exists and after the page's header and its
  findings are already on stdout, so a caller got half a page and a traceback,
  on `topology` and on the bare default page alike. The walk is an explicit
  stack now, and the method says so rather than being called `_recurse`. The arm
  that holds it takes its depth from `sys.getrecursionlimit()` rather than a
  literal, so it cannot go vacuous where that limit is raised.

- **The interactive trend page now answers from the configured wear floor.**
  `display.wear_row_floor_percent` reached three of its four consumers:
  `full.py` and `cli/commands/history.py` both threaded it, and the two TUI call
  sites did not, so the page fell back to the shipped default of 10 while
  `lsdsk trend` honoured the setting. Measured on a quiet wear series held at 50
  percent: the printed command drops the row at a floor above 50 and the page
  kept showing it at every floor. That breaks the rule `LsdskApp` states for
  itself, that a page and the command of the same name are one view under one
  name - and `full.py` already named THIS key as the one that "was honoured by
  `lsdsk trend` alone" the last time it happened. The harness that exists to
  catch this could not see it: every arm of `test_config_keys_are_live` drives
  the CLI, so no display key had a TUI arm at all. One has now been added, and
  it is parametrized so the next key can join it.

- **An unread PCIe link is no longer drawn like a healthy one.** The controllers
  table and the detail panel both chose the style by comparing the two figures
  they had just FORMATTED, and a string comparison cannot tell an unread figure
  from one that was read and matched. Both ends unread formatted to two dashes,
  compared equal, and were drawn with no style at all - identical to a link
  measured to be at capability, which is the blank-implies-fine this tool
  forbids itself. One end unread compared different and was drawn amber,
  claiming a shortfall against a capability nobody read. Measured over the five
  committed captures: 6 controllers carried an unread link drawn as a reading,
  and 40 dash cells across `capable`, `running`, `ports` and `free` carried no
  style while `driver`, `firmware` and `load` in the same row greyed theirs
  correctly. Both sites now share one `theme.link_pair_cells`, which decides
  from the model - a figure counts as read only when BOTH its speed and its
  width were published, since a speed with no width formats to a dash exactly
  as an unread speed does. The below-capability amber is unchanged for a
  shortfall that was actually measured. `ports` and `free` grey their dash like
  their neighbours. All 67 unread cells now carry `STYLE_UNKNOWN` and none is
  unstyled.

- **The size ceiling now holds for a file whose directory entry understates it.**
  `read_text_bounded` took the size from `path.stat().st_size`, refused anything
  over `MAX_INPUT_BYTES`, and then called the unbounded `path.read_text()`. A
  character device, a FIFO and nearly everything under `/proc` report a size of
  0 whatever they go on to deliver, so the guard was inert for exactly the
  inputs that can be unbounded, and it covered both files that reach this tool
  from outside it. Measured: `--replay /dev/zero` read until the process was
  killed, and `--history-file /dev/full record` was killed by the OOM killer at
  exit 137 with nothing on either stream. The reason it survived review is that
  the guard looks correct - `/proc/kcore` IS refused, being the one non-regular
  file that reports a real size. The read now also stops one byte past the
  ceiling and refuses there, which is the shape `read_bundled_pci_ids` already
  used for the decompressed database. A stream UNDER the ceiling still loads, so
  `--replay <(ssh host cat capture.json)` keeps working; refusing everything
  that is not a regular file would have closed the hole and taken that with it.
  The refusal from the second check states no figure, because the read stopped
  early and the size is not something that branch measured.

- **A reader that leaves early no longer reports a failing drive.** `lsdsk health
| head`, `lsdsk smart | less` quit early, and `lsdsk findings --format json | jq
  -e` all left exit 1, which is this tool's code for "found a warning or
  critical", so a monitoring check that pipes the output raised a hardware alarm
  for a machine that was fine. Nothing was printed on any stream, with or
  without `--traceback`, so there was no way to tell. The cause is not in
  `lib_cli_exit_tools`, whose translation the enum's docstring credited: click
  catches the `EPIPE` in its own `main` and calls `sys.exit(1)` before anything
  here runs. Both sinks now leave `ExitCode.BROKEN_PIPE` (141) at the write that
  fails - `safe_console.echo` for the JSON envelope and the rich writer for the
  human page, which are separate code paths and are tested separately. Stdout is
  pointed at the null device first, so the interpreter's own flush on the way
  down cannot raise a second time. The test spawns a real process and closes the
  pipe WITHOUT reading: taking a byte first is the shape a shell pipeline has and
  measured 5 failures in 12 runs, where closing first was 12 in 12. The declared
  exit code 141 was exempt from
  `test_every_declared_exit_code_is_one_the_tool_can_actually_produce` on the
  same false premise, which is why a green suite never saw this; it is checked
  like any other member now.

- **A configuration key this tool does not read no longer passes in silence.**
  `--set thresholds.wear_warning_percent=1` yields 16 findings on the
  `linux-nvme-board` capture and the one-letter typo
  `thresholds.wear_warnning_percent=1` yielded 5, which is the shipped default,
  with exit 0 and nothing on any stream; `lsdsk config` then printed the unknown
  key back, so the operator got positive confirmation of a setting that decided
  nothing. For a tool whose output is a judgement, that is the setting silently
  choosing the answer. A key in a section whose full key set lsdsk owns -
  `thresholds`, `display` and `history`, each exactly a model's fields and
  already held to the shipped TOML in both directions - is now refused from
  `--set` and warned about on stderr when it comes from a config file. The
  asymmetry is about who else writes it: a `--set` is typed for one run and has
  one consumer, so an unknown key there is always a mistake, while a config file
  is durable and shares its namespace with `lib_layered_config` and
  `lib_log_rich`, which accept keys this project ships no line for. Those
  sections, and any section nothing declares, are passed through untouched -
  closing the case that can be proven a typo rather than guessing at the case
  that cannot.

- **A run that was REFUSED a reading no longer reports itself complete.** The
  envelope's own promise is that `ok` saves a caller from inspecting every field,
  and this was the case where it failed: an AHCI port count is read by mapping
  the controller's own registers, which some hosts deny even to root, and a drive
  behind some RAID drivers refuses SMART passthrough the same way. The field went
  null, `ok` stayed true, and the run was indistinguishable from a complete one.
  Both readers already wrote the operating system's own words per device; the
  typed capture models named only the payload keys, so the reason was dropped at
  that boundary. They carry it now, a disk and a controller each carry
  `readings_refused`, and `skipped` names the device and what it said. The rule is
  keyed on a refusal that was RECORDED, never on a field being null: a null port
  count is also what an NVMe controller and a legitimately zero AHCI bitmap
  produce, so keying it there fired on every healthy capture. The Linux reader
  reports the refusal apart from a controller that simply exposes no such region,
  which is not an incomplete reading and says nothing.

- **A controller's name and firmware can no longer carry an escape sequence to
  the terminal.** They come from the HBA firmware's own `board_name` and
  `version_fw`, which are hardware-chosen exactly as a drive's model is, and the
  cleaning that covered the disk fields was a call the controller path did not
  make: measured 2 raw ESC bytes from `controllers` and 3 from the bare view,
  where the same payload in a disk's model was stripped. Cleaning now happens on
  the FIELD - `DeviceText` on every hardware-chosen string in the domain - so a
  value carrying a control character cannot be constructed, and a new builder,
  platform or field has nothing to remember. The Windows name fields and the
  `pci.ids` text are covered by the same move.
- **A diagnostic run's exit code is documented as the one it produces.** A
  hardware read the kernel refuses outright leaves `13`, and both the shipped
  skill and `COMMANDS.md` said a diagnostic run never does. Exit `22` likewise
  covers any argument the command cannot act on, not only a configuration
  section or profile name.
- **A device unplugged mid-scan no longer aborts the scan.** The four sysfs
  directory walks in the Linux reader were bare while every per-attribute read
  around them already swallowed `OSError`, so a hot-unplug between the listing
  and the read raised out of `collect()` past the CLI's named catches. They
  degrade like the reads do.

## [1.2.15] - 2026-09-18

### Added

- **The README says what lsdsk is in its first sentence.** A reader landing on
  the page met a scene, then a promise, and only then a definition; the
  definition is first now, and the paragraph it would otherwise have repeated
  says the thing it alone says, which is that nothing here starts a subprocess
  or touches the network. The c't Magazin article of 17 September 2026 is
  linked beneath it.

### Changed

- **The README describes the interface that shipped.** The detail panel and the
  selectable topology and trend pages arrived in 1.2.14 with no prose pass, so
  the README still said nothing had to be selected, which had stopped being true
  of six of the eight pages, and `i`, `shift+up`, `shift+down`, `,` and `.` were
  all bound and unmentioned. Those release notes gain the entries they never
  had, `CONFIG.md` names the six pages that carry a cursor and says why colour
  is not a configuration key, and the disks section says what a capacity and a
  speed figure mean. A guard now asserts that every action the interactive view
  binds is reachable by at least one key the README names: the command and
  option lists had one and the key list did not, which is why it was the one
  that drifted.

### Fixed

- **`achievable` reads the same pairing as the three figures beside it.** On an
  NVMe drive the detail panel's link group showed `port`, `drive` and
  `negotiated` as measured PCIe figures and then `achievable -`, because those
  three switch source by drive kind while `achievable` always asked
  `InterfaceLink`, which is empty on every NVMe drive by construction. The dash
  is this tool's NOT-READ symbol, so it was claiming the platform declined to
  answer about a pairing that had been fully measured. It now comes from the
  PCIe pair, as the slower of the drive's own capability and the seat's. The
  both-ends rule is unchanged: an end that was never read still yields a dash,
  because inheriting the drive's figure would turn "we could not measure this"
  into "the seat is fine". A SATA drive already read its own pairing and
  still does.

- **A SATA drive's `achievable` names what it is worth.** It was the one
  figure in the panel's link group with no bandwidth beside it, reading `6G`
  while `port`, `drive` and `negotiated` beside it read `6G (0.60 GB/s)`. A
  serial figure is now formatted for both views by one function, so a rate
  cannot carry its throughput in the table and lose it in the panel. The
  guard is written for the whole group rather than for that one label, so a
  figure added beside them later is covered by it.

## [1.2.14] - 2026-09-18

### Added

- **A panel under the table, answering for the row in front.** A table gives up
  most of what a scan reads as the terminal narrows - the disks table draws
  twelve of a drive's fields and the health table eleven, and between them they
  never show the drive's own temperature limits, the spare, the power cycles or
  a single SMART attribute - so the interactive view carries the record the
  tables cannot: one subject, every value it holds, then the findings that name
  it with their reasoning and their remedy. It is keyed by the SUBJECT rather
  than by the page, so a drive reads the same wherever the cursor meets it and
  only the order of its groups changes. `i` hides it, `shift+up` and
  `shift+down` scroll it, and `display.detail_height_percent` caps how much of
  the window it may take.

- **The topology and trend pages carry a cursor.** Both were rendered as text,
  so the panel could answer for a controller or a drive and not for a device on
  the fabric or a counter row. The topology page is a list of lines each paired
  with what it is about, and the trend page is a table, which puts a cursor on
  six of the eight pages. SMART and findings scroll as a page, as they did.

- **A link figure says what it is worth.** Every PCIe and SATA figure drawn in a
  column carries its own bandwidth - `Gen3x4 (3.94 GB/s)`, `Gen4x8 (15.75 GB/s)`,
  `6G (0.60 GB/s)` - in the disks, controllers and slots tables, in both trees
  and in the detail panel. A shape alone says nothing about throughput to a
  reader who does not carry the PCIe lane table in their head, which is the
  comparison those columns exist to draw.

- **The bandwidth is surrendered before any column is dropped.** A narrow
  terminal gives up the detail rather than a fact somebody asked for: measured
  over the committed captures it costs the disks table 33 characters of natural
  width, and without the surrender `size` came off both disk tables below about
  120 columns, which is the width every piped and redirected run uses. The
  fabric's hop pair has two tiers on the same rule, so below about 100 columns
  the tree draws what it drew before. A link figure is never clipped and a
  placeholder never gains a number.

- **The interactive view has its own palette.** The printed one has to stay
  legible on a black console and a white one at once, which caps a saturated hue
  near 4.2:1 and is why it could not simply be brightened. The interactive view
  paints its own background, so it carries brighter colours and is measured
  against that background at the body-text floor of 4.5. The roles are named
  once in `theme.Palette`; the printed constants derive from `PRINTED`, so no
  printed output changed. A gate renders all eight pages and fails if any
  printed colour appears in the picture.

- **A capacity can be written on both scales.** `theme.format_size_both` gives
  `500GB/466GiB`: the decimal figure the drive was sold as, then the binary one
  it reports. The detail panel uses it, where there is room for both.

- **The README shows the interface moving.** One recorded pass through the whole
  view - the cursor landing on a drive and the panel answering for it, the panel
  hidden and restored, the tree density cycling, then each page in turn - and
  every still below it is a frame of that same run. `scripts/make_demo.py`
  builds both, so the pictures can be regenerated rather than going stale.

- **A column header over the device rows.** They were the only column-shaped
  table in the tool with none, so two PCIe figures sat unlabelled on every row
  while the disk table one line below named its ten columns. The header is drawn
  from the same field plan as the rows - one arithmetic, two consumers - so it
  cannot name a column the width made the rows drop, nor sit a character off the
  values beneath it, and it repeats after a disk block for the reason the disk
  header already repeats per controller.

- **The topology view shows the whole PCI fabric.** Every PCI device - the
  bridges, the controllers, the unrelated devices beside them - now renders
  root-down under its own PCI structure, so a card on a root-complex port and
  one three bridges below a chipset used as a PCIe switch are no longer drawn
  identically, and a narrower intermediate hop is visible where it happens.
  The fabric tree travels with the JSON output as `pci_tree`.

### Changed

- **The shipped skill describes the topology view the tool actually draws.** It
  called the section a disk-to-controller tree and carried none of what replaced
  it, so a reader was sent to a wrong conclusion rather than to none: a `-` in a
  hop column read as a dead link is a fault report about working hardware, and a
  default that omits the graphics card reads as a tool that cannot see it. The
  skill now carries the board line, the three densities with the shipped default
  named, both hop symbols with their legends, the device column header, and the
  `capable`/`running` pair read against the port above. `--tree-density` joins
  the global-option list, which had gone one short.
  `tests/test_skill_describes_the_fabric_view.py` takes every string it checks
  from the producer that writes it, so rewording the note, a legend or a column
  fails until the skill follows.

- **A link figure is written closed, and in one spelling**: `Gen4 x4` and
  `4.0x4` are both `Gen4x4` now - the marketing form, which is what is printed
  on the box the part came in - in every column, in both trees, in the detail
  panel and in a finding's own sentence. The slots table wrote the marketing
  form while the detail panel one keypress away wrote the decimal one for the
  same port, so a reader comparing two views of one port had to work out that
  two different strings name one link, and a reader searching their own output
  for a figure the documentation quotes found it in one view and not another.
  `theme.format_pcie_decimal` is gone, and the domain's sentence formatter is
  public as `diagnostics.format_pcie_sentence` so a test can hold it and the
  render column to one spelling.

- **A capacity names the scale it is written on.** A drive is sold in powers of
  ten and reports in powers of two, and the two differ by about 7 percent per
  step, so a drive sold as 500 GB rendered `466G` beside its own model name read
  as a different drive from the one on the invoice. Every column now writes
  `466GiB`.

- **The detail panel labels the capacity.** It used to sit unlabelled in the
  heading between the model and the media kind, so a reader going down the
  labels found serial, firmware and wwn and concluded the panel did not carry
  the size at all. It is an identity pair now, on both scales.

- **Nothing in the interactive view is dimmed.** A repeated column header is an
  option the cursor must skip, so it is disabled, and Textual draws a disabled
  option at alpha 0.38 - which dimmed the tree's vertical rules for the height
  of every header they ran through. A skipped line is now drawn exactly like a
  reachable one.

- **The detail panel is fenced on both sides.** With a rule above it and nothing
  below, the record ran straight into the key bar and the two read as one block.

- **The detail levels now climb.** `TreeDensity` is declared from least detail
  to most, and the shipped default is its first member. Nothing looks a density
  up: the topology page's `d` key steps to the next member and `--help` lists
  the tokens in the same order, so the declaration is the sequence a reader is
  walked through. Declared most-first with the default at the far end, the very
  first press jumped from `storage-only` past `storage-and-siblings` to `full`
  and only then came back down. Each press now adds detail, `storage-only` ->
  `storage-and-siblings` -> `full`, and wraps to the least. `--tree-density`
  accepts exactly what it did before.

- **The tree's rules are box drawing, they turn down into what they carry, and
  they do not break.** A device that carries another says so on its own row with
  a turn into the column its children draw in, and a leader runs from every
  glyph to the address rather than leaving blank padding between them. The rule
  ENDS at the PCIe device: the drives under a controller are that controller's
  own table, not another level of fabric. Everything drawn between two devices
  at one level - a drive table, a repeated column header - now carries the rule
  that is live at that column, where each of them used to blank it and let it
  resume on the far side. The glyphs are box drawing
  rather than `|-` and `'-`, defined once for both trees and registered in the
  console's ASCII fallback table one character for one, so a legacy Windows
  console gets exactly the old picture with its widths intact rather than a page
  of question marks.
- **The hop columns carry symbols, and the section says what they mean.** An
  unread register is `-` and a device with no PCIe capability is `legacy`, with
  one line under the note spelling out whichever of the two the section actually
  drew. `not read` repeated down a whole page carried one bit at the cost of the
  device name beside it, and the column was 10 characters wide only because
  `legacy PCI` was; it is 7 now, which is the widest figure a shipping PCIe
  generation produces, so every device name gains 6. The old
  disk-and-controller tree keeps its own prose, which says `PCIe link not read`
  in a sentence rather than in a column.
- **A reduced density keeps the path to storage, not every bridge on the board.**
  Both reduced shapes kept every class-06 device in the machine, so a view that
  calls itself "storage and the bridges above it" drew the whole bridge skeleton
  - a downstream port leading to a graphics card, an LPC bridge, the four legs of
  a Thunderbolt switch. Measured on a reporter's capture, 11 of the 26 devices
  drawn at the default had no storage anywhere below them. The seed is now the
  storage controllers, plus the devices sharing a bridge with one at
  `storage-and-siblings`, and the bridges come with them as their ancestors.
  Device lines on the committed captures: 20 to 9, 14 to 5, 27 to 13, and 12 to 4
  on the Windows one.
- **The tree starts at the board that carries the fabric.** Every root complex is
  a port of the processor on that board, so the list now opens with the board
  itself - named where DMI named it, the machine where it did not - with its root
  complexes, the best link its own root ports publish, and how many PCI devices
  the machine holds. A platform that publishes no bridge registers gets no PCIe
  figure rather than a guess.
- **Every view opens on the least of the fabric, and says so.** Four device
  lines in five are unrelated to storage on real hardware, so the shipped
  `display.tree_density` is now `storage-only` rather than `full`, and each view
  carries a line above the tree naming what it draws and how to ask for more:
  the printed views name `--tree-density`, the interactive one names the `d`
  key. The same rule the kernel-virtual tally follows - folded away, never
  hidden.

### Fixed

- **The controllers and health pages named their own columns, and dropped
  some.** A hand-written column tuple had already cost the disk page `serial`
  and `firmware` for a whole minor series, and the same defect was still live
  in two of its neighbours: the controllers page was missing `free` and `load`
  and filled `ports` with "used of total" where the printed column of that name
  means "total", and the health page was missing `model`, so it identified a
  drive by path alone. Every page now derives both its columns and its cells
  from the printed table it shares a name with. Two guards cover all five table
  pages at once - one on the headings, one on the drawn cells - because taking
  the right headings and filling them from your own arithmetic is exactly what
  the controllers page was doing.

- **The detail panel put a capable throughput beside a running link.** A
  controller's link line ended with a single `carries` figure taken from the
  MAXIMUM, while the first value on that line was what the link is actually
  running at, so a reader comparing a downgraded card against its own capability
  took the number nearest what they were looking at. Each figure carries its own
  now and the stray third value is gone.

- **A hop column was sized by its figures and not by its own heading.** With the
  figures a character shorter the column would have been 6 while `capable` is 7,
  and every value would have sat one character right of the header naming it.
  The guard that was supposed to hold this measured the figures and never the
  title; there is a second one for the title now, over every field at every
  width.

- **The interactive slots page had drifted from the printed slots table.** It
  spelled out its own cells instead of building them from the table's row
  builder, and drew the decimal generation where the table drew the marketing
  one for the identical port. It builds from `report.slot_table_row` now.

- **A hop nobody could read no longer claims the device has no PCIe
  capability.** The hop columns decided between `not read` and `legacy PCI` by
  re-reading the dash they had just formatted, so every bridge on a Windows
  capture - where the platform publishes no bridge link registers at all - and
  every half-read register, where the speeds were read and the widths were not,
  asserted hardware that has no capability. Each platform now answers for
  itself: Linux publishes a PCIe device's link and nothing for a legacy one, so
  absence there is a reading; Windows answers neither way for a bridge, so
  absence there says `not read`. An unread hop is also dimmed now, as every
  other unread figure in the tool is.
- **`--tree-density` applies to whichever command follows it.** The global
  option reached `topology` alone: the bare page, `lsdsk report` and the
  interactive view's starting density all read the shipped default however the
  flag was spelled, although README documents every global option as applying
  to the command that follows.
- **The interactive topology page lays the fabric out at the width it has.** The
  page asked for the section with no width at all and got the piped default of
  120 columns, so names were clipped with room to spare in a wider window and
  columns were fitted for a width a narrower one did not have.
- **A device row keeps its columns apart, at every depth and every width.** The
  address field was exactly as wide as a PCI address, so padding it emitted no
  separator at all and the address ran into the speed beside it on every row of
  every capture - `0000:00:01.05.0 x8` reads as an address ending in 05 - while
  the width budget had been paying for three gaps the row never drew. The spine
  was padded to its own width minus the marker, so the deepest drawn row put its
  address, hops and name two columns right of every row above it. The disk
  header kept a marker field this section spends elsewhere, so every value sat
  three columns left of its own heading. And a row below about 50 columns
  wrapped onto a second line carrying no address, which reads as another device:
  the hop columns are now dropped whole when the width cannot hold them, never
  clipped, because `3.0 x16` cut to `3.0 x1` is not a shorter figure but a
  different one.
- **Listing the kernel-virtual devices fits the columns around them.** They were
  padded into columns measured over the drives alone, so `VIRTUAL` arrived as
  `VIR>` in a section with twenty columns to spare while the table the old tree
  draws printed it whole for the same machine at the same width.
- **A drive behind an Intel VMD keeps its place in the fabric.** The sysfs path
  parser matched a fixed four hex digits with nothing to their left, so on a
  domain of five - which is what a VMD re-enumerates its drives into - the
  parent of `10000:e1:00.0` resolved to `0000:e0:06.0`, an address in no
  capture. Every drive behind such a controller was detached into a phantom root
  complex of its own, and the same parse feeds a controller's upstream address,
  so the placement rules lost the port too. Verified byte-identical on all 322
  device paths of the committed captures.
- **A device with no PCI address is placed apart rather than on a nameless
  bus.** Windows publishes no address for some devices and the builder falls
  back to the instance identifier, which has no bus in it: splitting one on its
  last colon produced the empty string, so such devices shared a root labelled
  with nothing and devices from different buses were merged into it.
- **Two capture entries at one address both reach the tree.** Keying the sources
  by address collapsed the pair silently, last writer wins, so one device
  vanished while the survivor was drawn under the other's name - against this
  module's own rule that the fabric loses nothing a capture carries.
- **A reduced density draws every device it keeps.** The density selects by
  class and the drawing walks down through kept parents, so a kept device whose
  parent was not kept was selected and never reached - it vanished rather than
  floating, which is what happens below any device carrying no class code, and
  Windows publishes none for its host bridge. Whatever stands between a kept
  device and its root bus is kept with it, and the guard that claimed to hold
  this was a tautology over any tree the module can build.
- **A root complex with nothing beneath it is no longer listed.** The test for
  it asked whether any device sits on that bus, which is true by construction of
  every root the assembly makes, instead of asking whether anything survived the
  density.

### Removed

- **Five fabric helpers and one node property that nothing consumed.**
  `ports_of`, `subtree_of`, `contains_storage`, `descendant_count`, `walk` and
  `PciNode.class_name` had no caller in the package or its tests. `contains_storage`
  also encoded a SUBTREE rule where the densities are implemented as class
  membership, so wiring it in later on the strength of its name would have moved
  the device counts this repo pins.


## [1.2.13] - 2026-09-12

### Fixed

- **A controller that shares its PCIe port with another device is found on that
  port.** A port record names ONE of the devices behind it, so the join that
  asked which port names this controller found nothing whenever a sibling
  represented the port, and every placement rule then treated the controller as
  sitting on no port at all. The join now runs from the controller, which
  carries the address of the port above it. Measured consequence on a hand-built
  case through the real rules: the integrated-function floor HINT reverted to
  the oversubscription WARNING whose action tells the owner of a working card to
  replace it, which is the outcome that rule exists to prevent. Across the five
  committed captures exactly one controller's port resolution moves - the AHCI
  controller carrying the Windows capture's only disk, previously on no port -
  and no finding changes, because that platform publishes no bridge link data
  for a rule to act on.
- **A port is described by the device hardest to displace, and says how many it
  holds.** Both builders kept the first of a full child list, so a port holding
  several devices described itself by whichever the firmware listed first and
  reported holding one: on the committed Windows capture, the bridge leading to
  the machine's only disk claimed to hold a memory balloon. A display device now
  wins outright, else the widest capability, else the lowest address; an
  unreadable capability ranks last so an unmeasured device never outranks a
  measured one. 11 ports across the five captures hold more than one device, and
  each of them previously reported holding exactly one.
- **The switch-function vendor test reads the controller's own vendor.** It
  compared the port's vendor with its OCCUPANT's, which is a sibling whenever
  one represents the port.
- **The fixture serial guard reads a Windows capture.** It enumerated drives
  from the Linux `block` and `nvme` sections, so a Windows capture yielded no
  locations and the agreement check passed having inspected it not at all, while
  the anti-vacuity test beside it summed across every fixture against a floor
  the Linux captures meet alone. The floor is now asserted per fixture, the
  Windows layout is read, and a Windows control plants a serial and requires the
  check to name it.

## [1.2.12] - 2026-09-12

### Fixed

- **A port that can do more than the PCIe floor holds a part, not a function of
  the switch.** A function built into switch silicon sits behind an internal port
  that publishes the floor as its own capability, while a real downstream port
  passing a link to a separate card publishes the switch's. So a port capability
  that was read and reads above the floor now refutes the register-default hint,
  on the controller's own port and on the twin's, which the vendor check cannot
  do when a card and the switch share a maker: a card that genuinely is Gen1 x1,
  plugged into a switch of its own maker beside another floor-reading device,
  completed every other leg of the pattern and was excused as a register default.
  A port whose capability was not read refutes nothing, which is every Windows
  bridge, so judging there is unchanged.

## [1.2.11] - 2026-09-11

### Fixed

- **The capped-by-the-mainboard hint judges a port by what it would give the
  card.** A port was ranked by its own capability, so a PCIe 3.0 x16 port counted
  as faster for a PCIe 4.0 x4 drive it can only give PCIe 3.0 x4, the speed of one
  port could pair with the width of another, and freeing it was promised to take
  the drive to its own maximum. Now freeing a port quotes what that port would
  deliver, and where no port gives more the hint names a board of the card's own
  generation, not the next one up, or the port the card needs where the board
  already has that generation.
- **An NVMe drive with several namespaces is counted as one drive.** Each
  namespace is its own block device carrying the drive's PCIe link, so the
  oversubscription check added a drive's link up once per namespace and could
  warn that a drive with two namespaces was oversubscribed by itself, and the
  capped-by-the-mainboard hint said such a drive wanted twice what it can pull.
  The load column of the controllers table summed the same way. Namespaces now
  fold into their drive where they share a controller and a serial number;
  drives whose serial was not read, or that only share a tri-mode HBA, still
  count separately.

## [1.2.10] - 2026-09-11

### Changed

- **Moving or swapping a card is a warning only when the drives on it would
  notice.** A controller in a slower slot than it supports was told to move
  whatever it carried, two hard disks that could never use the difference
  included. Where the attached drives fit the slot the controller already has,
  the finding is now a hint that still names the faster slot for when more
  drives are added. A PCIe drive is weighed by what its link can carry rather
  than the speed it rests at while idle, which also corrects the
  capped-by-the-mainboard hint's sentence about whether the drives feel the cap.
- **The skill covers the graded move and swap advice and the vendor check behind
  the floor hint.** Its finding table gains rows for a faster slot or a swap the
  drives on a controller would not notice, the move row now means the drives
  would use the faster slot, and the floor section says both devices at the
  floor must carry the vendor of the switch ports in front of them, naming the
  JSON fields that show it.

### Fixed

- **A replay whose sections have the wrong shape is refused as a bad file.**
  Only a snapshot's outer keys were checked, so a wrong-shaped section - text
  where the block devices, the PCI devices, the sysfs classes or the Windows
  disks belong - reached a builder and failed there with a traceback under the
  wrong exit code, and a value of the wrong type, such as a numeric board name,
  was dropped without a word. Every section a builder reads is now typed where
  the reading enters, for a live run and a replay alike, and a file that does
  not fit is refused with the configuration exit code and the place it went
  wrong.
- **A board vendor that begins with a comma no longer crashes a scan.** Joining
  the vendor to the board name took the vendor's first word, and a vendor such
  as ", Inc." has none.
- **A hypervisor flag held as the text "false" no longer marks a machine as a
  virtual machine.** The flag was tested for truthiness, and any non-empty text
  is true.
- **A single drive is counted as one.** A controller with one drive on it read
  "1 drives can pull about ... together" in the oversubscription warning and
  "The 1 attached drives need about ..." in the capped-by-the-mainboard hint,
  and the trend view said "1 drives are on record" for a single recorded drive.
  Each now speaks of the drive.
- **A Windows disk behind a USB bridge is attributed to the controller above
  it.** The reader recorded only the device a disk hangs off, which for a USB
  disk is its mass-storage device rather than the host controller, so such a
  disk had no controller where the same disk on Linux names one. The reader now
  records every device above a disk and the builder takes the nearest PCI one;
  a snapshot taken before still reads its parent as it did.
- **The PCIe-floor hint no longer hides a real bottleneck because a separate
  device reads the same floor.** It stood in for the oversubscription warning
  when a second device on the same switch published 2.5 GT/s x1 beside a real
  link, and a separate part genuinely linked at that speed, such as a network
  or FireWire controller, satisfied that as well as a function built into the
  switch. The controller and that second device must now both carry the vendor
  of the switch ports in front of them, and `lsdsk slots --format json` carries
  both identifiers for every port so the reading can be checked.
- **The PCIe-floor hint needs a device on the switch actually running a real
  link.** A drive capable of PCIe 4.0 x4 that trained at 2.5 GT/s x1 counted as
  one, although with it every device on the switch runs at the floor, which is
  what a switch narrow everywhere produces.
- **The capped-by-the-mainboard hint no longer calls a controller empty when a
  drive's link was not read.** A drive whose rate is not read, such as a RAID
  logical drive, was left out of the demand, so the hint said nothing was
  attached or let the drives that were read stand for all of them. It now says
  what was not read.
- **The test suite no longer deletes other runs' coverage data.** Its setup
  removed the coverage database in the system temp directory at the start of
  every pytest session run without `COVERAGE_FILE`, so a plain pytest run left
  an earlier coverage run with no data to report. The redirect the same setup
  claimed to apply never reached pytest-cov, which creates its database before
  any conftest is imported, so both are gone.

## [1.2.9] - 2026-09-11

### Changed

- **The skill's finding table no longer offers an HBA as an equal remedy for an
  oversubscribed controller.** The row now says the uplink figure can be a
  register default, points the reader to the section that says to check that
  figure first, and puts moving a drive onto a controller already fitted ahead of
  buying an HBA, as that section does.
- **The skill knows the floor hint and what proves a switch.** Its finding table
  gains a row for a controller publishing the PCIe floor, the oversubscription
  section says when lsdsk recognises that pattern itself and when the check stays
  the reader's, and reading ports that share a bus as one switch now requires a
  bridge recorded above that bus, since ports directly on a root bus are
  independent slots.

### Fixed

- **lsdsk no longer tells the owner of a PCIe expansion card to replace working
  hardware.** A SATA controller integrated into a desktop chipset used as a PCIe
  switch publishes the PCIe floor, 2.5 GT/s x1, as both its running and capable
  link, and lsdsk read that register as a 0.25 GB/s ceiling and called the
  controller oversubscribed. When the controller's link reads the floor in both,
  another function on the same switch reads the identical floor, and a third
  device there has a real link, it now reports a hint that the figure is a
  register default rather than a ceiling. A switch is proven by a bridge recorded
  above its bus, so ports directly on a root complex, which are independent
  slots, are judged as before.
- **Moving the cursor off a row whose WWN was scrolled no longer paints one frame
  of the next identifier still scrolled.** The strip's rewind was queued until
  after the next refresh, which laid out and painted the new identifier at the
  old offset first; it now applies at once. The same window is what made one TUI
  test fail at random on a slow CI runner.

## [1.2.8] - 2026-09-11

### Fixed

- **`lsdsk config` names the command line as the source of a `--set` value.**
  An override replaced the value but kept the provenance of the layer it
  replaced, so `lsdsk --set display.wwn_width=8 config` printed 8 under the
  shipped default file's path, and following that answer led to a file holding
  24. The library's merge shares the original provenance map by design; the
  override path now rebuilds it, recording `cli` with no path for exactly the
  keys `--set` supplied.

### Changed

- **`snapshot` says what a capture carries.** Its help, and a line on stderr
  after the file is written, now name the drive serial numbers and the hostname
  a capture holds. The command describes a capture as a bug report and nothing
  said the file identifies the machine. The line goes to stderr in both output
  modes, so the `Wrote <path>` line and the JSON envelope a script parses are
  unchanged.
- **The shipped skill says a snapshot and the history store carry the
  hostname.** It named drive serial numbers alone, and the passage that tells
  a reader to attach a snapshot to a ticket said nothing about what the file
  identifies. Both now do, matching what `snapshot --help` and its write-time
  notice say.

## [1.2.7] - 2026-09-10

### Changed

- **The shipped skill can now overturn a finding, not only fill in what lsdsk
  cannot measure.** It offered published documentation as a supplement only, so
  a reader had no way to disbelieve a figure the tool did report. The
  arbitration now has a direction: a measured throughput above a reported
  ceiling refutes it, because a ceiling cannot be exceeded, while a published
  figure below the reading settles nothing, since that is what a downtrained or
  shared link looks like.
- **The oversubscription finding has a section of its own.** Its two remedies
  are put in order, moving a drive onto a controller the machine already has
  before fitting an HBA, and three readings mark an uplink figure as a register
  default rather than a data path. The discriminator is a second integrated
  function on the same silicon publishing the identical floor, not the floor
  value alone, because a dead link reads the same.
- **A controller row does not say whether the silicon is a card or soldered to
  the board**, so the shipped remedy naming a card is a template rather than an
  observation, with the two readings that usually settle it.
- **The controllers table's columns are defined**: `running` and `capable` are
  the controller's own PCIe link, and `load` is a capability sum of the attached
  drives' negotiated links rather than a measurement of traffic.

## [1.2.6] - 2026-09-10

### Fixed

- **A controller's ceiling is what its link can carry, not what it happens to
  be carrying.** A PCIe link drops to 2.5 GT/s while the device behind it is
  idle and retrains when work arrives, so reading the resting figure reported a
  controller as oversubscribed on hardware that has no bottleneck at all.
  Measured on one machine minutes apart: the same graphics card read x4 at
  8.0 GT/s with its core at 1265 MHz, and x4 at 2.5 GT/s with it at 151 MHz. A
  link that is genuinely stuck below what both ends support is a different
  fault, and the controller-link rule already names it with the remedy that
  fits.

## [1.2.5] - 2026-09-10

### Fixed

- **The skill's three monitoring snippets always reported a fault.** Each ran a
  `python3 -c` program whose continuation line was indented, which is an
  `IndentationError` and exits `1` - the same code the checks use for "a
  critical was found". A monitor built from them alerted on every machine,
  including one whose findings were hints only.
- **`report` was documented as taking `--format json`** in four places. It does
  not, deliberately: the machine-readable form of the whole page is
  `lsdsk snapshot`.
- Corrected the documented severity of a climbing CRC count (a count below the
  significance floor starts as a hint and history raises it one step, so it
  reads as a warning, not a critical), the structured speed fields for SATA and
  SAS drives (Gbit/s under `link`, with `pcie` null, rather than PCIe GT/s), the
  wear thresholds the sector and media counters are judged against, and the
  third `wwn` form an NVMe drive can publish.

### Changed

- Documentation corrections across README, CONFIG, INSTALL, DEVELOPMENT,
  CONTRIBUTING, SECURITY, the module reference, ADR 0001 and the AI stance,
  each re-verified against the running tool. Notably: an override file must
  live in a layer's `config.d/`, since a file beside `config.toml` is read by
  nothing; `uv sync` alone installs no development tools, because `dev` is an
  extra; and `make release` tags the committed version rather than bumping it.
- Two claims are now held by tests rather than only stated. The marketplace
  manifest's version is pinned to `pyproject.toml`, so a release cannot ship a
  stale one that no install re-fetches, and the default page's completeness
  guard now covers its eighth section.


## [1.2.4] - 2026-08-29

### Fixed

- **`lsdsk config` printed a list of secrets in full.** The second redaction
  pass hid a scalar under a sensitive-looking key and dropped that key on its
  way into a list or tuple, so nothing inside one was ever judged: `password`
  holding one secret was replaced and the same name holding several was
  printed. The key now governs every item beneath it, however deeply the lists
  nest, while a table under such a name still keeps its readable half, because
  a section named `auth` legitimately holds a username and a host beside its
  token.

### Changed

- The redaction walk is typed by a recursive `ConfigValue` rather than `Any`,
  so the shapes it returns are checked rather than assumed, and the two casts
  it needed are gone. The alias uses `Mapping` and `Sequence` rather than
  `dict` and `list` because those are invariant in their contents: an ordinary
  nested literal is not assignable to a `dict[str, ConfigValue]` parameter
  however plainly it is one.
- **A plural is now hidden like its singular.** `token` was recognised and
  `tokens` was not, which is the spelling a configuration file uses precisely
  when it holds several. A word is tried without its trailing `s` in addition
  to the word itself, never instead of it, because folding first turns `pass`
  into `pas` and loses a match it already had. What only means a secret in
  company still does: `api_keys` is hidden and a bare `keys` is not.
- One limit remains, and is now pinned by a test rather than left to be
  discovered: a name written as one squashed word (`privatekey`, `apikey`) is
  not recognised, because matching is against whole words. Widening that to a
  substring test would also blank any ordinary name containing a sensitive
  word, which hides the configuration a reader came to see.

## [1.2.3] - 2026-08-28

### Fixed

- The shipped Claude Code skill still printed the trend table's old `over`
  header in its rendered example, so a reader who parses that table by column
  was told to key on a header 1.2.2 no longer emits. Both documents that print
  the table now derive their header from `TREND_COLUMNS` in a test, the README
  included, so an example cannot name a column the renderer does not.
- That skill also described what an elevated run records without saying what
  1.2.1 changed: a run that records covers every drive it read, and a drive
  whose own power-on hour has not advanced has its newest row replaced rather
  than gaining one. It read as though a run stores one reading in total rather
  than one per drive, and it named a per-drive cap without naming the key that
  sets it.

## [1.2.2] - 2026-08-28

### Changed

- The trend view's `over` column is now called `span`. It carries the window the
  `change` figure covers, measured per counter, so one drive legitimately shows
  a different figure on every row; headed `over` it read as a property of the
  drive, and three rows for one NVMe drive at 531h, 78h and 6h looked like three
  contradictory answers to what its power-on hours were rather than one answer
  each for media errors, the error log and wear. The new name is the same four
  characters, so the column keeps its width on a table that gives up columns as
  the terminal narrows. The interactive Trend page renders through the same
  function and follows automatically.

### Fixed

- The trend table had no test of any kind: nothing referenced `render_trend`,
  `TREND_COLUMNS` or `trend_row`, so its headers and rows could drift unnoticed.
  It is now rendered in a test that reads the header off the real output.
- The README's trend example showed four different spans without saying why they
  differ, which is the misreading the rename exists to prevent. It now says.

## [1.2.1] - 2026-08-28

### Fixed

- **A finding's severity can now RISE on an existing store, so a job gating on
  the exit code may newly fail on hardware that has not changed.** That is this
  release working: a fault that is actively happening is graded as one. On the
  machine this was found on, `/dev/sdd` moves from warning to critical.
- The trend view called a counter unmeasurable on exactly the drives whose
  counters were moving. A reading is recorded when SOME drive's clock has
  advanced, and a run that records at all stores a row for EVERY drive, so a
  drive whose own clock stood still collected several rows inside one power-on
  hour; judging compared only the newest two, which on such a drive is a reading
  against itself. Measured: 43 rows per drive covering 15 power-on hours, 14 of
  19 drives holding a duplicated newest pair, and the two counters climbing
  fastest in the machine, one of them at 5776 CRC errors an hour, both rendered
  `+0, too soon to say`. Both ends now hold the rule that two rows in one hour
  carry one hour of information: recording folds a repeated hour into that
  drive's newest row, keeping the later reading because these counters only
  climb, and judging compares against the newest reading from a different hour.
  Where every reading sits in one hour the row behind is still used, so a rise
  inside a single hour is seen and still refused a rate.
- Those drives also regain their rising marker on the health page and the
  sentence naming what a count gained over what span, which had been reaching
  every drive except the ones that were failing.
- A refusal measuring a zero-hour span said "no power-on hours have passed since
  the first reading", which named the wrong thing. The span runs from where the
  counter last moved, not from when recording began, and a store holding 531
  power-on hours of readings was being described as its first one.

## [1.2.0] - 2026-08-28

### Added

- The `wwn` column is held to `display.wwn_width` characters, 24 by default, in
  the printed table and on the interactive disk page alike. An NVMe WWN runs to
  a hundred characters where the SATA ones beside it run to twenty, so on a
  machine with one NVMe drive that single identifier set the width of the column
  for every row: the page pushed nine columns off the screen, and the printed
  table spent a hundred columns on one row and left the other ten as gutter.
- A cut value stays readable in full on the disk page, in a strip under the
  table carrying the whole identifier of the row the cursor is on. The strip is
  exactly as wide as the column, which is what makes its scroll control appear
  on the values the column had to cut and on no others. `,` and `.` move it.
- `lsdsk disks --full-wwn` prints the whole identifier instead, laying the table
  out wider than the terminal rather than buying the width from the columns
  beside it, so the row runs off the side and a pager scrolls it. Raising the
  ceiling alone would not do this: the fitter shrinks a flexible column to its
  minimum long before it drops anything, and the renderer then compresses every
  column again to reach the terminal width.

### Changed

- Every printed table now marks a cut cell the same way the topology tree
  always has, with an ASCII `>` rather than an ellipsis character, so one drive
  reads the same in every view and the mark survives a cp1252 console.
- `lsdsk disks` caps the wwn column by default, where a wide terminal
  previously printed the whole identifier. `--full-wwn` restores it and
  `display.wwn_width` raises the ceiling.
- `LsdskApp.__init__` takes `display=`, a `DisplaySettings`, where it took
  `expand_virtual=`. One object rather than a keyword per value, so a page
  reads the same settings the printed command of its name reads and a second
  delivery path cannot leave one of them deaf. A caller constructing the app
  directly has to change.

The JSON envelope is unchanged and carries every WWN in full, whatever the
human view was asked for.

## [1.1.1] - 2026-08-28

### Fixed

- The interactive disk page now carries the drive's serial and firmware. A
  drive is identified by model, serial and firmware together - two disks of one
  model differ by serial, and a firmware revision is what a mixed-firmware
  finding sends the reader to check - and the page named only the model, so it
  could not answer the question its own finding raises. The page was built from
  its own column tuple rather than from the printed table's, so it never had
  either: the tuple was written that way at 1.0.0 and nothing compared the two.
  A test compares them now.

## [1.1.0] - 2026-08-27

### Changed

- Kernel-virtual block devices are shown rather than dropped. 1.0.8 stopped
  them at read time, which fixed the RAM disk that was failing every check but
  made hardware the machine really has vanish from its own inventory. They are
  kept and labelled now: `Inventory.disks` stays the physical drives every rule
  and every reading is about, and the new `Inventory.virtual_disks` carries
  zram, loop, zvol and device-mapper nodes on `BusType.VIRTUAL`.

- The topology tree and the disk table end with a tally of them - "12 not
  listed: 8 loop, 3 zd, 1 zram" - and `--expand-virtual` gives each one a row.
  Folded away by default because a Proxmox host has more of these than drives,
  and forty zvols would push the real drives off the view that exists to show
  them. Both views take that sentence from one function, so they cannot
  describe one machine differently, and the header counts the devices apart
  from the drives rather than adding them in.

- `--expand-virtual` is accepted before the command like every global option,
  and also after `topology`, `disks` and `tui`, because the tally names it. It
  lands on the new `display.expand_virtual` key, so a file, the global flag and
  a subcommand flag are one setting.

- The JSON envelope gained `data.virtual_disks`, always populated whatever the
  display setting says. The tally is a screen-space decision; a program parsing
  the output needs the whole machine.

### Fixed

- An optical drive is no longer hidden. The retired name-prefix list excluded
  `sr`, which is real hardware occupying a real AHCI port, so the port count
  was short by one on any machine that has one.

- A virtual device no longer reports a media kind it was never told. The
  builder mapped `queue/rotational`, which reads 0 for loop, zd and zram alike
  because it is a default the kernel fills in for a device with no media, so a
  zvol on a pool of spinning disks reported solid state.


## [1.0.8] - 2026-08-27

### Fixed

- The console adapter no longer asks click for the stream it is about to write
  to. click 8.5.0 deprecated `get_text_stream` (removal in 9.0) and routed it
  through a module `__getattr__`, so its type reads as unknown and the strict
  type gate failed at every call site. `echo` hands `file=` and `err=` to click
  unchanged now, and reads the encoding it judges the ASCII fallback against
  from `sys.stdout` or `sys.stderr`, which is where click resolves its own
  default target from. Those are the same stream wherever it matters: click
  returns `sys.stdout` untouched unless it is misconfigured to ascii, and on a
  Windows console it returns a `utf-16-le` writer while `sys.stdout` is already
  utf-8 under PEP 528, so both accept the glyph.

- `load_history`'s doctest no longer asks whether `/nonexistent/history.json`
  exists. On a Debian or Ubuntu box `/nonexistent` is the `nobody` account's
  home at mode 0700, so the stat raises `PermissionError` instead of answering
  no, and `Path.exists()` only stopped propagating that in Python 3.14. The
  example uses a directory it creates, so the missing file is missing because
  the example says so. CI never saw it: its runners have no such directory, and
  the doctest is only reached on the Python versions `make test-all` covers.

- A RAM-backed block device is no longer read as a disk. `zram0` reached the
  inventory on every Proxmox host here as a disk on a bus called `unknown` that
  reports no counters and never can, because the reader decided what was
  physical from a list of NAME PREFIXES and `zram` matches none of them (`ram`
  does not). It asks the kernel now: a device with no physical parent resolves
  under `/sys/devices/virtual`, which is a fact read from the system rather than
  an inference from something being absent, and it covers the next such device
  without anyone adding its name. Verified against real sysfs on a host: every
  real drive answers no, every `loop`, `zd` and `zram` answers yes.
- The real-hardware test suite ships a build the host cannot serve from cache.
  `uv run --reinstall --with <wheel>` keys uv's unpacked archive on the wheel's
  name and version, neither of which changes between builds of one version, so a
  re-run silently exercised the PREVIOUS build. Measured: a byte-identical wheel
  containing this fix loaded a module without it, and the suite reported the bug
  still present after it had been fixed. `--no-cache` is the only thing that
  reaches it; `--reinstall` and `uv cache clean lsdsk` do not.

### Added

- Tests for `echo`'s default target. Every existing case passed an explicit
  `file`, so the branch this had to rewrite had no coverage at all.

## [1.0.7] - 2026-08-07

Version 1.0.6 reached the plugin marketplace from the default branch and was
never published; the bundled skill changed after that, and a marketplace install
only re-fetches on a version change.

### Changed

- The whole-machine page is a command, `lsdsk report`, and the `--report` flag
  that 1.0.4 introduced is gone. Every section of that page was already a
  subcommand, so the page being a flag was inconsistent on its face, and it
  needed a rule nothing else here does: a flag that picks a view in one position
  and is refused in another. The reason recorded for keeping it out of the
  command list was that a command would duplicate what a bare `lsdsk` already
  printed - which stopped being true when the interactive view took that
  position, leaving the page with no name at a terminal at all. Removed rather
  than kept as an alias because the flag was hours old and published the same
  day.
- The README documents every command and every global option, in a reference
  table rather than only in prose. `--report` had a paragraph and no entry;
  `config`, `config-deploy`, `config-generate-examples` and `info` had never
  been listed at all. The commands row for a bare `lsdsk` still described it as
  the page, which the interactive default had made wrong.

### Added

- The bundled skill states the machine-readable contract instead of implying it.
  A finding's five fields are named, `severity` is pinned to exactly `critical`,
  `warning` or `hint`, and the four envelope keys get their meanings - `ok` says
  the command finished what it was asked, never that the hardware is healthy. It
  also says that a monitor has to read `data.privileged`, because an
  unprivileged run raises no SMART finding at all and a severity check alone
  reports clean on a machine nobody looked inside. And it documents the
  in-process path, `snapshot.load` plus `diagnose`, for a caller who does not
  want a subprocess.
- Three tests hold the README against the CLI: every registered command is
  named, every global option is named, and no option is documented that the
  program refuses. Documentation drift is silent, and nothing was asking.

## [1.0.5] - 2026-08-07

### Fixed

- A controller is named the same whatever the machine reports it. Windows
  localises its own device descriptions, so a German install showed
  "Standardmaessiger NVM Express-Controller" beside English column headings, and
  two machines with identical hardware disagreed about what was in them. The
  numeric vendor and device identifiers say it in one language, and resolving
  them is what Linux already did.
- Our own source carries no typographic characters. Four files had an em-dash in
  a docstring or a comment, against the project's own ASCII rule.

### Added

- The PCI name database ships with the package, because resolving those
  identifiers needs one and no Windows machine has a `pci.ids`. It is trimmed to
  the vendor and device lines this tool reads, which is 210 KB compressed, and
  where the system has its own copy that one is preferred, since a distribution
  refreshes it more often than this tool is released. See NOTICE: it is
  redistributed under the 3-clause BSD License.

The name Windows gives a PCIe PORT is untouched. It is quoted, in quotation
marks, because Windows publishes no link registers for a bridge and a name like
"Intel(R) PCIe RC 060 (x4) G4" is the only statement about that port's width and
generation. Substituting a quotation would discard the one thing it carries.

## [1.0.4] - 2026-08-07

Mostly about what the output looks like and who it is for.

Version 1.0.3 reached the plugin marketplace from the default branch but was
never published to PyPI, and its bundled skill still described a bare `lsdsk`
as always printing to a subprocess. This release supersedes it.

### Changed

- A bare `lsdsk` opens the interactive view at a terminal and prints the page
  everywhere else. The whole machine on one page is more than a reader takes in
  at once, but a full-screen application cannot run into a pipe, so the switch is
  what the output IS rather than a flag. Every existing pipe, redirect, CI run
  and agent keeps the printed page, and the exit code is the findings' in both,
  so `lsdsk; echo $?` means one thing regardless.
- The palette is readable on a light background as well as a dark one. Measured
  as WCAG contrast against four real terminal backgrounds, the previous hint and
  ceiling colour scored 1.7:1 and the warning colour 2.4:1 on a light background,
  where the floor for large text is 3.0. Two causes compounded: the faint
  attribute, which terminals implement by blending toward the background and
  which therefore removes the contrast it is asked to provide, and naming a
  colour the terminal resolves through its own palette. Nothing is faint any
  more, including column headers and whole columns of values that were dimmed
  wholesale, and every colour is now the most legible member of its hue at
  4.2:1 worst case.
- A trend refusal no longer reports an expectation that rounded away. "only 0.0
  were due" stated that none were due and left "only" contradicting its own
  number; a drive with one lifetime CRC error in 42278 hours predicts 0.000024 of
  one across an hour. Zero elapsed time and a real but sub-unit expectation now
  say what they each mean.

### Added

- `lsdsk --report` prints the whole-machine page whatever the terminal looks
  like. The switch above reads the terminal, and there is one thing it cannot
  see: a caller that allocates a pseudo-terminal for a program. IPython runs
  `!cmd` under pexpect, so a notebook cell presents a terminal on both ends and
  is indistinguishable from somebody sitting at a shell; `script`, expect and
  pty-allocating job runners do the same. The interactive view then waits for a
  keypress that has no keyboard behind it. Detection cannot be made to cover
  this, so the flag is the way out, and it is what anything unattended should
  say. Given before a subcommand, where it has no view to choose, it is refused
  rather than silently ignored.
- The version rides in the report banner and the interactive view's title. This
  output gets pasted into tickets, where the first question asked of a surprising
  reading is which build produced it.

### Fixed

- The bundled skill teaches the unmeasured-port finding that 1.0.2 introduced,
  and no longer tells a Windows user to re-run elevated to reveal a port's
  capability - the registers are not published there at any privilege, so the
  second run returns the same dashes.

## [1.0.2] - 2026-08-07

Corrects a false diagnosis. On Windows, a drive that was doing everything right
could be reported as faulty, with instructions to reseat hardware that is
soldered down and to check a cable that does not exist.

### Fixed

- A PCIe link is no longer called a fault when only one end of it was measured.
  Where the port's capability could not be read, the tool took the DEVICE's own
  maximum as the port's, so any drive faster than its socket looked like a
  negotiation failure. Reported from a Gen5 NVMe drive in the CPU-attached Gen4
  x4 M.2 socket of a Raptor Lake board: it was running exactly as fast as that
  socket allows, and was told to reseat the card, check the riser and cabling,
  and look for a BIOS slot-speed override. Such a shortfall is now reported as
  real but unattributable, in yellow, and the remedy no longer names a cause.
- Windows reports the driver behind each controller. It was never asked for, so
  every controller showed "-" where Linux shows the bound kernel module. The
  column now reads stornvme, storahci or iaStorVD, which is the same thing the
  Linux column means.

### Added

- Controllers carry the name of the port above them, and the structured output
  exposes it as `upstream_name`. Windows publishes no link registers for PCIe
  bridges - measured on one board: 8 bridges, none with a link speed, and no
  registry, WMI or user-mode API that has them - but it does name the port, and
  a name like "Intel(R) PCIe RC 060 (x4) G4" answers what the missing registers
  left open. It is quoted, never parsed into a capability: it comes from a
  driver package rather than from the hardware, and only some vendors put the
  width and generation in it.

## [1.0.1] - 2026-08-07

A maintenance release. It behaves exactly as 1.0.0 does: the only change inside
the package is which line an import sits on, and a sentence in a docstring.

What it really carries is the first green CI run. The outage on release day
cancelled every job before it executed a step, so 1.0.0 shipped on local
evidence alone. Running the matrix afterwards found nine failing
tests across Windows and macOS plus two modules Windows could not import, all
of them in the tests rather than the tool - which is consistent
with 1.0.0 installing and running correctly from PyPI throughout.

### Fixed

- The Linux reader module can be imported on a machine without ``fcntl``. It
  imported that Linux-only module at file scope, so on Windows the module could
  not be imported at all. No released behaviour depended on it: the snapshot
  adapter already imported the reader lazily and only on Linux, so the CLI never
  reached it. It made the module unreachable to tooling, and unimportable by
  anything that walks the package.
- The ``read_text_bounded`` docstring no longer shows a path that only a POSIX
  machine would print.

### Changed

- Tests no longer assume they are running on Linux. Nine failures came from that
  assumption: POSIX file modes, ``os.geteuid``, ``XDG_CONFIG_HOME``,
  ``Path.home()``, path separators in comparisons, and a captured pipe decoded
  with the runner's codepage rather than a stated encoding. The suite now runs on
  Python 3.11 through 3.14 across Linux, macOS and Windows.
- Tests no longer read the developer's own counter history or ``.env``. Both made
  a result depend on the machine it ran on, and one of them silently supplied the
  secret that another test needed in order to prove anything at all.

## [1.0.0] - 2026-08-06

First release. Everything below is what it does.

### Added

#### What it reports

- Disks grouped by the controller they hang off, with every interface link
  graded against what both ends of it can do: the port, the drive, and what the
  two negotiated, shown as three numbers rather than one verdict.
- SMART wear, temperature and error counters, judged against the thresholds each
  drive publishes for itself rather than against a fixed rule. An attribute the
  drive's own maker marks as failing is a critical finding.
- A mainboard slot view: every PCIe port, its capability, what occupies it, what
  that occupant needs, and which ports are free.
- The mainboard named from DMI, which is what makes the placement advice
  actionable.
- Controller oversubscription, where the drives on a controller together want
  more than its uplink carries.
- Findings carry the measurement that produced them and what to do about it, and
  severity is graded against what the machine can actually give: a link below a
  device's own maximum is a fault only when something better is available.

#### How you drive it

- A bare `lsdsk` renders the whole machine on one page; `topology`,
  `controllers`, `disks`, `health`, `smart`, `findings`, `slots` and `trend` are
  each one section of it, under the same names as the interactive pages.
- An interactive view (`lsdsk tui`) keyed like the `*top` family.
- `lsdsk snapshot` captures the raw reading, and `--replay` renders a capture
  from any machine through the identical decode and diagnosis path. `snapshot`
  itself always captures the machine it runs on and refuses `--replay` rather
  than silently ignoring it.
- `--format json` emits a validated envelope carrying `ok`, `command`, `data`
  and `skipped`, on every command that produces data, so one reader handles them
  all without branching on shape. `tui`, `fail` and `logdemo` have no structured
  mode, having no data to structure.
- Exit codes a caller can branch on, documented and fixed: `0` and `1` from the
  findings of a reporting command, `2` for a usage error, `13`, `22` and `78`
  for the three ways a run cannot proceed.

#### Counter history

- Counter history, so an error count becomes a rate. A drive keeps the lifetime
  total in its own non-volatile table and never keeps the past, so the total
  cannot say whether a fault is live or years old. `lsdsk trend` says which,
  every finding carries the measurement, and severity follows: a counter proved
  to be rising is escalated and one proved to be quiet is stood down.
- Rates are measured per power-on hour of the drive itself, so they survive
  clock steps, timezones and a machine that spends most of its time off.
- Silence counts as evidence only where the drive's own lifetime rate says
  errors should have appeared, so a slow trickle over a short span reports that
  it cannot tell rather than implying the drive is fine.
- `lsdsk record` stores one reading and prints nothing, for a timer; with
  `--format json` it reports what it stored. Any ordinary run also records once
  the drives' clocks have moved on, so the history feeds itself.
- The store is written atomically, is owner-only, and is capped per drive. A
  store that cannot be read is left exactly as it is rather than replaced,
  because unlike a capture it cannot be rebuilt from the hardware.
- As root the store lives at `/var/lib/lsdsk/history.json`, and per-user
  otherwise. Reading the counters needs root, so on a server the root path is
  the one that fills.

#### Platforms and safety

- Linux and Windows, issuing no subprocesses and making no network requests.
  Windows support is `ctypes` alone: no WMI, no PowerShell.
- Anywhere else runs `--replay` against a capture taken on a machine it supports.
- Text a device reports is stripped of control characters where it is decoded,
  so a model number cannot carry escape sequences into a terminal.
- A capture handed to `--replay` and a store handed to `--history-file` are
  refused above 64 MB, from the directory entry rather than after reading, so
  pointing either at a disk image fails immediately instead of spending the
  memory first. The largest capture from a real machine is 148 KB for 19 drives.
- Secrets in configuration are redacted by what a key's name means rather than
  by how it was spelled, in the human and the structured view alike.
- It runs unprivileged and says what that costs, naming the columns it could not
  read instead of reporting them as zero.

#### Configuration

- `[thresholds]`, `[display]` and `[history]` sections: every value the tool
  judges or lays out by is a documented configuration key, deployed with
  `lsdsk config-deploy` and overridable for one run with `--set`.
  Specification-fixed values, such as register offsets and the Kelvin offset,
  stay fixed.
- Every documented key is covered by a test that sets it two ways and requires
  the tool to behave two ways, so a key that reads as configurable is.

#### For agents

- A Claude Code skill teaching how to read the output and what to do about each
  finding, including that a large error count ranks nothing until the rate is
  known, and that a normal run records one reading.

[1.0.3]: https://github.com/bitranox/lsdsk/releases/tag/v1.0.3
[1.0.2]: https://github.com/bitranox/lsdsk/releases/tag/v1.0.2
[1.0.1]: https://github.com/bitranox/lsdsk/releases/tag/v1.0.1
[1.0.0]: https://github.com/bitranox/lsdsk/releases/tag/v1.0.0
