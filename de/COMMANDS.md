# Befehlsreferenz

[English](../COMMANDS.md) | **Deutsch**

Jeder Befehl, jede globale Option, der JSON-Umschlag und die Exit-Codes. Zurück
zur [README](README.md).

## Befehle

| Befehl                           | Zeigt                                                                                                    |
|----------------------------------|----------------------------------------------------------------------------------------------------------|
| `lsdsk`                          | Am Terminal die interaktive Ansicht, sonst die Seite darunter                                            |
| `lsdsk report`                   | Alles auf einer Seite. Jeder Befehl darunter ist ein Abschnitt davon                                     |
| `lsdsk topology`                 | Die Problemübersicht, dann die gesamte PCI-Struktur von der Wurzel her, mit den Platten je Controller    |
| `lsdsk controllers`              | Controller, PCIe-Platzierung, freie Anschlüsse, Last                                                     |
| `lsdsk disks`                    | Eine Zeile je Platte                                                                                     |
| `lsdsk health`                   | Verschleiß, Temperatur, Betriebsstunden und Fehlerzähler                                                 |
| `lsdsk smart`                    | Die SMART-Attribute jeder Platte, gegen ihre eigenen Schwellen                                           |
| `lsdsk findings`                 | Jeden Befund mit seiner Begründung und seiner Abhilfe                                                    |
| `lsdsk slots`                    | Jeden PCIe-Anschluss: Fähigkeit, Bestückung, was frei ist                                                |
| `lsdsk filesystems`              | Wie voll jedes Dateisystem, jeder Pool und jedes Volume ist und wie zerstückelt sein freier Platz ist    |
| `lsdsk trend`                    | Was jeder Fehlerzähler über die Zeit tut, nicht nur seinen Stand                                         |
| `lsdsk record`                   | Eine Messung ablegen und nichts ausgeben, für einen Timer                                                |
| `lsdsk tui`                      | Eine interaktive Seite je Frage, in der Art der `*top`-Werkzeuge                                         |
| `lsdsk snapshot -o f.json`       | Die rohe Messung aufnehmen                                                                               |
| `lsdsk snapshot -o -`            | Auf die Standardausgabe aufnehmen: `ssh host lsdsk snapshot -o - > f.json`                               |
| `lsdsk --replay f.json`          | Eine Aufnahme von einer beliebigen Maschine darstellen                                                   |
| `lsdsk config`                   | Die zusammengeführte Konfiguration, und aus welcher Schicht jeder Wert stammt                            |
| `lsdsk config-deploy`            | Die mitgelieferten Vorgaben dorthin schreiben, wo Sie sie bearbeiten können                              |
| `lsdsk config-generate-examples` | Kommentierte Beispieldateien schreiben, ohne die laufende Konfiguration anzufassen                       |
| `lsdsk install-shortcut`         | Eine Desktop-Verknüpfung anlegen, die lsdsk startet; `--install-uv` installiert uv zuvor, falls es fehlt |
| `lsdsk info`                     | Version, Projektseite und die Angaben, die ein Fehlerbericht braucht                                     |
| `lsdsk logdemo`                  | Eine Zeile je Protokollstufe, um die Protokollkonfiguration vorzuführen                                  |
| `lsdsk fail`                     | Bricht absichtlich ab, damit ein Aufrufer sieht, was dieses Werkzeug tut, wenn es scheitert              |

Die letzten beiden beantworten nichts über Ihre Platten. `logdemo` führt die
Protokollkonfiguration vor, und `fail` gibt es, damit der Fehlerpfad über den
echten Einstiegspunkt geprüft werden kann; beide stehen hier, weil `lsdsk
--help` sie anbietet und wer ihnen dort begegnet, sie hier finden soll.

