# TA‑09 · Lässt sich ein Prüftermin sechs Stunden vorher einplanen?

Festlegung vor der Datenerzeugung für diesen Versuch. Technische
Untersuchung einer Terminregel für künstliche Verläufe. Keine reale
Benachrichtigung, kein Eingriff in Kalender, App-Einstellungen, Geräte
oder Datenspeicher. Eine Eignung als Empfehlung für Menschen lässt sich
hiermit nicht beurteilen.

## Warum noch eine Regel?

[TA‑05](CADENCE.md) reduziert die Zahl der Termine von fünf auf zwei.
Auf den acht Profilen 201–208 traten bei dauerhaft sinkendem Bedarf
mit der Kombination sieben zulässige Anlässe an 24 ausgelassenen
Zeitpunkten auf. Die Sensorzeit unter 70 mg/dl nahm im Mittel zu.
Zudem kann die ohnehin vorgegebene Sperre nach einer Profiländerung
die nächste Prüfung wirkungslos machen. Eine ernsthafte Alternative
muss den Beitrag dieser Sperre vom Informationsgewinn einer Prognose
trennen.

## Intervention

Ein Versuch umfasst wie bisher zwei Einlauf- und sechs Auswertungstage.
Es gibt fünf mögliche Eingriffe nach 24, 48, 72, 96 und 120 Stunden
der Auswertung. Der automatische Terminplaner wird an jedem dieser
fünf Tage bereits nach 18 Stunden aufgerufen. Er sieht ausschließlich
die bisherigen Sensorwerte **dieses** Tages (216 Takte mit Lücken)
und ob der letzte tatsächliche Eingriff erst einen Tag zurückliegt.
Er kennt keinen Reglerzustand, keine Mahlzeiten, Modellparameter,
Szenarien, Personenkennungen, künftigen Werte oder Plasmawerte.

An einem vorgesehenen Termin entscheidet die unveränderte tägliche
[Modellregel](../PROTOCOL.md) anhand der vollen 24 Stunden. Sobald
eine Einladung ausbleibt, entfällt dieser Eingriff tatsächlich.
Eine zusätzliche Auswertung auf einer Kopie desselben bisherigen
Beobachterzustands protokolliert die ausgelassene Gelegenheit.
Sie ändert den Verlauf und die nächste Entscheidung nicht.

| Kürzel | Termine |
| --- | --- |
| `daily` | Alle fünf, auch während einer Sperre. |
| `unlocked` | Nur bei offener 48-Stunden-Sperre. Gleiche echten Änderungen und Rückkopplung wie täglich erforderlich. |
| `spaced` | Nur nach 48 und 96 Stunden, wie TA‑05. |
| `notice` | **Hauptvariante.** Mit sechs Stunden Vorlauf. Bei Sperre kein Termin. Sonst ein Termin, wenn weniger als 90 % der ersten 216 Messungen vorliegen oder eine der beiden erlernten Schwellen erreicht ist. |
| `late` | Wie `notice`, zusätzlich kurzfristiger Termin bei mindestens einer Messung unter 70 oder weniger als 90 % Messabdeckung im letzten Sechsstundenblock, sofern keine Sperre gilt. Den Mehraufwand separat zählen. |

Die kurzfristige Zusatzregel hat keinen Einfluss auf die Auswahl des
Hauptverfahrens. Die Zahl der automatischen Auswertungen ist keine
Zahl von Terminen. Im Modell ist jeder veranlasste Termin genau
eine angeforderte Prüfung. Ob ein Mensch darauf reagieren würde
oder wie viel Arbeit ihm das macht, bleibt unbeobachtet.

## Lernen und Schwellenwahl

