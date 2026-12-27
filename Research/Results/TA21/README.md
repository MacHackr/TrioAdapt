# TA‑21 · Welche Schätzung verdient mehr Gewicht?

Fünf Modelle sagen unabhängig voneinander etwas über die
nächste vollständige Stunde voraus. Eines hält seinen Schätzwert
konstant. Vier suchen mit unterschiedlichen Verfahren nach
Änderungen. Ihre Gewichte ändern sich erst, wenn die jeweils
vorhergesagte Stunde vergangen ist. Ein Modell mit früheren
Fehlern kann später wieder an Gewicht gewinnen.

[Herleitung und Grenzen](../../Study/POOLING.md) ·
[Vorher festgelegte Prüfung](../../Study/POOLING_EVALUATION.md) ·
[Reproduktion](../../Study/POOLING_RUN.md) ·
[Swift](../../../Trio/Sources/APS/TrioAdapt/Control/ForecastPool.swift)

## Zwei Fragen mit unterschiedlichen Antworten

1. **Ist die Stundenprognose besser?** Auf dem Verlauf der
   lernenden Mischung werden die jeweils fünf schon ausgegebenen
   Prognosen zusätzlich mit gleichen Gewichten nachgerechnet.
   Die Verlustsumme bezieht sich auf ein aus der Glukosebilanz
   abgeleitetes Hilfsziel. Die mathematische Obergrenze betrifft
   nur dieses Maß auf dieser Beobachtungsfolge.
2. **Ist die Regelung besser?** Dafür laufen beide Verfahren
   unabhängig im Kreis mit ihrem jeweiligen virtuellen Modell.
   Eigene Entscheidungen verändern spätere Glukosewerte. Die
   Zeitanteile und Änderungen werden deshalb nur anhand der
   wirklich entstandenen Verläufe verglichen. Der erste Entwurf
   aus TA‑01 läuft als dritter Arm mit.

## Technische Kontrolle

Die 20 Pilotfälle verwenden die Entwicklungsprofile 001 und 002
mit Startwert 101. Alle 20 Ausgaben des ersten Entwurfs stimmen
bytegenau mit ihren zuvor veröffentlichten Fingerabdrücken überein.
Für die beiden neuen Varianten ließen sich alle 7.632 vollständigen
Stunden mit den vorab geltenden Prognosen und dem jeweiligen
Ergebnis nachrechnen. Die Prüfung umfasst beide Einlauftage.
Die Pilotfälle bleiben von jedem Wirksamkeitsvergleich ausgeschlossen.

[60 Messreihen](pilot-measurements.csv) ·
[Verlust- und Pfadprüfung](pilot-audit.csv) ·
[Stundeneingänge, gzip](pilot-hours.csv.gz) ·
[Quellen und Prüfsummen](pilot.json)

## Neue Reizfolgen für zwei simglucose-Profile

**Die Mischung senkt den Vorhersageverlust geringfügig. Die Zielzeit
sinkt in allen vier dauerhaften Vergleichen.** Bei 16 Fällen je Zelle
sind 9 der 14 Punktbedingungen und 8 der Intervallbedingungen gegenüber
der festen Gleichgewichtung erfüllt. Nur zwei Profile stehen für die
Wiederholungsziehung zur Verfügung.

| Bedarf | Prüfung | Zielzeit Δ | unter 70 Δ | unter 54 Δ | Änderungen | Rettungen |
|---|---|---:|---:|---:|---:|---:|
| steigt | fest | −0,351 | 0 | 0 | – | 0 / 0 |
| steigt | täglich | −0,369 | −0,004 | 0 | 2 / 2 | 0 / 0 |
| sinkt | fest | −0,127 | −0,011 | 0 | – | 9 / 4 |
| sinkt | täglich | −0,141 | −0,004 | 0 | 1 / 2 | 8 / 5 |

Δ in Prozentpunkten, lernend minus gleich gewichtet. Paare jeweils
lernend / gleich. Bei sinkendem Bedarf ist die Plasmazielzeit ebenfalls
niedriger (−0,098 und −0,072 Punkte). Trotz der kürzeren Zeit unter
70 braucht die Simulation mehr virtuelle Rettungen. Gegenüber dem
ersten Entwurf sind nur 4/14 Bedingungen erfüllt. In dieser Gruppe
kommt dieser bei beiden dauerhaften Änderungen ohne Eingriff aus.