Ein bloßes `lsdsk` entscheidet zwischen beiden danach, ob stdin, stdout und der
Strom, auf den die Ansicht zeichnet, alle Terminals sind: irgendetwas muss `q`
drücken können, und unter Linux und macOS zeichnet die Ansicht auf stderr, also
gibt `lsdsk 2>err.log` an einem Terminal die Seite aus, statt eine Ansicht in die
Datei zu zeichnen. Unter Windows zeichnet sie auf stdout, dort bleibt die Ansicht
bei umgeleitetem stderr erhalten. `lsdsk tui` verlangt
die interaktive Ansicht ausdrücklich, also VERWEIGERT der Befehl dort mit `22`
und nennt `lsdsk report` - statt eine Ansicht zu öffnen, die niemand beenden
kann, oder stillschweigend eine Seite auszugeben, nach der niemand gefragt hat.

Jede Option unten ist global: sie steht vor dem Befehl und gilt für den Befehl,
der folgt. `--expand-virtual` wird auch nach `topology`, `disks` und `tui`
angenommen, weil genau das in der Zeile steht, die jene Geräte zusammenzählt.
`--tree-density` wird auch nach `topology` angenommen, und die interaktive
Ansicht schaltet dieselbe Einstellung mit `d` auf ihrer Topologieseite weiter.
`--replay` wird auch nach jedem Befehl angenommen, der Hardware liest, und
`--profile` auch nach `config` und `config-deploy`. Jede Ansicht öffnet auf
`storage-only` und sagt in einer Zeile über dem Baum, was sie zeichnet und wie
Sie mehr anfordern.

| Option                                                    | Tut                                                                                             |
|-----------------------------------------------------------|-------------------------------------------------------------------------------------------------|
| `--replay FILE`                                           | Eine Aufnahme darstellen, statt diese Maschine zu lesen                                         |
| `--history-file F`                                        | Zählerverlauf dort lesen und schreiben statt in der Zustandsdatei des Benutzers                 |
| `--no-record`                                             | Zähler gegen den Verlauf beurteilen, ohne diese Messung aufzunehmen                             |
| `--expand-virtual`                                        | Jedes kernelvirtuelle Gerät auflisten, statt sie in einer Zeile zusammenzuzählen                |
| `--tree-density storage-only\|storage-and-siblings\|full` | Wie viel der PCI-Struktur jede Ansicht zeichnet (Vorgabe `storage-only`)                        |
| `--no-elevate`                                            | Nie nach Administrator- oder Root-Rechten fragen, bevor die interaktive Ansicht öffnet          |
| `--profile NAME`                                          | Ein benanntes Konfigurationsprofil laden                                                        |
| `--set S.K=V`                                             | Einen Konfigurationswert überschreiben, wiederholbar                                            |
| `--env-file FILE`                                         | Diese `.env` lesen, statt vom Arbeitsverzeichnis aufwärts zu suchen                             |
| `--traceback` / `--no-traceback`                          | Im Fehlerfall den Python-Traceback ausgeben statt einer Zeile                                   |
| `--version`                                               | Die Version ausgeben und beenden                                                                |
| `--help` / `-h`                                           | Die eigenen Optionen dieses Befehls ausgeben und beenden, auch bei kaputter Konfigurationsdatei |

`lsdsk disks` hat eine eigene Option. Die Spalte `wwn` ist auf
`display.wwn_width` Zeichen begrenzt, weil eine NVMe-WWN fünfmal so lang ist wie
die SATA-WWNs daneben und sonst die Spaltenbreite für jede Zeile bestimmen
würde. Ein gekürzter Wert wird markiert und nicht stillschweigend gestutzt, und
auf der interaktiven Seite bleibt er in voller Länge in einem Streifen unter der
Tabelle lesbar, den `,` und `.` verschieben; auf keiner anderen Seite werden
diese beiden Tasten angeboten. `--full-wwn` gibt stattdessen die ganze Kennung
aus und legt die Tabelle breiter an als das Terminal, statt die Breite von den
Spalten daneben abzuziehen: die Zeile läuft seitlich hinaus, und ein Pager
schiebt sie (`lsdsk disks --full-wwn | less -S`). Der JSON-Umschlag trägt jede
WWN immer vollständig, gleich was die menschenlesbare Ansicht angefordert hat.

