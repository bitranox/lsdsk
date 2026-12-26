# Leitfaden für Beiträge

[English](../CONTRIBUTING.md) | **Deutsch**

Danke, dass Sie **lsdsk** verbessern helfen. Die folgenden Abschnitte fassen den
täglichen Ablauf zusammen, zeigen, was die Automatisierung des Repositories von
selbst tut, und nennen die Prüfungen, die vor einer Übernahme bestehen müssen.

## 1. Der Ablauf im Überblick

1. Forken und abzweigen. Nehmen Sie kurze Branch-Namen im Imperativ
   (`feature/cli-extension`, `fix/codecov-token`).
2. Eng gefasste Commits anlegen. Halten Sie unzusammenhängende Umbauten aus derselben
   Änderung heraus.
3. Vor dem Push lokal `make test` laufen lassen, siehe
   [Commits und Pushes](CONTRIBUTING.md#2-commits-und-pushes). Ein Pull Request startet keinen
   CI-Lauf, diese Prüfung ist also die, die zählt.
4. Dokumentation und Changelog-Einträge nachziehen, soweit die Änderung sie
   betrifft.
5. Einen Pull Request öffnen und die zugehörigen Issues nennen.

## 2. Commits und Pushes

- Commit-Nachrichten stehen im Imperativ (`Add rich handler`,
  `Fix CLI exit codes`).
- `make test` führt die gesamte Lint-, Typ- und Testkette aus und schreibt dabei
  in den Arbeitsbaum: es erzeugt das `Makefile` neu, wendet Formatierer und
  Korrekturen von Ruff an und hebt Mindestversionen in `pyproject.toml` an.
  Sehen Sie diese Änderungen durch, statt anzunehmen, ein sauberer Lauf habe
  nichts hinterlassen, und legen Sie die Commits selbst an, bevor Sie pushen
  oder Coverage-Artefakte hochladen.
- `make push` committet immer vor dem Push. Interaktiv fragt es nach einer
  Nachricht, beachtet `MSG="..."`, wenn angegeben (das Makefile reicht es als
  `BMK_COMMIT_MESSAGE` weiter), und legt einen leeren Commit an, wenn nichts
  vorgemerkt ist.

## 3. Regeln für den Code

- Es gelten die Clean-Architecture- und SOLID-Regeln des Repositories.
- Kleine Module und Funktionen mit einer Aufgabe; mischen Sie keine Belange, die
  nichts miteinander zu tun haben.
- Freie Funktionen und Module in `snake_case`, Klassen in `PascalCase`.
- Halten Sie die Laufzeitabhängigkeiten gering. Nehmen Sie die Standardbibliothek,
  wo es praktikabel ist.

## 4. Tests und Werkzeuge

- `make test` wendet Formatierer und Korrekturen von Ruff an und führt dann
  Bandit, die Import-Verträge (`lint-imports`), pip-audit, Pyright, Pytest, die
  Format- und Lint-Prüfungen von Ruff, PSScriptAnalyzer und ShellCheck aus.
  Pytest läuft immer unter Coverage; es gibt keinen Schalter, der das abstellt.
- Die Kette synchronisiert vor ihren Prüfungen das `.venv` des Projekts, die
  Werkzeuge sind also für Sie installiert. Diese Synchronisierung entfernt auch
  Pakete, die die deklarierten Extras nicht mitbringen: bewahren Sie im `.venv`
  also nichts auf, was `pyproject.toml` nicht nennt.
- Uploads zu Codecov brauchen einen Commit, den der oben beschriebene
  automatische Commit liefert. Für private Repositories setzen Sie
  `CODECOV_TOKEN` in der Umgebung oder in `.env`.
- Tests sind erzählend geschrieben: Namen wie
  `test_when_<bedingung>_<ergebnis>()`, jeder Fall haarscharf auf eine Sache
  gerichtet, Betriebssystem-Einschränkungen über die vorhandenen Marker
  (`@pytest.mark.os_agnostic`, `@pytest.mark.os_windows` und so fort).
- Wenn Sie ein CLI-Verhalten hinzufügen oder das Verhalten bei fehlenden
  Metadaten ändern, ziehen Sie die passende Geschichte in `tests/test_*.py` nach,
  damit die Spezifikation vollständig bleibt.

## 5. Prüfliste für die Dokumentation

Vor dem Öffnen eines Pull Requests:

- [ ] `make test` läuft lokal durch, und Sie haben die Dateien durchgesehen, die
      es neu geschrieben hat.
- [ ] Die betroffene Dokumentation (`README.md`, `DEVELOPMENT.md`,
      `docs/systemdesign/*`) ist nachgezogen.
- [ ] Keine erzeugten Artefakte und keine virtuellen Umgebungen sind committet.
- [ ] Versionssprünge halten, wo nötig, `pyproject.toml`, `CHANGELOG.md`,
      `src/lsdsk/__init__conf__.py` und `.claude-plugin/plugin.json` im
      Gleichschritt. `make bump-patch` erledigt alle vier;
      `tests/test_metadata_sync.py` schlägt fehl, wenn eines liegen bleibt.

## 6. Hardware, auf der wir nicht testen können

Einiges am Verhalten dieses Werkzeugs wartet auf Hardware, die hier niemand
besitzt, und diese Lücke lässt sich nicht durch mehr Code schließen. Wenn Ihnen
eines dieser Geräte gehört, ist eine Aufzeichnung der ganze Beitrag:

- **Ein Chipsatz, der als PCIe-Switch dient, unter Linux.** Die Regel, die ein
  Teil hinter einem Switch von einer im Switch eingebauten Funktion
  unterscheidet, liest die eigene Fähigkeit des Switch-Ports, die nur Linux für
  eine Brücke veröffentlicht, und sie ist dort nur in der negativen Richtung
  gemessen: Nichts hier zeigt, dass die internen Ports eines solchen Chipsatzes
  die PCIe-Untergrenze als ihre eigene Fähigkeit veröffentlichen. Eine
  Windows-Aufzeichnung einer solchen Platine gehört bereits zu den Tests; eine
  Linux-Aufzeichnung würde den Rest klären.
- **Ein Windows-Rechner mit mehr als einem PCI-Segment.** Der Windows-Leser gibt
  eine führende `0000` als Segment aus, und nichts fragt Windows danach. Auf
  einem solchen Rechner teilen sich zwei Geräte dieselbe Adresszeichenkette, und
  der Baum führt sie zusammen. Das Feld wegzulassen würde ein Format ändern, das
  jede vorhandene Windows-Aufzeichnung verwendet, und ein ungetestetes Auslesen
  des Segments würde einen neuen Pfad an genau die Anwender ausliefern, die am
  wenigsten berichten können, was er getan hat. Deshalb wartet es auf eine
  Maschine, die zeigen kann, was richtig ist.
- **Ein SAS-Controller mit einem Expander dahinter, unter Linux.** lsdsk liest
  den Link eines Laufwerks aus dem einen Host-Phy, den der Kernel ihm zuordnet,
  und behandelt die Phys eines Expanders (`phy-6:0:5`, mit einer dritten
  Komponente, die der eigene `phy-6:3` des HBAs nicht hat) als die Ports des
  Expanders, nicht des Controllers. Keine mitgelieferte Aufzeichnung enthält
  einen Expander, also werden diese Unterscheidung und der von ihr abgesicherte
  Weitport-Fall an keiner erprobt.
- **Ein Hardware-RAID-Controller.** lsdsk liest die Laufwerke, die ein
  Controller dem Betriebssystem zeigt. Ein RAID-HBA, der ein logisches Volume
  darstellt und seine Mitgliedslaufwerke hinter der eigenen Firmware verbirgt,
  ist von keiner Aufzeichnung hier abgedeckt; was lsdsk für das Volume meldet,
  und ob es die Mitglieder überhaupt erreicht, ist ungeprüft.

Erstellen Sie eine Aufzeichnung mit `lsdsk snapshot -o capture.json`. Sie hält
fest, was der Kernel oder Windows über Ihre Controller und Laufwerke
veröffentlicht hat, einschließlich Modell- und Seriennummern. Lesen Sie sie
also, bevor Sie sie versenden: die Seriennummer eines Laufwerks steht an bis zu
elf Stellen, und `tests/test_fixture_serials.py` hält fest, an welchen.

## 7. Sicherheit und Konfiguration

- Committen Sie niemals Geheimnisse. Ein Codecov-Token gehört in `.env`
  (von git ignoriert) oder in ein CI-Secret. Die Veröffentlichung auf PyPI braucht
  kein Token.
- Das Logging läuft durch den Scrubber von `lib_log_rich`. Ausgegebene
  Konfiguration bekommt ihren eigenen Schwärzungsdurchgang in
  `adapters/config/secrets.py`, der nicht am Logging-Pfad liegt. Ergänzen Sie
  ein Muster für den schützenswerten Schlüssel in demjenigen der beiden, der
  Ihren Fall abdeckt, statt an der Aufrufstelle zu schwärzen.

Viel Vergnügen beim Entwickeln.
