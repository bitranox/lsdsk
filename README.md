# lsdsk

<img src="https://raw.githubusercontent.com/bitranox/lsdsk/main/src/lsdsk/assets/icon/lsdsk-256.png" alt="lsdsk logo: a disk platter crossed by a heartbeat line" width="128" align="right">

**English** | [Deutsch](https://github.com/bitranox/lsdsk/blob/main/de/README.md)

<!-- Badges -->
[![CI](https://github.com/bitranox/lsdsk/actions/workflows/default_cicd_public.yml/badge.svg)](https://github.com/bitranox/lsdsk/actions/workflows/default_cicd_public.yml)
[![CodeQL](https://github.com/bitranox/lsdsk/actions/workflows/codeql.yml/badge.svg)](https://github.com/bitranox/lsdsk/actions/workflows/codeql.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/bitranox/lsdsk/blob/main/LICENSE)
[![Open in Codespaces](https://img.shields.io/badge/Codespaces-Open-blue?logo=github&logoColor=white&style=flat-square)](https://codespaces.new/bitranox/lsdsk?quickstart=1)
[![PyPI](https://img.shields.io/pypi/v/lsdsk.svg)](https://pypi.org/project/lsdsk/)
[![PyPI - Downloads](https://img.shields.io/pypi/dm/lsdsk.svg)](https://pypi.org/project/lsdsk/)
[![Code Style: Ruff](https://img.shields.io/badge/Code%20Style-Ruff-46A3FF?logo=ruff&labelColor=000)](https://docs.astral.sh/ruff/)
[![codecov](https://codecov.io/gh/bitranox/lsdsk/branch/main/graph/badge.svg)](https://app.codecov.io/gh/bitranox/lsdsk/tree/main)
[![Maintainability](https://qlty.sh/gh/bitranox/projects/lsdsk/maintainability.svg)](https://qlty.sh/gh/bitranox/projects/lsdsk)
[![security: bandit](https://img.shields.io/badge/security-bandit-yellow.svg)](https://github.com/PyCQA/bandit)
[![Ask DeepWiki](https://img.shields.io/badge/Ask-DeepWiki-blue.svg)](https://deepwiki.com/bitranox/lsdsk)

Ten drives, three controllers, a chipset and a riser between them and the CPU. The machine boots
fine, and nothing on it tells you that one card runs at x1 in an x8 slot, that two SSDs share a
link, or that the free port you were about to fill hangs off an uplink that is already full. Such a
shortfall can stay for years, and it is often easy to fix.

The numbers that would show it are spread over system files, drive queries and the mainboard manual.
lsdsk collects them in one place, puts each one next to what it should have been, and tells you what
to act on and what to leave alone. It runs on Linux and Windows. [More on why it
exists](https://github.com/bitranox/lsdsk/blob/main/WHY.md).

c't Magazin covered it on 17 September 2026, in German:
[Kommandozeilentool lsdsk: Performance-Engpässe bei SSDs und Controllern finden](https://www.heise.de/ratgeber/Kommandozeilentool-lsdsk-Performance-Engpaesse-bei-SSDs-und-Controllern-finden-11440011.html).

![The lsdsk interactive view: nine pages, the tree density cycling, the detail panel, and a table being scrolled](https://raw.githubusercontent.com/bitranox/lsdsk/main/docs/media/lsdsk-demo.gif)

## What you can use it for

- Find out why a drive is slow: [compare what the port, the drive and the link can do](https://github.com/bitranox/lsdsk/blob/main/WHY.md).
- Tell a bad cable from a dying drive, with [the evidence and the remedy for each finding](https://github.com/bitranox/lsdsk/blob/main/FINDINGS.md#what-it-finds).
- Plan an upgrade: see [which slot or port is free and how much bandwidth it has](https://github.com/bitranox/lsdsk/blob/main/FINDINGS.md#where-could-this-card-go).
- Check what a disk is used for before you pull it: [boot disk, mount points, drive letters, ZFS, LVM, RAID or encryption](https://github.com/bitranox/lsdsk/blob/main/FINDINGS.md#what-uses-a-disk-and-what-not-mounted-means).
- See whether an error counter is still climbing, by [recording it on a timer](https://github.com/bitranox/lsdsk/blob/main/FINDINGS.md#a-number-is-not-a-rate).
- Watch a server from a monitoring system, with [exit codes and JSON output](https://github.com/bitranox/lsdsk/blob/main/COMMANDS.md).
- Look at a machine you cannot log in to: [have a snapshot taken there and replay it here](https://github.com/bitranox/lsdsk/blob/main/COMMANDS.md#commands).

## What it does

- It groups every drive, USB drives included, under its controller and its PCIe or USB path.
- It shows the speed each link can do and the speed it runs at.
- It reads SMART values, wear, temperature and error counters, and shows how full each filesystem is.
- It has an [interactive view with nine pages](https://github.com/bitranox/lsdsk/blob/main/PAGES.md), a
  [printed report](https://github.com/bitranox/lsdsk/blob/main/REPORT.md) and a command for each topic.
- It only reads. Nothing it sends to a drive or a controller changes anything there.
- It needs no `smartctl`, `nvme` or `lspci`. It opens a network connection
  [only when you want it to](https://github.com/bitranox/lsdsk/blob/main/SECURITY.md#subprocess-and-network-surface):
  to send its log to a Graylog server, or to install uv.
- Without root or Administrator it still runs, but
  [SMART values, error counters and some port details are missing](https://github.com/bitranox/lsdsk/blob/main/INSTALL.md#what-needs-root).
  The interactive view asks for these rights when it starts.
- Inside an LXC container it cannot read most of these values, not even as root.

## Quick start

[Install or update uv](https://github.com/bitranox/lsdsk/blob/main/INSTALL.md#install-or-update-uv) first. lsdsk runs on Python 3.15, and uv
brings that along.

```bash
uv tool install --managed-python --python 3.15 --compile-bytecode --exclude-newer "7 days" --exclude-newer-package "lsdsk=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" --exclude-newer-package "pwshpy=false" --exclude-newer-package "fake-winreg=false" --exclude-newer-package "lib-registry=false" lsdsk
```

The long options keep every package out that is younger than 7 days, except lsdsk's own.
[The installation page](https://github.com/bitranox/lsdsk/blob/main/INSTALL.md#install-lsdsk) explains each one.

```bash
lsdsk          # the interactive view
lsdsk report   # everything as text on one page
```

The report starts with what is wrong. This is the top of one from a storage server:

```
lsdsk <version>  linux-sas-hba   19 disks on 5 controllers

    PROBLEMS      7 warning   7 hint
 !  /dev/nvme0n1  SAMSUNG MZVPV512HDGL-00000 logged 2 media errors
 !  /dev/sdc      Samsung SSD 870 EVO 4TB has 99345 interface CRC errors
 !  /dev/sdd      Samsung SSD 870 EVO 4TB has 2179485 interface CRC errors
 !  /dev/sde      Samsung SSD 870 EVO 500GB has 430 interface CRC errors
 !  /dev/sdj      Samsung SSD 870 EVO 4TB has 462640 interface CRC errors
 !  /dev/sdl      Hitachi HDS722020ALA330 has 4 reallocated sectors
                  and 8 more, run `lsdsk findings`
```

## Claude Code skill

lsdsk comes with a skill for Claude Code. With it, Claude can read the output, explain it and say
which findings need action. It also works on a JSON file from another machine, so no agent has to run
on the server.

```
# in claude code
/plugin marketplace add bitranox/lsdsk
/plugin install lsdsk@lsdsk
```

## Documentation

- [Installation](https://github.com/bitranox/lsdsk/blob/main/INSTALL.md): install, update and remove it, the desktop shortcut, what needs root
- [The nine pages](https://github.com/bitranox/lsdsk/blob/main/PAGES.md): the interactive view and its keys
- [The report](https://github.com/bitranox/lsdsk/blob/main/REPORT.md): the printed page, section by section
- [Commands](https://github.com/bitranox/lsdsk/blob/main/COMMANDS.md): every command and option, JSON output, exit codes
- [Findings](https://github.com/bitranox/lsdsk/blob/main/FINDINGS.md): what it reports, and what evidence each finding needs
- [Configuration](https://github.com/bitranox/lsdsk/blob/main/CONFIG.md): every setting and where to put it
- [Why lsdsk](https://github.com/bitranox/lsdsk/blob/main/WHY.md): the problem it was written for
- [Security](https://github.com/bitranox/lsdsk/blob/main/SECURITY.md): report a vulnerability, network and subprocess use
- [Changelog](https://github.com/bitranox/lsdsk/blob/main/CHANGELOG.md): what changed in each version
- [AI transparency](https://github.com/bitranox/lsdsk/blob/main/ai-transparency.md): where AI was used and what was checked
- [AI stance](https://github.com/bitranox/lsdsk/blob/main/ai-stance.md): why the project works this way
- [Contributing](https://github.com/bitranox/lsdsk/blob/main/CONTRIBUTING.md): how to propose a change, and which hardware is missing from the tests
- [Development](https://github.com/bitranox/lsdsk/blob/main/DEVELOPMENT.md): set up a checkout, run the tests, release
- [Module reference](https://github.com/bitranox/lsdsk/blob/main/docs/systemdesign/module_reference.md): the architecture and every module

Explore the code: [architecture diagram](https://gitdiagram.com/bitranox/lsdsk) (GitDiagram), [ask questions about it](https://deepwiki.com/bitranox/lsdsk) (DeepWiki). Both are made by AI of third parties and may contain errors.

## License

[MIT](https://github.com/bitranox/lsdsk/blob/main/LICENSE). lsdsk ships a shortened copy of the PCI ID database (`pci.ids.gz`) from the PCI ID
Project, under the 3-clause BSD License. See [NOTICE](https://github.com/bitranox/lsdsk/blob/main/NOTICE).