Die Spalte `used by` am Ende dieser Tabelle hat keine eigene Option und keinen eigenen
Konfigurationsschlüssel: sie ist flexibel und wird wie `model` mit einem markierten Schnitt
gekürzt, und sie ist die erste Spalte, die auf einer schmalen Seite entfällt. Ihr vollständiger
Text steht immer in der Detailtafel und im Feld `usage` des JSON-Umschlags, gleich was die
Tabelle gekürzt oder weggelassen hat. Siehe
[FINDINGS.md](FINDINGS.md#was-eine-platte-nutzt-und-was-not-mounted-bedeutet) dafür, was jeder
Zustand dieser Spalte bedeutet und woher er gelesen wird.

`lsdsk snapshot` braucht ein Ziel: `-o FILE`, ausgeschrieben `--output FILE`.
`-o -` schreibt die Aufnahme stattdessen auf die Standardausgabe; halten Sie
stderr dann aus der Umleitung heraus: `2>&1`, `&>` oder `ssh -t` legen den
Hinweis zu den Seriennummern mit in die Datei, und `--replay` lehnt sie mit `78`
ab. Eine Datei, die `-o FILE` schreibt, darf nur ihr Besitzer lesen; eine Datei,
die Ihre Shell aus `-o -` anlegt, bekommt Ihre umask, setzen Sie also vorher
`umask 077`.
`lsdsk logdemo` nimmt `--theme classic|dark|neon|pastel` und wählt damit, in
welchem der mitgelieferten Protokollthemen die Vorschau dargestellt wird.

Die Optionen von `config`, `config-deploy` (`--target`, `--force`, `--permissions`,
`--no-permissions`, `--dir-mode`, `--file-mode`) und `config-generate-examples`
(`--destination`, `--force`) beschreibt [CONFIG.md](CONFIG.md#cli-befehle).

`--format json` liefert einen maschinenlesbaren Umschlag, der den erzeugenden
Befehl nennt, bei jedem Befehl, der Daten erzeugt, außer `report`, dessen
maschinenlesbare Form `lsdsk snapshot` ist.

## Exit-Codes

`0` und `1` sind die Antwort, lsdsk passt also unmittelbar in eine
Überwachungsprüfung. Behandeln Sie alles über `1` als "hat die Frage nicht
beantwortet".

| Code  | Bedeutung                                                                                                     |
|-------|---------------------------------------------------------------------------------------------------------------|
| `0`   | Nichts zu tun                                                                                                 |
| `1`   | Eine Warnung oder ein kritischer Befund liegt vor                                                             |
| `2`   | Die Befehlszeile ist falsch                                                                                   |
| `13`  | Ein Recht fehlt                                                                                               |
| `22`  | Ein Argument, mit dem lsdsk nichts anfangen kann                                                              |
| `70`  | In lsdsk selbst ist ein Fehler aufgetreten, bitte melden                                                      |
| `74`  | Ein Schreibvorgang scheiterte, aber nicht an fehlenden Rechten                                                |
| `78`  | Eine Konfiguration, eine Aufnahme oder ein Verlauf ist unbrauchbar, oder die Plattform wird nicht unterstützt |
| `130` | Mit Strg-C abgebrochen                                                                                        |
| `141` | Das Programm, das die Ausgabe liest, hat die Pipe vorzeitig geschlossen                                       |

Was zu welchem Code führt:

- `0`: `record`, `snapshot`, `install-shortcut` und die `config`-Befehle melden keine
  Befunde, bei ihnen heißt es also nur, dass der Befehl geklappt hat.
- `1`: ein berichtender Befehl hat eine Warnung oder einen kritischen Befund gefunden.
  Bei `record` heißt es, dass sich von keinem Laufwerk die Betriebsstunden lesen
  ließen und deshalb nichts gespeichert wurde.
- `2`: eine unbekannte Option oder ein unbekannter Befehl, ein fehlendes
  Pflichtargument, eine ungültige `--format`-Wahl, ein `--dir-mode` oder
  `--file-mode`, der kein reiner Oktalmodus ist, oder eine Überschreibung mit
  `--set`, die lsdsk nicht unterbringt. Das ist ein Schlüssel, den einer seiner
  eigenen Abschnitte (`thresholds`, `display`, `history`) nicht hat, ein Abschnitt,
  der sich nur um einen Tippfehler von einem dieser unterscheidet, oder ein Wert, der
  tiefer als 95 Ebenen verschachtelt ist. Ein Abschnitt, der keinem davon ähnelt,
  gehört einer Bibliothek oder einem anderen Nutzer derselben Dateien;
  `--set bogus.key=1` ändert also nichts und lässt den Exit-Code, wie er war.
- `13`: ein `config-deploy`-Ziel, das root verlangt, eine Konfigurationsdatei, die
  dieser Lauf nicht lesen darf, eine Hardwarelesung, die der Kernel rundweg
  verweigert, oder ein Ziel, das `snapshot`, `record`, `config-generate-examples` oder
  `install-shortcut` nicht schreiben darf.
- `22`: ein Abschnitt, den `config --section` nennt und den es nicht gibt, ein nicht
  erlaubter `--profile`-Name, ein Rechtemodus, den `config-deploy` ablehnt
  (konfiguriert, mit `--set` gegeben, oder ein
  `--set lib_layered_config.default_permissions`, das keine Tabelle ist), `tui` ohne
  Terminal oder `record` mit `--no-record`. Ebenso eine Option, die nicht zum Befehl
  passt: `snapshot` mit `--replay`, `--format` bei `report` oder `tui`, und `-o -` mit
  `--format json` oder während auch die Protokollkonsole auf die Standardausgabe
  schreibt, denn dann lägen zwei Dinge auf einem Datenstrom.
- `70`: eine Ausnahme, die kein Befehl behandelt hat. Über die Maschine sagt das
  nichts.
- `74`: ein voller Datenträger, ein Pfad, den es nicht geben kann, oder eine
  Standardausgabe, die die Ausgabe ablehnte oder geschlossen ist. Der Schreibvorgang
  kann die Aufnahme von `snapshot` sein, der Verlauf von `record`, die Dateien von
  `config-deploy`, `config-generate-examples` oder `install-shortcut`, oder der
  Bericht selbst.
- `78`: eine Konfiguration, die lsdsk nicht laden kann, eine, die
  `config --format json` nicht schreiben kann, weil sie tiefer verschachtelt ist, als
  der JSON-Schreiber der Plattform trägt (98 Ebenen unter Windows; `--format human`
  gibt sie aus), eine Datei, die keine von dieser Fassung lesbare Aufnahme ist, ein
  Zählerverlauf, den `record` nicht lesen kann, eine Plattform ohne Hardwareleser
  oder ein `install-shortcut`, das keinen Desktop-Ordner oder nichts zum Starten
  findet.

`70` gibt es, damit eine Überwachungsprüfung eine ausfallende Platte von einem
kaputten Werkzeug unterscheiden kann, ohne den Fließtext auf stderr zu lesen.
Entschieden wird nach der Herkunft des Codes und nie nach der Zahl: ein
`OSError` trägt eine errno, die etwas bedeutet, und EPERM ist selbst `1`, eine
Verweigerung des Kernels behält also ihren eigenen Code, statt hier als Fehler
des Werkzeugs gemeldet zu werden.

## JSON-Ausgabe

Jeder Umschlag trägt neben `command` und `data` auch `ok` und `skipped`, und
gemeinsam sagen die beiden, ob die Antwort VOLLSTÄNDIG ist, nicht ob sie
sauber ist. Wer nur `data` liest, kann eine Platte ohne Fehler nicht von einer
unterscheiden, deren Zähler niemand lesen durfte - zwei gegenteilige Schlüsse.
`skipped` enthält einen Satz je Art von Messung, die nicht stattgefunden hat -
`smart: needs root or Administrator`, `slot-numbers: needs root or
Administrator`, `physical-link-rules: suppressed, the hypervisor invents these
values` sowie je einen Satz für jedes Gerät, das eine Messung verweigert hat -,
und `ok` sagt lediglich, ob diese Liste leer ist. `ok` kann also `false` sein,
obwohl der Lauf nichts Schlechtes gefunden hat: eine Überwachung liest den
EXIT-CODE für den Zustand der Maschine und `ok` dafür, ob die Frage
vollständig beantwortet wurde.

Eine Verweigerung wird zusätzlich bei dem Gerät vermerkt, von dem sie kam: jeder
Controller und jede Platte trägt `readings_refused`, eine Liste aus
`{reading, reason}`. `reading` ist die Bezeichnung des jeweiligen Lesers für das,
wonach er gefragt hat - `smart-data`, `identify`, `ahci-port-count` -, und
`reason` ist, was das Betriebssystem geantwortet hat. Eine leere Liste ist der
Normalfall. Erst das macht ein `null` in `data` lesbar: ein Zähler, der fehlt
und eine Verweigerung neben sich hat, wurde nicht gemessen; einer, der fehlt und
keine hat, wurde von der Platte nicht veröffentlicht.

Ein Lauf, der in `--format json` FEHLSCHLÄGT, antwortet ebenfalls in diesem
Format, statt zu verstummen, damit eine `jq`-Pipeline einen gescheiterten Lauf
von einem Befehl unterscheiden kann, der keine Daten erzeugt hat: ein Objekt auf
stdout mit `ok: false`, dem `command`, das fehlgeschlagen ist, und einem `error`
aus `{type, message}`. Der `type` ist der Name des Exit-Codes selbst -
`CONFIG_ERROR`, `INVALID_ARGUMENT`, `IO_ERROR`, `PERMISSION_DENIED` oder
`USAGE_ERROR` -, er kann dem Code, den der Prozess hinterlässt, also nicht
widersprechen. Ein Absturz (70) schreibt keinen Umschlag, und 1 ist ein Urteil
über die Platten, kein Fehler. Derselbe Satz geht weiterhin an stderr, für
jemanden, der mitliest, und ein Fehlschlag im menschenlesbaren Modus legt nichts
auf stdout.

`lsdsk record` ist die eine Ausnahme, und zwar eine gewollte: Kann es die
Messung nicht ablegen - ein Speicher, den es nicht lesen kann (`78`), ein
Schreibvorgang, den das Dateisystem verweigert (`13`), jeder andere
fehlgeschlagene Schreibvorgang (`74`) -, antwortet es trotzdem mit seinem eigenen
Aktions-Umschlag und ohne `error`-Objekt. `ok` ist `false`, `data` enthält
`recorded: false` und das `outcome` samt Speicher und der Zahl gelesener Laufwerke, und der Grund
steht als Satz in `skipped`, denn der Befehl hat trotzdem etwas getan: Er hat
die Maschine gelesen. Der Exit-Code ist derselbe, den der Fehlschlag ohnehin
hinterlässt; wer zuerst `ok` und den Code liest, behandelt `record` also wie
alles andere, wer nur nach `error.type` sucht, sieht hier nichts.

`lsdsk record` nennt, welches seiner Ergebnisse eingetreten ist, statt eines
Satzes für alle, und zwar in `data.outcome` - `recorded`, `nothing new`,
`no drive readable`, `store not readable`, `not permitted` oder
`could not write` -, denn sie bedeuten Verschiedenes: nichts Neues zum Ablegen,
was in Ordnung ist und deshalb `ok: true` mit leerem `skipped` meldet; kein
Laufwerk, dessen Betriebsstunden überhaupt gelesen werden konnten, meist ein Lauf
ohne root- oder Administratorrechte; ein Speicher, der zu einer anderen Maschine
gehört oder nicht gelesen werden kann, den `record` behält statt ersetzt; und ein
fehlgeschlagener Schreibvorgang. Die letzten drei bedeuten, dass der Verlauf
nicht mehr wächst, und jeder hinterlässt einen Code - `1`, wenn kein Laufwerk
gelesen werden konnte, `78` für einen Speicher, der nicht gelesen
werden kann, und bei einem fehlgeschlagenen Schreibvorgang `13`, wenn das
Dateisystem die Rechte verweigert, und `74` bei jedem anderen Grund, dieselbe
Aufteilung wie bei `snapshot` -, denn die menschenlesbare Form von `record`
schweigt absichtlich, ein Timer ohne JSON-Auswertung hat also sonst keinen
Anhaltspunkt.

`lsdsk trend --format json` trägt wie jeder andere Abschnitt das Inventar der
Maschine und dazu `data.trend`: einen Eintrag je Laufwerk und Zähler, dem die
gedruckte Tabelle eine Zeile gibt, jeweils `{device, counter, trend}`. `trend`
enthält das Urteil, das diese Zeile zeichnet - `kind` (gleich `counter`),
`verdict` (`first-sample`, `too-close`, `rising`, `quiet` oder `reset`),
`latest`, `delta`, `span_hours`, `per_hour` und `expected_from_lifetime`, jeweils
`null`, wo die Tabelle einen Strich zeichnet. Beobachtet werden `crc_errors`,
`reallocated_sectors`, `pending_sectors`, `uncorrectable_sectors`,
`media_errors`, `error_log_entries` und `percent_used`. Ein Zähler, der nie
angeschlagen hat, bekommt keinen Eintrag, und der Verschleiß erst, wenn er
steigt oder `display.wear_row_floor_percent` überschritten hat; eine leere Liste
heißt also, dass nichts eine Zeile wert ist oder für diese Laufwerke noch nichts
aufgezeichnet wurde. Lässt sich der Zählerverlauf nicht lesen, ist die Liste aus
einem anderen Grund leer, und der Lauf sagt das: `ok` ist `false`, und `skipped`
trägt den Satz, der den Speicher und den Grund nennt, damit ein unlesbarer
Verlauf nie für einen ruhigen gehalten wird. Der Exit-Code bleibt das Urteil
über die Maschine.

`lsdsk filesystems --format json` trägt wie jeder andere Abschnitt das Inventar der Maschine, und
`data.filesystems` ist eine Liste mit einem Eintrag je eingehängtem Dateisystem, ZFS-Pool oder
Windows-Volume auf einer inventarisierten Platte, jeweils `{kind, name, other_mounts, fs_type, disks,
size_bytes, used_bytes, free_bytes, inodes_total, inodes_free, read_only, space_is_quota, free_space, readings_refused}`. `kind`
ist `mount`, `pool` oder `volume`; die Byte- und Inode-Zahlen sind ganze Zahlen, jeweils `null`, wo sie
nicht gelesen wurden; `free_bytes` ist der Platz, der einem gewöhnlichen Benutzer frei zur Verfügung
steht. `space_is_quota` ist `true`, wo ein Kontingent pro Benutzer Größe, Belegung und freien Platz
bestimmt (Windows); `free_space` beschreibt dann das ganze Volume und nicht das Kontingent. `free_space` ist `null`, wo es nicht gelesen wurde oder der Dateisystemtyp dafür keine Quelle hat,
und sonst `{fragmentation_percent, free_extent_count, free_extent_bytes, largest_free_extent_bytes,
histogram}`: `fragmentation_percent` ist der Wert auf der Skala, die `zpool list` verwendet (0 ist
freier Platz in großen Stücken, 100 in kleinen), oder `null`, wenn keine Zahl existiert; danach
kommen Anzahl, Gesamtgröße und größtes der freien Extents und `histogram`, die freien Bytes in
jeder von 21 Größenklassen ab 512 B. Ein ZFS-Pool trägt den Wert, `null` für die Extent-Zahlen und
ein leeres `histogram`. Die Liste selbst ist `null`, wenn die Dateisysteme gar nicht gelesen wurden,
etwa in einem Container oder aus einer Aufnahme, die vor ihnen gemacht wurde, und eine leere Liste
heißt, dass sie gelesen wurden und keines auf einer inventarisierten Platte liegt. Eine Messung, die
das System verweigert hat, steht in den `readings_refused` des Dateisystems (`statvfs` oder
`free-extents` für einen Einhängepunkt, `volume-space`, `volume-info` oder `volume-bitmap` für ein
Windows-Volume) oder, wenn sie zu keinem einzelnen Dateisystem gehört, als `skipped`-Zeile
`zfs-pools: filesystems - <Grund>`, `zfs-fragmentation: filesystems - <Grund>`,
`zfs-pool-disks: filesystems - pool <Name>: <Grund>` (ein Pool, den die ZFS-Liste nennt und der sich
auf keine inventarisierte Platte zurückführen lässt) oder, unter Windows, `volume: filesystems -
<Grund>` (ein Volume, dessen Pfade oder Platten-Extents nicht gelesen werden konnten, sodass es sich
nicht zuordnen ließ; der Grund nennt es beim Laufwerksbuchstaben, wo es einen hat); ein Windows-Lauf
ohne Administratorrechte fügt `fragmentation: filesystems - needs Administrator` hinzu; die
gedruckte Dateisystem-Ansicht und Seite 9 nennen diese Verweigerungen, die den ganzen Lauf
betreffen, zusätzlich unter der Tabelle. Der Lauf über die freien Extents ist begrenzt, und ein
Dateisystem jenseits einer Grenze wird als `free-extents`- oder `volume-bitmap`-Verweigerung seiner
Zeile festgehalten, deren Grund die Zahl nennt: mehr als eine Million freie Extents (unter Windows
freie Läufe) oder, unter Linux, mehr als vier Millionen Einträge der Platzkarte beliebiger Art, denn
`FS_IOC_GETFSMAP` liefert jeden Eintrag und nicht nur die freien. `ok` ist also `false`, und eine
fehlende Zahl wird nie für eine ruhige gehalten. Der Exit-Code bleibt das Urteil über die Maschine.

`lsdsk --no-record record` wird mit `22` abgelehnt statt befolgt. Bei jedem
anderen Befehl bedeutet die Option „die Zähler gegen den Speicher beurteilen,
ohne diese Messung aufzunehmen“, und das ergibt Sinn; bei `record`, dessen
einzige Aufgabe das Aufnehmen dieser Messung ist, bleibt nichts zu tun. Würde
sie befolgt, nähme ein Timer, der die Option von einem Wrapper geerbt hat, nie
etwas auf und sagte es nie. Die Ablehnung nennt, was stattdessen zu tun ist, so
wie `snapshot` es bei einem globalen `--replay` tut.

Eine Befehlszeile, die der Parser ablehnt, wird ebenso beantwortet, als
`USAGE_ERROR` und Exit `2`, und der Usage-Block geht unverändert an stderr.
Dieser Fall wird aus der Befehlszeile selbst gelesen, denn click lehnt sie ab,
bevor irgendein Befehl läuft, und `--format` ist noch nicht geparst; erkannt
werden daher `--format json` und `--format=json`, und nichts hinter einem
einzelnen `--` wird gelesen. Der Exit-Code hängt nicht davon ab, welches Format
verlangt wurde: eine Ablehnung, die in einen Leser läuft, der weggegangen ist,
hinterlässt in beiden Modi `2`, `13`, `22` oder `78`, und nur ein Lauf, dessen
Ausgabe den Leser nie erreicht hat, antwortet mit `141`. Ein Absturz bleibt dort
ebenfalls bestehen, aus einem anderen Grund: `70` sagt nichts darüber aus, was
die Ausgabe enthielt, eine Prüfung, die `lsdsk` nach `head` oder `jq` leitet,
liest also den Absturz und nicht das Weggehen des eigenen Lesers.

Die `1` eines Abschnittsbefehls ist das Urteil über die ganze MASCHINE, nicht
über seine eigene Seite. `lsdsk smart` liest einen Teil der Maschine und endet
mit `1`, weil irgendein Laufwerk eine Warnung hat - genau das braucht eine
Überwachung, die irgendeinen Abschnitt beobachtet. Den Code auf die jeweilige
Seite zu beschränken würde eine Prüfung auf `lsdsk health` still davon abhalten,
je einen Verbindungsfehler zu bemerken, den die Topologieregeln gefunden haben.
Stattdessen legt die Seite Rechenschaft über den Code ab: ein Abschnitt, der
nicht mit null endet, schließt mit einer Zeile, die nennt, wie viele Befunde er
nicht gezeigt hat und wo sie zu lesen sind. Was als nicht gezeigt gilt, wird pro
Seite bestimmt: `lsdsk disks` markiert für jedes Laufwerk mit einem Problem eine
Zeile und nennt deshalb nur jene, für die es keine Zeile gab. `topology` und die
Gesamtseite zeichnen den `PROBLEMS`-Block ohnehin, und `findings` ist die Liste,
diese drei sagen also nichts zusätzlich. Die maschinenlesbare Form bleibt
unverändert: ihr Umschlag trägt die Befunde selbst.

Ein Schreibvorgang, der nicht stattfinden konnte, hinterlässt `74`, nie `1`. Bei
einem berichtenden Befehl ist `1` der Befund, dass eine Warnung oder ein
kritischer Befund vorliegt; eine Überwachungsprüfung, deren Ausgabeplatte voll
gelaufen ist, würde sonst wegen eines Laufwerksfehlers alarmieren, den es nicht
gibt. Ein `snapshot` oder `record`, dessen Ziel ablehnte, ein `config-deploy`
oder `config-generate-examples`, das seine Dateien nicht schreiben konnte, und
jeder Befehl, dessen Ausgabe die Standardausgabe ist, wenn diese sie ablehnte
oder geschlossen war, hinterlassen ihn (`snapshot -o <Datei>` braucht keine
Standardausgabe und gelingt auch ohne; lehnt die Standardausgabe die Zeile ab,
die den Mitschnitt meldet, hinterlässt es `74`, obwohl der Mitschnitt geschrieben
wurde, und diese Zeile sagt das und nennt die Datei); eine Ablehnung wegen fehlender Rechte bleibt `13`. Die
errno-Nummer ist nie der Exit-Code, ein volles Ziel hinterlässt also kein `28`,
denn die Codes eines Dateisystems überschneiden sich mit den obigen und bedeuten
hier etwas anderes. `74` bleibt stehen, auch wenn der Leser ebenfalls gegangen
ist, denn es sagt etwas über das Ziel, nicht über das, was ein Leser zu sehen
bekam.

`config-deploy` und `config-generate-examples` sagen in `data.outcome`, was sie
getan haben: `written`, oder `already present`, wenn jede Zieldatei schon
existierte und nichts geschrieben wurde. Beides ist `ok: true` mit leerem
`skipped` und Exit `0`, denn die Dateien schon vorzufinden ist das erwartete
Ergebnis, wenn einer der beiden Befehle zweimal läuft, und kein gescheiterter
Schreibvorgang; der hinterlässt `13` oder `74`. Wer wissen muss, ob dieser Lauf
etwas geändert hat, liest `outcome`; `--force` überschreibt.

`2` ist der Verwendungsfehler von Click und heißt, dass die Befehlszeile falsch
war, nicht dass eine Datei fehlte: eine unbekannte Option, ein unbekannter
Befehl, ein fehlendes Argument und eine falsche `--format`-Wahl erzeugen ihn
alle, ebenso ein `--replay`-Pfad, den es nicht gibt.
