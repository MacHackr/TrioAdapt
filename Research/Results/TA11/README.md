# TA‑11 · Anfangseinstellung und späterer Bedarfswechsel

[Plan](../../Study/OFFSET.md) · [Berechnung und Datenschema](../../Study/OFFSET_RUN.md) · [Prüfsummen](predictors.json)

Kann das Verfahren einen zu Beginn falsch eingestellten Modellregler
von einem späteren Wechsel des Bedarfs unterscheiden? Vier neu
erzeugte Hovorka-Modelle beginnen jeweils mit drei unterschiedlichen
Einstellungen. Physiologischer Startzustand, Mahlzeiten, Meldungen und
Messfehler sind innerhalb eines Modells die gleichen. Die Reaktionen
nach dem Start entstehen in getrennten virtuellen Regelkreisen.

Die Hauptfrage in dieser Zusatzstudie betrifft den gemeinsamen
Wechselfilter mit derselben Mahlzeitenvorgabe wie beim ursprünglichen
Trio. Der Vergleich mit Trio benötigt die vollständige eigene Serie
von 80 Referenzläufen. Die neutralen Fälle sind nur eine technische
Gegenprobe für die prädiktiven Verfahren.

## Was aus nominell 15 Prozent Abweichung wird

Das simulierte Pumpenraster rundet das vorgegebene Profil.
Die Tabelle zeigt die tatsächlichen Startabweichungen gegenüber
dem ungerundeten stationären Referenzwert im jeweiligen Modell.
Gezählt werden vier Modelle. Die unterschiedlichen Eingänge
sind **keine unabhängigen Personen**.

| Modell | Niedrigerer Start 9301 | Neutraler Start 9300 | Höherer Start 9302 |
|---|---:|---:|---:|
| 401 | −17,98 % | −4,31 % | +9,36 % |
| 402 | −9,99 % | +1,26 % | +12,51 % |
| 403 | −16,23 % | −4,26 % | +19,67 % |
| 404 | −16,20 % | −0,96 % | +14,27 % |

Ein konkretes Beispiel zeigt eine Grenze der Modellannahmen.
Bei 401/9301 beträgt der Logarithmus des Verhältnisses
Bedarf zu Startprofil **+0,19816**. Der Startanteil im
[Wechselfilter](../../../Trio/Sources/APS/TrioAdapt/Control/RegimePosterior.swift)
reicht nur von −0,18 bis +0,18. Auch bei eindeutigem Signal kann
sein Mittelwert die wahre Startabweichung hier um mindestens 0,01816
logarithmische Einheiten unterschätzen. Ein Teil der Differenz
könnte stattdessen als späterer Wechsel erscheinen. Bei 403/9302
liegt der Wert mit −0,17958 noch knapp innerhalb der Grenze.
Wegen der umgekehrten Bezugsgröße sind die beiden Grenzen als
Prozentwerte nicht symmetrisch. Auch das neutrale Profil kann
durch die Rundung leicht abweichen.

## Technische Ausführung

Der gesicherte Quellstand
`b1b3de15dc24db874079df4c22db8416c6995e63` verwendet die
in [TA‑10b](../TA10/Feedback/choice.json) gewählte Reaktion.
Swift 6.2.3 unter Linux. [960 Verläufe](predictors.csv)
mit 2.211.840 Fünf-Minuten-Schritten, 120 Fälle mit je acht
Verfahren. Je Verfahren und Ausgangslage fünf Bedarfsverläufe,
jeweils mit festem und täglich geprüftem Profil. Die acht
Verfahren umfassen auch die zwei Gegenproben, die eine
Startabweichung im Schätzer ausschließen.

- [Einzelbelege](checks.csv) für die äußeren Einflüsse, die
  Vorgeschichte und die Rechenprüfung. Bei 480 Verläufen mit
  Wechselfilter betrug der größte absolute Unterschied im
  nachgerechneten Signal 4,82 × 10⁻¹⁵.
- [1.728 Schätzpunkte](estimates.csv) für die getrennten
  Start- und Wechselanteile bei festem Profil. Die gemeinsame
  Vorgeschichte zählt je Modell, Start und Verfahren nur einmal.
- [384 Nachfenster](recovery.csv) ab dem Ende eines
  24-Stunden-Pulses, unabhängig davon, ob der interne Faktor
  zuvor die Reaktionsschwelle erreicht hatte.

Alle Angaben beziehen sich ausschließlich auf synthetische
Modelle. Die simulierten Profileingriffe sind keine beobachteten
Handlungen von Menschen.

## Vergleiche innerhalb von TrioAdapt

