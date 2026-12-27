# Wenn die niedrigen Minuten und die einzelnen Abschnitte auseinanderlaufen

**Weniger Zeit im niedrigen Bereich kann mit mehr einzelnen
Abschnitten oder mehr simulierten Rettungen einhergehen.**
Diese [ergänzende Auswertung](../../Study/EXPOSURE.md) arbeitet
mit bereits vorhandenen Messgrößen. Eine Folge von mindestens
drei Werten unter einer Grenze zählt als ein Abschnitt ab
15 Minuten. Kürzere Folgen gehen in die Gesamtzeit und die
längste Folge ein. Fehlende Werte trennen Abschnitte. Alle
Zahlen beziehen sich auf die sechs Tage nach dem Einlauf.

Die Tabellen vergleichen die jeweils bezeichnete Entwicklung
links mit der Originalreferenz rechts. Die Zeitanteile der
Hauptauswertung behalten ihren eigenen Stellenwert. Ein
Messwert unter 54 ist auch in der Zeit unter 70 enthalten.
Alle Rettungen beruhen auf derselben künstlichen Regel.

## Erster Entwurf auf 003–010 mit täglicher Prüfung

Je 32 Verläufe pro Seite. Die Zahlen sind **Summen**, keine
Minuten pro Person. Insgesamt werden je Zeile und Regler 276.480
Minuten ausgewertet.

| Bedarf | Minuten unter 70 | Abschnitte ab 15 min unter 70 | Davon unabhängig gezählt unter 54 | Rettungen |
|---|---:|---:|---:|---:|
| Anstieg | 50 / 160 | 2 / 6 | 0 / 0 | 0 / 1 |
| Rückgang | 1.365 / 2.160 | 26 / 41 | 1 / 4 | 25 / 41 |
| Eintägiger Anstieg | 635 / 680 | 18 / 18 | 0 / 0 | 8 / 9 |
| Eintägiger Rückgang | 450 / 975 | 10 / 18 | 0 / 3 | 6 / 18 |
| Stabil | 250 / 805 | 7 / 17 | 0 / 1 | 3 / 12 |

Bei dauerhaftem Rückgang sinkt die Zeit unter 70 in 17 Paaren.
In einem davon steigt die Zahl der niedrigen Abschnitte. Im
Beispiel **009/4103** werden aus 405 Minuten 310, die längste
Folge schrumpft von 105 auf 90 Minuten, die Zahl der Abschnitte
steigt aber von fünf auf sechs. Die Zeit im Zielbereich nimmt
um 110 Minuten zu, die Zeit unter 54 sinkt um fünf Minuten,
eine von zwei Änderungen entfällt. Der Fall zählt folgerichtig
zu den drei Paaren mit weniger Änderungen und günstigen oder
gleichen Sensorzeiten beim Rückgang in [TA‑15](../TA15/README.md).
Die zusätzliche Aufschlüsselung zeigt eine weitere Eigenschaft
dieses Verlaufs.

Bei stabilem Bedarf hat **009/4101** 95 statt 180 Minuten unter 70
und keinen Profilwechsel statt einem, zugleich zwei statt einer
Rettung. Die Anzahl der Messwerte ist kein Ersatz für die
Anzahl solcher Ereignisse.

[Alle 320 Paare](primary-trio-cases.csv) ·
[Zehn Gruppen](primary-trio-groups.csv) ·
[Prüfsummen](primary-trio.json)

## Spalten

`*_left` und `*_right` enthalten ganze Minuten (`*_min`)
oder Anzahlen. `*_delta` in den Falltabellen ist links minus
rechts. `*_less`, `*_equal` und `*_more` in den Gruppentabellen
zählen Fälle. `observed_min` gilt für jede Seite einzeln.
`lower70_any` zählt Fälle mit weniger Minuten unter 70 und
entweder mehr Abschnitten unter 70, längerer längster Folge
oder mehr Rettungen. `saved_and_zones` verlangt weniger Änderungen
in demselben Paar ohne Verschlechterung der drei Sensoranteile.
`saved_and_zones_other_rise` zählt daraus Fälle mit mindestens
einer der drei genannten Zunahmen oder mehr Abschnitten unter 54.
Alle Flaggen sind als 0 oder 1 je Paar gespeichert. Für das
Modellplasma werden die vollständigen 8.640 Minuten berücksichtigt.
