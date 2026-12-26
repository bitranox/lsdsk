# Configuration System

**English** | [Deutsch](de/CONFIG.md)

This project uses [`lib_layered_config`](https://github.com/bitranox/lib_layered_config) to manage configuration through a layered merging system. Configuration values are loaded from multiple sources and merged in a defined order, allowing flexible overrides from system-wide defaults down to individual command-line arguments.

## Key Concepts

- **Layered merging**: Configuration is assembled from multiple files and sources, with later layers overriding earlier ones
- **Cross-platform paths**: Follows XDG conventions on Linux, standard locations on macOS and Windows
- **Profile support**: Named profiles allow environment-specific configurations (e.g., `production`, `staging`, `test`)
- **TOML format**: All configuration files use TOML syntax
- **Runtime overrides**: Values can be overridden via environment variables or CLI flags without modifying files

---

## Configuration Layers

Configuration is loaded and merged in the following order (lowest to highest precedence):

| Priority | Layer        | Description                                     |
|:--------:|--------------|-------------------------------------------------|
| 1        | **defaults** | Bundled with the package (`defaultconfig.toml`) |
| 2        | **app**      | System-wide settings for all machines           |
| 3        | **host**     | Machine-specific overrides                      |
| 4        | **user**     | User's personal settings                        |
| 5        | **.env**     | Project directory dotenv file                   |
| 6        | **env vars** | Environment variables                           |
| 7        | **CLI**      | Command-line `--set` flags (highest priority)   |

**Merge behavior**: Each layer only needs to specify values it wants to override. Unspecified values inherit from lower layers.

---

## File Locations

### Platform-Specific Paths

| Layer    | Linux                                   | macOS                                                               | Windows                                               |
|----------|-----------------------------------------|---------------------------------------------------------------------|-------------------------------------------------------|
| defaults | (bundled with package)                  | (bundled with package)                                              | (bundled with package)                                |
| app      | `/etc/xdg/{slug}/config.toml`           | `/Library/Application Support/{vendor}/{app}/config.toml`           | `C:\ProgramData\{vendor}\{app}\config.toml`           |
| host     | `/etc/xdg/{slug}/hosts/{hostname}.toml` | `/Library/Application Support/{vendor}/{app}/hosts/{hostname}.toml` | `C:\ProgramData\{vendor}\{app}\hosts\{hostname}.toml` |
| user     | `~/.config/{slug}/config.toml`          | `~/Library/Application Support/{vendor}/{app}/config.toml`          | `%APPDATA%\{vendor}\{app}\config.toml`                |

### Path Placeholders

| Placeholder  | Linux           | macOS / Windows |
|--------------|-----------------|-----------------|
| `{slug}`     | `lsdsk`         | -               |
| `{vendor}`   | -               | `bitranox`      |
| `{app}`      | -               | `lsdsk`         |
| `{hostname}` | System hostname | System hostname |

### Concrete Examples

**Linux:**
- User config: `~/.config/lsdsk/config.toml`
- App config: `/etc/xdg/lsdsk/config.toml`
- Host config: `/etc/xdg/lsdsk/hosts/myserver.toml`

**macOS:**
- User config: `~/Library/Application Support/bitranox/lsdsk/config.toml`

**Windows:**
- User config: `%APPDATA%\bitranox\lsdsk\config.toml`

---

## CLI Commands

### Global Options

These options apply to all commands and go **before** the command name:

| Option                    | Description                                                                                                    |
|---------------------------|----------------------------------------------------------------------------------------------------------------|
| `--version`               | Show version and exit.                                                                                         |
| `--profile NAME`          | Load configuration from a named profile (e.g., `production`, `test`).                                          |
| `--set SECTION.KEY=VALUE` | Override a configuration setting. Can be repeated for multiple overrides.                                      |
| `--env-file PATH`         | Explicit `.env` file path. Skips the default upward directory search.                                          |
| `--replay FILE`           | Render a capture taken earlier instead of reading this machine.                                                |
| `--history-file FILE`     | Read and write counter history there rather than the per-user state file.                                      |
| `--no-record`             | Judge counters against recorded history without adding this reading.                                           |
| `--expand-virtual`        | List every kernel-virtual device rather than tallying them in one line.                                        |
| `--tree-density LEVEL`    | How much of the PCI fabric the topology draws: `storage-only` (the default), `storage-and-siblings` or `full`. |
| `--no-elevate`            | Never ask for Administrator or root before the interactive view opens (`display.auto_elevate` for one run).    |
| `--traceback`             | Show full Python traceback on errors (useful for debugging).                                                   |
| `--no-traceback`          | Hide traceback, show only error message (default).                                                             |

`--replay`, `--expand-virtual`, `--tree-density` and `--profile` are also
accepted **after** a command that honours them, and the command's own value
wins: `--expand-virtual` on `disks`, `topology` and `tui`, `--tree-density` on
`topology`, `--profile` on `config` and `config-deploy`, `--replay` on every
command that reads hardware. `--expand-virtual` and `--tree-density` are there
because the line under each view names them - the tally of folded-away devices,
and the note above the tree saying how much of the fabric it drew - and a reader
who types what they were just told must not meet "no such option".

**Example usage:**

```bash
# Use a specific profile
lsdsk --profile production config

# Override settings at runtime (repeatable)
lsdsk --set lib_log_rich.console_level=DEBUG config

# Load configuration from an explicit .env file
lsdsk --env-file /etc/myapp/.env config

# Show full traceback for debugging
lsdsk --traceback config-deploy --target user
```

---

### View Configuration

Display the merged configuration from all sources (defaults -> app -> host -> user -> .env -> env vars).

Values whose key reads as a secret (token, key, secret, password) print as
`***REDACTED***`. The redaction is on the printed output only, so it changes
nothing about the value the tool uses.

#### Options Reference

| Option           | Required | Description                                                                   |
|------------------|:--------:|-------------------------------------------------------------------------------|
| `--format`       | No       | Output format: `human` (default) or `json`.                                   |
| `--section NAME` | No       | Show only a specific section (e.g., `display`, `thresholds`, `lib_log_rich`). |
| `--profile NAME` | No       | Load configuration for a specific profile.                                    |

#### Examples

```bash
# Show merged configuration from all sources
lsdsk config

# Output as JSON (useful for scripting)
lsdsk config --format json

# Show specific section only
lsdsk config --section lib_log_rich

# Load configuration for a specific profile
lsdsk config --profile production

# Combine options
lsdsk config --profile staging --format json --section lib_log_rich
```

### Deploy Configuration Files

Deploy bundled default configuration to platform-specific directories.

#### Options Reference

| Option             | Required | Description                                                                       |
|--------------------|:--------:|-----------------------------------------------------------------------------------|
| `--format`         | No       | Output format: `human` (default) or `json`.                                       |
| `--target`         | Yes      | Target layer: `app`, `host`, or `user`. Can be specified multiple times.          |
| `--force`          | No       | Overwrite existing configuration files. Without this, existing files are skipped. |
| `--profile NAME`   | No       | Deploy to a profile-specific subdirectory (e.g., `profile/production/`).          |
| `--permissions`    | No       | Enable Unix permission setting (default).                                         |
| `--no-permissions` | No       | Disable permission setting; use system umask instead.                             |
| `--dir-mode MODE`  | No       | Override directory permissions (octal: `750` or `0o750`).                         |
| `--file-mode MODE` | No       | Override file permissions (octal: `640` or `0o640`).                              |

#### Basic Examples

```bash
# Create user configuration file
lsdsk config-deploy --target user

# Deploy to system-wide location (requires privileges)
sudo "$(command -v lsdsk)" config-deploy --target app

# Deploy host-specific configuration
sudo "$(command -v lsdsk)" config-deploy --target host

# Deploy to multiple locations at once
lsdsk config-deploy --target user --target host

# Overwrite existing configuration
lsdsk config-deploy --target user --force

# Deploy to a specific profile directory
lsdsk config-deploy --target user --profile production

# Deploy production profile and overwrite if exists
lsdsk config-deploy --target user --profile production --force
```

#### Deploying for Other Users

To deploy user-level configuration for a different user account, use `sudo -u`. The account needs a
copy of lsdsk it can run. The one uv installs into your own home usually is not, so
`/path/to/lsdsk` below stands for one that is:

```bash
# Deploy user config for 'serviceaccount' user
sudo -u serviceaccount /path/to/lsdsk config-deploy --target user

# Deploy with a specific profile
sudo -u serviceaccount /path/to/lsdsk config-deploy --target user --profile production

# The config will be created at that user's home directory:
# /home/serviceaccount/.config/lsdsk/config.toml
```

**Important notes:**

- Using `sudo` alone (without `-u`) deploys to root's home directory, not the target user's
- Always use `sudo -u <username>` when deploying for service accounts or other users
- Files are created with ownership of the target user (correct behavior)
- File permissions are set according to the `user` layer defaults (`0o700`/`0o600` = private)

**Common deployment scenarios:**

```bash
# System admin deploying app-wide config (all users)
sudo "$(command -v lsdsk)" config-deploy --target app

# System admin deploying for a service account
sudo -u myservice /path/to/lsdsk config-deploy --target user

# System admin deploying host-specific config
sudo "$(command -v lsdsk)" config-deploy --target host

# Regular user deploying their own config (no sudo needed)
lsdsk config-deploy --target user
```

#### File Permissions (POSIX Only)

On Linux and macOS, `config-deploy` sets Unix file permissions based on the target layer. Windows uses ACLs and applies no mode, so a mode configured in a file or the environment is not read there; a mode given on the command line (`--dir-mode`, `--file-mode` or a `--set` of a `lib_layered_config.default_permissions` key) is still checked, and an unsafe one is refused on every platform.

| Target | Directory Mode      | File Mode           | Description                             |
|--------|:-------------------:|:-------------------:|-----------------------------------------|
| `app`  | `0o755` (rwxr-xr-x) | `0o644` (rw-r--r--) | World-readable for system-wide config   |
| `host` | `0o755` (rwxr-xr-x) | `0o644` (rw-r--r--) | World-readable for host-specific config |
| `user` | `0o700` (rwx------) | `0o600` (rw-------) | Private to user only                    |

**Permission options:**

```bash
# Skip permission setting entirely (use system umask)
lsdsk config-deploy --target user --no-permissions

# Override directory mode (octal)
lsdsk config-deploy --target user --dir-mode 750

# Override file mode (octal)
lsdsk config-deploy --target user --file-mode 640

# Both overrides together
lsdsk config-deploy --target user --dir-mode 750 --file-mode 640

# Octal formats: both "750" and "0o750" are accepted
lsdsk config-deploy --target user --dir-mode 0o750
```

**Configurable defaults:**

Permission defaults can be customized in `[lib_layered_config.default_permissions]`:

```toml
[lib_layered_config.default_permissions]
# Values: octal strings, quoted ("0o755", "0755", "755"). config-deploy judges every mode
# when it applies it and refuses, before anything is written, a bare integer, text that is
# not plain octal digits, a mode adding group or world write, an execute bit on a file,
# or a special bit, and a directory mode without owner rwx. A mode given with --set is
# applied the same way, and judged on every config-deploy run, even one that would not
# apply it (--no-permissions, or both --dir-mode and --file-mode given).
# An integer of only the digits 0-7 (755, 644, 420) stops the run at startup (exit 78):
# write it as text, "0755" or "0o755".
app_directory = "0o755"
app_file = "0o644"
host_directory = "0o755"
host_file = "0o644"
user_directory = "0o700"
user_file = "0o600"

# Set to false to disable permission setting by default
enabled = true
```

The deploy never reads a mode from a `.env` file, and reads an `app_*` or `host_*` mode only from the
shipped defaults, the app and host files, the environment and `--set`, never from a user
configuration file. Nor does it read any mode from a file it deploys to, whether it rewrites that file or keeps it: a
`user_file` in the copy `--target user` replaces decides nothing, valid or not, and neither does one in
a `config.toml` that a deploy without `--force` keeps, which the warning then names as kept rather than
rewritten. Where such a key would have decided something - its value differs from the one
the deploy reads - `config-deploy` names it, and the file it came from, in a warning after the deploy has run,
so it does not read as applied. A user file `config-deploy` wrote itself carries the shipped modes and draws
no warning, and a refused deploy answers with its refusal alone. Nothing is named where the deploy reads no
configured mode: on Windows, with `--no-permissions` or `enabled = false`, or when `--dir-mode` and
`--file-mode` are both given.

### Generate Example Configuration Files

Create example TOML files showing the layout of a configuration tree, with documentation comments. They carry a generic placeholder section rather than lsdsk's own `[thresholds]`, `[display]` and `[history]` keys, so use them to learn where files go; for the keys themselves see the shipped defaults or the tables below.

#### Options Reference

| Option              | Required | Description                                                         |
|---------------------|:--------:|---------------------------------------------------------------------|
| `--format`          | No       | Output format: `human` (default) or `json`.                         |
| `--destination DIR` | Yes      | Directory to write example files.                                   |
| `--force`           | No       | Overwrite existing files. Without this, existing files are skipped. |

#### Examples

```bash
# Generate examples in a specific directory
lsdsk config-generate-examples --destination ./examples

# Overwrite existing example files
lsdsk config-generate-examples --destination ./examples --force

# Generate examples in current directory
lsdsk config-generate-examples --destination .
```

#### Generated Files

| File                                   | Description                                         |
|----------------------------------------|-----------------------------------------------------|
| `.env.example`                         | Environment-variable form of the same settings      |
| `xdg/lsdsk/config.toml`                | A system layer's main file                          |
| `xdg/lsdsk/hosts/your-hostname.toml`   | Where a per-host file goes, named after the machine |
| `home/lsdsk/config.toml`               | A user layer's main file                            |
| `home/lsdsk/config.d/10-override.toml` | An override file, which outranks `config.toml`      |

The `xdg/` and `home/` directories mirror the layers they stand for, so the tree
shows which file belongs where. Each carries commented documentation.

### Runtime Overrides

Use `--set` to override configuration values without modifying files. This option:
- Has the **highest precedence** among configuration layers, including the
  prefixed environment variables described under Environment Variables below.
  The native `LOG_*` variables are read by `lib_log_rich` itself rather than
  merged, so they still decide logging behaviour whatever `--set` says
- Can be **repeated** to set multiple values
- Must appear **before** the command name

#### Syntax

```
--set SECTION.KEY=VALUE
--set SECTION.SUBSECTION.KEY=VALUE
```

#### Examples

```bash
# Override a single value
lsdsk --set lib_log_rich.console_level=DEBUG config

# Override multiple values
lsdsk --set lib_log_rich.console_level=DEBUG --set lib_log_rich.console_format_preset=short config

# Override a nested value
lsdsk --set lib_layered_config.default_permissions.app_file=0o600 config

# Override with JSON arrays/objects (use single quotes around the value)
lsdsk --set lib_log_rich.scrub_patterns='{"totp": "(?i)totp"}' config

# Combine with profile
lsdsk --profile production --set lib_log_rich.console_level=DEBUG config
```

#### Supported Value Types

| Type        | Example                                                       |
|-------------|---------------------------------------------------------------|
| String      | `--set section.key=value`                                     |
| Integer     | `--set section.timeout=30`                                    |
| Float       | `--set section.ratio=0.5`                                     |
| Boolean     | `--set section.enabled=true` or `--set section.enabled=false` |
| JSON Array  | `--set section.hosts='["a.com", "b.com"]'`                    |
| JSON Object | `--set section.metadata='{"key": "value"}'`                   |

---

## What lsdsk Itself Reads

Three sections belong to lsdsk rather than to the configuration library. Every
value the tool judges or lays out by is one of these keys, so a threshold is
never a constant buried in a function.

Deploy them with `lsdsk config-deploy --target user`, which writes
`config.d/60-thresholds.toml`, `70-display.toml` and `50-history.toml` with the
shipped values and their explanations. Override one for a single run with
`--set`:

```bash
lsdsk --set thresholds.crc_errors_significant=10 findings
```

### `[thresholds]` - what the rules judge against

These decide severity, and therefore the exit code.

| Key                               | Default | Effect                                                                                       |
|-----------------------------------|---------|----------------------------------------------------------------------------------------------|
| `wear_warning_percent`            | `80`    | Rated endurance consumed before a drive is called a warning                                  |
| `wear_critical_percent`           | `95`    | And before it is called critical                                                             |
| `crc_errors_significant`          | `100`   | Below this an interface CRC count is a hint rather than a warning                            |
| `mixed_firmware_threshold`        | `2`     | Distinct firmware revisions of one model before it is reported                               |
| `wear_projection_min_points`      | `2`     | Percentage points of measured wear movement before a wear-out date is projected              |
| `quiet_expected_min`              | `10.0`  | Errors the drive's own rate must have predicted before silence counts as evidence            |
| `min_span_hours`                  | `1`     | Power-on hours between two readings before a rate is computed at all                         |
| `filesystem_full_hint_percent`    | `85`    | How full a filesystem, pool or volume is, at or above, before it is a hint                   |
| `filesystem_full_warning_percent` | `95`    | And, at or above, before it is a warning, which exits 1                                      |
| `inodes_full_hint_percent`        | `85`    | How much of a fixed inode table (ext2, ext3, ext4) is used, at or above, before it is a hint |
| `inodes_full_warning_percent`     | `95`    | And, at or above, before it is a warning, which exits 1                                      |

The four fill keys take a whole percentage from 1 to 100. A value outside that range, or one that is
not a whole number, falls back to the default with a warning. A read-only filesystem is judged by
none of them.

### `[display]` - layout and colour

These change what a report looks like. None of them changes severity or the exit
code: that comes from `[thresholds]` and from the limits a drive publishes about
itself.

| Key                       | Default        | Effect                                                      |
|---------------------------|----------------|-------------------------------------------------------------|
| `piped_width`             | `120`          | Width used when output is not a terminal                    |
| `summary_limit`           | `6`            | Findings named in the verdict line before "and N more"      |
| `wear_row_floor_percent`  | `10`           | Wear below this gets no trend row, in either view           |
| `expand_virtual`          | `false`        | List kernel-virtual devices instead of tallying them        |
| `tree_density`            | `storage-only` | How much of the PCI fabric every view draws                 |
| `wwn_width`               | `24`           | Most characters the wwn column is given in either view      |
| `detail_height_percent`   | `33`           | Most of the interactive window the detail panel takes       |
| `auto_elevate`            | `true`         | Whether the interactive view asks for Administrator or root |
| `offer_desktop_shortcut`  | `true`         | Offer a desktop shortcut on a qualifying interactive start  |
| `traceback_summary_limit` | `500`          | Characters kept in a short traceback                        |
| `traceback_verbose_limit` | `10000`        | And under `--traceback`                                     |

A kernel-virtual device is one the kernel provides with no hardware behind it:
zram, a loop mount, a ZFS zvol, a device-mapper node. It has no controller, no
link and no counters, so it is counted and named rather than listed. It is never
hidden: the header counts them, the tree and the disk table say how many were
left out, and the JSON envelope carries every one of them under `virtual_disks`
whatever this key is set to.

`tree_density` picks how much of the PCI fabric every view draws - `lsdsk
topology`, the one-page report, and the interactive view alike. The three
spellings run from least detail to most. `storage-only`, the shipped default,
keeps the storage controllers, the USB host controller of any USB drive, and the
bridges ABOVE them - the path from the board down to each drive, and nothing that leads elsewhere - because four
device lines in five are unrelated to storage on real hardware;
`storage-and-siblings` keeps those plus the non-storage devices that share a
bridge with one; `full` names every device the board came with, root-down. No
view holds anything back silently: each says in a line above the tree what it is
drawing and how to ask for more. Those are the only spellings
accepted - the token is the value, case-insensitive. The interactive view cycles
the same setting with `d` on its topology page, and a capture's whole tree
travels in the JSON envelope under `pci_tree` whatever the display shows.

`detail_height_percent` caps the detail panel in the interactive view - the box
under the tables carrying the whole record of whatever the cursor is on, on the
seven pages that carry one (topology, controllers, disks, health, slots, trend
and filesystems): every
value the row had no column for, then the findings that name it with their
reasoning and their remedy. It is a CEILING rather than a height, so a short
record takes the lines it needs and a long one scrolls inside the panel. Set
`25` for a quarter of the window. Press `i` to hide it and give the table the
whole screen. It changes nothing a printed command draws.

`auto_elevate` decides whether the interactive view asks for Administrator
(Windows) or root (Linux, macOS) before it reads anything. Without it every SMART
figure reads `-`, and on Windows a SATA drive's link speed too, because they are
given only to an elevated process, and a running process cannot be raised. On
Windows the view shows the Administrator prompt and, if you allow it, opens
elevated in a new window while the one you typed in waits and hands back its
exit code. On Linux and macOS sudo asks for your password and, if it grants
root, lsdsk restarts as root in the same terminal. If you refuse, or sudo does
not grant root, it opens here unelevated and says so above every page. It never
asks on another platform, when already elevated, on a Linux machine whose disks
have no device node to open (a container), for `--replay`, or for any printed
command.
`--no-elevate` turns it off for one run. The elevated copy is started with
`--elevated-relaunch`, which stops it from asking again and from offering the
desktop shortcut a second time; it is not shown in `--help` and is not meant to
be typed.

`offer_desktop_shortcut` decides whether a qualifying interactive start offers to
create a desktop shortcut that launches lsdsk, so you need not remember the
command. The offer appears once, as a one-line question with three answers:
create it, not now (asked again next time), or never, which writes this key
`false` for you. It stays silent when output is piped or redirected, when the
account has no desktop folder (a server with no graphical interface), when the
shortcut already exists, in the elevated copy the interactive view starts, in a
run that already holds root or Administrator (an answer given there would be
written by that account into your own configuration directory), or when this
key is `false`. `lsdsk install-shortcut`
creates the shortcut outright whatever this is set to, wherever a desktop folder
exists.

Colour is not a key, although this section is named for it. The printed palette
has to stay readable on a black console and a white one at once, which is a
measurement rather than a taste: sweeping a saturated hue's lightness puts its
ceiling near 4.2:1 against both, so the gate holding every shipped colour sits
at 4.0 across four real backgrounds, two dark and two light. The interactive
view paints its own background, so it carries a second palette measured against
that one at the body-text floor of 4.5. Neither can be overridden from a file,
because a value failing those gates would make a severity unreadable - and where
colour carries a severity it is never the only thing carrying it, so a report
read with colour off says the same as one read with it on.

### `[history]` - the counter store

| Key                     | Default | Effect                                                                            |
|-------------------------|---------|-----------------------------------------------------------------------------------|
| `enabled`               | `true`  | Whether an ordinary run records a reading. `--no-record` turns it off for one run |
| `path`                  | `""`    | Where the store lives. Empty resolves per platform AND per privilege              |
| `max_samples_per_drive` | `512`   | Readings kept per drive before the series is thinned                              |

An empty `path` resolves to `/var/lib/lsdsk/history.json` for a root run on
Linux, and to the per-user state directory otherwise
(`$XDG_STATE_HOME/lsdsk/`, `~/Library/Application Support/bitranox/lsdsk/`,
`%LOCALAPPDATA%\bitranox\lsdsk\`). Reading the counters needs root, so on a
server the root path is the one that fills. `lsdsk record --format json` prints
the path this run resolved, under `store`.

Override it for one run with the global `--history-file`.

### A setting that does nothing says so

Everything above falls back to the shipped value rather than failing the run: a
malformed threshold must never stop you diagnosing a failing drive. But a value
that fell back is inert, and an inert value otherwise reads exactly like one that
was applied, so both ways of getting it wrong are reported.

A key these three sections do not have is a typo and nothing else. From `--set`
it is refused outright, with exit 2 and the key you probably meant; in a file it
is warned about instead, because a file is durable and shared with the libraries
that write the same namespace:

```
$ lsdsk --set thresholds.wear_warnning_percent=1 findings
Error: Invalid override 'thresholds.wear_warnning_percent=1': [thresholds] has no key 'wear_warnning_percent'. Did you mean thresholds.wear_warning_percent?
```

A value the key cannot take is warned about on both surfaces, naming what judged
the machine instead:

```
$ lsdsk --set thresholds.wear_warning_percent=abc --set display.tree_density=bogus findings
Warning: ignoring thresholds.wear_warning_percent=abc: not a whole number above zero, or too large to use. Using 80.
Warning: ignoring display.tree_density=bogus: not one of storage-only, storage-and-siblings, full. Using storage-only.
```

Both go to stderr in every output mode, so `--format json` on stdout stays
exactly what a parser expects. Keys outside these three sections are left alone:
`lib_log_rich`, `lib_layered_config` and a top-level key read from a `.env` accept
names this project ships no line for, and refusing there would fail you over
somebody else's business.

A misspelled SECTION is refused the same way, and it has to be judged first: the
key check cannot see a wrong section, because it says nothing at all about a
section this tool does not own - which is exactly what `threshold` looks like to
it. Otherwise one dropped letter would leave the shipped values in force without
a word:

```
$ lsdsk --set threshold.wear_warning_percent=1 findings
Error: Invalid override 'threshold.wear_warning_percent=1': there is no section [threshold]. Did you mean [thresholds]?
```

Only a CLOSE match is refused, so `lib_log_rich` and any other foreign namespace
still pass through untouched. A section that resembles nothing owned, such as
`a.b.c=1`, passes through too: lsdsk cannot prove it is a mistake rather than a key
another reader of the same file wants.

## Logging

The `[lib_log_rich]` section configures the log lines lsdsk writes, not its
reports. These are the keys you are most likely to change:

| Key                     | Default     | Effect                                                              |
|-------------------------|-------------|---------------------------------------------------------------------|
| `console_level`         | `INFO`      | Lowest level shown on the console                                   |
| `console_stream`        | `stderr`    | Where console lines go: `stderr`, `stdout`, `both` or `none`        |
| `console_format_preset` | `short_loc` | Layout of a console line                                            |
| `console_theme`         | `dark`      | Colours: `classic`, `dark`, `neon` or `pastel`                      |
| `backend_level`         | `WARNING`   | Lowest level sent to journald and the Windows Event Log             |
| `enable_journald`       | `false`     | Send log lines to journald (Linux)                                  |
| `enable_eventlog`       | `false`     | Send log lines to the Windows Event Log                             |
| `enable_graylog`        | `false`     | Send log lines to a Graylog server. This opens a network connection |
| `graylog_endpoint`      | `[]`        | The Graylog host and port                                           |

`lsdsk config --section lib_log_rich` prints every key of the section. The file
`90-logging.toml`, which `lsdsk config-deploy` writes into `config.d/`, explains
each one. `lsdsk logdemo` shows what a setting looks like.

## Profiles

Profiles provide isolated configuration namespaces for different environments (e.g., `production`, `staging`, `test`).

### Profile Name Requirements

Profile names are validated for security and cross-platform compatibility:

| Rule                   | Description                                                                                                                                                       |
|------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Maximum length**     | 64 characters                                                                                                                                                     |
| **Allowed characters** | ASCII letters (`a-z`, `A-Z`), digits (`0-9`), hyphens (`-`), underscores (`_`), dots (`.`)                                                                        |
| **Start character**    | Must start with a letter or digit (not `.`, `-` or `_`)                                                                                                           |
| **End character**      | Must not end with a dot                                                                                                                                           |
| **Reserved names**     | Windows reserved names rejected in any case and with any extension: `CON`, `PRN`, `AUX`, `NUL`, `COM1`-`COM9`, `LPT1`-`LPT9` (so `con` and `COM1.txt` too)        |
| **Path safety**        | No path separators (`/`, `\`) or other characters a path cannot hold (`:`, `*`, a blank). A name is always one directory, so `a..b` is a name and not a traversal |

**Valid examples:** `production`, `staging-v2`, `test_env`, `dev01`, `eu.prod`

**Invalid examples:** `../etc` (path separator), `-invalid` (starts with hyphen), `.hidden` (starts with a dot), `CON` (Windows reserved)

### Which Layers Are Affected?

| Layer    | Affected by Profile? | Notes                               |
|----------|:--------------------:|-------------------------------------|
| defaults | No                   | Always loaded from package          |
| app      | Yes                  | Uses `profile/<name>/` subdirectory |
| host     | Yes                  | Uses `profile/<name>/` subdirectory |
| user     | Yes                  | Uses `profile/<name>/` subdirectory |
| .env     | No                   | Project directory                   |
| env vars | No                   | Environment                         |
| CLI      | No                   | Command line                        |

### Profile Path Examples

**Without profile:**
- `~/.config/lsdsk/config.toml`

**With profile `production`:**
- `~/.config/lsdsk/profile/production/config.toml`

### Reading Behavior

Profile directories are **separate namespaces**. Configuration deployed with a profile is only visible when reading with that same profile.

| Command                       | Sees `app` layer?                  | Sees `user` layer?                 |
|-------------------------------|------------------------------------|------------------------------------|
| `config` (no profile)         | Only if deployed without profile   | Only if deployed without profile   |
| `config --profile production` | Only if deployed with `production` | Only if deployed with `production` |

**Example**: If you deploy `app` with `--profile production` but `user` without a profile:

| Command                       | app layer | user layer |
|-------------------------------|:---------:|:----------:|
| `config`                      | No        | Yes        |
| `config --profile production` | Yes       | No         |

### A Profile Nothing Answers To

Because a profile REPLACES the directories rather than adding to them, a name
with one letter wrong reads no file at all and every value falls back to the
shipped one. The run still exits `0`, and `config` afterwards reports those
fallen-back figures as the values in force.

So a `--profile` that contributed no layer says so on stderr, whether it is given
before the subcommand or to `config` or `config-deploy`, and names the closest
profile on this machine when one is close enough:

```text
Warning: profile prodd named nothing, so every value the environment or --set does not give is the shipped default. Did you mean prod?
```

Case counts, because a profile directory is matched exactly: `--profile PROD`
does not find `prod` and gets the same line. The warning is a warning rather
than a refusal, so the run still reports on the hardware in front of you. A
directory that exists but holds nothing readable gets it too, because it is a
silent fallback in exactly the same way.

Only the profile's own files are missing: the shipped defaults, a `.env` file, the
environment and `--set` still apply. The first `config-deploy --profile X` that
creates profile X prints the line as well, because X held nothing when the run
loaded it; the next run does not.

---

## Environment Variables

Configuration can be overridden via environment variables using two methods:

### Method 1: Native lib_log_rich Variables

For logging configuration, use the native `LOG_*` variables (highest precedence):

```bash
LOG_CONSOLE_LEVEL=DEBUG lsdsk info
LOG_ENABLE_GRAYLOG=true LOG_GRAYLOG_ENDPOINT="logs.example.com:12201" lsdsk info
```

### Method 2: Application-Prefixed Variables

For any configuration section, use the format: `<PREFIX>___<SECTION>__<KEY>=value`

```bash
LSDSK___LIB_LOG_RICH__CONSOLE_LEVEL=DEBUG lsdsk info
```

**Separator reference:**
- `___` (triple underscore) - separates prefix from section
- `__` (double underscore) - separates section from key

---

## .env File Support

Create a `.env` file in your project directory for local development overrides:

```bash
# .env
LOG_CONSOLE_LEVEL=DEBUG
LOG_CONSOLE_FORMAT_PRESET=short
LOG_ENABLE_GRAYLOG=false
```

By default, the application searches upward from the current directory to the filesystem root and
reads the first `.env` it finds. Where it finds none, it reads the per-user `.env` beside the user
configuration: `~/.config/lsdsk/.env` on Linux, `~/Library/Application Support/bitranox/lsdsk/.env`
on macOS, `%APPDATA%\bitranox\lsdsk\.env` on Windows. Logging takes its `LOG_*` lines from that
same file, so one run never reads its configuration from one `.env` and its logging from another.

The elevated copy the interactive view starts reads no `.env` at all unless `--env-file` names one.
It starts in the directory you typed in, and a `.env` left there would otherwise choose the
copy's history store, its log levels and a Graylog destination. An `--env-file` you typed reaches the copy
unchanged and is read there.

To load a specific `.env` file instead, use `--env-file`:

```bash
# Load from an explicit path (skips upward directory search)
lsdsk --env-file /opt/myapp/config/.env config
```

The file must exist and be readable; Click validates this before the command runs.

---

## Default Configuration

The `defaultconfig.toml` and files in `defaultconfig.d/` (bundled with the package) provide baseline values. These serve as the fallback when no external configuration files are deployed.

---

## Customization Best Practices

**Do NOT modify deployed configuration files directly.** `lsdsk config-deploy --force` rewrites them, so an edit made in place is lost the next time anyone runs it.

Instead, create your own override files in the appropriate layer directory using a high-numbered prefix:

```bash
# User-level customization (Linux)
~/.config/lsdsk/config.d/999-myconfig.toml

# User-level customization (macOS)
~/Library/Application Support/bitranox/lsdsk/config.d/999-myconfig.toml

# User-level customization (Windows)
%APPDATA%\bitranox\lsdsk\config.d\999-myconfig.toml

# System-wide customization (Linux)
/etc/xdg/lsdsk/config.d/999-myconfig.toml
```

**Why this works:**
- A layer reads `config.toml` and the files in its `config.d/` directory, and
  nothing else. A file dropped beside `config.toml` rather than inside
  `config.d/` is silently ignored, which looks exactly like a setting that does
  not work
- Inside `config.d/` files load in alphabetical order, so a high number loads last
- Everything in `config.d/` outranks that layer's `config.toml`
- Your custom file is not touched by `config-deploy`, which writes `config.toml`
  and the shipped `config.d` files (`40-layered-config.toml` to `90-logging.toml`)

That order is also why a `config-deploy` without `--force` over an existing
`config.toml` can change what is in force: it keeps the file and creates the
shipped `config.d` files beside it, which outrank it. After such a deploy, each
value the kept file sets that a file this deploy created now overrides with a
different value is named in a warning with both files and both values, such as
`Warning: display.wwn_width=40 in .../config.toml is now overridden by
.../config.d/70-display.toml, which this deploy created and which sets 24.`, and
one hint follows: `--force` does not keep these values, because it replaces the
kept file with the shipped copy too, so set each in the file that now decides
it, or move it into a `config.d` file of your own that sorts after the shipped
ones, such as `config.d/99-local.toml`. A value the environment, a `.env` or
`--set` gives is never named.

**Example `999-myconfig.toml`:**

```toml
# My custom overrides - survives package updates

[lib_log_rich]
console_level = "DEBUG"
```
