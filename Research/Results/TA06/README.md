# TA‑06 · Was kann der Regler aus den Messungen wissen?

## A · Gleiche Beobachtungen, unterschiedliche Bedarfsverläufe

Für einen kausalen Regler mit identischem Anfangszustand müssen gleiche
Eingaben zu gleichen Entscheidungen führen. Wie lange passen trotzdem
unterschiedliche Vorgeschichten des Insulinbedarfs zu **genau derselben**
Folge von Messungen und Rückmeldungen? Der [Messplan](../../Study/AMBIGUITY.md)
konstruiert dafür einen zweiten Organismus und eine begrenzte zusätzliche
Messabweichung. Beide Welten laufen mit eigenen virtuellen Pumpen und
Reglern. In jedem bestätigten Zeitraum stimmen sämtliche verfügbaren
Eingaben, Entscheidungen, Rettungen und Quittungen überein.

Die Zeiten sind **nachgewiesene Möglichkeiten**, keine Wahrscheinlichkeiten
oder Schätzungen einer typischen Sensorgenauigkeit. Es handelt sich um
gezielt konstruierte Gegenbeispiele und bereits untersuchte künstliche
Profile. Das Ende eines Zeitraums bedeutet nur, dass genau diese
Konstruktion eine der vorgegebenen Grenzen überschreitet.
Ein Regler könnte auch danach noch unsicher sein.

### Beispiel mit entgegengesetzten Veränderungen

Erste Welt +25 %, zweite Welt −25 %. Kombination aus TA‑04. Jede Spalte
erhöht den zugelassenen zusätzlichen Betrag in mg/dl und die maximale
Änderung in mg/dl je fünf Minuten. Angegeben ist der Median der
Zeiten je Gruppe in Minuten.

| Modellgruppe | Paare | 5 / 0,5 | 10 / 1 | 20 / 2 | 30 / 3 |
|---|---:|---:|---:|---:|---:|
| simglucose 003–010 | 32 | 32,5 | 70 | 130 | 185 |
| Hovorka 101–108 | 16 | 25 | 35 | 82,5 | 110 |
| Hovorka 201–208 | 8 | 25 | 40 | 82,5 | 112,5 |

Im letzten Modellkollektiv sind bei der Grenze 20 / 2 die Eingaben
in sechs von acht Paaren mindestens eine volle Stunde gleich. Ohne den
gezielten Fehler würde sich der gerundete Sensorwert bei denselben
bisherigen Eingaben im Median schon nach 15 Minuten unterscheiden.
Der erste Entwurf erreicht für das konstruierte Paar mit 20 / 2
75 Minuten, die Kombination 82,5. Der Unterschied ist kein Nachweis
eines besseren Reglers. Schon die Ausgangssimulationen führen zu
anderen Zuständen, von denen aus sich der Bedarf ändert.

### Beginn und Ende einer Veränderung

Median der möglichen identischen Vorgeschichte, zusätzliche Abweichung
20 / 2. Die Tabelle zeigt jeweils den ersten Entwurf und die Kombination
in Minuten. Bei Rückkehr beginnt die Zeit **erst nach dem ersten Tag**,
an dem der Bedarf noch in beiden Welten gleich ist.

| Modellgruppe | Stabil / Anstieg | Stabil / Abfall | Anstieg / Rückkehr | Abfall / Rückkehr |
|---|---:|---:|---:|---:|
| simglucose 003–010 | 310 / 312,5 | 210 / 210 | 280 / 280 | 255 / 250 |
| Hovorka 101–108 | 145 / 145 | 115 / 115 | 127,5 / 127,5 | 120 / 127,5 |
| Hovorka 201–208 | 145 / 150 | 110 / 120 | 152,5 / 160 | 137,5 / 140 |

