# Acht Tage aus dem Original nachprüfen

Diese Verläufe stammen vollständig aus **synthetischen Versuchen**.
Sie enthalten keine Messungen an Personen. Der Regler ist das
[unveränderte Trio v1.1.0](../../Study/README.md#originalrechnungen-einzeln-nachprüfen).
Die beiden zusätzlichen Reihen `primary-logarithmic` und
`primary-sigmoid` verwenden dessen alternative dynamische Optionen.
Jeder Versuch enthält 576 Vorlaufschritte und 1.728 Messschritte.
Die Glukosezeiten der sechs Messtage darf man nicht auf acht Tage beziehen.

## Aus einer frischen Arbeitskopie

Vom Wurzelverzeichnis aus mit [Python und den Auswertungspaketen](../../Study/README.md)
arbeiten. Die Prüfung benötigt weder eine Apple-Umgebung noch Netzwerkzugriff
oder eine neue Ausführung des Reglers.

```bash
# Zuordnung, Tar-Inhalt, Einzelprüfsummen und sämtliche Fallkennzahlen
python3 -B Research/Study/original_archive.py check pilot-trio --rescore

# Original-CSV als einzelne gzip-Dateien in einen neuen Ordner schreiben
python3 -B Research/Study/original_archive.py restore pilot-trio --output Research/.build/restored/pilot
python3 -B Research/Study/original_replay.py pilot --all --traces Research/.build/restored/pilot

# Eine einzelne Datei auch mit Standardwerkzeugen prüfen
tar -xOJf Research/Results/Originals/pilot-trio/001.tar.xz \
  trio-1-101-up-fixed-2304-nominal.csv | shasum -a 256
```

Der letzte Befehl muss
`78a3af3925dbc814f31dbbfd61d4e990ef816c0b7f11b000fdfa67bdb90ab19a`
liefern, die erste Verlaufsprüfsumme aus der [Pilottabelle](../Pilot/reference.csv).
Alle Archive folgen dem Muster `<Plan>-<Arm>/<Modellnummer>.tar.xz`.
Beim Wiederherstellen ausschließlich einen neuen Ordner verwenden.
Einzelne gzip-Umschläge können anders komprimiert sein. Entscheidend sind
die **Bytes der entpackten CSV**, einschließlich der Kopfzeile.

## Was wird damit geprüft?

Jede vollständige Ergebnistabelle legt Namen, Reihenfolge und SHA‑256 aller
erwarteten CSV-Dateien fest. Die [Archivprüfung](../../Study/original_archive.py)
kontrolliert auch die Dateiliste, Dateitypen, Größen, Kopfzeilen im Tar-Format,
übrige Bytes und die Prüfsummen von Archiv und Tabelle im jeweiligen
`index.json`. Mit `--rescore` berechnet sie die Kennzahlen aus den exportierten
Schritten neu und prüft jedes Feld. Ohne den Schalter werden die einzelnen
Inhalte und ihre Zuordnung geprüft. Das ist von einer unabhängigen
[erneuten Ausführung des Reglers](../../Study/README.md#originalrechnungen-einzeln-nachprüfen)
zu unterscheiden.

Veröffentlicht werden ausschließlich abgeschlossene Reihen.
Der vollständige Prüfauftrag `check all --rescore` verlangt zwölf Reihen
mit zusammen 86 Profilarchiven, 1.856 CSV-Dateien und 4.276.224 Schritten.
Die Profilarchive überlappen sich zwischen Experimenten und zählen keine
unabhängigen Versuchspersonen. Die Reihen enthalten weder Lernarme noch
zusätzliche Prüfpläne aus [TA‑25c](../../Study/RULE_COMPLETION.md).
Die kompakteren Daten der iPhone-Ansicht haben einen eigenen
[Prüfweg](../../PHONE_REPLAY.md).

## Vom Originalexport bis zur App

Die [Prüfung der abgeleiteten Daten](../../Study/original_projections.py)
entpackt die veröffentlichten Originalverläufe in ein eigenes
temporäres Verzeichnis. Sie vergleicht die daraus erzeugten Bytes
mit den hinterlegten Dateien. Die Befehle lesen ausschließlich
vollständige Reihen. Die Kalenderprüfung zieht die passende
tägliche Referenz automatisch hinzu.

```bash
python3 -B Research/Study/original_projections.py transfer
python3 -B Research/Study/original_projections.py all
```

Für sieben Gruppen umfasst der vollständige Lauf folgende Daten.

- 1.016 Sensorverläufe mit internem Faktor und Änderungszeitpunkten
  sowie die zeitgleichen Modellzonen. Die 96 Paare von App-Paketen
  müssen bytegenau reproduzierbar sein.
- 288 erste Tage nach einer kurzen Störung aus [TA‑10c](../TA10/Reference/README.md).
- 280 feste Originalverläufe nach zeitlichem Abstand zur Mahlzeit
  aus [TA‑06c](../TA06/README.md).
- 200 Prüfgelegenheiten aus 40 Vergleichen zwischen zwei und fünf
  Terminen mit dem Original aus [TA‑05](../TA05/README.md).

Die Prüfung nutzt dieselben Ableitungsfunktionen wie die Veröffentlichung
mit einem frisch rekonstruierten Eingabebestand. Damit sind fehlende
Arbeitsdateien, falsche Zuordnungen oder eine abweichende App-Datei
prüfbar. Ein Fehler, der bereits in einer gemeinsamen Ableitungsfunktion
liegt, kann dabei unentdeckt bleiben. Den ergänzenden Test des
Swift-Codes beschreibt die [App-Gegenprobe](../../PHONE_REPLAY.md).

### Prüfung aus einem Git-Archiv

Am 28. Dezember 2026 wurden alle sieben App-Reihen aus dem
[gesicherten Stand](https://github.com/MacHackr/TrioAdapt/commit/1c4a3a93d98c81bde5ab1fd56e35bfb66abab89e)
in einem temporären Verzeichnis wiederhergestellt.
`original_projections.py all` bestätigte 1.016 Verläufe, alle 96
Paketpaare, 288 Nachbeobachtungen, 280 Mahlzeitenhistorien und
200 Prüftermine. Im Verzeichnis lagen ausschließlich die
versionierten Eingaben. Die lokalen Rechenordner und ausführbaren
Dateien der Kampagnen wurden für diese Prüfung nicht benutzt.

Die beiden zusätzlichen dynamischen Konfigurationen von Trio
besitzen keine eigenen Anzeigepakete. Ihre Einzelverläufe gehören
zur getrennten Prüfung mit `original_archive.py check all --rescore`.
