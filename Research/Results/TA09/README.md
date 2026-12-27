# TA‑09 · Wie früh lässt sich ein künstlicher Prüftermin planen?

**Die erste Regel hat zu wenig Evidenz für eine Auswahl.** Die
[Vorabfestlegung](../../Study/NOTICE.md) verlangt auch in der
seltener vertretenen Modellfamilie hinreichend viele Gruppen mit
einer tatsächlichen Änderung. Trotz 25.200 möglichen Prüfterminen
ist diese Bedingung für keine der beiden Richtungen erfüllt.
Damit entspricht die erlernte Regel in ihrer Wirkung exakt der
einfachen Sperrfrist. Die kurzfristige Ergänzung kann ebenfalls
keinen weiteren Termin auslösen.

## Vom Tagesfenster zur Entscheidung

Zwei getrennte logistische Regressionen ordnen die Prüftage nach
Hinweisen auf eine Erhöhung oder Senkung des simulierten Profils.
Sie sehen 44 Merkmale aus höchstens 18 Stunden mit künstlichen
Sensorwerten. Die Modellprüfung selbst erfolgt erst sechs Stunden
später. Die Modelle erhalten weder die künftigen Messwerte noch
den Reglerzustand. Alle Zeitfenster und Labels stammen aus den
beiden täglich überprüften Reglerwelten der Entwicklung.
Die Grenzwerte nutzen andere Startwerte als die Regressionsgewichte.

| Kalibrierung | Richtung | Gruppen mit Änderung | Rang | Eigene Grenze in Ganzzahleinheiten |
| --- | --- | ---: | ---: | ---: |
| simglucose | Erhöhung | 2 | 0 | immer einladen |
| simglucose | Senkung | 11 | 0 | immer einladen |
| Hovorka | Erhöhung | 183 | 9 | −402.398.903 |
| Hovorka | Senkung | 193 | 9 | −700.791.074 |

Eine Gruppe umfasst alle fünf Tage und beide Regler eines Profils
bei gleichem Startwert und Szenario. Wiederholte Änderungen einer
Richtung innerhalb dieser Gruppe zählen bei der Grenzwahl nur
einmal. Die Gruppen teilen Modellparameter und sind keine
unabhängigen Menschen. Der aufsteigende Rang ist der abgerundete
Wert von (Gruppenzahl + 1) / 20. Ab 19 Gruppen gibt es überhaupt
einen endlichen Rang. Für die Kombination beider Modellfamilien
entscheidet je Richtung die weniger einschränkende Grenze.
Die beiden Zahlen aus Hovorka werden daher **nicht** allein verwendet.

| Bei unverändert täglichem Verlauf | Möglichkeiten | gesperrt | eingeladen | davon ohne Änderung |
| --- | ---: | ---: | ---: | ---: |
| Lernen (9070–9087) | 15.120 | 1.066 | 14.054 | 12.789 |
| Grenzwahl (9088–9099) | 10.080 | 709 | 9.371 | 8.546 |

Die Tabelle legt die Einladungslogik nachträglich auf die täglichen
Entwicklungsverläufe. Sie beschreibt weder eine unabhängige Prüfung
noch menschliches Verhalten. Die getrennte geschlossene Untersuchung
vergleicht fünf Terminpläne und lässt ausgelassene Eingriffe wirklich
ausfallen. Ihr Hauptvergleich auf den bereits aus TA‑07 bekannten
Profilen 301–308 bleibt explorativ.

## Reproduktion

- [Zeitfenster und Prüfprotokoll](Training/capture.json) mit dem
  Studienprogramm zu `5b645024c`, Binärdatei `0cd3d165…`.
  [Komprimierte Rohdaten](Training/daily.jsonl.gz) enthalten nur
  synthetische Messwerte, Merkmale und Tagesereignisse.
- [Gruppierte Rangwerte](Training/groups.csv) und [beide Modelle](Training/ranking.json)
  mit Versionen, Rechenschranken und Diagnostik. Die größten
  absoluten rechnerischen Schranken bleiben unter 68 Milliarden
  und damit innerhalb des Bereichs von Int64.
- [Prüfvermerk](Training/parity.json) und [Swift-Tabelle](../../../Trio/Sources/APS/TrioAdapt/Generated/NoticeRanks.swift).
  Aus je 216 Eingangswerten wurden in Swift alle 1.108.800 Merkmale,
  50.400 Ränge und 25.200 Einladungsentscheidungen exakt bestätigt.
  Befehle in der [Studienanleitung](../../Study/README.md).

## Fünf Terminpläne auf den Profilen 301–308

[400 vollständige Reglerverläufe](coordination-trials.csv),
[2.000 Prüftage](coordination-events.csv) und
[1.400 gepaarte Kennzahlen](coordination-schedules.csv).
Je Feld stehen **Termine / Änderungen / ausgelassene zulässige
Änderungen** über acht Profile. Ein ausgelassener Anlass wird am
betreffenden Tag auf der dann gültigen Geschichte geprüft. Er
ist keine Schätzung der Gesamtzahl an späteren Änderungen.

