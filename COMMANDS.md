# Command reference

**English** | [Deutsch](de/COMMANDS.md)

Every command, every global option, the JSON envelope and the exit codes.
Back to the [README](README.md).

## Commands

| Command                          | Shows                                                                                              |
|----------------------------------|----------------------------------------------------------------------------------------------------|
| `lsdsk`                          | At a terminal, the interactive view. Anywhere else, the page below                                 |
| `lsdsk report`                   | Everything on one page. Each command below is one section of it                                    |
| `lsdsk topology`                 | The problem summary, then the whole PCI fabric root-down with each controller's disks nested on it |
| `lsdsk controllers`              | Controllers, PCIe placement, free ports, load                                                      |
| `lsdsk disks`                    | One row per disk                                                                                   |
| `lsdsk health`                   | Wear, temperature, hours and error counters                                                        |
| `lsdsk smart`                    | Every disk's SMART attributes against its thresholds                                               |
| `lsdsk findings`                 | Every finding with its reasoning and its remedy                                                    |
| `lsdsk slots`                    | Every PCIe port: capability, occupant, what is free                                                |
| `lsdsk filesystems`              | How full each filesystem, pool or volume on a disk is, and how scattered its free space is         |
| `lsdsk trend`                    | What each error counter is doing over time, not just its total                                     |
| `lsdsk record`                   | Store one reading and print nothing, for a timer                                                   |
| `lsdsk tui`                      | An interactive page per question, `*top` style                                                     |
| `lsdsk snapshot -o f.json`       | Capture the raw reading                                                                            |
| `lsdsk snapshot -o -`            | Capture to standard output: `ssh host lsdsk snapshot -o - > f.json`                                |
| `lsdsk --replay f.json`          | Render a capture from any machine                                                                  |
| `lsdsk config`                   | The merged configuration, and which layer each value came from                                     |
| `lsdsk config-deploy`            | Write the shipped defaults where you can edit them                                                 |
| `lsdsk config-generate-examples` | Write commented example files without touching live config                                         |
| `lsdsk install-shortcut`         | Drop a desktop shortcut that launches lsdsk; `--install-uv` installs uv first if it is missing     |
| `lsdsk info`                     | Version, homepage and the metadata a bug report needs                                              |
| `lsdsk logdemo`                  | One line at each log level, to preview how logging is configured                                   |
| `lsdsk fail`                     | Raises on purpose, so a caller can see what this tool does when it breaks                          |

The last two answer nothing about your disks. `logdemo` previews the logging
configuration and `fail` exists so the error path can be exercised through the
real entry point; both are listed because `lsdsk --help` offers them and a
reader who meets one there should find it here.

A bare `lsdsk` decides between the two by whether stdin, stdout and the stream
the view draws on are all terminals: something has to press `q`, and on Linux
and macOS the view draws on stderr, so `lsdsk 2>err.log` at a terminal prints
the page rather than drawing a view into the file. On Windows it draws on
stdout, so a redirected stderr leaves the view in place. `lsdsk tui` asks for the
interactive view by name, so where that is not true it REFUSES at `22` and
names `lsdsk report`, rather than opening a view nobody can quit or quietly
printing a page the caller did not ask for.

Every option below is global: it goes before the command, and it applies to
whichever command follows. `--expand-virtual` is also accepted after `topology`,
`disks` and `tui`, because that is what the line tallying those devices tells
you to type. `--tree-density` is also accepted after `topology`, and the
interactive view cycles the same setting with `d` on its topology page.
`--replay` is also accepted after every command that reads hardware, and
`--profile` after `config` and `config-deploy`. Every
view opens on `storage-only` and says in a line above the tree what it draws and
how to ask for the rest.