Der Schätzer meldet bei festem Profil den Anstieg bis Stunde 24
in beiden Fällen 11/16-mal, bis Stunde 48 jeweils 15/16-mal.
Der Rückgang wird bis Stunde 12 häufiger erkannt (8 statt 3),
nach 24 Stunden in beiden Fällen immer. Beim stabilen Bedarf gibt
es 10 statt 8 Fehlsignale. Am Tag nach dem kurzen Anstieg verliert
die Mischung 0,043 bzw. 0,065 Punkte Zielzeit. Nach dem kurzen
Rückgang sind es zweimal 1,020 Punkte weniger Zielzeit und 0,152
Punkte mehr unter 70. Bis Stunde 24 nach dem Ende kehren 15 statt
16 Schätzungen beim kurzen Rückgang zurück.

Auf den 30.556 vorab prognostizierten Stunden des aktiven Arms
sinkt der Verlust in Summe von 2.238,679 auf 2.232,945.
In 87 von 160 Verläufen fällt er kleiner aus, darunter verschlechtert
sich 25-mal mindestens eine der drei Glukosezeiten. Kein einziger
Fall vereint weniger Verlust, weniger Änderungen und unveränderte
oder bessere Glukosezeiten. Für beide Varianten wurden insgesamt
61.111 Stunden unabhängig geprüft. Diese neuen Reizfolgen stellen
keinen zusätzlichen Vergleich mit Trio dar.

[Messwerte](freshS-measurements.csv) · [Stunden](freshS-hours.csv.gz) ·
[Prüfung](freshS-audit.csv) · [Überschneidung](Analysis/freshS-agreement.csv) ·
[Gleiche Gewichte](Analysis/freshS-pool-vs-equal.csv) ·
[Erster Entwurf](Analysis/freshS-pool-vs-adapt.csv) · [Quellen](freshS.json)

## Neue Reizfolgen für vier Hovorka-Profile

**Die Mischung vermeidet fünf Änderungen und verkürzt die niedrigen
Zeiten in beiden Richtungen. Bei täglicher Prüfung verfehlt sie die
Zielzeit in beiden Richtungen knapp.** 12/14 Punktbedingungen und
7/14 Intervallbedingungen gegenüber der Gleichgewichtung. Je 32
Verläufe, aber nur vier Profile. Die Eingriffe sind
simulierte Profiländerungen bei täglicher Prüfung.

| Bedarf | Prüfung | Zielzeit Δ | unter 70 Δ | unter 54 Δ | Änderungen | Rettungen |
|---|---|---:|---:|---:|---:|---:|
| steigt | fest | +0,004 | −0,139 | −0,002 | – | 11 / 18 |
| steigt | täglich | −0,002 | −0,038 | −0,007 | 18 / 19 | 19 / 21 |
| sinkt | fest | +0,273 | −0,680 | −0,141 | – | 284 / 343 |
| sinkt | täglich | −0,061 | −0,250 | −0,009 | 41 / 45 | 227 / 245 |

Δ in Prozentpunkten, lernend minus gleich gewichtet. Paare jeweils
lernend / gleich. Die beiden Einbußen entsprechen über alle 32
Verläufe insgesamt einer bzw. 34 Messungen zu fünf Minuten.
Beim Anstieg verlieren 19 Einzelverläufe Zielzeit und 12 gewinnen
hinzu. Das fast ausgeglichene Mittel verbirgt also gegenläufige
Veränderungen. Die Profilintervalle reichen von −0,250 bis +0,335
bzw. von −0,224 bis +0,114. Keine nachträgliche Toleranzschwelle.
Anhand des simulierten Plasmas steigt die Zielzeit in allen vier
Vergleichen. Die vielen virtuellen Rettungen, besonders beim Abfall,
bleiben trotz der Verbesserung ein Warnsignal.

Bei festem Profil erkennt die Mischung bis Stunde 24 den Anstieg
31- statt 29-mal und den Abfall 32- statt 27-mal. Bis Stunde 48
erreichen beide jeweils 32/32. Bei konstantem Bedarf entstehen
dagegen 15 Fehlsignale statt null. Am Tag nach dem kurzen Anstieg
ändert sich die Zielzeit um +0,098 bzw. −0,087 Punkte, nach dem
kurzen Rückgang um −0,119 bzw. +0,130 Punkte. Bis 24 Stunden
nach dessen Ende kehren nur 28 statt 31 Schätzungen zurück.
Nach dem kurzen Anstieg kehren beide 32-mal zurück.

