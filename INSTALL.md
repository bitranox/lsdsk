# Installing lsdsk

**English** | [Deutsch](de/INSTALL.md)

lsdsk runs on Linux and Windows. On any other system, such as macOS, it can only show a snapshot
taken on one of those two (`lsdsk --replay FILE`). Back to the [README](README.md).

## Install or update uv

uv installs lsdsk and the Python it needs. Install it first:

```bash
# Linux and macOS
curl -LsSf https://astral.sh/uv/install.sh | sh
```

```powershell
# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

You already have uv? Update it:

```bash
uv self update
```

If that answers "Self-update is only available for uv binaries installed via the standalone
installation scripts", a package manager installed uv. Update it there, for example with
`brew upgrade uv` or `winget upgrade astral-sh.uv`.

## Install lsdsk

lsdsk runs on Python 3.15. You do not need to install Python yourself, uv brings 3.15 along:

```bash
uv tool install --managed-python --python 3.15 --compile-bytecode --exclude-newer "7 days" --exclude-newer-package "lsdsk=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" --exclude-newer-package "pwshpy=false" --exclude-newer-package "fake-winreg=false" --exclude-newer-package "lib-registry=false" lsdsk
```

This installs lsdsk in an environment of its own and adds one command, `lsdsk`. The options are
there for a reason:

- `--managed-python --python 3.15` takes uv's own Python 3.15, whatever Python the machine has.
  Without it, uv may pick an older Python and then install an old release of lsdsk without telling
  you.
- `--exclude-newer "7 days"` is a cooldown. uv skips every release younger than 7 days, for all
  packages lsdsk needs. That leaves time to find and remove a hijacked release before it reaches
  you.
- `--exclude-newer-package "NAME=false"` exempts lsdsk and the packages of the same author from the
  cooldown, so a new lsdsk is available at once.
- `--compile-bytecode` compiles the Python files during the installation. lsdsk is often run as
  root. Without this option, root leaves files in your installation that you cannot delete, and the
  next update or removal can fail with "Permission denied".

If the shell does not find `lsdsk` afterwards, run this and open a new terminal:

```bash
uv tool update-shell
```

Check the installation:

```bash
lsdsk --version
lsdsk
```

### Try it without installing

```bash
uvx --managed-python --python 3.15 --exclude-newer "7 days" --exclude-newer-package "lsdsk=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" --exclude-newer-package "pwshpy=false" --exclude-newer-package "fake-winreg=false" --exclude-newer-package "lib-registry=false" lsdsk@latest
```

This opens the interactive view and leaves no command behind. Put a command such as `report` at the
end of the line to run that instead.

## Update

```bash
uv tool upgrade lsdsk
```

The Python version and the cooldown you installed with are kept.

Two cases need more than that:

- **It says "Nothing to upgrade", but there is a newer release.** lsdsk was installed with an older
  Python. Run the [install line](#install-lsdsk) again. It replaces the installation.
- **It fails with "Permission denied".** Files in the installation belong to root. On Linux and
  macOS, take them back and run the [install line](#install-lsdsk) again:

  ```bash
  sudo chown -R "$(id -un)" "$(uv tool dir)/lsdsk"
  ```

## What needs root

lsdsk runs without special rights. Topology, PCIe link state, SATA capability and negotiated speed,
SAS link rates, a USB disk's link, capacity, controller firmware and NVMe temperature can be read by
any user on Linux. These need root, or Administrator on Windows:

- SMART values and wear
- the error counters, and with them `lsdsk trend` and `lsdsk record`
- PCIe slot numbers, and whether a port is a real connector
- the AHCI capability register, which gives a SATA controller's port speed and number of ports
- on Linux before kernel 6.9, what a USB disk itself can do
- on Windows, a SATA drive's link speed and how scattered a volume's free space is

What could not be read is shown as `-`, and the output says what is missing.

The interactive view asks for these rights when it starts. For every other command, give them
yourself. On Linux and macOS:

```bash
sudo "$(command -v lsdsk)" report
```

A plain `sudo lsdsk` often fails, because sudo does not look in the folder uv installs to. On
Windows, open the terminal as Administrator.

A scheduled `lsdsk record` belongs in root's crontab or in a systemd timer of the system. Write the
full path that `command -v lsdsk` prints.

In an LXC container most of these values cannot be read, not even as root.

## Desktop shortcut

```bash
lsdsk install-shortcut
```

This creates a desktop shortcut that starts lsdsk. The interactive view also offers one when it runs
at a terminal and finds none. Run the command again to replace a shortcut that no longer starts
lsdsk.

- **Linux:** a `.desktop` file on the desktop and in the application menu. The desktop folder is the
  one named in `~/.config/user-dirs.dirs`, for example `~/Schreibtisch` on a German desktop, or
  `~/Desktop` if none is named there.
- **Windows:** a `.lnk` file on the desktop and in the Start menu. It starts lsdsk as Administrator,
  so Windows asks once before lsdsk opens. If you cancel, nothing starts. The desktop is the folder
  Windows names for your account, also when it is in OneDrive.
- **macOS:** a `.command` file on the desktop.

lsdsk never creates the desktop folder. Without one, for example on a server, the interactive view
offers no shortcut, and `lsdsk install-shortcut` stops and names the folder it looked for.

If `uvx` is available, the shortcut starts lsdsk with the same Python version and the same cooldown
as above:

```bash
uvx --managed-python --python 3.15 --exclude-newer "7 days" --exclude-newer-package "lsdsk=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" --exclude-newer-package "pwshpy=false" --exclude-newer-package "fake-winreg=false" --exclude-newer-package "lib-registry=false" lsdsk@latest
```

If only an installed `lsdsk` is found, the shortcut starts that.

If the machine has neither, `lsdsk install-shortcut --install-uv` first installs uv with the
official astral.sh installer, in a fixed version. The interactive view offers the same and asks
before it installs anything.

To stop the interactive view from offering a shortcut, set `display.offer_desktop_shortcut = false`
(see [CONFIG.md](CONFIG.md#display---layout-and-colour)).

## Uninstall

```bash
uv tool uninstall lsdsk
```

This leaves the configuration, the counter history and a desktop shortcut in place. To remove them
too, look up where they are before you uninstall: `lsdsk config` shows the file each setting comes
from, and `lsdsk record --format json` names the history file under `store`. Runs as root on Linux
keep their history in `/var/lib/lsdsk`. Delete the shortcut from the desktop and from the menu by
hand.