| Regler und Verlauf | Täglich | Nur entsperrt | Vorlauf | Zweitägig |
| --- | ---: | ---: | ---: | ---: |
| Gedächtnis, Anstieg | 40 / 6 / 0 | 35 / 6 / 0 | 35 / 6 / 0 | 16 / 3 / 4 |
| Gedächtnis, Abfall | 40 / 8 / 0 | 33 / 8 / 0 | 33 / 8 / 0 | 16 / 5 / 4 |
| Gedächtnis, Tagesanstieg | 40 / 4 / 0 | 36 / 4 / 0 | 36 / 4 / 0 | 16 / 1 / 4 |
| Gedächtnis, Tagesabfall | 40 / 7 / 0 | 33 / 7 / 0 | 33 / 7 / 0 | 16 / 2 / 5 |
| Gedächtnis, stabil | 40 / 4 / 0 | 37 / 4 / 0 | 37 / 4 / 0 | 16 / 2 / 2 |
| Kombination, Anstieg | 40 / 6 / 0 | 35 / 6 / 0 | 35 / 6 / 0 | 16 / 3 / 4 |
| Kombination, Abfall | 40 / 11 / 0 | 32 / 11 / 0 | 32 / 11 / 0 | 16 / 6 / 8 |
| Kombination, Tagesanstieg | 40 / 5 / 0 | 36 / 5 / 0 | 36 / 5 / 0 | 16 / 2 / 3 |
| Kombination, Tagesabfall | 40 / 10 / 0 | 30 / 10 / 0 | 30 / 10 / 0 | 16 / 5 / 5 |
| Kombination, stabil | 40 / 4 / 0 | 37 / 4 / 0 | 37 / 4 / 0 | 16 / 3 / 1 |

Bei identischem Regler waren die Messdateien für Vorlauf, Vorlauf
mit später Ergänzung und reine Sperrregel in allen 80 Paargruppen
bytegleich. Gegen die einfache Sperre scheitert die erlernte
Terminregel daher an der [geforderten strikten Verringerung](coordination-schedules.json).
Alle tatsächlich ausgelösten Änderungen und Messwerte stimmen in
diesen drei Varianten mit dem täglichen Versuch überein. Nach
einem Eingriff an der fünften Grenze existiert im Zeitraum kein
weiterer Prüftermin. Auch deshalb entspricht die Zahl entfallener
Termine nicht immer der Zahl der Änderungen.

## Wiederholung auf simglucose 003–010

Die [1.600 vollständigen Verläufe](primary-trials.csv) mit
[8.000 Prüfereignissen](primary-events.csv) reproduzieren das
Ergebnis der ersten Vorlaufregel. Alle 320 Dreiergruppen aus
Sperre, Vorlauf und kurzfristiger Erweiterung sind bytegleich.
Das [Vorlaufkriterium](primary-schedules.json) ist für keinen
Regler erfüllt. Mit Gedächtnis reduziert allein die Sperre 160
mögliche Termine auf 156 bei Anstieg und 154 bei Abfall. Es
bleiben vier bzw. sechs Änderungen. Nur zwei Prüfungen je Fall
lassen drei bzw. vier zulässige Anlässe aus.

Die [1.400 gepaarten Kennzahlen](primary-schedules.csv) zeigen
die Änderungen aller Glukoseendpunkte und Folgetage für die
unterschiedlichen Zeitpläne. Eine eigene Frage ist, ob der
[zusätzliche späte Kontrollpunkt](Timing/README.md) die frühe
Planung selektiver machen kann.

## Zwei weitere Wiederholungen mit dem Hovorka-Modell

Auf [101–108](transfer-schedules.json) und [201–208](validation-schedules.json)
sind weitere 800 und 400 Experimente abgeschlossen. Erneut sind
alle 240 Dreiergruppen aus Sperre, Vorlauf und kurzfristiger
Erweiterung identisch. Die frühe Regel erfüllt bei keinem Regler
die zusätzliche Bedingung für eingesparte Termine.

Die folgende Tabelle zeigt das Mahlzeitengedächtnis. Jede Zelle
mit zwei Zahlen nennt angebotene Termine und tatsächliche
Änderungen in der Simulation. „Ausgelassen“ zählt separat, an wie
vielen Tagen der jeweilige Verlauf unter dem starren Zweitagesplan
einen zulässigen Anlass ohne Termin hat. Wegen des anschließend
abweichenden Verlaufs ist das keine Differenz der Änderungen.

