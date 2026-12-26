# TA‑04 · Erster Entwicklungstest

**Entwicklungsdaten.** Die Ergebnisse dienten der Weiterentwicklung. Sie
prüfen weder die unabhängigen Fälle von TA‑04 noch den Vergleich mit Trio.
Die Spalte `adapt` bezeichnet den bereits lernenden TA‑01-Regler. Hier wird
nur der Zusatznutzen der beiden neuen Verfahren untersucht.

Sechs virtuelle Profile, zwei Startwerte, 14 Verläufe und zwei Prüfregeln,
insgesamt 336 Fälle je Verfahren. [Versuchsplan und Verfahren](../../Study/FORECAST.md).
Die folgende Übersicht gewichtet jeden Fall innerhalb einer Modellfamilie
gleich. Es sind bewusst auch schwierige Szenarien enthalten. Die Häufigkeit
im Versuchsplan sagt nichts über die Häufigkeit im Alltag aus.

| Familie | Verfahren | TIR % | <70 % | <54 % | Modell <70 % | Eingriffe je Fall¹ | Änderungen² |
|---|---|---:|---:|---:|---:|---:|---:|
| simglucose | adapt | 97,865 | 0,086 | 0,007 | 0,033 | 0,179 | 0 |
| | reversible | 97,626 | 0,094 | 0,010 | 0,073 | 0,161 | 5 |
| | calibrated | 97,738 | 0,081 | 0,005 | 0,056 | 0,143 | 3 |
| | combined | 97,780 | 0,075 | 0,006 | 0,055 | 0,161 | 2 |
| Hovorka | adapt | 84,702 | 2,286 | 0,248 | 2,257 | 4,152 | 86 |
| | reversible | 84,629 | 2,408 | 0,262 | 2,406 | 4,567 | 91 |
| | calibrated | 85,589 | 1,039 | 0,098 | 1,060 | 1,978 | 54 |
| | combined | 85,604 | 1,095 | 0,097 | 1,102 | 2,036 | 55 |

Die ersten drei Zeitanteile verwenden den simulierten Sensor. „Modell“
bezieht sich auf die dem Regler verborgene Glukose der virtuellen Strecke.
¹ Simulierte Rettungseingriffe in sechs Tagen. ² Gesamtzahl der Änderungen
durch die gemeinsame Prüfregel in 56 bzw. 112 Fällen mit dieser Regel.
Bei festem Profil sind Änderungen konstruktionsbedingt ausgeschlossen.

## Was die Mittelwerte verdecken

- In Hovorka erklärt die Prognoseanpassung den größten Teil der Verringerung
  tiefer Werte. Die neue Bedarfsschätzung allein **erhöht** dort TBR70
  und die Änderungszahl. Die Kombination ist bei TBR70 etwas schlechter
  als die Prognosekorrektur allein. In 18 von 224 Paaren steigt TBR70
  gegenüber `adapt`. In 4 Paaren steigt TBR54.
- In simglucose liegt die Zielzeit bereits sehr hoch. Der simulierte Sensor
  zeigt im Mittel weniger Zeit unter 70 mg/dl, die Modellglukose dagegen
  mehr. Bei der Kombination steigt in 8 von 112 Paaren die Sensor-TBR70,
  in 2 die Sensor-TBR54. Alleinige Bewertung am Sensor wäre irreführend.
- Bei festem Profil und fehlenden Mittagsmeldungen sinkt die Zahl scheinbarer
  globaler Wechsel mit der Kombination bei Hovorka von 7 auf 2 der 8 Fälle,
  bei simglucose von 4 auf 3 der 4 Fälle. Die zusätzlich nötige Evidenz
  kostet Zeit. Bei Hovorka steigt die begrenzte mittlere Reaktionszeit für
  dauerhaften Mehrbedarf von 13,50 auf 17,50 Stunden.
- Nach dem 24-Stunden-Impuls mit Minderbedarf erholt sich die Schätzung
  bei festem Profil im Mittel nur wenig schneller. In Hovorka sinkt die
  begrenzte mittlere Rückkehrzeit von 15,38 auf 15,00 Stunden, in
  simglucose von 21,00 auf 20,50 Stunden. Die Zielzeit am Folgetag fällt
  dabei von 85,50 auf 85,37 % bzw. von 97,57 auf 96,79 %.
- Der größte einzelne Zielzeitverlust der Kombination liegt bei
  −3,47 Prozentpunkten mit Messlücke im Profil 901, Startwert 9002,
  bei beiden Prüfregeln. Das sind zwei gekoppelte Beobachtungen desselben
  Verlaufs, keine zwei unabhängigen Replikationen.

Die anschließende Suche soll deshalb auch die verborgene Modellglukose,
Rückkehr, Eingriffe und ungünstige Einzelverläufe berücksichtigen.
Der Regler erhält keinen Zugriff auf die Bewertungsdaten.

## Nachvollziehen

Quellstand `736b934e3`, Linux-Release mit Swift 6.2.3.
SHA-256 `60b27633367e4f6c7066fdab01fd41d48de73481c384e1bbb2d43361e066a9bf`.
Die Falltabelle enthält die Prüfsummen der vollständigen Verläufe sowie der
äußeren Ereignisse. Die Zusammenfassung wird aus den Paaren neu erzeugt.

```bash
python3 Research/Study/development.py --output Research/.build/first-check
cmp Research/.build/first-check/development-summary.csv Research/Results/Forecast/development-summary.csv
```