Langsame Änderungen bleiben wesentlich länger mehrdeutig. Beim
allmählichen Anstieg von 1 auf 1,25 über 72 Stunden sind mit der
Kombination die Eingaben im Median 2.180, 1.232,5 bzw. 1.220 Minuten
gleich. Bei einem nur sechsstündigen Anstieg sind in simglucose
**16 von 32 Fällen je Verfahren** sogar nach 72 Stunden nicht getrennt.
Beim sechsstündigen Abfall sind es dort 12 von 32. Die Zeiten sind
rechtszensiert. Der aus auf 72 Stunden begrenzten Werten berechnete
Median ist hier entsprechend vorsichtig zu lesen. In den beiden
Hovorka-Gruppen endet die Konstruktion bei 20 / 2 immer vor 72 Stunden.

### Verdeckte Tiefs

Bei der Grenze 20 / 2 meldet der Sensor in einigen Paaren noch
mindestens 70 mg/dl, obwohl nur die zweite Modellglukose unter 70 liegt.
Im simglucose-Paar Anstieg gegen Abfall mit der Kombination sind es
34 solcher Messpunkte bei einem von 32 Paaren. Es gibt im gesamten
Versuch bei 20 / 2 **keinen** entsprechenden Punkt unter 54 mg/dl.
Bei 30 / 3 treten solche Werte in sechs Paaren auf. Bei langsamem
Abfall in Profil 009, Serie 4104, betrifft das beide Verfahren mit
je sechs Messpunkten. Die Dauer hängt von der erlaubten Störung ab.
Die Antwort auf einen niedrigen Sensorwert wurde nicht verändert.

### Nachweis

- [Alle 4.032 Grenzen für 1.008 Paare](ambiguity.csv) ·
  [216 getrennte Gruppen](ambiguity-summary.csv) ·
  [drei vorab bestimmte Beispiele mit jedem Messpunkt](ambiguity-examples.csv).
- Quellstand `41a6cb26cd2e6bd1697c8ae37ac35dcb0795824e`, Swift 6.2.3
  unter Linux, SHA‑256 des Programms
  `eb20741e96ff96772d273c8f776373158eabb98de8afea7287ded95c0898db77`.
  Die 336 Ausgangsverläufe sind bytegleich mit den eingefrorenen Daten.
  Sämtliche geschlossenen Gegenläufe bestanden die Gleichheitsprüfung.
  Die Auswertung allein aus den Einzelzeilen reproduziert die
  Gruppentabelle bytegenau.
- Diese Teilstudie quantifiziert die Mehrdeutigkeit für die tatsächlich
  verwendeten virtuellen Eingaben zweier TrioAdapt-Varianten. Sie liefert
  keinen direkten Vergleich mit dem ursprünglichen Trio.

## B · Sensorfehler wirken über zwei Wege

[Plan und Störmuster](../../Study/SENSOR.md) ·
[unabhängige Messprüfung](../../Study/sensor.py) ·
[gepaarte Effekte](../../Study/sensor_report.py)

Bei gleichem Bedarf vergleichen wir zuerst einen gemeinsamen,
zusätzlich gestörten Messkanal mit der gewöhnlichen Messung (11 minus
00). In zwei weiteren künstlichen Welten sieht jeweils nur der Regler
oder nur die simulierte Rettungsregel den zusätzlichen Fehler. Die
mittleren Beiträge beider Kanäle erklären zusammen 11 minus 00.
Der Interaktionsterm misst, wie stark sich der Effekt eines Kanals in
Anwesenheit der anderen Störung ändert. Das ist eine nachträgliche
Diagnose, kein Vorschlag, eine Rettung bei Menschen auszulassen.

### simglucose 003–010

[7.040 vollständige Verläufe](sensor-primary.csv) ·
[3.906 Effektschätzungen mit Intervallen](sensor-primary-effects.csv)

Je 32 Paare und acht virtuelle Profile. Die Tabelle zeigt die
**Kombination bei stabilem Bedarf**. Δ Zeitanteile in Prozentpunkten
über sechs Tage. Rettungen sind zusätzliche simulierte Ereignisse je
Verlauf. Ein Ausschlag liegt vor, wenn in einem abgeschlossenen
Sechs-Stunden-Fenster mindestens 58 der 72 Faktorwerte um
mindestens 12,5 % in dieselbe Richtung vom Ausgangswert abweichen.