| Option                                                    | Does                                                                          |
|-----------------------------------------------------------|-------------------------------------------------------------------------------|
| `--replay FILE`                                           | Render a capture instead of reading this machine                              |
| `--history-file F`                                        | Read and write counter history there instead of the per-user state file       |
| `--no-record`                                             | Judge counters against history without adding this reading to it              |
| `--expand-virtual`                                        | List every kernel-virtual device instead of tallying them in one line         |
| `--tree-density storage-only\|storage-and-siblings\|full` | How much of the PCI fabric every view draws (default `storage-only`)          |
| `--no-elevate`                                            | Never ask for Administrator or root before the interactive view opens         |
| `--profile NAME`                                          | Load a named configuration profile                                            |
| `--set S.K=V`                                             | Override one configuration value, repeatable                                  |
| `--env-file FILE`                                         | Read that `.env` rather than searching upward from the working directory      |
| `--traceback` / `--no-traceback`                          | Print the Python traceback on an error instead of one line                    |
| `--version`                                               | Print the version and exit                                                    |
| `--help` / `-h`                                           | Print that command's own options and exit, even while a config file is broken |

`lsdsk disks` takes one option of its own. The `wwn` column is held to
`display.wwn_width` characters, because an NVMe WWN is five times the length of
the SATA ones beside it and would otherwise set the column's width for every
row; a cut value is marked rather than shortened in silence, and on the
interactive page it stays readable in full in a strip under the table, which
`,` and `.` scroll; neither key is offered on any other page.
`--full-wwn` prints the whole identifier instead, and lays the table out wider
than the terminal rather than buying the width from the columns beside it, so
the row runs off the side and a pager scrolls it (`lsdsk disks --full-wwn |
less -S`). The JSON envelope always carries every WWN in full, whatever the
human view was asked for.

