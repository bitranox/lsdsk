# Installation

[English](../INSTALL.md) | **Deutsch**

lsdsk läuft unter Linux und Windows. Auf jedem anderen System, etwa macOS, kann es nur eine Aufnahme
anzeigen, die auf einem der beiden entstanden ist (`lsdsk --replay FILE`). Zurück zur
[README](README.md).

## uv installieren oder aktualisieren

uv installiert lsdsk und das Python, das es braucht. Installieren Sie zuerst uv:

```bash
# Linux und macOS
curl -LsSf https://astral.sh/uv/install.sh | sh
```

```powershell
# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Sie haben uv schon? Dann aktualisieren Sie es:

```bash
uv self update
```

Lautet die Antwort "Self-update is only available for uv binaries installed via the standalone
installation scripts", hat eine Paketverwaltung uv installiert. Aktualisieren Sie es dann dort, zum
Beispiel mit `brew upgrade uv` oder `winget upgrade astral-sh.uv`.

## lsdsk installieren

lsdsk läuft mit Python 3.15. Sie müssen Python nicht selbst installieren, uv bringt 3.15 mit:

```bash
uv tool install --managed-python --python 3.15 --compile-bytecode --exclude-newer "7 days" --exclude-newer-package "lsdsk=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" --exclude-newer-package "pwshpy=false" --exclude-newer-package "fake-winreg=false" --exclude-newer-package "lib-registry=false" lsdsk
```

Das installiert lsdsk in eine eigene Umgebung und fügt einen Befehl hinzu, `lsdsk`. Jede der Optionen
hat ihren Grund:

- `--managed-python --python 3.15` nimmt das uv-eigene Python 3.15, gleich welches Python auf der
  Maschine ist. Ohne diese Angabe nimmt uv womöglich ein älteres Python und installiert dann eine alte
  Version von lsdsk, ohne es Ihnen zu sagen.
- `--exclude-newer "7 days"` ist eine Wartezeit. uv überspringt jede Veröffentlichung, die jünger als
  7 Tage ist, bei allen Paketen, die lsdsk braucht. So bleibt Zeit, eine gekaperte Veröffentlichung zu
  finden und zu entfernen, bevor sie bei Ihnen ankommt.
- `--exclude-newer-package "NAME=false"` nimmt lsdsk und die Pakete desselben Autors von der Wartezeit
  aus, damit ein neues lsdsk sofort verfügbar ist.
- `--compile-bytecode` kompiliert die Python-Dateien schon bei der Installation. lsdsk wird oft als
  root ausgeführt. Ohne diese Option hinterlässt root in Ihrer Installation Dateien, die Sie nicht
  löschen können, und die nächste Aktualisierung oder Deinstallation kann mit "Permission denied"
  scheitern.

Findet die Shell `lsdsk` danach nicht, führen Sie dies aus und öffnen ein neues Terminal:

```bash
uv tool update-shell
```

Prüfen Sie die Installation:

```bash
lsdsk --version
lsdsk
```

### Ohne Installation ausprobieren

```bash
uvx --managed-python --python 3.15 --exclude-newer "7 days" --exclude-newer-package "lsdsk=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" --exclude-newer-package "pwshpy=false" --exclude-newer-package "fake-winreg=false" --exclude-newer-package "lib-registry=false" lsdsk@latest
```

Das öffnet die interaktive Ansicht und lässt keinen Befehl zurück. Hängen Sie einen Befehl wie
`report` an das Ende der Zeile, um stattdessen diesen auszuführen.

## Aktualisieren

```bash
uv tool upgrade lsdsk
```

Die Python-Version und die Wartezeit, mit denen Sie installiert haben, bleiben erhalten.

In zwei Fällen reicht das nicht:

- **Es meldet "Nothing to upgrade", aber es gibt eine neuere Version.** lsdsk wurde mit einem älteren
  Python installiert. Führen Sie die [Installationszeile](INSTALL.md#lsdsk-installieren) noch einmal aus. Sie
  ersetzt die Installation.
- **Es scheitert mit "Permission denied".** Dateien in der Installation gehören root. Holen Sie sie
  sich unter Linux und macOS zurück und führen Sie die [Installationszeile](INSTALL.md#lsdsk-installieren) noch
  einmal aus:

  ```bash
  sudo chown -R "$(id -un)" "$(uv tool dir)/lsdsk"
  ```

## Was Root-Rechte braucht

lsdsk läuft ohne besondere Rechte. Topologie, Zustand der PCIe-Verbindungen, SATA-Fähigkeit und
ausgehandelte Geschwindigkeit, SAS-Linkraten, die Verbindung einer USB-Platte, Kapazität,
Controller-Firmware und NVMe-Temperatur kann unter Linux jeder Benutzer lesen. Root, oder unter
Windows Administrator, brauchen:

- SMART-Werte und Verschleiß
- die Fehlerzähler und damit `lsdsk trend` und `lsdsk record`
- PCIe-Steckplatznummern und ob ein Anschluss ein echter Steckverbinder ist
- das AHCI-Fähigkeitsregister, aus dem die Anschlussgeschwindigkeit und die Zahl der Anschlüsse eines
  SATA-Controllers kommen
- unter Linux vor Kernel 6.9: was eine USB-Platte selbst kann
- unter Windows: die Verbindungsgeschwindigkeit eines SATA-Laufwerks und wie zerstückelt der freie
  Platz eines Volumes ist

Was nicht gelesen werden konnte, erscheint als `-`, und die Ausgabe sagt, was fehlt.

Die interaktive Ansicht fragt beim Start nach diesen Rechten. Bei jedem anderen Befehl müssen Sie sie
selbst geben. Unter Linux:

```bash
sudo "$(command -v lsdsk)" report
```

Ein einfaches `sudo lsdsk` scheitert oft, weil sudo nicht in dem Ordner sucht, in den uv installiert.
Unter Windows öffnen Sie das Terminal als Administrator.

Ein geplantes `lsdsk record` gehört in die crontab von root oder in einen systemd-Timer des Systems.
Schreiben Sie dort den vollständigen Pfad hin, den `command -v lsdsk` ausgibt.

In einem LXC-Container lassen sich die meisten dieser Werte nicht lesen, auch nicht als root.

## Desktop-Verknüpfung

```bash
lsdsk install-shortcut
```

Das legt eine Desktop-Verknüpfung an, die lsdsk startet. Auch die interaktive Ansicht bietet eine an,
wenn sie an einem Terminal läuft und keine findet. Startet eine Verknüpfung lsdsk nicht mehr, führen
Sie den Befehl noch einmal aus, um sie zu ersetzen.

- **Linux:** eine `.desktop`-Datei auf dem Desktop und im Anwendungsmenü. Der Desktop-Ordner ist der,
  den `~/.config/user-dirs.dirs` nennt, auf einem deutschen Desktop zum Beispiel `~/Schreibtisch`,
  oder `~/Desktop`, wenn dort keiner genannt ist.
- **Windows:** eine `.lnk`-Datei auf dem Desktop und im Startmenü. Sie startet lsdsk als
  Administrator, Windows fragt also einmal nach, bevor lsdsk sich öffnet. Brechen Sie ab, startet
  nichts. Der Desktop ist der Ordner, den Windows für Ihr Konto nennt, auch wenn er in OneDrive liegt.
- **macOS:** eine `.command`-Datei auf dem Desktop.

lsdsk legt den Desktop-Ordner nie selbst an. Gibt es keinen, etwa auf einem Server, bietet die
interaktive Ansicht keine Verknüpfung an, und `lsdsk install-shortcut` bricht ab und nennt den Ordner,
nach dem es gesucht hat.

Ist `uvx` vorhanden, startet die Verknüpfung lsdsk mit derselben Python-Version und derselben
Wartezeit wie oben:

```bash
uvx --managed-python --python 3.15 --exclude-newer "7 days" --exclude-newer-package "lsdsk=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" --exclude-newer-package "pwshpy=false" --exclude-newer-package "fake-winreg=false" --exclude-newer-package "lib-registry=false" lsdsk@latest
```

Findet sich nur ein installiertes `lsdsk`, startet die Verknüpfung dieses.

Fehlt beides auf der Maschine, installiert `lsdsk install-shortcut --install-uv` zuerst uv mit dem
offiziellen Installer von astral.sh, in einer festen Version. Die interaktive Ansicht bietet dasselbe
an und fragt, bevor sie etwas installiert.

Soll die interaktive Ansicht keine Verknüpfung anbieten, setzen Sie
`display.offer_desktop_shortcut = false` (siehe [CONFIG.md](CONFIG.md#display---anordnung-und-farbe)).

## Deinstallieren

```bash
uv tool uninstall lsdsk
```

Die Konfiguration, der Zählerverlauf und eine Desktop-Verknüpfung bleiben dabei liegen. Wollen Sie
auch diese entfernen, sehen Sie vor dem Deinstallieren nach, wo sie sind: `lsdsk config` zeigt, aus
welcher Datei jede Einstellung kommt, und `lsdsk record --format json` nennt unter `store` die Datei
des Verlaufs. Läufe als root unter Linux führen ihren Verlauf in `/var/lib/lsdsk`. Löschen Sie die
Verknüpfung von Hand vom Desktop und aus dem Menü.