| Störung | Δ Sensorzielzeit | Δ Sensor unter 70 | Δ Modellzielzeit | Δ Modell unter 70 | Δ Rettungen | Δ Anteil mit Ausschlag |
|---|---:|---:|---:|---:|---:|---:|
| Druck 10 | +0,024 | +0,024 | +0,060 | 0 | +0,063 | 0 |
| Druck 24 | +0,116 | +0,065 | +0,166 | +0,013 | +0,125 | 0 |
| Druck 48 | −0,090 | +0,391 | +0,177 | +0,027 | +1,094 | 0 |
| Täglicher Druck 55 | −1,161 | +1,452 | +0,257 | −0,045 | +4,719 | +6,25 |
| Abweichung −25 | +0,190 | +0,161 | −3,194 | −0,043 | +0,313 | +43,75 |
| Abweichung +25 | −0,302 | +0,114 | +0,971 | +0,441 | +0,188 | +15,625 |
| Zweimal täglich 15 min Lücke | +0,257 | +0,020 | +0,215 | 0 | +0,031 | −18,75 |

**Wiederholter Druck.** Die Zahl der Rettungen steigt in der Kombination
von 3 auf 154. Bei 152 davon liegt die Modellglukose im selben Takt
bei mindestens 70 mg/dl. Das belegt keine fehlende Notwendigkeit.
Vom Anstieg um 4,719 je Verlauf entfallen im Mittel 4,703 auf den
Rettungskanal und 0,016 auf den Reglerkanal. Das 95-%-Profilintervall
der gesamten Zunahme reicht von +3,500 bis +5,969 Ereignissen.
Beim ersten Entwurf steigt die Anzahl von 3 auf 127. Die Zunahme
ist in der Kombination um 0,844 je Verlauf größer, Intervall
[+0,281, +1,375].

**Anhaltender Messfehler.** Bei der Abweichung nach unten erscheint die
Sensorzielzeit leicht besser. Die Modellzielzeit sinkt um 3,194 Punkte,
Intervall [−4,006, −2,490]. Bei der Abweichung nach oben liegen 67
Modelltakte unter 54 mg/dl. In 62 davon zeigt der Sensor gleichzeitig
mindestens 70. Ohne Zusatzfehler gab es in dieser Gruppe keinen solchen
Modelltakt. Die geringe mittlere Differenz kann einzelne erhebliche
Abweichungen verdecken.

**Lücken und wechselnder Bedarf.** Ein Rückgang der Ausschläge bei
stabilem Bedarf ist hier kein Fortschritt. Bei dauerhaftem Anstieg fällt
die Zahl der erkannten Änderungen in der Kombination von 31 auf 0, bei
Abfall von 32 auf 0. Auch bei den beiden 24-Stunden-Impulsen gibt es
keinen Treffer. Beim ersten Entwurf bleiben zwei von 32 dauerhaften
Anstiegen und kein Abfall erkennbar. Jeweils 36 von 1.728 Messungen
fehlen, entsprechend einer Abdeckung von 97,92 %.

Der zeitliche Abstand ist entscheidend. In der Kombination löscht
[`interrupt(long: false)`](../../../Trio/Sources/APS/TrioAdapt/Control/ReversibleEstimate.swift)
die gesammelten Stunden. Für die nächste Aktualisierung braucht es
zwölf abgeschlossene Stunden. Zwischen den beiden Lücken liegen aber
nur 141 Messpunkte, selbst ohne die zusätzliche Wiederanlaufzeit zu
wenig für 144 auswertbare Übergänge. Das Problem betrifft die
Anpassung des Faktors. Die kurzzeitige Rückkopplung kann weiterarbeiten.
Das Ergebnis verlangt einen eigenen Versuch zu unterbrochenen
Messreihen. Die eingefrorene Variante bleibt unverändert.

