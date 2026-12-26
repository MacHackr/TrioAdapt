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
