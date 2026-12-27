# Gemeinsame Fallprüfung reproduzieren

[Fragestellung und Kriterien](JOINT_CASES.md) ·
[Ergebnisse](../Results/TA15/README.md)

Aus dem Projektverzeichnis mit den in dieser Studie festgehaltenen
Python-Abhängigkeiten. Die vollständigen zusammengefassten Messwerte
genügen. Kein Swift-Neubau und keine privaten Rohdaten nötig.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -m unittest discover -s Research/Study -p 'test_joint*.py'
for group in primary transfer validation coordination offset; do
  python3 Research/Study/joint_analysis.py "$group" --stage controllers
  python3 Research/Study/joint_analysis.py "$group" --stage trio
done
python3 Research/Study/joint_analysis.py primary --stage dynamic
```

Der jeweilige Referenzaufruf setzt alle Messwerte dieser Gruppe
voraus. Der erste Aufruf pro Gruppe und Stufe zur Erzeugung benötigt
`--write`. Anschließend den Aufruf ohne `--write` wiederholen.
Zum Prüfen eigener Varianten mit `--output` einen leeren Ordner
wählen. Die Prüfungen überschreiben keine abweichenden Ergebnisse.

## Zuordnung

1. `joint_tables.load_matrix` übernimmt aus TA‑13 die Sollfälle
   und die vollständigen nominellen Tabellen je Verfahren mit zehn
   Verläufen pro Profil und Startwert. Jede Auswertung verwendet
   die in TA‑13 festgelegten Vergleiche. Die Wahl der Richtungen,
   die Anzahl vorheriger Änderungen und das Ansprechen auf einen
   Wechsel beeinflussen die Aufnahme in die Gruppe nicht.
2. `joint_cases` rekonstruiert aus den Zeitanteilen die ganzzahligen
   Anzahlen. Es prüft die Deckung der sechs Tagesabschnitte je
   Verlauf. Je Fall ist die Einheit **Minuten**, bei Profilen und
   Gruppen werden die **Summen** gespeichert. Für einen Mittelwert
   durch `n` teilen. Die Spalten `edits`, `reference_edits` und
   `change` zählen Änderungen, `*_rescues` Differenzen der Rettungen.
   `signal` und `reference_signal` zählen Fälle mit der definierten
   Faktorreaktion oder ohne ein Fehlsignal im stabilen Fall.
3. `joint_verify` setzt bei den gleichen vier Messzeilen neu an.
   Dezimalrechnung und Bitmasken bestimmen die Vergleichsrichtungen
   der 6, 14 und 50 Glukose- und Rettungsgrößen. Für den Aufwandsvorteil
   muss zusätzlich die Differenz der Änderungen strikt negativ sein.
   Mengenoperationen zählen gemeinsame Treffer. Jeder Tabellenwert
   muss vor der Veröffentlichung mit dem ersten Rechenweg übereinstimmen.
4. `joint_analysis` bindet die Skripte und geladenen Messungen über
   Prüfsummen an das Manifest. Die enthaltenen SHA-256-Werte der
   Messungen betreffen eine kanonische Darstellung der eingelesenen
   Zahlen einschließlich ihrer ursprünglichen Verlaufssignaturen.

## Ausgabedateien unter TA15/Analysis

| Endung | Zeile |
|---|---|
| `-cases.csv` | Ein Profil, Startwert, Szenario und Vergleich. Enthält auch die täglichen Differenzen. |
| `-profiles.csv` | Ein Profil, Szenario und Vergleich. `successes` zählt Einzelfälle, `all_seeds` verlangt sämtliche Startwerte dieses Profils. |
| `-summary.csv` | Ein Szenario und Vergleich. Die fünf Kategorien ergeben gemeinsam `n`. |
| `-directions.csv` | Ein Anstieg und Abfall bei gleicher Dauer mit demselben Fallindex. `up_and_down` verlangt alle Bedingungen auf beiden Seiten, `cohort` verlangt sie beim Mittelwert. |
| `.json` | Eingänge, Anzahl Profile und Fälle, Stufe, Vergleiche, Zeilenanzahlen, Prüfsummen. |

`six`, `goal`, `guarded`, `daily` und `reverse` sind Entscheidungen
für die jeweilige Zeile anhand ihrer Summen. In den Gruppentabellen
unterscheiden sich diese daher von `six_cases`, `fewer_met`,
`guarded_cases`, `daily_cases` und `reverse_cases`. Letztere zählen
einzeln erfüllte Fälle. `mean_profiles` zählt erfolgreiche Profilmittel
und `all_profiles` Profile mit durchgehendem Erfolg. `reference_active`
ist der Nenner der Fälle mit einer Änderung im Vergleichsarm. Bei null
gibt es keine bedingte Quote. Die Markierung `daily` verschärft die
Bedingungen anhand jeder Tagesglukose und bezeichnet keinen dritten
Terminplan.

Die Spalten für `fixed` und `standard` stehen für festes Profil und
tägliche Prüfung. Gruppen mit dem Zusatz `offset-low` und `offset-high`
berichten getrennt über die zwei Anfangsbedingungen. In der gemeinsamen
Zeile `offset` zählen weiterhin nur vier Profile. Keine Addition dieser
drei Auswertungen.