### Hovorka 101–108

[3.520 vollständige Verläufe](sensor-transfer.csv) ·
[3.906 Effektschätzungen mit Intervallen](sensor-transfer-effects.csv)

Dieselben Kontraste für 16 Paare aus acht Profilen mit zwei zeitlich
verschobenen Serien. Wieder **stabiler Bedarf in der Kombination**,
11 minus 00, Zeitanteile in Prozentpunkten über sechs Tage.

| Störung | Δ Sensorzielzeit | Δ Sensor unter 70 | Δ Modellzielzeit | Δ Modell unter 70 | Δ Rettungen | Δ Anteil mit Ausschlag |
|---|---:|---:|---:|---:|---:|---:|
| Druck 10 | −0,011 | 0 | −0,007 | +0,007 | 0 | 0 |
| Druck 24 | −0,011 | −0,004 | −0,018 | +0,007 | 0 | 0 |
| Druck 48 | −0,116 | +0,043 | −0,109 | +0,014 | +0,125 | +6,25 |
| Täglicher Druck 55 | −1,950 | +0,698 | −1,277 | +0,018 | +1,500 | +12,50 |
| Abweichung −25 | −0,297 | +0,279 | −2,713 | −0,181 | +0,750 | +43,75 |
| Abweichung +25 | −0,224 | −0,105 | +0,814 | +0,427 | −0,125 | +18,75 |
| Zweimal täglich 15 min Lücke | −0,217 | −0,041 | −0,423 | −0,072 | −0,063 | −6,25 |

**Gegenläufige Tiefs.** Bei der Abweichung nach oben sinkt die
Sensorzeit unter 70 und es gibt zwei Rettungen weniger. Gleichzeitig
steigt die Modellzeit unter 70 um 0,427 Punkte, Intervall
[+0,069, +0,886]. In 35 von 36 Modelltakten unter 54 liegt der Sensor
bei mindestens 70. Beim ersten Entwurf betrifft dies 75 von 102 Takten.

**Wiederholter Druck.** Die Rettungen steigen in der Kombination von
12 auf 36. Mittelwerte je Verlauf ergeben einen Beitrag von −0,375
über den Regler und +1,875 über den Rettungskanal. Der Nettoanstieg
beträgt +1,500 bei einem Intervall von [+0,750, +2,313]. Beim ersten
Entwurf ist die mittlere Zunahme genau gleich, von 35 auf 59.

**Zeitpunkt des ersten Ausfalls.** Die Lücken beginnen hier je nach
Startzeit unterschiedlich spät nach dem Bedarfswechsel. Die Kombination
erkennt noch fünf von 16 anhaltenden Anstiegen und acht von 16
Abfällen. Ohne Zusatzfehler waren es jeweils alle 16. Beim ersten
Entwurf bleibt je ein Treffer. Die Zahl der Treffer allein beschreibt
nicht, wie lange nach der ersten Unterbrechung noch gelernt wird.

### Hovorka 201–208

[1.760 vollständige Verläufe](sensor-validation.csv) ·
[3.906 Effektschätzungen mit Intervallen](sensor-validation-effects.csv)

Je acht Paare mit der Ausgangsserie der TA‑04-Prüfgruppe. Es handelt
sich hier um eine nachträgliche Mechanismusanalyse. Wieder **stabiler
Bedarf in der Kombination**, 11 minus 00, Zeitanteile in Prozentpunkten.