1. Auf den sechs schon verwendeten **Entwicklungsprofilen** 001, 002,
   901–904 mit den 14 zuvor festgelegten Störungen und dem
   `ForecastTraining`-Zeitplan je zwei getrennte tägliche Welten
   simulieren. Es sind die Kombination von TA‑04 und das Gedächtnis
   von TA‑07, jeweils unverändert. Lernstartwerte 9070–9087, getrennte
   Schwellenbestimmung 9088–9099. Das ergibt 3.024 und 2.016
   Verläufe mit je fünf möglichen Ereignissen. Die zurückliegenden
   18 Stunden jedes Prüftages und seine Ereignisse ermöglichen eine
   Rekonstruktion aus archivierten künstlichen Messungen. Für Tests
   vorab nur 9067–9069. Keine Auswahl nach späteren Vergleichsdaten.
2. Jeweils die letzten 1, 3, 6 und 18 Stunden der bekannten Folge
   betrachten. Pro Fenster die Anzahl gültiger Messungen, Anzahl
   unter 54, unter 70, unter 85, über 160, über 180 und über 250,
   ferner Summe der gültigen Werte, niedrigster, höchster und letzter
   Wert. Bei leerem Fenster alle Zahlen null. Somit 44 ganze Zahlen.
   Keine Imputation. Eine unzureichende Abdeckung löst bei offener
   Sperre unabhängig von den Zahlen eine Einladung aus.
3. Je Richtung eine binäre logistische Regression auf allen
   Lerntagen mit offener Sperre und ausreichender Abdeckung nach
   18 Stunden. Label ist der wirklich ausgeführte Eingriff dieser
   Richtung nach 24 Stunden. Auch ein späterer Datenausfall zählt
   als Tag ohne Änderung. Gleiche Gewichte pro Tag. Merkmale anhand
   der Lerntage zentrieren und auf Populationsstandardabweichung
   skalieren, bei Nullstreuung Divisor eins. Scikit-learn 1.8.0,
   L2, C = 1, lbfgs, tol = 1e-8, max_iter = 10000. Keine
   Hyperparametersuche. Für Swift den linearen Ausdruck auf die
   ursprünglichen Merkmale zurückrechnen und mit Faktor 100.000.000
   auf ganze Zahlen runden (nächste gerade Zahl im Gleichstandsfall).
   Die Schwellen gelten **für diese Ganzzahlrechnung**. Es ist eine
   Reihenfolge von Prioritäten, kein Versprechen kalibrierter
   Wahrscheinlichkeiten.
4. Zur Schwellenbestimmung Wiederholungen zusammenhalten. Je
   Richtung, Modellfamilie und Kombination aus Profil, Startwert und
   Szenario den kleinsten ganzzahligen Wert bei einem tatsächlich
   ausgeführten Eingriff dieser Richtung über beide täglichen
   Reglerverläufe und alle fünf Tage verwenden. Automatische
   Einladungen wegen Datenmangels brauchen keine Schwelle und werden
   hier ausgelassen. Gruppen ohne solchen Eingriff gehören nicht in
   diese Rangfolge. Je Familie die aufsteigend geordnete Position
   `floor((n + 1) / 20)` zählen, beginnend bei 1. Bei Position 0
   keine Einschränkung zulassen, dann in dieser Richtung immer
   einladen. Pro Richtung den niedrigeren der beiden Familienwerte
   nehmen. Eine Überschreitung oder Gleichheit in **einer** Richtung
   genügt für eine Einladung.
5. Die Rangregel orientiert sich an einer niedrigen Auslassungsrate.
   Sie garantiert **keine** höchstens fünf Prozent verpasste
   Ereignisse. Verläufe teilen sich Modellparameter, es gibt
   Verteilungswechsel, und ein ausgelassener Eingriff kann die
   spätere Verteilung verändern. Das Vorabverfahren wird nach
   Überprüfung beider Rangfolgen festgeschrieben. Ein unbrauchbar
   niedriger Grenzwert bleibt ein Ergebnis.

## Überprüfung

- In Swift jedes Eingabefenster bis Takt 216 begrenzen, die
  Entscheidung vor den letzten 72 Takten treffen und gegen spätere
  Informationen abschirmen. Nur `late` besitzt den getrennten
  Zusatzkanal. Kein Schreiben ins Profil des iPhones.
