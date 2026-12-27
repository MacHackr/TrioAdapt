# TA‑12 reproduzieren

Zuerst [Fragestellung und Gültigkeit der Schranken](NECESSITY.md)
lesen. Der Versuch verwendet den explizit festgelegten Filter aus
TA‑10b, die Wiederholungen von TA‑10c und die zusätzlichen
Profilbedingungen aus TA‑11. Die vier neuen Modellprofile dürfen
nicht vor der überprüften Auswahl des Verfahrens erzeugt werden.

## Prüfung veröffentlichter Ergebnisse

In der Projektwurzel für die bereits vollständig archivierten
Gruppen ausführen. Die dynamischen Varianten bilden eine getrennte
Reihe und benötigen die **beiden** vollständigen TA‑02-Tabellen.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 Research/Study/schedule_analysis.py primary transfer validation coordination offset
python3 Research/Study/schedule_analysis.py primary --dynamic
```

Ohne Schreiboption werden die Dateien neu berechnet und gegen
das Archiv geprüft. Das benötigt keine lokalen Swift-Binärdateien.
Bei einer Wiederholung am ursprünglichen Commit werden die damals
gültigen Quellstände und Prüfsummen herangezogen. Das Archiv mit
den Zählern und Entscheidungsnachweisen ist ausreichend für die
Auswertung. Die tatsächliche erneute Erzeugung der Verläufe prüft
zusätzlich die Simulation und alle Eingaben.

## Simulationskontrollen und neue Messungen

Die gesonderte Programmdatei liegt in
`Research/.build/regime-reference/trio-study`. Eine Änderung der
Binärdatei oder der Prüfsummen erfordert ein getrenntes
Arbeitsverzeichnis. Niemals verschiedene Stände in einem
Messordner mischen.

```sh
python3 Research/Study/schedule_runner.py controls --probe
python3 Research/Study/schedule_runner.py controls --write
python3 Research/Study/schedule_runner.py primary transfer validation coordination offset --write
```

- Die Probe ist kein Ergebnis. Die anschließenden zwölf Kontrollen
  führen für zwei vorab festgelegte Aufgaben und sechs Verfahren
  alle 32 Terminpläne direkt aus. Jede direkte CSV-Datei muss mit
  der Rekonstruktion aus der jeweiligen Klasse bytegleich sein.
  Eine Klasse umfasst genau die Terminpläne, die denselben
  numerischen Verlauf und dieselben ausgeführten Änderungen haben.
- Erst nach allen zwölf Kontrollen die vollständigen Messreihen
  öffnen. In jeder Gruppe muss die festgelegte Kandidatenliste
  vollständig vorliegen, einschließlich der früheren Endpunkte
  ohne Eingriff, mit täglichen Terminen und gegebenenfalls dem
  Abstand von zwei Tagen. Die Prüfung umfasst jeden Zeitpunkt
  und alle virtuellen Quittungen.
- Bei Unterbrechung denselben Befehl wiederholen. Bereits vollständige
  Verläufe werden erneut geprüft. `--cache-only` verhindert eine
  Nachberechnung bei fehlenden Daten. Dieselben Kommandos ohne
  `--write` überprüfen einen unveränderten Ergebnisstand.
- Für die erstmalige Berechnung der Vergleichstabellen die beiden
  oberen Analysebefehle mit `--write` ausführen. Die Tabellen erst
  nach der Prüfung aller Fälle jeder Originalgruppe verwenden.

## Das Archiv lesen

**Schedules** enthält je Gruppe eine Zeile pro tatsächlich
simuliertem Klassenvertreter. Die 25 Zähler sind in der
Reihenfolge außerhalb 70–180, unter 70, unter 54 angegeben,
zuerst für sechs Tage Sensordaten, dann für Modellplasma.
Es folgen die Rettungszahl und sechs einzelne Sensortage.
Jeder Takt dauert fünf Minuten. Eine Ausgabe von 0 bei
`outside` entspricht 100 % Zielzeit.

Die fünf Zeichen unter `potential` sind die Entscheidungen bei
hypothetischer Prüfung am Ende von Tag 1 bis 5. `+` bedeutet
Erhöhung, `d` Absenkung, `s` stabil, `b` gesperrt und `l`
Stufengrenze. `offered`, `possible` und `executed` sind die
Bitmasken des jeweils ausgeführten Vertreters. `plans` ist die
Anzahl der zugehörigen Terminmengen. Die Dateien `*-links.csv`
verknüpfen die Klassen mit den vollständigen früheren Endpunkten.

**Comparisons** enthält Einzelfälle und Gruppen. In `*-cases.csv`
bezeichnen `lower` und `upper` die Grenzen aus nur zwei
Vergleichsläufen. `best_low` und `best_high` beziehen zusätzlich
die retrospektive Vollsuche ein, wo vorhanden. `witness` ist die
gewählte Terminmaske. Bei Gleichstand wird die Terminmenge mit den
wenigsten Angeboten und dann mit der kleinsten Maskenzahl gewählt.
`feasible` zählt alle geeigneten Terminpläne und `patterns` die
verschiedenen darin vorkommenden Änderungsmuster. Leere Felder
sind keine Nullen.

In `*-groups.csv` sind alle Eingriffszahlen Summen.
`fixed_percent` ist der Anteil der Fälle, in denen null
Änderungen reichen. `fixed_despite_edits` zählt die Teilmenge,
bei der die tägliche Prüfung tatsächlich etwas geändert hatte.
In `vs_daily_*` und `vs_target_*` steht die mittlere Differenz des
festen Profils zum genannten Bezug. Glukosezeiten in
Prozentpunkten, Rettungen als Zahl je Verlauf. Die Einzelfalldatei
führt die zugehörigen Differenzen als ganze Messzeitpunkte bzw.
Anzahlen. Positive TIR ist günstiger, positive TBR ungünstiger.

Unter `comparison_*` enthalten nur `fewer` und `more` anhand der
Grenzen eindeutige Unterschiede der nötigen Anpassungen gegenüber
dem gemeinsamen Trio-Ziel. `equal` bedeutet dasselbe eindeutige
Minimum. Bei `overlap` lassen die Grenzen mehrere Möglichkeiten
zu. `impossible` und `open` dürfen weder mit Gleichständen noch
mit fehlenden Eingriffen zusammengezählt werden.

## Zusätzliche Kontrollen mit unterschiedlichen Profilverläufen

[Plan und Anlass](NECESSITY_AUDIT.md). Erst nach den fünf vollständigen
Terminmatrizen. Die Messung benötigt die ursprünglichen Steuerdaten
und die Klassen im separaten Ordner `Research/.build/schedule-review`.
Der Prüfer liest die Klassen ausschließlich aus diesem Bestand. Die
neuen 896 direkten Verläufe liegen unter `branches` im selben Ordner.

```sh
python3 Research/Study/schedule_branches.py --write
python3 Research/Study/schedule_branches.py --cache-only
python3 Research/Study/schedule_branches.py
```

Der erste Befehl erzeugt die direkten Kontrollen und schreibt den
verknüpften Nachweis in `TA12/Schedules/branches.json`. Der zweite
wiederholt den vollständigen Bytevergleich ohne Neuberechnung.
Der dritte benötigt nur das Repository. Er prüft anhand aller fünf
Gruppen erneut die Auswahl, die vollständige Zuordnung der 32
Terminpläne, ausgeführte Änderungen und die Übereinstimmung der
Prüfsummen jedes Klassenvertreters mit einer direkten Berechnung.
Die übrigen Einzelprüfsummen sind ohne die Verläufe nur formal
prüfbar. Die Anzahl unterschiedlicher Verläufe pro Aufgabe ist ein
Merkmal der Überprüfung. Sie ist kein Maß für die Güte der Regler.
