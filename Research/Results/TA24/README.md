# TA‑24 · Gleiche Zielzeit, andere Minuten?

[Versuchsplan](../../Study/CLOCK_OVERLAP.md) ·
[Tabellen und Prüfung](../../Study/CLOCK_OVERLAP_RUN.md) ·
[Tiefphasen und Modellplasma](../Exposure/README.md)

Zwei Regler können gleich lange im Zielbereich liegen und dabei
zu verschiedenen Zeitpunkten außerhalb des Bereichs sein. Wir
vergleichen ihre virtuellen Verläufe zur selben Modellminute
und zählen, wann genau einer der beiden im jeweiligen Bereich ist.

Die Angaben in den folgenden Tabellen sind **Minuten pro Paar**
im angegebenen Zeitraum. Die Dateien daneben enthalten die genauen
ganzzahligen Summen. Alle Vergleiche verwenden dieselben äußeren
Reize. Folgen früherer Entscheidungen können in beiden Welten
unterschiedlich sein. Das ist eine nachträgliche Beschreibung der
Simulation und keine weitere Prüfung eines klinischen Nutzens.

## Kombination bei 201–208

[Gruppen](validation-groups.csv) · [Paare](validation-pairs.csv) ·
[Lernkurven](validation-learner.json.gz) · [Prüfsummen](validation.json)

Bei dauerhaftem Rückgang und täglicher Prüfgelegenheit liegt die
Kombination laut Sensor im Mittel 9,375 Minuten weniger unter 70 mg/dl.
In **fünf von acht Paaren** gibt es jedoch sowohl Zeitabschnitte,
die nur mit der Kombination niedrig sind, als auch andere, die nur
mit Trio niedrig sind. Im Plasma liegt die Kombination im Mittel
15,625 Minuten länger unter 70. Hier sind ebenfalls fünf der acht
Paare in beiden Richtungen betroffen.

| Sechs Tage mit Rückgang | Nur Trio | Nur Kombination | Beide | Differenz |
|---|---:|---:|---:|---:|
| Zielbereich, Sensor | 210,625 | 141,25 | 7.558,125 | −69,375 |
| Zielbereich, Plasma | 230,625 | 123,125 | 7.538,125 | −107,5 |
| Unter 70, Sensor | 72,5 | 63,125 | 156,25 | −9,375 |
| Unter 70, Plasma | 54,375 | 70 | 164,375 | +15,625 |

Im [Beispiel 202 / 9101](../Exposure/README.md) mit denselben
Bedingungen betragen die niedrigen Sensorzeiten nur mit Trio
95 Minuten, nur mit der Kombination 70 und gemeinsam 145.
Im Modellplasma sind es 20, 150 und 125 Minuten. So entstehen beim
selben Paar −25 Minuten laut Sensor und +130 Minuten im Modell.
Auch das Vorzeichen der Zielzeit dreht sich von +105 auf −75.
Das Modellplasma ist ein zusätzliches Signal der Simulation.

## Mahlzeitengedächtnis bei 301–308

[Gruppen](coordination-groups.csv) · [Paare](coordination-pairs.csv) ·
[Lernkurven](coordination-learner.json.gz) · [Prüfsummen](coordination.json)

**3,75 Minuten mehr Zielzeit in sechs Tagen** stehen bei
dauerhaftem Minderbedarf mit täglicher Prüfung **543,75 Minuten
unterschiedlicher Zuordnung zum Zielbereich** gegenüber. Alle acht
Paare enthalten Abschnitte mit Vorteil für die eine und andere
Abschnitte mit Vorteil für die andere Seite. Schon der Tagesvergleich
wechselt die Richtung. Am ersten Tag sind es im Mittel +39,375,
am vierten −29,375 Minuten im Sensorziel.

| Sechs Tage mit Rückgang | Nur Trio | Nur Gedächtnis | Beide | Differenz |
|---|---:|---:|---:|---:|
| Zielbereich, Sensor | 270 | 273,75 | 7.352,5 | +3,75 |
| Zielbereich, Plasma | 267,5 | 286,875 | 7.303,75 | +19,375 |
| Unter 70, Sensor | 208,125 | 83,125 | 91,875 | −125 |
| Unter 70, Plasma | 217,5 | 73,125 | 83,75 | −144,375 |

Für Profil 308 fällt der Einzelvergleich anders aus. An
475 Sensorminuten liegt allein Trio im Ziel, an 135 allein das
Gedächtnis. An 250 Minuten ist nur das Gedächtnis unter 70,
an 55 nur Trio. Im Modellplasma betragen die entsprechenden
niedrigen Zeiten 245 und 25 Minuten. Diese Ergebnisse gehören
zum [Modellvergleich TA‑07](../TA07/README.md).