**Kein Verfahren erfüllt in diesen 24 Paarungen alle 14 Bedingungen.**
Die Übersicht unten bezieht sich ausschließlich auf die beiden
abweichenden Startprofile zusammen. Die Spalten zählen Bedingungen
von 14 und zusätzliche Warnsignale von 12. Bei gleichbleibender
Glukosezeit erfordert ein Erfolg immer noch weniger simulierte
Eingriffe in beiden Richtungen. Die Zähler eignen sich nicht
als Rangliste der Sicherheit.

| Paarung, jeweils links gegen rechts | Mittelwerte | Intervall vollständig günstig¹ | Warnsignale |
|---|---:|---:|---:|
| Erster Entwurf gegen denselben Planer ohne Lernen | 13 | 12 | 3 |
| Wechselfilter gegen die Kombination aus TA‑04 | 5 | 4 | 6 |
| Wechselfilter gegen dieselbe Regel ohne geschätzten Startfehler | 10 | 6 | 1 |
| Wechselfilter mit Gedächtnis gegen TA‑07 | 5 | 3 | 5 |
| Wechselfilter mit gegen ohne Gedächtnis | 12 | 6 | 1 |
| Wechselfilter mit Gedächtnis gegen denselben ohne geschätzten Startfehler | 6 | 3 | 2 |

¹ Einschließlich zulässiger Gleichheit bei den Glukosezeiten.
Die [vollständige Aufzählung aller 256 Stichproben](Comparisons/controllers-enumeration.csv)
zieht je vier ganze Modelle mit Zurücklegen. Sie liefert in allen
24 Gruppen dieselben Anzahlen wie die 10.000 zufälligen Ziehungen
auf Profilebene. Die Intervallgrenzen können sich unterscheiden.
Die vier Modelle erlauben keine Aussage über die Streuung bei Menschen.

### Was verändert der Wechselfilter?

Links TA‑10 mit gemeinsamer Mahlzeitenvorgabe, rechts TA‑04.
Differenzen der CGM-Zeiten in Prozentpunkten über sechs Tage.
Anzahl tatsächlicher simulierter Änderungen und Rettungen über
alle acht Paare. Bei täglicher Prüfung fünf Termine je Verlauf.

| Dauerhafter Bedarf | Profil | Δ TIR | Δ unter 70 | Δ unter 54 | Änderungen links / rechts | Rettungen links / rechts |
|---|---|---:|---:|---:|---:|---:|
| höher | fest | +0,492 | +0,036 | 0 | 0 / 0 | 1 / 0 |
| höher | täglich geprüft | +0,528 | +0,029 | 0 | 5 / 5 | 1 / 0 |
| niedriger | fest | −0,318 | +0,130 | +0,022 | 0 / 0 | 50 / 46 |
| niedriger | täglich geprüft | −0,109 | −0,007 | +0,036 | 10 / 8 | 35 / 34 |

Die Zunahme unter 70 bei festem Profil und geringerem Bedarf liegt
im vollständigen 95-Prozent-Profilintervall bei +0,043 bis +0,275
Punkten. Vor allem die Kombination von zu hohem Startprofil und
anschließend gesunkenem Bedarf ist problematisch. Für den
Wechselfilter ergeben sich hier **5,584 %** unter 70 und 46
Rettungen über vier Verläufe. Bei niedrigerem Startprofil sind
es **0,651 %** und vier Rettungen. Mit der täglichen Regel
entfallen beim höheren Start sieben Änderungen auf den Wechselfilter
und fünf auf TA‑04. Beim niedrigeren Start sind es drei für beide.

Die Wirkung des Mahlzeitengedächtnisses ist getrennt erkennbar.
Bei gesunkenem Bedarf und festem Profil erhöht das Gedächtnis
innerhalb von TA‑10 die Zielzeit um 0,904 Punkte und verringert
die Zeit unter 70 um 1,244 sowie unter 54 um 0,260 Punkte. Die
Rettungen sinken von 50 auf 25. Im Vergleich zur früheren
Gedächtnisregel TA‑07 gehen dagegen 0,304 Punkte Zielzeit verloren,
die Zeit unter 70 steigt um 0,210 Punkte und die Rettungen von
22 auf 25. Beide Perspektiven sind für die Einordnung wichtig.

### Erkennt der Filter den Ursprung einer Abweichung?

Vor dem wahren Wechsel ist die richtige zeitliche Komponente null.
Bei niedrigerem Start sinkt ihr mittlerer absoluter Fehler durch
die zusätzliche Schätzung des Anfangsfehlers von 0,196 auf 0,083.
Bei höherem Start sinkt er von 0,168 auf 0,075. Alle Werte sind
Logarithmen im Modell. Die [Fehler nach Zeitpunkt](Comparisons/errors.csv)
zeigen auch große Verwechslungen im Einzelfall.

