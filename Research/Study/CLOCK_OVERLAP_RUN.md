# TA‑24 · Vergleich zweier Beobachtungsreihen ausführen

[Festlegung](CLOCK_OVERLAP.md) · [Berechnung](clock_overlap.py) ·
[Archiv und Abgleich](clock_report.py) · [Ergebnisse](../Results/TA24/README.md)

Python 3.12 und NumPy im Repository-Stamm. Die Prüfung benötigt für
eine Gruppe deren vollständige Ergebnistabellen und die beiden
entsprechenden iPhone-Archive. Bei der Erzeugung kommen die
unveränderten Rohdaten der benannten Lernverfahren hinzu. Alle
Dateien sind synthetisch.

```bash
# Eine bereits veröffentlichte Gruppe ohne Rohdaten prüfen
python3 Research/Study/clock_report.py validation

# Auch mit dem ursprünglichen Arbeitsverzeichnis der Versuche abgleichen
python3 Research/Study/clock_report.py validation --raw

# Beim ersten Erzeugen, nachdem die ganze Gruppe vorliegt
python3 Research/Study/clock_report.py validation --raw --write

# Alle sieben Gruppen ohne Rohdaten abgleichen, sobald sie vollständig sind
python3 Research/Study/clock_report.py all
```

Als Gruppe sind `primary`, `stress`, `transfer`, `validation`,
`cadence`, `coordination` und `offset` zulässig. Die ersten
beiden verwenden die Originalreihen des ersten Lernverfahrens im
Ordner `confirm`. Die Verfahren für `coordination` und `offset`
werden mit [der Entpackung von TA‑13](paired_runner.py) aus den
verknüpften Läufen entnommen. Für die drei weiteren Gruppen wird
jeweils der gleichnamige Arbeitsordner verwendet. `--write` setzt
`--raw` und genau eine vollständige Gruppe voraus. Eine schon
veröffentlichte abweichende Datei wird nicht ersetzt.

## Dateien je Gruppe

- `*-learner.json.gz` enthält im Feld `cases` je einen Datensatz
  pro veröffentlichtem Verlauf. Der Schlüssel ist der Originalschlüssel
  aus [Case](metrics.py). `cgm` enthält Werte oder `null`,
  `factors` den simulierten Faktor und `preFactor` dessen Median im
  letzten Einlauftag. `edits` nennt den ersten Schritt nach einer
  Modelländerung als Index ab null. `rescueCount` ist die Zahl der
  virtuellen Rettungen. Die Liste `changes` beginnt bei null und
  enthält jeweils Startindex und neue Modellklasse. Die Klassen
  sind wie im [Vergleichsplan](CLOCK_OVERLAP.md) mit 0 bis 3 kodiert.
  `sha256` verweist auf den kompletten ursprünglichen Rohverlauf.
- `*-pairs.csv` enthält 14 Zeilen pro Vergleichspaar. `signal`
  steht für `sensor` oder `model`, `day` für die Tage 1 bis 6.
  Die zusätzliche Zeile mit Tag 0 ist die Gesamtauswertung.
  Diese Zeile bei einer Summe über Tage ausschließen.
- `*-groups.csv` fasst die Fälle pro Szenario, Prüfregel,
  Startabweichung, Signal und Tag zusammen. `pairs` und `profiles`
  geben die Nenner an. Jedes Paar geht einmal ein. Alle Minuten sind
  Summen. Die Versuche mit verschiedenen Ausgangsprofilen 9301
  (`lower`) und 9302 (`higher`) werden getrennt gezählt.
- `*.json` enthält die Prüfsummen der beiden Ergebnistabellen,
  der verwendeten iPhone-Dateien und der drei Ausgabedateien.

## Lesebeispiel für die Spalten

`m12_min` sind beim Original 54 bis unter 70 mg/dl und beim
Lernverfahren 70 bis 180 mg/dl zum selben Zeitpunkt. `m21_min` ist
die umgekehrte Kombination. Die Summe der 16 Felder
`m00_min` bis `m33_min` ist `observed_min`. Mit
`missing_min` ergibt sich die vollständige Zeitachse. Die
Kennzeichnungen `target`, `low70` und `low54` sind getrennte
Sichten auf diese Matrix. `low70` enthält `low54` bereits.

| Endung | Bedeutung |
|---|---|
| `_both_min` | Im selben Bereich auf beiden Seiten |
| `_trio_only_min` | Nur bei Trio in diesem Bereich |
| `_learner_only_min` | Nur beim ausgewählten Lernverfahren in diesem Bereich |
| `_net_min` | Nur beim Lernverfahren minus nur bei Trio |
| `_bidirectional` | Anzahl der Paare mit positiven Zeiten in beiden einseitigen Kategorien |

Bei Tag 0 wird das beidseitige Vorkommen über alle sechs Tage
bestimmt. Das kann bei wechselnder Richtung zwischen Tagen
vorkommen, obwohl es an keinem einzelnen Tag vorkommt.
Die Originaltabellen enthalten tägliche Sensormessgrößen, aber
nur Sechstagesanteile für Plasma. Die tägliche Plasmaaufteilung
wird daher aus der Modellfolge neu bestimmt, gegen die
Sechstagessumme und die einzelnen Positionen geprüft. Der
Offline-Lauf kann die Ableitung aus den gesamten Rohdaten
allein nicht garantieren. Dafür gibt es den zweiten Abgleich mit
`--raw`.
