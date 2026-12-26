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