| Profile und Bedarf | Täglich | Sperre oder Vorlauf | Zweitagesplan | Ausgelassen |
| --- | ---: | ---: | ---: | ---: |
| 101–108 Anstieg | 80 / 11 | 71 / 11 | 32 / 5 | 5 |
| 101–108 Abfall | 80 / 10 | 72 / 10 | 32 / 4 | 10 |
| 201–208 Anstieg | 40 / 2 | 38 / 2 | 16 / 0 | 2 |
| 201–208 Abfall | 40 / 5 | 37 / 5 | 16 / 2 | 6 |

Die [Prüfereignisse der ersten](transfer-events.csv) und
[zweiten Gruppe](validation-events.csv) enthalten auch die
eintägigen Wechsel und den stabilen Verlauf. Alle vier bisher
untersuchten Gruppen sprechen gegen einen zusätzlichen Nutzen
der ursprünglichen Vorlaufregel. Eine spätere, exakt berechenbare
Ergänzung wird [getrennt ausgewertet](Timing/README.md).

### Originalvergleich auf 003–010

Mit der ursprünglichen Vorlaufregel bietet der kombinierte
Regler bei dauerhaftem Anstieg wie Abfall jeweils 156 von 160
täglichen Terminen an. Mit Gedächtnis sind es 156 und 154.
Die Zahl der tatsächlichen Änderungen sinkt gegenüber Trio
von acht auf vier beim Anstieg und von neun auf vier bzw.
sechs beim Abfall. Beide Varianten verfehlen bei Abfall die
Zielzeit (−0,432 bzw. −0,720 Prozentpunkte).

Die zeitlich frühere Vorhersage und die einfache Sperre liefern
auf diesen Fällen dieselben Termine. Die Differenz gegenüber
täglichem Trio erklärt also keinen eigenständigen Nutzen der
Vorhersage. [Schätzungen](primary-trio.csv) ·
[Bedingungen](primary-trio.json) ·
[Gleiche Vorprüfung auf beiden Seiten](../TA18/README.md)

### Profile 301–308 gegenüber dem täglich geprüften Trio

Bei Anstieg lädt die Vorlaufregel mit Gedächtnis zu 35 von 40
Terminen ein, beim Abfall zu 33. Sechs statt sieben Änderungen
beim Anstieg und acht statt zwölf beim Abfall. Der Anstieg
verfehlt die gemeinsame Vorgabe wegen 0,043 Prozentpunkten
mehr Zeit unter 70 mg/dl. Beim Abfall sind alle Mittelwertziele
für diese Richtung erreicht. Ohne Gedächtnis fehlen beim Abfall
zusätzlich 0,926 Prozentpunkte Zielzeit. Der Vergleich benachteiligt
die Referenz bei der Terminzahl, da dort noch alle fünf Gelegenheiten
je Verlauf gezählt sind. [Gepaarte Daten](coordination-trio.csv) ·
[Prüfergebnis](coordination-trio.json) ·
[Symmetrische Vorprüfung](../TA18/README.md)

### Profile 201–208 gegenüber dem täglich geprüften Trio

Über alle fünf Szenarien bleiben bei der Kombination 184 von
200 möglichen Terminen mit 18 Änderungen, mit Gedächtnis 188
mit 14 Änderungen. Beim täglich geprüften Trio sind es 19
Änderungen in 200 Terminen. Bei dauerhaftem Anstieg bleiben
in beiden Entwürfen 38 von 40 Terminen und je zwei Änderungen
wie bei Trio. Mit dauerhaftem Rückgang bleiben 35 Termine
mit sieben Änderungen bzw. 37 mit fünf Änderungen gegenüber
neun Änderungen in 40 Terminen. Die Zielzeit sinkt dabei um
0,803 bzw. 0,282 Prozentpunkte. Der Anstieg erhöht in beiden
Fällen die Zeit unter 70 um 0,014 Punkte. Damit erfüllt keiner
der beiden Entwürfe alle Anforderungen.

[Gepaarte Daten](validation-trio.csv) ·
[Bedingungen](validation-trio.json) ·
[Symmetrische Vorprüfung](../TA18/README.md)

## Prüfaufwand in der zweiten Modellfamilie

Über alle fünf Szenarien werden 352 Termine für die Kombination
und 362 für das Gedächtnis gemeldet. Auf Seiten von Trio werden alle
400 möglichen Termine gezählt. An 63 bzw. 48 Terminen wird eine
Änderung vorgenommen, gegenüber 67 bei Trio. Bei Rückgang erspart
das Gedächtnis zehn Änderungen, verfehlt das strikte Zielzeitkriterium
aber um einen einzelnen Messpunkt über 16 Fälle. Bei Anstieg nehmen
die niedrigen Werte zu. Die Anforderungen sind für beide Entwürfe
verfehlt. [Vergleich](transfer-trio.csv) · [Kriterien](transfer-trio.json) ·
[Vorprüfung mit später Ergänzung](Timing/README.md)
