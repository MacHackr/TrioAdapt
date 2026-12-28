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

## Kombination auf den Profilen 201–208

Bei dauerhaftem Rückgang und täglicher Kontrolle ergeben sich
über acht Verläufe 1.755 statt 1.830 Minuten unter 70.
Die Anzahl von Abschnitten ab 15 Minuten sinkt leicht auf
34 statt 35. Die simulierten Rettungen nehmen auf 44 statt
40 zu. Vier der acht Paare zeigen eine kürzere niedrige
Sensorzeit. In zwei davon nimmt die niedrige Plasmazeit zu.

Das einzige Paar beim dauerhaften Rückgang mit gemeinsamem
Erfolg in [TA‑15](../TA15/README.md) ist **202/9101**.
Hier wächst bei täglicher Prüfung die Zielzeit des Sensors
von 6.895 auf 7.000 Minuten. Die folgende Tabelle trennt die
beiden Messgrößen.

| 202/9101, tägliche Prüfung | Kombination | Trio |
|---|---:|---:|
| Änderungen | 1 | 2 |
| Sensorminuten unter 70 | 215 | 240 |
| Sensorminuten unter 54 | 30 | 40 |
| Sensorabschnitte ab 15 Minuten unter 70 | 7 | 4 |
| Längster Abschnitt unter 70 in Minuten | 65 | 75 |
| Simulierte Rettungen | 7 | 5 |
| Minuten im Modellplasma unter 70 | 275 | 145 |

Der Abgleich der Rohwerte von Takt 576 bis 2.303 zeigt,
wie sich die Zeit unter 70 zusammensetzt. Bei der Kombination
sind 165 Minuten auf beiden Seiten niedrig, 50 nur im Sensor
und 110 nur im Modellplasma. Bei Trio sind es 115, 125 und
30 Minuten. Das Modellplasma ist ein berechneter Zustand.
Es handelt sich um keine real gemessenen Blutwerte.

[Alle 80 Paare](validation-trio-cases.csv) ·
[Zehn Gruppen](validation-trio-groups.csv) ·
[Prüfsummen](validation-trio.json)

## Mahlzeitengedächtnis auf den Profilen 301–308

Bei dauerhaftem Rückgang und täglicher Kontrolle sind es
über acht Verläufe 1.400 statt 2.400 niedrige Minuten, 29
statt 39 Abschnitte ab 15 Minuten unter 70 und 34 statt
59 simulierte Rettungen. In sechs Paaren sinkt die niedrige
Sensorzeit. In einem davon (**306/9201**) steigt die Zahl
der Abschnitte von vier auf fünf, obwohl die längste Folge
von 65 auf 55 Minuten schrumpft und die 30 Minuten unter 54
ganz entfallen. Dort spart das Gedächtnis eine Änderung,
verliert aber 90 Minuten Zielzeit. In den zwei Paaren mit
weniger Änderungen und ohne Einbußen bei den Sensoranteilen
nimmt keine der zusätzlich gezählten Größen zu.

Bei dauerhaftem Anstieg unter täglicher Prüfung gibt es für
308 insgesamt 30 Minuten unter 70, davon 20 Minuten am Stück.
Nur diese längste Folge erfüllt die 15-Minuten-Regel. Bei Trio
gibt es keine niedrigen Sensorwerte. Die Zahl der simulierten
Rettungen beträgt in beiden Fällen null.

[Alle 80 Paare](coordination-trio-cases.csv) ·
[Zehn Gruppen](coordination-trio-groups.csv) ·
[Prüfsummen](coordination-trio.json)

## Zeitgleiche Sensor- und Plasmakategorien der Referenz auf 201–208 und 301–308

Der direkte Vergleich im selben Originalverlauf hält Zeit und
Regler fest. Je acht Profile mit dauerhaft sinkendem Bedarf
und täglicher Prüfung. Jede Zeile teilt 69.120 Minuten in
vier Gruppen ohne Messlücken.

| Profile | Schwelle | Beide darunter | Nur Sensor | Nur Modellplasma | Beide darüber oder gleich |
|---|---:|---:|---:|---:|---:|
| 201–208 | 70 | 1.200 | 630 | 550 | 66.740 |
| 201–208 | 54 | 145 | 110 | 170 | 68.695 |
| 301–308 | 70 | 1.805 | 595 | 605 | 66.115 |
| 301–308 | 54 | 240 | 165 | 200 | 68.515 |