| Störung | Δ Sensorzielzeit | Δ Sensor unter 70 | Δ Modellzielzeit | Δ Modell unter 70 | Δ Rettungen | Δ Anteil mit Ausschlag |
|---|---:|---:|---:|---:|---:|---:|
| Druck 10 | −0,007 | 0 | 0 | +0,007 | 0 | 0 |
| Druck 24 | −0,058 | 0 | −0,029 | 0 | 0 | 0 |
| Druck 48 | −0,694 | +0,188 | −0,499 | +0,022 | +0,625 | −12,50 |
| Täglicher Druck 55 | −2,279 | +0,738 | −1,685 | +0,014 | +2,125 | 0 |
| Abweichung −25 | −0,181 | +0,268 | −3,306 | −0,065 | +0,500 | +25,00 |
| Abweichung +25 | −0,145 | −0,166 | +1,555 | +0,427 | −0,250 | +12,50 |
| Zweimal täglich 15 min Lücke | −0,101 | −0,021 | −0,347 | −0,022 | 0 | −12,50 |

**Die mittlere Modellzeit unter 70 steigt bei positiver Abweichung
erneut um 0,427 Prozentpunkte**, Intervall [+0,022, +0,962]. In dieser
Gruppe fällt die Modellglukose der Kombination dabei allerdings nie
unter 54. Im ersten Entwurf liegen 39 Takte unter 54, davon 36 bei
einem Sensorwert von mindestens 70. Die Ergebnisse sind modell-
und profilabhängig.

**Wiederholter Druck.** Die Rettungen steigen in der Kombination von
3 auf 20. Der mittlere Beitrag des Rettungskanals beträgt +2,188,
der des Reglerkanals −0,063. Im ersten Entwurf steigt die Zahl von
15 auf 24. Die Kombination hat also mit Störung insgesamt vier
Rettungen weniger, obwohl ihre Zunahme gegenüber der eigenen
Ausgangslage um eine Rettung je Verlauf größer ist.

**Erkennung bei Lücken.** Nur einer von acht Anstiegen und vier von
acht Abfällen werden in der Kombination noch erkannt. Das betrifft
jeweils sowohl anhaltende als auch eintägige Veränderungen.

### Reproduktion der Messkanäle

Die drei unter [TA‑06](../../Study/README.md)
aufgeführten Schritte für Messung, Nachprüfung und Effektschätzung
verwenden die gespeicherten Tabellen als Referenz. Messprogramm aus
`5739f6d1c`, SHA‑256
`2e525a7d8d687621879a71859ac422f4c89160233a696edc9dfc5e0c2fc54aa0`.
Mehrere Störungen derselben Ausgangsserie verwenden denselben
ungestörten Verlauf. Auch innerhalb eines Profils sind Wiederholungen
abhängig. Daher beruhen die Intervalle auf ganzen Profilen. Die
Gruppen werden weder gepoolt noch als unabhängige Studien gezählt.

### Nachprüfung der vermeintlichen Treffer bei Messlücken

[1.120 Faktorverläufe ab der ersten Lücke](gap-history.csv) ·
[Auswertungsprogramm](../../Study/gap_history.py)

Nachträgliche Diagnose aus demselben Cache. Alle folgenden Zahlen für
**beide Kanäle gestört** (11), ausschließlich Kombination. Die andere
Anordnung mit Lücke am Regler und ungestörter Rettungsmessung (10)
ergibt dieselben Anzahlen. Die beiden Anordnungen sind abhängig.

| Gruppe | Verläufe insgesamt | Faktor ab erster Lücke konstant | Treffer über vier Änderungsszenarien | davon erst nach Lücke bestätigt | erkannte Impulse ohne Rückkehr |
|---|---:|---:|---:|---:|---:|
| 003–010 | 160 | 160 | 0 von 128 | 0 | keine Treffer |
| 101–108 | 80 | 80 | 26 von 64 | 22 | 13 von 13 |
| 201–208 | 40 | 40 | 10 von 32 | 10 | 5 von 5 |

