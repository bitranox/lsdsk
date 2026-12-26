# Sicherheitsrichtlinie

[English](../SECURITY.md) | **Deutsch**

## Unterstützte Versionen

| Version | Unterstützt |
|---------|-------------|
| latest  | ja          |

## Eine Sicherheitslücke melden

Wenn Sie in diesem Projekt eine Sicherheitslücke finden, melden Sie sie bitte
verantwortungsvoll:

1. Öffnen Sie **kein** öffentliches GitHub-Issue für Sicherheitslücken.
2. Melden Sie sie vertraulich auf GitHub:
   [eine vertrauliche Meldung öffnen](https://github.com/bitranox/lsdsk/security/advisories/new).
   Haben Sie kein GitHub-Konto, schreiben Sie dem Betreuer des Projekts an
   `bitranox@gmail.com`.
3. Beschreiben Sie die Lücke, die Schritte zur Reproduktion und alles, was sonst
   hilft: Logs, Bildschirmfotos.

Eine erste Antwort erhalten Sie innerhalb von 72 Stunden.

## Unterprozesse und Netzzugriff

lsdsk startet keinen Unterprozess und stellt keine Netzwerkanfrage, mit drei
engen Ausnahmen:

- **Die Graylog-Protokollsenke** ist standardmäßig aus. Schaltet man sie ein,
  öffnet sie eine Verbindung zum konfigurierten Graylog-Host, und sonst nichts.
- **Das Einrichten von uv nach ausdrücklicher Zustimmung.** Nimmt man das
  Angebot an, eine Desktop-Verknüpfung auf einer Maschine ohne `uvx` anzulegen,
  kann lsdsk uv einrichten, indem es den offiziellen astral.sh-Installer
  ausführt. Es läuft erst nach dieser Bestätigung, der Installer ist auf eine bekannte
  uv-Version festgelegt, er bleibt auf das einzige Modul
  `adapters/uv_bootstrap.py` beschränkt, und `tests/test_no_subprocess_or_network.py`
  lässt die Tests scheitern, wenn irgendein anderes Modul etwas aufruft oder
  einen Socket öffnet.
- **Der Neustart mit erhöhten Rechten** startet lsdsks eigene erhöhte Kopie:
  eine UAC-Abfrage unter Windows, `sudo` unter Linux und macOS. Er startet kein
  anderes Programm, und `--no-elevate` schaltet ihn ab.

## Sicherheitswerkzeuge

Die CI läuft jede Nacht und von Hand. Sie prüft den Code mit:

- **Bandit**: statische Analyse auf verbreitete Sicherheitsprobleme in Python
- **pip-audit**: bekannte Sicherheitslücken in den Abhängigkeiten, aus dem
  Advisory-Dienst von PyPI. Ein Befund ist dort eine Warnung und lässt den Lauf
  nicht scheitern
- **Ruff-Sicherheitsregeln**: die Regelsätze S (flake8-bandit) und B
  (flake8-bugbear)

**CodeQL**, das Code-Scanning von GitHub, läuft jede Woche in einem eigenen
Workflow.

`make test`, die Prüfung vor jedem Push, führt Bandit, pip-audit und Ruff
ebenfalls aus.

## Umgang mit Abhängigkeiten

- Produktive Abhängigkeiten nennen eine Mindestversion (`>=`). `pip-audit` prüft
  sie bei jedem CI-Lauf.
- Wo eine transitive Abhängigkeit eine bekannte CVE hatte, verlangt
  `pyproject.toml` mindestens die behobene Version und nennt die CVE in einem
  Kommentar.
- Die [Installationszeile](INSTALL.md#lsdsk-installieren) verwendet eine
  Wartezeit, uv überspringt also Veröffentlichungen, die jünger als 7 Tage sind.