Für 61.002 vollständige Prognosestunden der lernenden Mischung
ergibt sich ein Verlust von 4.558,240 gegenüber 4.699,765 auf
derselben Folge mit gleichen Gewichten. In 270 von 320 Verläufen
ist der Verlust geringer. In 150 davon verschlechtert sich
mindestens eine Glukosezeit. Fünf Verläufe vereinen geringeren
Verlust, weniger Änderungen und keine Verschlechterung dieser
drei Zeiten. Die beiden geschlossenen Varianten umfassen zusammen
121.994 überprüfte Stunden.

Gegenüber dem ersten Entwurf sind 9/14 Punktbedingungen erfüllt.
Bei täglicher Prüfung steigt die Zahl der Änderungen beim Anstieg
von 17 auf 18. Beim Abfall fällt sie von 47 auf 41, während die
Zielzeit um 0,532 Punkte zunimmt und beide niedrigen Zeiten
abnehmen. Für diese neue Reizfolge gibt es keinen Trio-Arm.

[Messwerte](freshH-measurements.csv) · [Stunden](freshH-hours.csv.gz) ·
[Prüfung](freshH-audit.csv) · [Überschneidung](Analysis/freshH-agreement.csv) ·
[Gleiche Gewichte](Analysis/freshH-pool-vs-equal.csv) ·
[Erster Entwurf](Analysis/freshH-pool-vs-adapt.csv) · [Quellen](freshH.json)

## Gegenprobe auf der ersten Hauptgruppe

**Die bessere Stundenprognose geht selten mit beiden gesuchten
Verbesserungen einher.** In 199 der 320 Verläufe der Mischung ist
der Prognoseverlust kleiner als bei gleich gewichteter Nachrechnung
auf denselben Messungen. In 81 dieser 199 Fälle verschlechtert
sich im eigenen Regelkreis mindestens eine Glukosezeit gegenüber
dem gleich gewichteten Regelkreis. Ein einziger Fall verbindet
den kleineren Verlust mit weniger Änderungen und einer günstigen
oder gleichen Entwicklung aller drei Glukosezeiten.

Die 61.096 vollständigen Stunden des lernenden Arms ergeben
3.386,095 statt 3.436,441 Verlust. In beiden neuen Regelkreisen
zusammen wurden 122.192 Stunden nachgerechnet. Alle 320 Läufe
des ersten Entwurfs stimmen bytegenau mit TA‑01 überein. Diese
acht Profile und vier Reizfolgen je Profil sind bereits bekannt.

| Bedarf | Prüfung | Zielzeit Δ | unter 70 Δ | unter 54 Δ | Änderungen | Rettungen |
|---|---|---:|---:|---:|---:|---:|
| steigt | fest | +0,445 | −0,024 | 0 | – | 0 / 1 |
| steigt | täglich | +0,474 | −0,009 | 0 | 5 / 5 | 1 / 1 |
| sinkt | fest | −0,083 | −0,076 | +0,002 | – | 43 / 37 |
| sinkt | täglich | −0,002 | −0,051 | +0,002 | 7 / 8 | 35 / 33 |

Δ in Prozentpunkten, lernende Mischung minus Gleichgewichtung.
Zählungen jeweils über 32 Verläufe als lernend / gleich. 9/14
Punktbedingungen und 6/14 Intervallbedingungen erfüllt. Beim
Anstieg ändert sich kein einziger Änderungszähler. Die knapp
längere Zeit unter 54 beim Abfall entspricht jeweils einem
zusätzlichen Fünf-Minuten-Wert über die ganze Gruppe. Für die
niedrige Zeit im Modellplasma und die Rettungen gibt es beim
Abfall ebenfalls ungünstige Vorzeichen.