- In Python unabhängig aus beobachteten Werten Abdeckung, Sperre,
  Merkmale, Skalen, Rangwerte, Termine, Modellereignisse und
  Rückkopplungsbeginn rekonstruieren. Alle Lern- und Kalibrierungsfälle
  in der Ganzzahlrechnung mit Swift abgleichen. Rechenbereich prüfen.
- Der tägliche Arm muss alle 2.304 Takte der gespeicherten
  Vergleichsserie der entsprechenden Regler reproduzieren. Auch der
  Zweitagesarm der Kombination muss, soweit in TA‑05 vorhanden, dort
  exakt übereinstimmen. Andere Terminpläne benötigen bis zur ersten
  unterschiedlichen **Änderung** gleiche physiologische Zustände und
  Entscheidungen. Abweichende Prüfmarken sind zulässig. Keine
  ausgelassenen Ereignisse nachträglich als echte Änderung einsetzen.
- Keine Vergleiche mit unvollständigen Armen, Instabilitäten nicht
  nachträglich herausfiltern. Quellen, Pläne und Ergebnisse mit
  Prüfsummen sichern.

## Auswertung

Hauptvergleich **Gedächtnis mit Vorlauf gegen unverändertes Trio mit
fünf Terminen** auf den acht Profilen 301–308 von TA‑07, gleicher
Startwert 9201 und gleiche fünf Kernfälle. Diese Ausgangsläufe sind
bereits bekannt, die Terminregel ist neu. Dies ist eine **explorative
Folgeuntersuchung**. Die Regel wird nur auf den Entwicklungsprofilen
gelernt. Die gleichen unabhängigen täglichen Referenzläufe dürfen
wiederverwendet werden. Frühere Gruppen 003–010, 101–108 und 201–208
getrennt ausweisen. Keine gemeinsame Stichprobengröße erfinden.

Pro Profil- und Startwertkombination beide Regler, fünf Terminregeln
und fünf Kernfälle vollständig geschlossen rechnen. Das ergibt über
die vier Gruppen 3.200 Verläufe. Zusätzlich zum Hauptvergleich für
beide Regler den Vorlauf gegen die jeweilige tägliche, entsperrte und
feste Zweitage-Regel sowie die kurzfristige Erweiterung gegen den
Vorlauf und täglich prüfen. Den Vorlauf der Kombination ebenfalls mit
dem täglichen Trio vergleichen. Alle Unterschiede gepaart, gleiche
Profilgewichtung und 10.000 deskriptive Intervallziehungen wie TA‑01.

Für **beide** dauerhaften Richtungen je fünf Bedingungen gegen
tägliches Trio vor Rundung prüfen. Weniger veranlasste Termine,
weniger tatsächliche Änderungen, keine Abnahme der Sensorzielzeit
und keine Zunahme von Sensorzeit unter 70 und unter 54. Bei mehr
Tiefs im Modellplasma oder mehr simulierten Rettungen gesondert
warnen. Ein strengerer Nachweis für die Terminwahl selbst verlangt
zusätzlich je Richtung weniger Termine als `unlocked`, **keinen**
ausgelassenen zulässigen Eingriff, unveränderte Änderungen und eine
mit der täglichen Regel identische physiologische Folge.

Die fünf Möglichkeiten, Einladungen mit Vorlauf, späte Einladungen,
zugelassene Änderungen, ausgelassene zugelassene Änderungen je
Richtung, gesperrte Anlässe und Termine ohne Änderung getrennt
zählen. Zeitliche Erkennung eines Bedarfswechsels und Erkennung
eines künftigen Prüfanlasses bleiben verschiedene Aufgaben. Für
Anstieg, Abfall, beide Tagesimpulse und gleichbleibenden Bedarf
jeweils die vierte und fünfte Termingrenze sowie die Folgetage
im Ereignisprotokoll sichtbar halten. Kein Übertragen auf echte
Prüfroutinen oder Glukoseverläufe.