Die erste Lücke liegt je nach Modelluhr 60 bis 665 Minuten nach
der Bedarfsänderung. Bei den späteren Lücken folgen nie mehr als
141 gültige Messungen hintereinander. In diesen 280 Fällen ändert sich
der Faktor nach der ersten Unterbrechung kein einziges Mal. Ein
Faktor, der kurz davor schon die Schwelle überschritten hat, kann
allein durch Verharren den [vorab definierten Treffer](../../PROTOCOL.md)
erreichen. Bei 32 von 36 Treffern endet das erste qualifizierende
Zeitfenster erst nach der Unterbrechung. **Keiner der 18 erkannten
24-Stunden-Impulse** erreicht im Nachlauf das Rückkehrkriterium.
Ein auffällig früher Treffer kann also mit einem dauerhaft veralteten
Schätzwert einhergehen. Das ist keine Aussage darüber, ob der
kurzfristige Regler selbst stehen bleibt.

Der erste Entwurf verhält sich anders. In 263 der 280 Verläufe
verändert er den Faktor nach dem Ausfall noch zwischen einem und fünf
Mal. [Die alte Tagesbilanz](../../../Trio/Sources/APS/TrioAdapt/Control/DailyEstimate.swift)
liefert vor dem Aufbau von zwölf vollständigen Stunden den neutralen
Wert. Der umgebende Schätzer kann sich diesem in mehreren Schritten
annähern. Solche Änderungen sind **kein Nachweis neuer brauchbarer
Bedarfsevidenz**. Bei zehn Treffern in den vier Änderungsszenarien
liegen alle Bestätigungen nach der ersten Lücke.

Die Zeitregel wird hier präzise mit mindestens 58 von 72 Werten
angegeben. Eine frühere Kurzbeschreibung klang nach 72 von 72.
Das vorab festgelegte Kriterium und der ausführbare Code wurden nicht
geändert.

## C · Die Tiefs liegen je nach Modell in anderen Zeitfenstern

[Auswertungsplan](../../Study/MEAL_TIMING.md) ·
[Quellcode](../../Study/meal_timing.py) · 560 vollständige,
bereits gesicherte Verläufe der beiden prädiktiven Verfahren mit festem
Profil. Die Zuordnung verwendet nur frühere Mahlzeitenmeldungen.
Die Tabelle zeigt **dauerhaft sinkenden Bedarf** bei der Kombination.
Ein Takt entspricht fünf Minuten.

| Modell und Gruppe | Abstand zur letzten Meldung | Anteil der Zeit | Takte unter 70 | Anteil aller Takte unter 70 | Unter 70 innerhalb des Fensters | Rettungen |
|---|---|---:|---:|---:|---:|---:|
| simglucose 003–010 | 185–300 min | 24,63 % | 10 | 3,61 % | 0,07 % | 1 |
| simglucose 003–010 | >300 min | 37,87 % | 258 | 93,14 % | 1,23 % | 23 |
| Hovorka 101–108 | 185–300 min | 24,76 % | 706 | 75,27 % | 10,31 % | 87 |
| Hovorka 101–108 | >300 min | 37,72 % | 29 | 3,09 % | 0,28 % | 0 |
| Hovorka 201–208 | 185–300 min | 24,69 % | 356 | 80,54 % | 10,43 % | 45 |
| Hovorka 201–208 | >300 min | 37,68 % | 18 | 4,07 % | 0,35 % | 2 |

Die Anteile beziehen sich auf alle vier Fenster einschließlich der
ersten drei Stunden. Von 1 bis 3 Stunden nach einer Meldung liegen bei
Hovorka 201–208 weitere neun Rettungen. Bei simglucose liegen dort
nur eine Rettung und 3,25 % aller Takte unter 70.

Auch die modellinterne Glukose unterscheidet sich deutlich. In den
beiden gezeigten Zeitfenstern gibt es bei simglucose zwei bzw. 208 Takte
unter 70, bei Hovorka 201–208 dagegen 311 bzw. null. Der erste
Reglerentwurf liefert dasselbe qualitative Muster. Bei ihm liegen
4,14 %, 78,28 % bzw. 79,45 % der Sensortakte unter 70 im Fenster
185–300 Minuten.

