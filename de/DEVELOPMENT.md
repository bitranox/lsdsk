# An lsdsk entwickeln

[English](../DEVELOPMENT.md) | **Deutsch**

Wie Sie einen Checkout einrichten, die Tests ausführen und veröffentlichen. Zurück
zur [README](README.md).

## Einrichten

[Installieren oder aktualisieren Sie zuerst uv](INSTALL.md#uv-installieren-oder-aktualisieren), dann:

```bash
git clone https://github.com/bitranox/lsdsk.git
cd lsdsk
uv sync --extra dev          # legt .venv mit den Entwicklungswerkzeugen an
.venv/bin/lsdsk --version    # .venv\Scripts\lsdsk.exe unter Windows
```

lsdsk braucht Python 3.15, und `uv sync` holt es, wenn es fehlt. `dev` ist ein
Extra, ein einfaches `uv sync` installiert lsdsk also ohne die Test- und
Lint-Werkzeuge.

Das Projekt zielt auf Linux und Windows. Die Testsuite läuft auch unter macOS,
und mitgelieferte Aufnahmen prüfen den Leser jeder Plattform auch auf den anderen
Plattformen.

### Die Sperrdatei

`uv.lock` legt jede Abhängigkeit, auch transitive, auf eine genaue Version und auf
die Prüfsummen ihrer Dateien fest. Die Einstellung `exclude-newer` unter
`[tool.uv]` in `pyproject.toml` hält Veröffentlichungen heraus, die jünger als
7 Tage sind. So führen Sie genau den festgelegten Stand aus:

```bash
uv sync --locked
.venv/bin/lsdsk --version
```

Das veröffentlichte Paket nennt nur Untergrenzen, die Sperrdatei schützt eine
Installation also nicht. Das tut die Wartezeit in der
[Installationszeile](INSTALL.md#lsdsk-installieren).

### Einen Checkout oder ein Wheel installieren

Um eine unveröffentlichte Version in den PATH zu legen, führen Sie dies im
Checkout aus:

```bash
uv tool install --managed-python --python 3.15 --compile-bytecode --exclude-newer "7 days" --exclude-newer-package "lsdsk=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" --exclude-newer-package "pwshpy=false" --exclude-newer-package "fake-winreg=false" --exclude-newer-package "lib-registry=false" .
```

Für eine Maschine ohne Checkout bauen Sie ein Wheel, kopieren es dorthin und geben
seinen Pfad anstelle des Punkts an:

```bash
make build                   # schreibt dist/lsdsk-<version>-py3-none-any.whl
```

## Das Bausystem

Alles läuft über [bmk](https://github.com/bitranox/bmk), das das `Makefile`
ERZEUGT. Die erste Zeile des `Makefile` lautet `# BMK MAKEFILE <version>`, und
jedes Ziel, das bmk aufruft, schreibt sie neu. Ein verändertes `Makefile` im
Arbeitsbaum nach einem `make test` ist also zu erwarten und kann bedenkenlos
committet werden.

**`make help` ist die maßgebliche Liste der Ziele.** Es liest die Zielkommentare
des Makefile selbst aus und kann daher nicht im Widerspruch zu dem stehen, was
tatsächlich läuft. Dieses Dokument wiederholt sie bewusst nicht: eine von Hand
kopierte Liste veraltet in dem Moment, in dem bmk die Datei neu erzeugt.

Die gebräuchlichsten:

| Befehl                 | Was es tut                                                                          |
|------------------------|-------------------------------------------------------------------------------------|
| `make test`            | Die Prüfkette: Formatierung, Lint, Typprüfung, Import-Verträge, Sicherheit, pytest  |
| `make testintegration` | Nur die als `integration` markierten Tests, die echte Maschinen brauchen            |
| `make test-all`        | pytest und pyright auf jeder deklarierten Python-Version, nicht die ganze Prüfkette |
| `make run`             | Die CLI über bmk ausführen                                                          |
| `make build`           | Wheel und sdist nach `dist/` bauen                                                  |
| `make push`            | Die Prüfkette laufen lassen, dann committen und pushen                              |
| `make release`         | Taggen und veröffentlichen                                                          |

Den Rest zeigt `make help`, und die Optionen eines Befehls `bmk <befehl> --help`.

## Tests

```bash
make test                    # die Prüfkette
.venv/bin/python -m pytest tests/ -q          # nur pytest, schneller beim Arbeiten
.venv/bin/python -m pytest tests/ -q -k trend # ein Bereich
```

`make test` ist die Prüfkette vor dem Push. Sie ist eine echte Obermenge jeder
Teilmenge, die Sie von Hand laufen lassen könnten: ein grünes `ruff` plus ein
grünes `pytest` ist also nicht dasselbe Signal.

### Marker

| Marker                                              | Bedeutung                                                     |
|-----------------------------------------------------|---------------------------------------------------------------|
| `os_agnostic`                                       | Läuft überall                                                 |
| `os_posix` / `os_linux` / `os_macos` / `os_windows` | Wird sonst übersprungen, verdrahtet in `tests/conftest.py`    |
| `integration`                                       | Braucht externe Maschinen; aus `make test` ausgeschlossen     |
| `local_only`                                        | Braucht die Maschinen dieses Entwicklers; läuft nie in der CI |

Ein Marker überspringt nur deshalb etwas, weil `tests/conftest.py` ihn
verdrahtet. Ihn in `pyproject.toml` einzutragen bringt die Warnung über
unbekannte Marker zum Schweigen und überspringt nichts.

### Tests auf echter Hardware

`tests/e2e/` schickt eine Sonde über ssh auf echte Maschinen und prüft den
Vertrag dort. Eine abgespielte Aufnahme beweist die Dekoder und die Bauer; den
Leser der Plattform kann sie nicht beweisen, denn eine Aufnahme enthält bereits
das, was der Leser zu holen vermochte.

Sie brauchen Maschinen, die Hostliste steht daher in `.env`, die nie committet
wird:

```bash
LSDSK_E2E_HOSTS="server-a:root:linux,workstation-b:admin:windows"
```

Das Format steht in `.env.example`. Ohne sie überspringen die Tests und sagen
es. Jeder Lauf berichtet, was er berührt hat, sowohl in der Zusammenfassung im
Terminal als auch in `e2e-coverage.json`, denn `make testintegration` gibt nur
den Ergebnisumschlag von bmk aus, und ein Durchgang über null Maschinen sähe
sonst genauso aus wie ein vollständiger.

### Fixtures

`tests/fixtures/hw/*.json` sind Aufnahmen echter Maschinen, erzeugt vom
produktiven Leser, in denen die Seriennummern der Laufwerke und die
Maschinennamen durch erfundene ersetzt sind, damit das Repository nicht
veröffentlicht, um welche physischen Geräte es sich handelt. Modelle,
Firmwarestände und jede Messung sind wie aufgenommen.

Jede ist danach benannt, was sie enthält, und nicht danach, woher sie kommt; ein
Test, der eine nennt, sagt damit, was er prüft: `linux-sas-hba`,
`linux-nvme-board`, `linux-minimal`, `linux-usb-ehci`, `linux-zfs-filesystems`,
`linux-ext4-xfs-filesystems`, `linux-btrfs-raid1-zoned-xfs`, `windows-ahci`,
`windows-usb-uas`, `windows-chipset-switch`, `windows-storage-spaces`.
`linux-sas-hba-later` ist dieselbe Aufnahme zu einem späteren Zeitpunkt, und die
beiden teilen sich absichtlich einen Hostnamen, weil die Verlaufstests ihn
brauchen: der Speicher weigert sich, zwei Maschinen zu vermischen.

Auffrischen oder neu anlegen:

```bash
lsdsk snapshot -o /tmp/capture.json
```

Dann umbenennen, das Feld `hostname` neu schreiben und die Seriennummern
ersetzen, bevor Sie committen. Eine Aufnahme hält dieselbe Seriennummer an bis
zu elf Stellen fest, darunter zwei, die sie vor jeder Textsuche verbergen: die
NVMe-Subsystem-NQN bettet sie in eine Namenszeichenkette ein, und das `wwid` in
sysfs bettet sie als Hex ein. Nur das JSON-Feld zu säubern, oder nur die
Stellen, die man sieht, lässt die echte eingebettet zurück und bringt die
Fixture in Widerspruch zu sich selbst.

Statt nach einer Liste zu arbeiten, führen Sie
`pytest tests/test_fixture_serials.py` aus: es dekodiert jede Stelle und schlägt
fehl unter Nennung jeder einzelnen, deren Seriennummer von dem abweicht, was das
Werkzeug für dieses Laufwerk meldet. Das ist die Prüfung, die vor dem Committen
einer Aufnahme bestanden sein muss.

Die WWN eines Laufwerks kennzeichnet es so sicher wie seine Seriennummer. In einer
Windows-Aufnahme behalten Sie das NAA-Nibble und die OUI der IDENTIFY-WWN (Wörter
108-111) und setzen ihre herstellerspezifischen Bits auf null, an jeder Stelle,
die sie trägt; derselbe Test weist eine Windows-Fixture zurück, die noch eine
echte veröffentlicht.

Prüfen Sie auf Bereiche statt auf genaue Werte, wo sich etwas von selbst ändert:
Betriebsstunden und Verschleiß steigen nur, und eine genaue Zusicherung geht
beim nächsten Neuaufnehmen einer Fixture kaputt.

## Codequalität

Die Schichtgrenzen werden durch import-linter-Verträge in `pyproject.toml`
durchgesetzt, `lint-imports` prüft sie. Die Typprüfung ist pyright im
strict-Modus, und Typlücken von Drittbibliotheken werden mit typisierten Fassaden
geschlossen statt mit Unterdrückungen: siehe `adapters/cli/typed_click.py` und
`adapters/tui/typed_table.py`.

`make test` führt `pip-audit` aus. Ein Befund wird behandelt, indem die
Mindestversion der betroffenen Abhängigkeit in `pyproject.toml` angehoben wird,
in `[project].dependencies` oder im dev-Extra, je nachdem, wo sie liegt, mit der
CVE als Kommentar daneben.

## CI und Veröffentlichung

Die Workflows liegen in `.github/workflows/` und werden von einer externen
Vorlage verwaltet. **Bearbeiten Sie sie nicht in diesem Repository**; ändern Sie
sie in der Vorlage und verteilen Sie sie neu.

| Workflow                     | Wann                                   |
|------------------------------|----------------------------------------|
| `default_cicd_public.yml`    | Jede Nacht und von Hand                |
| `default_release_public.yml` | Beim Push eines `v*`-Tags und von Hand |
| `codeql.yml`                 | Jede Woche und von Hand                |

Ein Push oder ein Pull Request startet keinen CI-Lauf, es entscheidet also
`make test` auf Ihrer Maschine. Der Workflow zum Veröffentlichen baut und
veröffentlicht nur. Er führt keine Tests aus.

Veröffentlicht wird über bmk (`make release` / `make ship`), das `vX.Y.Z` an der
Version taggt, die bereits in `pyproject.toml` steht, und das Tag pusht. Das Tag
startet den Workflow zum Veröffentlichen, der das Paket auf PyPI veröffentlicht.
Keiner der beiden Befehle hebt die Version an: das tun `make bump-patch`, `make
bump-minor` und `make bump-major`. Heben Sie sie nicht an, wenn die Version in
`pyproject.toml` noch nicht veröffentlicht ist, sonst wird diese Version
übersprungen.

Der Workflow authentifiziert sich nur über einen Trusted Publisher bei PyPI, mit
seiner OIDC-Identität. Er bricht vor dem Hochladen ab, wenn es ein Secret
`PYPI_API_TOKEN` gibt.

Die Version steht in `pyproject.toml` und wird in `__init__conf__.py` und
`.claude-plugin/plugin.json` gespiegelt; `tests/test_metadata_sync.py` schlägt
fehl, sobald eine der Kopien abweicht.

## Dieses Repository ist auch ein Marktplatz für Claude Code

Es liefert den Skill unter `skills/lsdsk/` mit. Heben Sie `version` in
`.claude-plugin/plugin.json` bei jeder ausgelieferten Änderung an, sonst holen
bestehende Installationen nie neu. `skills/lsdsk/SKILL.md` wird ausschließlich
über das Verfahren `bitranox:meta-skill-writer` bearbeitet; eine Absicherung
erzwingt das.