Bei festem Profil erreichen bis Stunde 24 beide Verfahren beim
Anstieg 27/32 Treffer. Bis Stunde 48 sind es 29/32 statt 31/32.
Beim Abfall werden 31/32 statt 29/32 bis Stunde 24 erreicht,
bis Stunde 48 beide Male 32/32. Beim eintägigen Abfall verbessert
sich die Zielzeit am Folgetag um 0,250 bzw. 0,347 Punkte. Bei
festem Profil kehren innerhalb von 24 Stunden 31 statt 32
Schätzungen zurück. Bei konstantem Bedarf entstehen vier statt
fünf Fehlsignale. Die täglichen Prüfungen ergeben dort dennoch
zwei statt einer Änderung.

**Gegen den ersten Entwurf** erreicht die Mischung nur 3/14
Punktbedingungen. Die Zielzeit fällt beim Anstieg um 0,620
bzw. 0,590 Punkte. Die Zeit unter 70 steigt beim Abfall um
0,152 bzw. 0,096 Punkte. Die Profilintervalle schließen in
allen vier Fällen die Null aus. Beim Abfall steigen die
Rettungen von 25 auf 43 bzw. von 25 auf 35. Die frühere
Hauptauswertung bleibt unverändert.

[Messwerte](primary-measurements.csv) · [Stunden](primary-hours.csv.gz) ·
[Prüfung](primary-audit.csv) · [Überschneidung](Analysis/primary-agreement.csv) ·
[Gleiche Gewichte](Analysis/primary-pool-vs-equal.csv) ·
[Erster Entwurf](Analysis/primary-pool-vs-adapt.csv) · [Quellen](primary.json)

## Beide Mischungen gegenüber Trio 1.1.0 in der Hauptgruppe

**Beide Mischungen verfehlen bei sinkendem Bedarf die Zielzeit
in beiden Prüfregeln.** Für beide ergeben sich 12/14
Punktbedingungen. Bei der lernenden Mischung stützen die
Profilintervalle sieben, bei gleichen Gewichten vier Bedingungen.
Das ist eine nachträgliche Gegenprobe auf denselben acht
virtuellen Profilen wie beim ersten Entwurf.

| Bedarf | Prüfung | Zielzeit Δ | unter 70 Δ | unter 54 Δ | Änderungen | Rettungen |
|---|---|---:|---:|---:|---:|---:|
| steigt | fest | +0,606 | −0,038 | 0 | – | 0 / 0 |
| steigt | täglich | +0,615 | −0,009 | 0 | 5 / 8 | 1 / 1 |
| sinkt | fest | −0,233 | −0,259 | −0,063 | – | 43 / 54 |
| sinkt | täglich | −0,228 | −0,192 | −0,002 | 7 / 9 | 35 / 41 |

Δ in Prozentpunkten, lernende Mischung minus Trio. Zählungen über
32 Paare als Mischung / Trio. Beim Abfall stammen die insgesamt
zwei eingesparten Änderungen aus einem einzigen Fall. Beim Anstieg
entfallen in vier Fällen Änderungen, in einem Fall kommt eine
hinzu. Beide Profilintervalle schließen Gleichstand ein. Beim
Abfall mit täglicher Prüfung steigt die Zeit unter 54 im
Modellplasma um 0,002 Punkte, während sie am Sensor um 0,002
Punkte sinkt.

Innerhalb von 24 Stunden trifft die lernende Mischung die
Faktorschwelle beim Anstieg in 27 statt drei Fällen und beim
Rückgang in 31 statt 18. Bei der ursprünglichen Referenz kann
die Anstiegsschwelle bereits durch den zulässigen Faktorbereich
unerreichbar sein. Siehe [TA‑16](../TA16/README.md). Bei
konstantem Bedarf zählen vier statt 13 Fehlreaktionen.

Beim kurzen Anstieg entstehen dagegen sieben statt vier
Änderungen. Am Tag danach steigt die Zeit unter 70 um 0,022
bzw. 0,033 Punkte. Nach dem kurzen Rückgang ist die Zielzeit
am Folgetag um 1,194 bzw. 1,172 Punkte kürzer. Von den zuvor
erkannten kurzen Rückgängen kehren bei festem Profil bis 24
Stunden nach dem Ende 30/31 bzw. 15/18 Schätzungen zurück.
Die unterschiedlichen Nenner ergeben sich aus der Erkennung.