**Gegenbeispiel im iPhone-Tab**. Bedarfswechsel wählen, Modell
Startabweichung, Profil 403, Start −15 %, unveränderter Bedarf und
festes Profil. Unter Beginn die zeitliche Komponente ablesen.
Nach den beiden Einlauftagen schätzt der Filter bereits +25,01 %
Wechsel. Nach 24 Stunden sind es +28,11 %, nach 143 Stunden
+33,82 %. Tatsächlich bleibt der Bedarf in allen acht Tagen
konstant. Der nominelle Eingangsfehler fällt durch die Rundung
etwas größer aus, liegt aber innerhalb des darstellbaren Bereichs.
Diese Verwechslung lässt sich also nicht allein mit der Grenze aus
401/9301 erklären. Die Prozente sind `100 × expm1(change)` aus der
[Einzeltabelle](estimates.csv). Die App rundet auf eine Nachkommastelle.

### Geschwindigkeit und Pulsende

Bei Mehrbedarf wird der Faktor im festen Profil innerhalb von
24 Stunden in drei von acht Fällen auffällig, beim Vorgänger in
sieben. Nach 48 Stunden sind es fünf gegen sieben. Zwei Anstiege
bleiben beim Wechselfilter über alle sechs Tage unerkannt.
Bei Minderbedarf sind es fünf gegen acht nach 24 Stunden und
acht gegen acht nach 48 Stunden. Im konstanten Szenario wird eine
gegenüber drei falschen Bewegungen relativ zum eigenen Vortag gezählt.
Ein Startfehler kann schon in diesem Vortag enthalten sein.

Nach dem 24-stündigen Anstieg erreicht der interne Faktor im
Mittel nach 11,69 gegen 15,13 Stunden das Rückkehrkriterium.
Nur drei gegen sieben hatten den Anstieg überhaupt erkannt.
Nach dem Abfall dauert die Rückkehr 35,48 gegen 15,13 Stunden.
Eine von acht Rückkehrzeiten des neuen Verfahrens bleibt unbeobachtet
und wird dafür auf 120 Stunden begrenzt. Die Differenz von +20,35
Stunden hat ein beschreibendes 95-Prozent-Intervall von +2,58
bis +40,52 Stunden. Am ersten Tag nach dem Abfall sinken bei
festem Profil gleichzeitig die Zielzeit um 0,477 und die Zeit
unter 70 um 0,174 Punkte. Im täglichen Versuch werden über
sechs Tage neun statt sieben Änderungen gezählt.

[Zusammenfassung](Comparisons/controllers-summary.csv) ·
[Schätzungen und Intervalle](Comparisons/controllers-effects.csv) ·
[Einzelverluste](Comparisons/controllers-losses.csv) ·
[Ereigniszähler](Comparisons/controllers-events.csv) ·
[Vergleich der Ausgangseinstellungen](Comparisons/controllers-condition.csv) ·
[Einzelbedingungen und Zeitmaße](Comparisons/controllers-details.json) ·
[Herkunft](Comparisons/controllers.json)

## Prüfung der Originalreferenz

Die [Kontrollen vor dem ersten Originalvergleich](prefix-controls.json)
umfassen je zehn frühere Einzelläufe aus beiden Modellfamilien.
Die beiden Gruppen 003/4101 und 201/9101 ergeben 6.856.496
bytegenau übereinstimmende Zeichen der Ergebnisdateien. In
jeder Gruppe waren 8.624 Aufrufe für 23.040 Zeitpunkte erforderlich.
Alle 73 Eingabedateien des ursprünglichen Algorithmuspakets wurden
geprüft. Die zusätzlichen unabhängigen Einzelläufe innerhalb der
Gruppe 401–404 gehören zur späteren Abschlussprüfung.

### Abschluss der Originalrechnung

[Alle 80 Verläufe](offset-trio.csv) bilden vier virtuelle Profile mit
je zwei entgegengesetzten Startabweichungen, fünf Ereignissen und
zwei Prüfregeln ab. Die Berechnung umfasst 184.320 Fünf-Minuten-Schritte.
Für identische Vorgeschichten konnten 87.134 wiederholte Aufrufe
entfallen. 97.186 Aufrufe blieben erforderlich.

