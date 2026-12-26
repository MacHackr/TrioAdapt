# TA‑07 · Erinnerung an frühere Mahlzeiten

Teil des [Plans für die Fortsetzungen](../Study/FORKS.md). Beobachtbare
Information und nachträglich erzeugtes Lernziel werden getrennt
behandelt. Das Gedächtnis gehört immer genau einem virtuellen Durchlauf.
Bei einem neuen Profil, falscher zeitlicher Reihenfolge oder fehlender
Quittung wird es neu aufgebaut. Kein Schreiben auf ein Gerät oder in
einen Datenspeicher der App.

## Beobachtung an einer Meldung

Jeder Takt t enthält eine optionale Sensormessung, eine mögliche
Rettung, eine mögliche Mahlzeitenmeldung, den Zustand des virtuellen
Profils und die Quittung t−1. Die Entscheidung t ist noch unbekannt.
Der Wert t kann daher zur **vorhergehenden** Episode beitragen.
Eine neue Episode beginnt erst nach Wahl der Stufe.

Die folgenden Merkmale sind ganzzahlig. Das erleichtert die unabhängige
Rekonstruktion aus dem gemessenen Verlauf und die Übertragung eines
Baummodells zwischen Python und Swift. CGM-Werte werden als ganze mg/dl
im synthetischen Raster dargestellt. Ein fehlender Absolutwert wird mit
0, ein fehlender Unterschied mit −999 kodiert. Mittelwerte nichtnegativer
Größen werden abgerundet. Es wird keine Profilnummer, Uhrzeit,
Modellkennung oder wahre Mahlzeitengröße verwendet.

| Position ab 0 | Merkmal |
|---|---|
| 0–2 | Aktueller Sensorwert, gemeldete Gramm, Rettungsindikator. Einzige Merkmale der Kontrolle ohne Gedächtnis. |
| 3–4 | Voriger globaler Faktor und seine Unsicherheitsgröße, beide mit 1.000 multipliziert und auf die nächste ganze Zahl gerundet. Bei Neustart 1.000 und 0. |
| 5 | Sensoränderung seit genau sechs Takten bei zwei verfügbaren Endpunkten. Keine Interpolation. |
| 6–13 | Die jüngsten 24 Takte einschließlich t. Gültige Werte, Minimum, Maximum, Mittel, Zahl unter 80, Zahl über 180, Rettungszahl und Anzahl der erhaltenen Quittungen mit auf null gesetztem Stundenanteil. |
| 14–21 | Wie zuvor, aber über die jüngsten 144 Takte. |
| 22 | Zahl der nutzbaren Episoden, höchstens fünf. |
| 23–31 | Neun Größen der jüngsten nutzbaren Episode. |
| 32–40 | Dieselben neun Größen über die bis zu fünf Episoden, mit dem doppelten Gewicht für die jüngste. |

Die Grenze 80 dient allein als Merkmal der Simulation. Sie ändert keine
Auswertungsschwelle. Die beiden Zeitfenster können am Anfang oder nach
einem Neustart kürzer sein. Eine gerade neu eingegangene Quittung zählt
mit dem Eingangstakt. Eine fehlende Quittung ist keine Nullabgabe.

## Episoden

Die Folge beginnt mit der **ersten Messung nach** einer Meldung.
Abschluss nach 60 Takten, oder früher an der nächsten Meldung. Die
frühere Episode kann nur berücksichtigt werden, wenn mindestens 42 Takte
vorliegen und mindestens 90 % ihres Fensters Sensorwerte besitzen. Diese
Festlegung verringert Überlappungen, kann bei kurzen Abständen und
häufigen Lücken aber systematisch Information entfernen. Die jüngste
nutzbare Episode kann deshalb älter als die letzte Mahlzeit sein.
Eine neue Meldung eröffnet immer eine eigene Episode. Rettungen eröffnen
keine. Eine ungemeldete Mahlzeit ist nicht erkennbar.

Die neun Größen in Reihenfolge sind

1. gemeldete Gramm bei Beginn,
2. tatsächlich gewählte Stufe 0 bis 3,
3. höchster beobachteter Wert der ersten 24 Takte,
4. niedrigster beobachteter Wert danach,
5. Mittelwert der beobachteten Werte danach,
6. Zahl der Werte unter 80 im gesamten Fenster,
7. Zahl der Rettungen im gesamten Fenster,
8. Zahl der Quittungen mit Stundenanteil null,
9. letzter verfügbarer Sensorwert des Fensters.

Ohne verwertbare Episode bleiben beide Neunerblöcke null. Eine
ausgelassene Messung zählt nicht als Tief. Die gespeicherten
Zusammenfassungen können eine späte fallende Reaktion beschreiben.
Sie enthalten auch die früheren Entscheidungen. Es handelt sich
um **Rückkopplungsdaten**, nicht um eine physiologische Messung der
Empfindlichkeit.

## Abgrenzung zum Lernziel

Die vier Kopien der Studienumgebung müssen exakt denselben Vektor
liefern, bevor die jeweilige Fortsetzung beginnt. Das Lernziel bezieht
sich auf die folgenden fünf Stunden einschließlich etwaiger späterer
Meldungen. Die nächste reale Entscheidung im virtuellen Versuch wird
wieder aus der bis dahin entstandenen **eigenen** Geschichte getroffen.
Sie kann damit von der zuvor für die Datenerzeugung vorgegebenen Folge
abweichen. Der langfristige Test mit Rückkopplung ist deshalb nötig.
