# Zweistufige Auswahl TA‑04

Diese Tabellen dokumentieren die **Entwicklung** der zwei verbundenen
Erweiterungen. Sie sind kein unabhängiger Vergleich mit Trio. Der
[vorab gesicherte Plan](../../../Study/FORECAST_SEARCH.md) steht in
`5949cc143`. Swift-Quellstand `87448485d`, Suchprogramm `e7647fc1d`.
[Prüfsummen](search-manifest.json) binden den historischen Release-Build
und die zur Ausführung benutzten Skripte. Die Python-Prüfung benötigt
keinen lokal archivierten Build.

- `stage*-counts.csv` enthält alle Zähler. Index −1 ist die gesperrte
  TA‑01-Auswahl, 0 die erste kombinierte Fassung. Positive Indizes 1–512
  gehören zum deterministischen Halton-Plan. Alle Zeitangaben mit der
  Endung `Steps` sind Anzahlen von Fünf-Minuten-Schritten.
- `stage*-ranking.csv` enthält die vollständige Rangfolge der Kandidaten.
  `priority` ist der exakte Bruch P für Mehrbelastung durch tiefe Werte.
  `score` entspricht S, dem gewichteten Mittel mit Zusatzgewicht auf die
  ungünstigsten Verläufe und verlorene Zielzeit. `sim` und `hov`
  unterscheiden die Modellfamilien. Positive Differenzen bei `outside`
  bedeuten weniger Zeit im Zielbereich.
- Jede Tabellenzeile lässt sich mit `forecast_freeze.py` aus den
  ganzzahligen Daten und der Indexnummer rekonstruieren. Die unabhängige
  Kontrolle der schnellen Messung mit vollständigen CSV-Verläufen umfasst
  alle 1.092 Fälle der Indizes −1 und 0 über beide Stufen.

## Erste Stufe

21.588 Fälle einschließlich Bezugsregler. 497 von 513 Kandidaten
erreichen P = 0. Das besagt lediglich, dass acht getrennte Mittelwerte
der Zeit unter den Grenzwerten nicht ansteigen. Es ist kein Schutz vor
einem einzelnen schlechten Verlauf. Der Startpunkt landet auf Platz
189, nimmt daher zusätzlich zu den ersten 24 an der zweiten Stufe teil.
Der erste Rang von Index 375 in dieser Stufe legt die Auswahl nicht fest.

```bash
python3 Research/Study/forecast_freeze.py --first-only
```

## Zweite Stufe und Festschreibung

**Keine der 25 Varianten erreicht P = 0.** Bei 13.104 Fällen einschließlich
Bezugspunkt zeigen die zwei vordersten Varianten dieselbe kleinste
Verschlechterung P = 125/1512. Index **477** hat mit S = 35,060619 den
geringeren gewichteten Verlust als Index 451 mit S = 36,747432. Der
Startpunkt erreicht Rang drei. Die eigentliche Prüfung erfolgt mit 477,
auch für die isolierten Komponenten. Die Prüfung umfasst damit bewusst
eine Variante mit beobachtetem Nachteil.

| Differenz von 477 gegenüber dem lernenden TA‑01-Regler | simglucose | Hovorka |
|---|---:|---:|
| Zielzeit am Sensor | −0,14378 | +0,58676 |
| Sensor unter 70 mg/dl | −0,00448 | −1,07777 |
| Sensor unter 54 mg/dl | **+0,00344** | −0,10093 |
| Modell unter 70 mg/dl | −0,00620 | −1,34566 |
| Modell unter 54 mg/dl | 0 | −0,15260 |

Werte in Prozentpunkten über alle Entwicklungsfälle der zweiten Stufe,
einschließlich der Belastungsszenarien. Im simglucose-Teil stehen 49
statt 39 Messpunkte unter 54 mg/dl in insgesamt 168 Läufen. Alle sechs
abweichenden Fallpaare betreffen künstliche Druckartefakte. Profil 001
mit Startwert 9021 trägt +2 und +6 Punkte bei, Profil 002 mit demselben
Startwert −1 und −1 sowie mit 9023 jeweils +2. Die unterschiedliche
Richtung bei Sensor und Modell ist ein Grund, künftige Störungen
ausdrücklich zu prüfen. Die Beobachtung berechtigt nicht dazu, niedrige
Sensorwerte generell zu verwerfen oder Ergebnisse auszublenden.

```bash
python3 Research/Study/forecast_freeze.py
```

Der Befehl überprüft beide Stufen einschließlich aller **34.692**
Messreihen und der [14 Koeffizienten](../../../../Trio/Sources/APS/TrioAdapt/Generated/ForecastSelection.swift).
Eine Wiederholung der Suche auf demselben Host ist mit den Befehlen
im [Ausführungsabschnitt](../../../Study/FORECAST_SEARCH.md#ausführung)
möglich. Für den historischen Programmstand einen separaten Archivordner
verwenden, ohne den aktiven Branch oder die Vergleichsreferenz zu ändern.