Bei 301–308 unterscheiden sich die gesamten niedrigen Zeiten
unter 70 nur um zehn Minuten. An 1.200 Minuten liegen
Sensor und Modellplasma dennoch auf unterschiedlichen Seiten
der Grenze. Die reine Zeitdifferenz verschleiert diese
Verschiebung. Die Zuordnung gilt für den ungerundeten
Modellwert zu Beginn des Fünf-Minuten-Takts.

[Alle Werte 201–208](validation-plasma.csv) ·
[Alle Werte 301–308](coordination-plasma.csv) ·
[Herleitung und Format](../../Study/EXPOSURE.md#wenn-sensor-und-modell-voneinander-abweichen)

## Zeitgleiche Sensor- und Plasmakategorien der Hauptreferenz

Über 32 tägliche Prüfverläufe je Richtung mit Trio 1.1.0.
Jede Zeile enthält 276.480 Minuten der sechs Auswertungstage
aller 32 Verläufe. Die vier Kategorien ergeben zusammen die
Beobachtungsdauer, jeweils ohne Sensorlücke.

| Bedarf | Grenze | Beide darunter | Nur Sensor | Nur Modellplasma | Beide darüber oder gleich |
|---|---:|---:|---:|---:|---:|
| Anstieg | 70 | 25 | 135 | 90 | 276.230 |
| Anstieg | 54 | 0 | 0 | 0 | 276.480 |
| Rückgang | 70 | 1.190 | 970 | 495 | 273.825 |
| Rückgang | 54 | 20 | 85 | 55 | 276.320 |

Im Rückgang fallen 1.190 der 2.160 niedrigen Sensorminuten
mit niedrigen Plasmawerten zusammen. Weitere 495 Minuten sind
nur im Modellplasma niedrig. Der Vergleich benutzt bewusst
keine nachträgliche Zeitverschiebung zwischen den Signalen.
Die Minuten sind zeitlich abhängig und geben keine Zahl
unabhängiger Ereignisse an.

[Alle 320 Referenzfälle mit beiden Schwellen](primary-plasma.csv) ·
[Prüfsummen](primary-plasma.json)

## TA‑11 · Drei niedrigere Einzelwerte und eine höhere Summe

Beim dauerhaften Rückgang und **15 % zu hohem Startprofil**
sinkt bei täglicher Prüfung in drei der vier virtuellen Profile
die Zeit unter 70 mg/dl mit dem Wechselfilter. Die Summe steigt
dennoch um 115 Minuten. Ein einziger Fall kehrt die Bilanz um.

| Profil / Startwert | Minuten unter 70 | Abschnitte ab 15 min | Längste Folge in Minuten | Rettungen |
|---|---:|---:|---:|---:|
| 401 / 9302 | 455 / 135 | 10 / 3 | 65 / 60 | 10 / 4 |
| 402 / 9302 | 265 / 295 | 5 / 5 | 75 / 70 | 4 / 7 |
| 403 / 9302 | 160 / 195 | 3 / 4 | 70 / 70 | 4 / 5 |
| 404 / 9302 | 430 / 570 | 6 / 7 | 105 / 125 | 11 / 12 |

Links steht der Wechselfilter, rechts Trio. Bei 402 sinkt die
Gesamtzeit trotz einer längeren Einzelfolge. Bei 401 liegen
zusätzlich zehn statt null Minuten unter 54 mg/dl. Mit **15 %
zu niedrigem Startprofil** steigt die Summe unter 70 ebenfalls,
von 285 auf 345 Minuten. Der Einzelfall 401 trägt auch dort
einen Anstieg von 140 Minuten bei. Beide Startlagen benutzen
dieselben vier Profile und dieselben äußeren Reize.

[Gruppen](offset-trio-groups.csv) · [Fälle](offset-trio-cases.csv) · [Prüfbeleg](offset-trio.json)

## TA‑11 · Modellbereiche in beiden Ausgangslagen

Für die 80 Originalverläufe sind die acht zugehörigen
[Plasmapakete](../../../Trio/Resources/TrioAdaptPlasma) geprüft.
Bei dauerhaftem Rückgang und täglicher Kontrolle sind von 69.120
Minuten über die acht Verläufe des ursprünglichen Trio 1.105
**gleichzeitig** im Sensor und im Modellplasma unter 70 mg/dl.
375 weitere Minuten zählen nur im Sensor, 545 nur im Modell.
Unter 54 sind es 185 gemeinsame, 115 nur im Sensor und 35 nur
im Modell. Die Richtung der Abweichung hängt somit von der
betrachteten Grenze ab. Die Modellbereiche werden der App erst
für die nachträgliche Auswertung zur Verfügung gestellt.

[Minuten pro Fall](offset-plasma.csv) · [Prüfsummen](offset-plasma.json)

## Bei strengerer Regel kann die längste niedrige Folge wachsen

Beim dauerhaften Rückgang zählen die 16 Verläufe unter
strengerer Prüfung insgesamt 610 gegenüber 1.060 Minuten
unter 70 mg/dl, 13 gegenüber 23 Abschnitte ab 15 Minuten und
neun gegenüber 23 simulierte Rettungen. Mit der großzügigeren
Regel sind es 665 gegenüber 1.315 Minuten, 17 gegenüber 30
Abschnitte und zwölf gegenüber 27 simulierte Rettungen.
In beiden Vergleichen steht der erste Entwurf links und Trio
rechts.

Ein Beispiel für die Grenzen dieser Bilanz ist 009/6102 mit
strengerer Prüfung. Hier sinkt die Zeit unter 70 von 395 auf
270 Minuten und die Zahl der Abschnitte von acht auf vier.
**Der längste ununterbrochene Abschnitt wächst von 75 auf
85 Minuten.** Die Zahl der Profiländerungen bleibt bei drei.

[Gruppen](settings-trio-groups.csv) · [Fälle](settings-trio-cases.csv) · [Prüfbeleg](settings-trio.json)

## Zweites Modell · Dauer und Häufigkeit niedriger Werte

Bei sinkendem Bedarf unter täglicher Prüfung hat der erste Entwurf
in acht der 16 Paare weniger Minuten unter 70 als Trio. Über alle
Fälle steigen jedoch die niedrigen Minuten um 1.565. Die Zahl der
mindestens 15 Minuten langen Abschnitte steigt um 37. Alle Angaben
sind Summen über 16 synthetische Fälle und je sechs Tage.

| Bedarf und Prüfung | Minuten unter 70 | Abschnitte unter 70 | Abschnitte unter 54 | Rettungen |
|---|---:|---:|---:|---:|
| Anstieg, keine | 890 / 0 | 23 / 0 | 1 / 0 | 10 / 0 |
| Anstieg, täglich | 655 / 175 | 15 / 5 | 1 / 0 | 10 / 0 |
| Rückgang, keine | 6.515 / 6.415 | 137 / 109 | 21 / 17 | 149 / 155 |
| Rückgang, täglich | 5.410 / 3.845 | 108 / 71 | 16 / 10 | 125 / 85 |

Zuerst steht der erste Entwurf, dann die Referenz. Bei Rückgang
ohne Nachstellen nimmt die Zahl der Rettungen trotz häufigerer
und insgesamt längerer niedriger Abschnitte ab.

[Gruppen](transfer-trio-groups.csv) · [Fälle](transfer-trio-cases.csv) · [Prüfbeleg](transfer-trio.json)

## Zweites Modell · Die beiden Kanäle der Referenz auf dem iPhone

Die 16 zusätzlichen Pakete enthalten für den Originalregler die
simulierte Plasmazone an jedem Messzeitpunkt. Über 16 Fälle mit
sinkendem Bedarf bei täglicher Prüfung liegen Sensor und Modell
in 2.410 Minuten gemeinsam unter 70 mg/dl. Weitere 1.435 Minuten
liegen nur am Sensor und 750 nur im Modell unter dieser Grenze.
Unter 54 sind es 190 gemeinsame Minuten, 255 nur am Sensor und
125 nur im Modell. Es handelt sich um einen Vergleich innerhalb
von Trio. Die Angaben sind über die Fälle summiert.
[Zeitgleiche Zuordnung](transfer-plasma.csv) · [Prüfsummen](transfer-plasma.json)

## TA‑05 · Niedrige Bereiche bei identisch reduziertem Kalender

Für die Profile 201–208 verwenden beide Verfahren zwei Prüfzeitpunkte.
Bei anhaltendem Anstieg gibt es in keiner der beiden Gruppen eine
niedrige Sensorminute. Bei anhaltendem Rückgang summiert sich die Zeit
unter 70 auf 1.975 Minuten bei der Kombination und 2.315 bei Trio.
Es sind 36 statt 43 Episoden unter 70, vier statt neun unter 54 und
47 statt 54 modellierte Rettungen.

In sechs von acht Fällen sinkt die Zeit unter 70. Bei drei dieser
sechs Fälle verschlechtert sich gleichzeitig je eine Verlaufsgröße.

- Bei Profil 203 steigt die Anzahl der Episoden von neun auf zehn.
  Die niedrige Zeit im Modell steigt von 700 auf 755 Minuten.
- Bei Profil 204 steigt die längste zusammenhängende Zeit von 70
  auf 100 Minuten. Genau hier entfällt die einzige eingesparte
  Profiländerung beim Rückgang.
- Bei Profil 207 steigt die Anzahl der simulierten Rettungen von
  sieben auf acht. Die niedrige Modellzeit steigt von 355 auf 395 Minuten.

Das erklärt die Abweichung zwischen den Gruppensummen und gleichzeitigen
Nachteilen in Einzelverläufen. Der [Kalendervergleich](../TA05/README.md)
enthält den getrennten Kontrast mit fünf statt zwei Prüfzeitpunkten.

[Gruppen](cadence-trio-groups.csv) · [Fälle](cadence-trio-cases.csv) · [Prüfbeleg](cadence-trio.json)

## TA‑05 · Sensor und Modell im Original mit zwei Terminen

Alle acht [iPhone-Pakete](../../../Trio/Resources/TrioAdaptPlasma)
für die Vergleiche mit zwei Terminen sind jetzt auch mit den
unabhängig ermittelten Modellbereichen verfügbar. Beim dauerhaften
Anstieg fällt in diesen 8 × 8.640 Minuten keine Messung in eine
niedrige Zone. Beim dauerhaften Rückgang liegen 1.585 Minuten
gleichzeitig am Sensor und im Modell unter 70 mg/dl, 730 nur
am Sensor und 675 nur im Modell. Der kleine Unterschied der
Summen von 55 Minuten lässt 1.405 Minuten mit einseitiger
Unterschreitung unberücksichtigt. Unterhalb von 54 liegen
175 Minuten gemeinsam, 155 nur am Sensor und 225 nur im Modell.

[Tabelle je Verlauf](cadence-plasma.csv) · [Prüfsummen](cadence-plasma.json)

## Modellvarianten · Ähnliche Summen verdecken verschiedene Ereignisse

Bei Rückgang und Empfindlichkeit aus dem Modellprofil entfallen beim
ersten Entwurf auf 16 Verläufe 750 statt 1.890 Sensorminuten unter 70.
Es bleiben 15 statt 42 Episoden und 18 statt 44 simulierte Rettungen.
In der gesonderten Modellrechnung ohne Rettungen sind es 1.610 statt
2.760 Minuten, aber 16 statt 19 Episoden. Beide Unterschiede der
Gesamtzeit betragen rund 19 Stunden über die gesamte Gruppe.

Für 009/7102 mit Rückgang ohne Rettungen sinkt die Zeit unter 70
von 1.275 auf 700 Minuten. Die Episodenzahl steigt von sechs auf
neun. Für 009/7101 mit Anstieg und der anderen Ausgangsempfindlichkeit
sinkt die Gesamtzeit von 175 auf 95 Minuten, während die längste
Episode von 65 auf 80 Minuten wächst. Alle Vergleiche gelten je
Verlauf für dieselbe Annahme auf beiden Seiten.

[Gruppen](model-trio-groups.csv) · [Fälle](model-trio-cases.csv) · [Prüfbeleg](model-trio.json)

## iPhone · Was eine Sensorstörung im Modell verdeckt

Die 16 zusätzlichen Pakete enthalten die **Bereiche** des simulierten
Plasmawerts für alle 256 Belastungsfälle der Originalreferenz.
Die [512 Auswertungen](stress-plasma.csv) zeigen dieselben Uhrzeiten
für Sensor und Modell, je einmal mit beiden Schwellen. Die folgenden
Zahlen summieren jeweils 16 Verläufe über sechs Tage.

- Bei simuliertem Druck meldet der Sensor 1.040 Minuten unter 54.
  Der Modellwert liegt im gesamten Szenario nie unter 54.
- Bei Messversatz fallen 305 Minuten in beiden Signalen unter 70.
  Hinzu kommen 200 nur im Sensor und 985 nur im Modell.
- Beim Ausfall fehlen 23.040 Sensorminuten. In 15 davon liegt das
  Modell unter 70. Eine Lücke bleibt eine Lücke, auch wenn zur selben
  Zeit ein Modellbereich vorliegt.

Der [Rechenbeleg](stress-plasma.json) gehört zur Originalreferenz.
Er vergleicht zwei Darstellungen desselben virtuellen Organismus,
keine unterschiedlichen Regler und keine klinischen Messverfahren.

## Belastungen · Dauer und Länge einzelner niedriger Abschnitte

Beim Bedarfsrückgang um 40 % zählen wir für den ersten Entwurf über
16 Verläufe 2.120 Sensorminuten unter 70 mg/dl, für Trio 3.670.
Die Ereigniszahl sinkt von 86 auf 48. In 14 Fällen ist die gesamte
niedrige Zeit kürzer. In drei davon verlängert sich dennoch der
längste zusammenhängende Abschnitt. Bei 010/5102 stehen beispielsweise
75 statt 140 Minuten insgesamt, aber 70 statt 50 Minuten am Stück.

Bei fehlender Mahlzeitenmeldung im Fall 009/5102 sinkt die
Sensordauer von 305 auf 220 Minuten. Gleichzeitig verlängert sich
die niedrige Zeit des simulierten Plasmawerts von 90 auf 135 Minuten.
Und bei Sensordruck in 006/5102 werden trotz zehn Minuten weniger
unter 70 im Sensor fünf statt vier Rettungen ausgelöst. In beiden
Modellverläufen dieses Paars gibt es keine einzige Minute unter 70.

[Gruppen](stress-trio-groups.csv) · [Fälle](stress-trio-cases.csv) · [Prüfbeleg](stress-trio.json)

## Sigmoidale Referenz · Die längste niedrige Episode einzeln prüfen

Beim dauerhaften Rückgang und täglicher Prüfung entfallen beim
ersten Entwurf auf 32 Fälle 1.365 statt 2.050 Minuten unter 70.
Die Zahl der Episoden sinkt von 42 auf 26 und die der Rettungen
von 40 auf 25. Bei 009/4103 sind es zwar 310 statt 370 Minuten
unter 70. Die längste Episode wächst von 85 auf 90 Minuten.

Der eintägige Anstieg führt bei 009/4102 zu einer anderen
Verschiebung. Die Gesamtdauer sinkt von 160 auf 145 Minuten,
die längste Folge von 65 auf 35. Die Zahl der Episoden steigt
von vier auf fünf und die der modellierten Änderungen von eins
auf zwei. Dies sind Einzelfälle aus einem Vergleich mit denselben
32 Startbedingungen wie im Hauptversuch.

[Gruppen](primary-sigmoid-groups.csv) · [Fälle](primary-sigmoid-cases.csv) · [Prüfbeleg](primary-sigmoid.json)

## Logarithmische Referenz · Einzelfall mit kürzerer Gesamtzeit

Bei dauerhaftem Rückgang und täglicher Prüfung summieren sich die
niedrigen Sensorzeiten des ersten Entwurfs auf 1.365 statt 2.020
Minuten bei der logarithmischen Trio-Option. Unter 70 zählen wir
26 statt 43 Episoden sowie insgesamt 25 statt 38 simulierte Rettungen.
In 15 von 32 Fällen ist die niedrige Zeit kürzer. Bei 009/4103
sinkt sie von 440 auf 310 Minuten, während die längste Episode
von 85 auf 90 Minuten steigt. Dieser Fall spart zugleich eine
Profiländerung ein und gewinnt 185 Minuten im Ziel.

Bei eintägigem Anstieg sind es in 009/4101 trotz fünf Minuten
weniger unter 70 zwei statt einer modellierten Rettung sowie
zwei statt einer Änderung. Die Einzelfallergebnisse enthalten
beide Arten von Abweichungen.

[Gruppen](primary-logarithmic-groups.csv) · [Fälle](primary-logarithmic-cases.csv) · [Prüfbeleg](primary-logarithmic.json)