Die fest vorgegebene einmalige Mahlzeiteneingabe ist damit ein
plausibler Gegenstand eines neuen Experiments. Ein pauschaler Eingriff
in diesem Fenster würde jedoch im ersten Modell den Großteil der
beobachteten Tiefs verfehlen. Ohne Gegenversuch lässt sich keine
Ursache zuschreiben. Simulierte und tatsächliche Physiologie sind
verschieden, die Modellgruppen dürfen nicht zu einem Mittelwert
vermischt werden.

| Gruppe | Vier Zählfenster je Verlauf | Zusammenfassung aller fünf Szenarien |
|---|---|---|
| 003–010 | [320 Läufe](meal-primary-predictive.csv) | [Zeitfenster](meal-primary-predictive-windows.csv) |
| 101–108 | [160 Läufe](meal-transfer-predictive.csv) | [Zeitfenster](meal-transfer-predictive-windows.csv) |
| 201–208 | [80 Läufe](meal-validation-predictive.csv) | [Zeitfenster](meal-validation-predictive-windows.csv) |

`*_pct` ist der Prozentwert innerhalb des Zeitfensters.
`*_share` ist der Anteil des Zeitfensters an allen Takten bzw.
Ereignissen der entsprechenden Spalte. Bei leerem Nenner bleibt der
Wert leer. Die vollständigen Referenzläufe werden je Population
getrennt ergänzt.

### Originalreferenz · simglucose 003–010

Bei Trio 1.1.0 mit festem Profil liegen **82 von 1.191 Takten
unter 70** im Fenster 185–300 Minuten nach der letzten Meldung
(6,88 %). Das entspricht 82 von 68.090 Messungen in diesem
Fenster (0,12 %). Die erste Quote beschreibt die Lage aller
niedrigen Werte, die zweite die Häufigkeit niedriger Werte im
Fenster.

Auf die Zeit nach 300 Minuten entfallen 37,87 % der Messungen,
aber 1.058 der 1.191 niedrigen Werte, alle 92 Werte unter 54 und
104 von 114 Rettungsereignissen. Die späte Häufung in dieser
Modellgruppe tritt damit auch bei Trio auf. Aufeinanderfolgende
Messungen können zum selben Ereignis gehören.
[160 Originalverläufe](meal-primary-trio.csv) ·
[Fenster je Szenario](meal-primary-trio-windows.csv)

### Originalreferenz auf den Profilen 201–208

Im Hovorka-Modell fallen bei festem Profil **771 der 937**
niedrigen Sensortakte (82,28 %) in die 185 bis 300 Minuten
nach der letzten Meldung. Das sind 4,52 % der 17.065 Takte
in diesem Fenster. Über alle Zeitfenster genommen wurden
69.120 Takte gemessen. 115 der 141 Werte unter 54 und 85
von 106 Rettungen entfallen auf das gleiche Fenster. Auch
das Modellplasma zeigt dort eine Häufung (776 von 996 Takten
unter 70).

Die zeitliche Verteilung weicht deutlich von der früheren
simglucose-Reihe mit demselben Referenzregler ab. Zwischen
beiden Reihen ändern sich auch die künstlichen Personen und
die exogenen Signale. Der Zeitabstand allein belegt daher
keine Ursache. [40 Referenzverläufe](meal-validation-trio.csv) ·
[Fenster je Szenario](meal-validation-trio-windows.csv)

## Referenz für die Profile 101–108

In [80 Verläufen ohne Nachstellen](meal-transfer-trio.csv) liegt
das Fenster von 185 bis 300 Minuten nach einer Mahlzeit bei 24,76 %
der 138.240 Messzeiten. Darin liegen 1.409 von 1.933 Messungen unter
70 (72,89 %), 152 von 210 unter 54 (72,38 %) und 154 von 222
simulierten Rettungen (69,37 %). Auch beim Original häufen sich die
niedrigen Werte in diesem Modell nach Mahlzeiten. Das Zeitfenster
belegt keine Kausalität. [Aufteilung nach Szenario](meal-transfer-trio-windows.csv)