Die zusätzliche direkte Rechnung für 401/9301 bei Anstieg mit
festem Profil und 404/9302 bei Abfall mit täglicher Prüfung stimmt in
allen 682.352 Byte mit den neu zusammengesetzten Verläufen überein.
Die acht App-Pakete enthalten je zehn Sensorverläufe.
[Rechenbeleg und Stichproben](offset-trio-history.json) ·
[Rückkehr nach einem eintägigen Wechsel](offset-trio-recovery.csv).

## Gegenüber dem unveränderten Trio 1.1.0

**Der vorab bestimmte Wechselfilter verfehlt das gemeinsame
Ziel.** Acht von vierzehn Bedingungen sind in den Punktschätzungen
erfüllt, fünf auch mit dem jeweiligen Intervall. Sowohl im
Bootstrap als auch über alle 256 geordneten Profilziehungen mit
Zurücklegen ergeben sich fünf. Die vier Profile gehen stets mit
beiden Startfehlern in die gemeinsame Auswertung ein. Acht Paare
pro Zeile bedeuten hier vier unabhängige Modellprofile.

| Dauerhafter Bedarf | Verfahren zur Prüfung | Δ Zielzeit | Δ unter 70 | Δ unter 54 | Änderungen | Rettungen |
|---|---|---:|---:|---:|---:|---:|
| höher | fest | +5,259 | +0,014 | 0 | 0 / 0 | 1 / 2 |
| höher | täglich | +3,479 | +0,065 | 0 | 5 / 8 | 1 / 2 |
| niedriger | fest | −0,441 | −0,571 | −0,231 | 0 / 0 | 50 / 62 |
| niedriger | täglich | −0,615 | +0,253 | −0,152 | 10 / 10 | 35 / 34 |

Die Differenzen in Prozentpunkten beziehen sich auf Sensorzeit,
die Summen auf Wechselfilter / Trio. Beim Anstieg und **zu niedrigem**
Startprofil gewinnt der Filter täglich 5,411 Punkte Zielzeit ohne
zusätzliche niedrige Zeit. Bei **zu hohem** Startprofil gewinnt er
1,548 Punkte, die Zeit unter 70 steigt aber um 0,130 Punkte. Bei
Minderbedarf sinkt die tägliche Zielzeit in beiden Startlagen.
Die [Einzelbeispiele](../Exposure/README.md) zeigen, wie stark
Profil 401 die Bilanz der niedrigen Zeiten beeinflusst.

### Was bedeutet eine schnellere Reaktion?

Bei festem Profil zeigt der interne Faktor den Anstieg nach 24 Stunden
in drei gegenüber einem Fall an, nach 48 Stunden in je fünf von acht
Fällen. Beim Rückgang sind es nach 24 Stunden fünf gegenüber drei,
nach 48 Stunden acht gegenüber drei. Der schnellere Rückgang des
Faktors geht dennoch mit **weniger** Zielzeit und bei täglicher
Prüfung mit derselben Zahl von Änderungen einher.

Am Tag nach einem eintägigen Anstieg nimmt die tägliche Zielzeit
um 0,955 Punkte zu und die Zeit unter 70 um 1,042. Nach eintägigem
Rückgang sinkt die Zielzeit am Folgetag um 1,172 Punkte, die
Zeit unter 70 steigt um 0,434. Über sechs Tage zählt der Filter
in diesen beiden Pulsversuchen fünf gegenüber fünf und neun
gegenüber sechs Änderungen. Für die Zähler sind die zwei
unterschiedlichen Richtungen daher nicht austauschbar.

### Frühere Entwürfe auf denselben Fällen

Der erste Entwurf erreicht 7, die Kombination 10, das
Mahlzeitengedächtnis 13 und der Wechselfilter mit Gedächtnis 11
der 14 Punktkriterien. Beim Mahlzeitengedächtnis allein genügen
fünf statt acht sowie acht statt zehn Änderungen. Bei sinkendem
Bedarf und täglicher Prüfung fehlt das Zielzeitkriterium mit
−0,318 Punkten. Diese ergänzenden Ergebnisse ändern weder die
festgelegte Hauptpaarung noch die ursprüngliche TA‑01-Prüfung.

[Übersicht](Comparisons/trio-summary.csv) ·
[Effekte und Intervalle](Comparisons/trio-effects.csv) ·
[Alle Profilziehungen](Comparisons/trio-enumeration.csv) ·
[Einzelverluste](Comparisons/trio-losses.csv) ·
[Prüfereignisse](Comparisons/trio-events.csv) ·
[Startvergleich](Comparisons/trio-condition.csv) ·
[Detailwerte](Comparisons/trio-details.json) ·
[Eingangs- und Ergebnisbeleg](Comparisons/trio.json)