The `used by` column at the end of that table has no option or configuration key of its own: it is
flexible and clipped with a marked cut like `model`, and the first column dropped on a narrow page.
Its full text is always in the detail panel and in the JSON envelope's `usage` field, whatever the
table dropped or clipped. See
[FINDINGS.md](FINDINGS.md#what-uses-a-disk-and-what-not-mounted-means) for what each state of
that column means and where it reads from.

`lsdsk snapshot` needs somewhere to write: `-o FILE`, spelled `--output FILE`
in full. `-o -` writes the capture to standard output instead, so keep stderr off
that redirect: `2>&1`, `&>` or `ssh -t` put the serial-number notice into the
file and `--replay` refuses it at `78`. A file `-o FILE` writes is owner-only; a
file your shell creates from `-o -` takes your umask, so run `umask 077` first.
`lsdsk logdemo` takes `--theme classic|dark|neon|pastel`, which picks
which of the shipped logging themes the preview renders in.

The options of `config`, `config-deploy` (`--target`, `--force`, `--permissions`,
`--no-permissions`, `--dir-mode`, `--file-mode`) and `config-generate-examples`
(`--destination`, `--force`) are described in
[CONFIG.md](CONFIG.md#cli-commands).

`--format json` gives a machine-readable envelope naming the command that
produced it, on every command that produces data except `report`, whose
machine-readable form is `lsdsk snapshot`.

## Exit codes

`0` and `1` are the answer, so lsdsk drops straight into a monitoring check.
Treat anything above `1` as "did not answer the question".

| Code  | Meaning                                                                                 |
|-------|-----------------------------------------------------------------------------------------|
| `0`   | Nothing to act on                                                                       |
| `1`   | A warning or a critical was found                                                       |
| `2`   | The command line is wrong                                                               |
| `13`  | Permission is missing                                                                   |
| `22`  | An argument lsdsk cannot act on                                                         |
| `70`  | lsdsk itself broke: a bug to report                                                     |
| `74`  | A write failed, for another reason than permission                                      |
| `78`  | A configuration, capture or history lsdsk cannot use, or a platform it does not support |
| `130` | Interrupted with Ctrl-C                                                                 |
| `141` | The program reading the output closed the pipe before lsdsk was done                    |

What leads to each one:

- `0`: `record`, `snapshot`, `install-shortcut` and the `config` commands report no
  findings, so for them it only means that the command worked.
- `1`: a reporting command found a warning or a critical. From `record` it means that
  no drive's power-on hours could be read, so nothing was stored.
- `2`: an unknown option or command, a missing required argument, a bad `--format`
  choice, a `--dir-mode` or `--file-mode` that is not a plain octal mode, or a
  `--set` override lsdsk cannot place. That is a key one of its own sections
  (`thresholds`, `display`, `history`) does not have, a section one typo away from
  one of those, or a value nested deeper than 95 levels. A section that resembles
  none of them belongs to a library or to another reader of the same files, so
  `--set bogus.key=1` changes nothing and leaves the exit code as it was.
- `13`: a `config-deploy` target that needs root, a configuration file this run may
  not read, a hardware read the kernel refuses outright, or a destination that may
  not be written by `snapshot`, `record`, `config-generate-examples` or
  `install-shortcut`.
- `22`: a section `config --section` names that does not exist, a `--profile` name
  that is not allowed, a permission mode `config-deploy` refuses (configured, given
  with `--set`, or a `--set lib_layered_config.default_permissions` that is not a
  table), `tui` without a terminal, or `record` with `--no-record`. Also an option
  that does not fit the command: `snapshot` with `--replay`, `--format` with
  `report` or `tui`, and `-o -` with `--format json` or while the logging console
  writes to standard output too, which would put two things on one stream.
- `70`: an exception no command handled. It says nothing about the machine.
- `74`: a full disk, a path that cannot exist, or a standard output that refused the
  output or is closed. The write can be the capture of `snapshot`, the history of
  `record`, the files of `config-deploy`, `config-generate-examples` or
  `install-shortcut`, or the report itself.
- `78`: a configuration lsdsk cannot load, one `config --format json` cannot write
  because it nests deeper than the JSON writer of that platform carries (98 levels
  on Windows; `--format human` prints it), a file that is not a snapshot this
  version reads, a counter-history store `record` cannot read, a platform with no
  hardware reader, or an `install-shortcut` with no desktop folder or nothing to
  start.

`70` exists so that a monitoring check can tell a failing drive from a broken
tool without reading the prose on stderr. It is decided by where the code
came from and never by the number: an `OSError` carries an errno that means
something, and EPERM is itself `1`, so a refusal the kernel gave keeps its own
code rather than being reported as a bug here.

## JSON output

Every envelope carries `ok` and `skipped` beside `command` and `data`, and
together they say whether the answer is COMPLETE rather than whether it is
clean. A machine reading `data` alone cannot tell a drive with no errors from a
drive whose counters nobody was allowed to read, which are opposite
conclusions. `skipped` holds one sentence per class of reading that was not
taken - `smart: needs root or Administrator`, `slot-numbers: needs root or
Administrator`, `physical-link-rules: suppressed, the hypervisor invents these
values`, and one naming each device that refused a reading - and `ok` is simply
whether that list is empty. So `ok` can be `false` on a run that found nothing
wrong, and a monitoring check reads the EXIT CODE for the machine's health and
`ok` for whether the question was fully answered.

A refusal is also recorded against the device it came from: every controller and
every disk carries `readings_refused`, a list of `{reading, reason}` where
`reading` is the platform reader's own label for what it asked for - `smart-data`,
`identify`, `ahci-port-count` - and `reason` is what the operating system said.
An empty list is the ordinary case. This is what makes a null in `data`
readable: a counter that is absent with a refusal beside it was not measured,
and a counter that is absent with none was not published by the drive.

A run that FAILS in `--format json` answers in that format too, rather than
falling silent, so a `jq` pipeline can tell a failed run from a command that
produced no data: one object on stdout carrying `ok: false`, the `command` that
failed, and an `error` of `{type, message}`. The `type` is the exit code's own
name - `CONFIG_ERROR`, `INVALID_ARGUMENT`, `IO_ERROR`, `PERMISSION_DENIED` or
`USAGE_ERROR` - so it cannot disagree with the code the process leaves. A crash
(70) writes no envelope, and 1 is a verdict about the drives rather than an
error. The same sentence still goes to stderr for a person reading along, and a failure in
human mode puts nothing on stdout.

`lsdsk record` is the one exception, and a deliberate one: when it cannot store
the reading - a store it cannot read (`78`), a write the filesystem refused
(`13`), any other failed write (`74`) - it still answers with its own action
envelope and no `error` object. `ok` is `false`, `data` carries `recorded:
false` and the `outcome` with the store and how many drives were read, and the reason is a
sentence in `skipped`, because the command still did something: it read the
machine. The exit code is the same one the failure would leave anyway, so a
caller that reads `ok` and the code first handles `record` like everything else;
one that looks only for `error.type` sees nothing here.

`lsdsk record` says which of its outcomes happened rather than one sentence for
all of them, in `data.outcome` - `recorded`, `nothing new`, `no drive readable`,
`store not readable`, `not permitted` or `could not write` - because they mean
different things: nothing new to store, which is healthy and so reports
`ok: true` with nothing in `skipped`; no drive whose power-on hours could be read
at all, typically a run without root or Administrator; a store belonging to
another machine or one that cannot be read, which `record` keeps rather than
replaces; and a write that failed. The last three mean the record has stopped
growing, and each leaves a code - `1` when no drive could be read, `78` for a
store that cannot be read, and for a failed write `13` when the filesystem
refused permission and `74` for any other reason, the same split `snapshot`
makes - because the human form of `record` is silent by design, so a timer that
is not parsing JSON has nothing else to go on.

`lsdsk trend --format json` carries the machine's inventory like every other
section, plus `data.trend`: one entry per drive and counter that the printed
table gives a row, each `{device, counter, trend}`. `trend` holds the verdict
that row draws - `kind` (equal to `counter`), `verdict` (`first-sample`,
`too-close`, `rising`, `quiet` or `reset`), `latest`, `delta`, `span_hours`,
`per_hour` and `expected_from_lifetime`, each `null` where the table draws a
dash. The counters watched are `crc_errors`, `reallocated_sectors`,
`pending_sectors`, `uncorrectable_sectors`, `media_errors`, `error_log_entries`
and `percent_used`. A counter that has never fired gets no entry, and wear gets
one only once it is rising or past `display.wear_row_floor_percent`, so an empty
list means nothing worth a line, or nothing recorded for these drives yet. When the
counter-history store cannot be read the list is empty for a different reason,
and the run says so: `ok` is `false` and `skipped` carries the sentence naming
the store and why, so an unreadable history is never mistaken for a quiet one.
The exit code is still the machine's verdict.

`lsdsk filesystems --format json` carries the machine's inventory like every other section, and
`data.filesystems` is a list with one entry per mounted filesystem, ZFS pool or Windows volume on
an inventoried disk, each `{kind, name, other_mounts, fs_type, disks, size_bytes, used_bytes,
free_bytes, inodes_total, inodes_free, read_only, space_is_quota, free_space, readings_refused}`. `kind` is `mount`, `pool` or
`volume`; the byte and inode figures are integers, each `null` where it was not read; `free_bytes`
is the space free to an ordinary user. `space_is_quota` is `true` where a per-user quota set size,
used and free (Windows), and `free_space` then describes the whole volume rather than the quota. `free_space` is `null` where it was not read or the filesystem
type has no source for it, and otherwise `{fragmentation_percent, free_extent_count,
free_extent_bytes, largest_free_extent_bytes, histogram}`: `fragmentation_percent` is the score on
the scale `zpool list` uses (0 is free space in large pieces, 100 in small ones) or `null` if no
figure exists, then come the number, total size and largest of the free extents, and
`histogram`, the free bytes in each of 21 size classes from 512 B up. A ZFS pool carries the score,
`null` for the extent figures and an empty `histogram`. The list itself is `null` when the
filesystems were not read at all, as in a container or from a capture taken before they were, and
an empty list means they were read and none lives on an inventoried disk. A reading the system
refused is recorded in the filesystem's `readings_refused` (`statvfs` or `free-extents` for a mount,
`volume-space`, `volume-info` or `volume-bitmap` for a Windows volume) or, when it belongs to no
single filesystem, as the `skipped` line `zfs-pools: filesystems - <reason>`,
`zfs-fragmentation: filesystems - <reason>`, `zfs-pool-disks: filesystems - pool <name>: <reason>`
(a pool the ZFS listing names that no inventoried disk can be traced to) or, on Windows,
`volume: filesystems - <reason>` (a volume whose paths or disk extents could not be read, so it
could not be placed; the reason names it by its drive letter where it has one); a Windows run
without Administrator adds
`fragmentation: filesystems - needs Administrator`; the printed filesystems view and page 9 name
those run-wide refusals under the table as well. The free-extent walk is bounded, and a filesystem
past a bound is recorded as that row's `free-extents` or `volume-bitmap` refusal, its reason naming
the number: more than a million free extents (free runs, on Windows) or, on Linux, more than four
million space-map records of any kind, since `FS_IOC_GETFSMAP` lists every record and not only the
free ones. So `ok` is `false` and a missing figure is never mistaken for a quiet one. The exit code
is still the machine's verdict.

`lsdsk --no-record record` is refused at `22` rather than obeyed. On every other
command the flag means "judge the counters against the store without adding this
reading to it", which is sensible; on `record`, whose only job is to add this
reading, it leaves nothing to do. If it were obeyed, a timer that inherited the
flag from a wrapper would never record and never say so. The refusal names what to do instead, the way
`snapshot` does for a global `--replay`.

A command line the parser refuses answers the same way, as `USAGE_ERROR` and
exit `2`, and the usage block still goes to stderr unchanged. That one is read
from the command line itself, because click refuses it before any command runs
and no `--format` has been parsed yet, so `--format json` and `--format=json` are
both recognised and nothing past a bare `--` is read. The exit code does not
depend on which format was asked for: a refusal piped into a reader that walked
away leaves `2`, `13`, `22` or `78` in either mode, and only a run whose output
the reader never received answers `141`. A crash stands there too, for a
different reason: `70` says nothing about what the output contained, so a check
piping `lsdsk` into `head` or `jq` reads the crash rather than its own reader
leaving.

A section command's `1` is the whole MACHINE's verdict, not its own page's.
`lsdsk smart` reads one part of the machine and exits `1` because a drive
somewhere has a warning, which is what a monitoring wrapper watching any section
needs. Scoping the code to each page would silently stop a check on `lsdsk
health` from ever catching a link fault the topology rules found. So the page
accounts for the code instead: a section that exits non-zero ends with one line
naming how many findings it did not show and where to read them. What counts as
not shown is worked out per page, so `lsdsk disks`, which marks a row for each
drive with a problem, reports only the ones it had no row for. `topology` and
the whole-machine page draw the `PROBLEMS` block already and `findings` is the
list, so those three say nothing extra. The machine-readable form is unchanged:
its envelope carries the findings themselves.

A write that could not happen leaves `74`, never `1`. On a reporting command `1`
is the verdict that a warning or a critical was found, so a monitoring check
whose output disk filled up would otherwise page somebody about a drive fault
that does not exist. A `snapshot` or `record` whose destination refused, a
`config-deploy` or `config-generate-examples` that could not write its files, and
any command whose output is standard output, when that refused it or was closed,
all leave it (`snapshot -o <file>` needs no standard output and succeeds without
one; when standard output refuses the line reporting the capture, it leaves `74`
although the capture landed, and that line says so, naming the file);
a refusal for lack of permission stays `13`. The errno is never the exit code - a
full destination does not leave `28` - because the codes a filesystem produces
overlap the ones above and mean something else here. `74` stands even when the
reader has also gone, because it is about the destination rather than about what
a reader was shown.

`config-deploy` and `config-generate-examples` say what they did in
`data.outcome`: `written`, or `already present` when every target file already
existed and nothing was written. Both are `ok: true` with nothing in `skipped`
and exit `0`, because finding the files in place is the expected result of
running either command twice, not a failed write, which leaves `13` or `74`
instead. A caller that needs to know whether this run changed anything reads
`outcome`; `--force` overwrites.

`2` is Click's usage error and means the command line was wrong, not that a file
was missing: an unknown option, an unknown command, a missing argument and a bad
`--format` choice all produce it, alongside a `--replay` path that is not there.