Mit **gleichen Gewichten** betragen die Änderungen 5/8 beim
Anstieg und 8/9 beim Abfall. Die Verluste an Zielzeit beim
Abfall betragen 0,150 bzw. 0,226 Punkte. Ein Vorteil der
gesamten Mischung gegenüber Trio kann deshalb noch nicht
dem Lernen der Gewichte zugeschrieben werden.

[Lernend gegen Trio](Analysis/primary-pool-vs-trio.csv) ·
[Gleiche Gewichte gegen Trio](Analysis/primary-equal-vs-trio.csv) ·
[Prüfsummen](Analysis/primary-trio.json)

## Übertragung der Mischung auf frühere Hovorka-Profile

In den 160 Fällen der Profile 101–108 sinkt die Summe der
Prognoseverluste auf demselben Strom von 2.133,258 auf
2.073,100 bei 30.497 gewerteten Stunden. Das gelingt in 117
Fällen. Davon verschlechtert sich in 76 mindestens eine der
drei Glukosezeiten im getrennten Regelkreis gegenüber der
Gleichgewichtung. Nur zwei verbinden einen geringeren Verlust
mit weniger Änderungen und keiner solchen Verschlechterung.

Die lernende Gewichtung erfüllt **10/14** Punktbedingungen
gegenüber gleichen Gewichten. Sechs trägt auch das Intervall.
Bei einem dauerhaften Anstieg sinkt die Zielzeit bei festem
Profil um 0,051 Prozentpunkte. Bei täglicher Prüfung steigt
die Zeit unter 70 um 0,141 Punkte und es gibt neun statt acht
Änderungen. Beim Rückgang entfallen drei Änderungen (20/23),
die Zeit unter 70 sinkt um 0,217 und die unter 54 steigt um
0,014 Punkte. Auch die Schwellen liefern ein gemischtes Bild.
Bei festem Profil erkennt der Faktor bis Stunde 24 den Anstieg
in 12/16 statt 10/16, den Rückgang in 16/16 statt 14/16.
Bei stabilem Bedarf treten fünf statt null Fehlreaktionen auf.

Nach einem eintägigen Rückgang steigt am Folgetag die Zeit
unter 70 um 0,195 bzw. 0,043 Punkte (fest bzw. täglich).
Nach 24 Stunden sind 15/16 bzw. 14/14 zuvor reagierende
Schätzungen zurückgekehrt. Beim kurzen Anstieg sind es 12/12
und 10/10. Gegenüber dem ersten Entwurf TA‑01 gelten **12/14**
Punktbedingungen. Die Zielzeit bei steigendem Bedarf sinkt
um 0,734 bzw. 0,615 Punkte trotz weniger Zeit unter 70.
Die Profile waren in der früheren Forschung bereits bekannt.

[Prüfsummen](transfer.json) ·
[Prognosen und Glukosezeiten](Analysis/transfer-agreement.csv) ·
[Gleiche Gewichte](Analysis/transfer-pool-vs-equal.csv) ·
[Erster Entwurf](Analysis/transfer-pool-vs-adapt.csv)

## Expertenmischung gegen das Original im zweiten Modell

Die gelernte Gewichtung erfüllt sechs von 14 Punkten, die gleiche
Gewichtung vier. Die Profilintervalle stützen zwei bzw. einen.
Bei Anstieg ohne Nachstellen gewinnt die gelernte Mischung
0,127 Prozentpunkte Zielzeit. Es entstehen aber 0,184 Punkte
mehr unter 70.

Unter täglicher Prüfung gibt es bei Anstieg neun statt zwölf
Änderungen. Die Zielzeit fällt um 0,094 Punkte, die Zeit unter
70 steigt um 0,333 Punkte. Bei Rückgang bleibt es auf beiden
Seiten bei 20 Änderungen. Jetzt fällt die Zielzeit um 1,081
Punkte und die Zeit unter 70 steigt um 0,586 Punkte. Es ergeben
sich 100 statt 85 simulierte Rettungen. Die Erfahrungen mit der
Gewichtung in dieser Modellfamilie führen zu keinem gemeinsamen
Vorteil gegenüber der unveränderten Referenz.

[Gelernte Gewichte](Analysis/transfer-pool-vs-trio.csv) ·
[Gleiche Gewichte](Analysis/transfer-equal-vs-trio.csv) ·
[Prüfbeleg](Analysis/transfer-trio.json)
