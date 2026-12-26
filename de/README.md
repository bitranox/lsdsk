# lsdsk

<img src="https://raw.githubusercontent.com/bitranox/lsdsk/main/src/lsdsk/assets/icon/lsdsk-256.png" alt="lsdsk-Logo: eine Festplattenscheibe, durchzogen von einer Herzschlaglinie" width="128" align="right">

[English](../README.md) | **Deutsch**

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

Zehn Laufwerke, drei Controller, dazwischen ein Chipsatz und eine Riserkarte auf dem Weg zur CPU.
Die Maschine startet einwandfrei, und nichts an ihr sagt Ihnen, dass eine Karte im x8-Steckplatz nur
mit x1 läuft, dass sich zwei SSDs eine Verbindung teilen oder dass der freie Anschluss, den Sie
gerade belegen wollten, an einer schon ausgelasteten Anbindung hängt. So ein Mangel kann jahrelang
bestehen, und oft ist er leicht zu beheben.

Die Werte, an denen man ihn erkennen würde, stehen verstreut in Systemdateien, in Abfragen an die
Laufwerke und im Mainboard-Handbuch. lsdsk sammelt sie an einer Stelle, stellt jeden neben den Wert,
der es hätte sein sollen, und sagt Ihnen, wo Sie handeln müssen und was Sie in Ruhe lassen können.
Es läuft unter Linux und Windows. [Mehr dazu, warum es lsdsk gibt](https://github.com/bitranox/lsdsk/blob/main/de/WHY.md).

Das c't Magazin hat lsdsk am 17. September 2026 vorgestellt:
[Kommandozeilentool lsdsk: Performance-Engpässe bei SSDs und Controllern finden](https://www.heise.de/ratgeber/Kommandozeilentool-lsdsk-Performance-Engpaesse-bei-SSDs-und-Controllern-finden-11440011.html).

![Die interaktive Ansicht von lsdsk: neun Seiten, die wechselnde Baumdichte, die Detailtafel und eine Tabelle, die verschoben wird](https://raw.githubusercontent.com/bitranox/lsdsk/main/docs/media/lsdsk-demo.gif)

## Wofür Sie lsdsk nutzen können

- Herausfinden, warum ein Laufwerk langsam ist: [vergleichen, was Anschluss, Laufwerk und Verbindung können](https://github.com/bitranox/lsdsk/blob/main/de/WHY.md).
- Ein schlechtes Kabel von einem sterbenden Laufwerk unterscheiden, mit [Beleg und Abhilfe zu jedem Befund](https://github.com/bitranox/lsdsk/blob/main/de/FINDINGS.md#was-es-findet).
- Eine Aufrüstung planen: sehen, [welcher Steckplatz oder Anschluss frei ist und wie viel Bandbreite er hat](https://github.com/bitranox/lsdsk/blob/main/de/FINDINGS.md#wo-könnte-diese-karte-hin).
- Vor dem Ziehen einer Platte prüfen, wofür sie gebraucht wird: [Startplatte, Einhängepunkte, Laufwerksbuchstaben, ZFS, LVM, RAID oder Verschlüsselung](https://github.com/bitranox/lsdsk/blob/main/de/FINDINGS.md#was-eine-platte-nutzt-und-was-not-mounted-bedeutet).
- Sehen, ob ein Fehlerzähler noch steigt, indem Sie ihn [regelmäßig per Timer aufzeichnen](https://github.com/bitranox/lsdsk/blob/main/de/FINDINGS.md#eine-zahl-ist-keine-rate).
- Einen Server mit einem Überwachungssystem beobachten, über [Exit-Codes und JSON-Ausgabe](https://github.com/bitranox/lsdsk/blob/main/de/COMMANDS.md).
- Eine Maschine ansehen, auf der Sie sich nicht anmelden können: [dort eine Aufnahme machen lassen und sie hier abspielen](https://github.com/bitranox/lsdsk/blob/main/de/COMMANDS.md#befehle).

## Was es tut

- Es ordnet jedes Laufwerk, auch USB-Laufwerke, unter seinem Controller und seinem PCIe- oder USB-Pfad ein.
- Es zeigt, welche Geschwindigkeit jede Verbindung kann und mit welcher sie läuft.
- Es liest SMART-Werte, Verschleiß, Temperatur und Fehlerzähler und zeigt, wie voll jedes Dateisystem ist.
- Es hat eine [interaktive Ansicht mit neun Seiten](https://github.com/bitranox/lsdsk/blob/main/de/PAGES.md), einen
  [gedruckten Bericht](https://github.com/bitranox/lsdsk/blob/main/de/REPORT.md) und für jedes Thema einen Befehl.
- Es liest nur. Nichts, was es an ein Laufwerk oder einen Controller schickt, ändert dort etwas.
- Es braucht weder `smartctl` noch `nvme` oder `lspci` und öffnet keine Netzwerkverbindung, außer Sie
  schalten eine von [zwei Ausnahmen](https://github.com/bitranox/lsdsk/blob/main/de/SECURITY.md#unterprozesse-und-netzzugriff) ein.
- Ohne root oder Administrator läuft es auch, aber dann
  [fehlen SMART-Werte, Fehlerzähler und einige Angaben zu den Anschlüssen](https://github.com/bitranox/lsdsk/blob/main/de/INSTALL.md#was-root-rechte-braucht).
  Die interaktive Ansicht fragt beim Start nach diesen Rechten.
- In einem LXC-Container kann es diese Werte nicht lesen, auch nicht als root.

## Schnellstart

[Installieren oder aktualisieren Sie zuerst uv](https://github.com/bitranox/lsdsk/blob/main/de/INSTALL.md#uv-installieren-oder-aktualisieren).
lsdsk läuft mit Python 3.15, und uv bringt es mit.

```bash
uv tool install --managed-python --python 3.15 --compile-bytecode --exclude-newer "7 days" --exclude-newer-package "lsdsk=false" --exclude-newer-package "lib-cli-exit-tools=false" --exclude-newer-package "lib-layered-config=false" --exclude-newer-package "lib-log-rich=false" --exclude-newer-package "pwshpy=false" --exclude-newer-package "fake-winreg=false" --exclude-newer-package "lib-registry=false" lsdsk
```

Die langen Optionen halten jedes Paket fern, das jünger als 7 Tage ist, ausgenommen die eigenen von
lsdsk. [Die Installationsseite](https://github.com/bitranox/lsdsk/blob/main/de/INSTALL.md#lsdsk-installieren) erklärt jede einzelne.

```bash
lsdsk          # die interaktive Ansicht
lsdsk report   # alles als Text auf einer Seite
```

Der Bericht beginnt mit dem, was nicht stimmt. So sieht der Anfang bei einem Speicherserver aus:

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

## Skill für Claude Code

lsdsk bringt einen Skill für Claude Code mit. Damit kann Claude die Ausgabe lesen, sie erklären und
sagen, bei welchen Befunden Sie handeln müssen. Das geht auch mit einer JSON-Datei von einer anderen
Maschine, auf dem Server muss also kein Agent laufen.

```
# in claude code
/plugin marketplace add bitranox/lsdsk
/plugin install lsdsk@lsdsk
```

## Dokumentation

- [Installation](https://github.com/bitranox/lsdsk/blob/main/de/INSTALL.md): installieren, aktualisieren und entfernen, die Desktop-Verknüpfung, was Root-Rechte braucht
- [Die neun Seiten](https://github.com/bitranox/lsdsk/blob/main/de/PAGES.md): die interaktive Ansicht und ihre Tasten
- [Der Bericht](https://github.com/bitranox/lsdsk/blob/main/de/REPORT.md): die gedruckte Seite, Abschnitt für Abschnitt
- [Befehle](https://github.com/bitranox/lsdsk/blob/main/de/COMMANDS.md): jeder Befehl und jede Option, JSON-Ausgabe, Exit-Codes
- [Befunde](https://github.com/bitranox/lsdsk/blob/main/de/FINDINGS.md): was lsdsk meldet und welchen Beleg jeder Befund braucht
- [Konfiguration](https://github.com/bitranox/lsdsk/blob/main/de/CONFIG.md): jede Einstellung und wohin sie gehört
- [Warum es lsdsk gibt](https://github.com/bitranox/lsdsk/blob/main/de/WHY.md): das Problem, für das es geschrieben wurde
- [Sicherheit](https://github.com/bitranox/lsdsk/blob/main/de/SECURITY.md): eine Sicherheitslücke melden, Netzzugriff und Unterprozesse
- [Changelog](https://github.com/bitranox/lsdsk/blob/main/CHANGELOG.md): was sich in jeder Version geändert hat (Englisch)
- [KI-Transparenz](https://github.com/bitranox/lsdsk/blob/main/de/ai-transparency.md): wo KI eingesetzt wurde und was geprüft ist
- [Haltung zu KI](https://github.com/bitranox/lsdsk/blob/main/de/ai-stance.md): warum das Projekt so arbeitet
- [Beitragen](https://github.com/bitranox/lsdsk/blob/main/de/CONTRIBUTING.md): wie Sie eine Änderung vorschlagen und welche Hardware in den Tests fehlt
- [Entwicklung](https://github.com/bitranox/lsdsk/blob/main/de/DEVELOPMENT.md): einen Checkout einrichten, die Tests ausführen, veröffentlichen
- [Modulreferenz](https://github.com/bitranox/lsdsk/blob/main/docs/systemdesign/module_reference.md): die Architektur und jedes Modul (Englisch)

Den Code erkunden: [Architekturdiagramm](https://gitdiagram.com/bitranox/lsdsk) (GitDiagram), [Fragen dazu stellen](https://deepwiki.com/bitranox/lsdsk) (DeepWiki). Beide stammen von der KI anderer Anbieter und können Fehler enthalten.

## Lizenz

[MIT](https://github.com/bitranox/lsdsk/blob/main/LICENSE). lsdsk enthält eine gekürzte Kopie der PCI-ID-Datenbank (`pci.ids.gz`) des PCI ID
Project, die unter der 3-Klausel-BSD-Lizenz steht. Siehe [NOTICE](https://github.com/bitranox/lsdsk/blob/main/NOTICE).
