# Gepaarte Ergebnisse

Die CSV- und JSON-Dateien entstehen aus dem [Auswertungsprogramm](../../Study/analyze.py).
Für Angaben pro Fall, einschließlich aller ungünstigen Verläufe, siehe
[TA‑01](../TA01/README.md) und [Pilot](../Pilot/README.md).
Die [Spaltenerklärung](../../Study/README.md#gepaarte-auswertung) enthält das
Vorgehen für die Unsicherheitsintervalle. Die gemeinsame Entscheidungsregel
ist im [Protokoll](../../PROTOCOL.md) festgelegt.

## Vergleich des festgelegten Reglers mit Trio 1.1.0

**Das gemeinsame Ziel ist verfehlt.** Der erste festgelegte
Regler (`adapt`) löst bei beiden dauerhaften Veränderungen
weniger Profiländerungen aus. Der mittlere Anteil niedriger
Sensorwerte nimmt in beiden Bereichen unter beiden Prüfregeln
nie zu. Bei dauerhaftem Minderbedarf fällt jedoch die Zielzeit
unter beiden Regeln. **12 von 14** Punktschätzungen erfüllen
das vor dem Vergleich festgelegte Kriterium. Sieben der 14
Intervalle erfüllen es ebenfalls, sieben lassen mehrere
Schlüsse zu. Keine nachträgliche Toleranz.

[549 gepaarte Kennzahlen](primary-vs-trio.csv) ·
[Kriterien und Zeiten](primary-vs-trio.json) ·
[Originalfälle](../TA01/primary-trio.csv) ·
[TrioAdapt mit und ohne Lernen](../TA01/primary-adapt-ablation.csv)

Je Zeile und Regler 32 Verläufe aus acht Modellprofilen mit
je vier Startwerten. Vor den sechs Auswertungstagen liegen zwei
Einlauftage. Gleiche äußere Einflüsse, eigener Stoffwechsel je
Arm. Alle Zahlenpaare in der folgenden Tabelle bedeuten
**TrioAdapt / Trio 1.1.0**. Die Zeitanteile sind Mittelwerte in
Prozent, Änderungen und simulierte Rettungen sind Summen.

| Bedarf | Prüfung | 70–180 | Unter 70 | Unter 54 | Änderungen | Rettungen |
|---|---|---:|---:|---:|---:|---:|
| +25 % | fest | 91,893 / 90,667 | 0,004 / 0,056 | 0 / 0 | – | 0 / 0 |
| +25 % | täglich | 92,426 / 91,222 | 0,018 / 0,058 | 0 / 0 | 5 / 8 | 0 / 1 |
| −25 % | fest | 98,367 / 98,642 | 0,481 / 0,892 | 0,027 / 0,099 | – | 25 / 54 |
| −25 % | täglich | 98,427 / 98,575 | 0,494 / 0,781 | 0,025 / 0,038 | 6 / 9 | 25 / 41 |

### Weniger Änderungen sind nicht gleichmäßig verteilt

Bei Mehrbedarf ändern sich die Einstellungen in 27 statt
25 der 32 Verläufe **keinmal**. Vier Paare haben weniger
Änderungen, 27 gleich viele und eines mehr (009/4102).
Bei Minderbedarf bleiben bei beiden Reglern je 28 Verläufe
ohne Änderung. Alle drei eingesparten Änderungen stammen aus
Profil 009, je eine bei 4101, 4102 und 4103. In keinem der
32 Paare aus Profil und Startwert gibt es in **beiden** Richtungen
eine Einsparung. Die Häufigkeit modellierter Änderungen sinkt
je Richtung um 0,094 pro Sechs-Tage-Verlauf. Das 95%-Intervall
reicht jeweils von −0,281 bis 0.

### Zielzeit und Tiefs

Die folgenden Intervalle betreffen Differenzen in Prozentpunkten,
TrioAdapt minus Trio. Angegeben ist die gepaarte Neugewichtung der
acht vollständigen Profile mit 10.000 Ziehungen. Die Intervalle
gelten einzeln, ohne gemeinsame Absicherung aller 14 Kriterien.

| Bedarf und Prüfung | Δ Zielzeit [95 %] | Δ unter 70 [95 %] | Δ unter 54 [95 %] |
|---|---:|---:|---:|
| +25 % fest | +1,226 [−0,201 bis +3,183] | −0,052 [−0,163 bis +0,005] | 0 [0 bis 0] |
| +25 % täglich | +1,204 [−0,121 bis +2,687] | −0,040 [−0,119 bis 0] | 0 [0 bis 0] |
| −25 % fest | −0,275 [−1,051 bis +0,360] | −0,411 [−0,998 bis −0,033] | −0,072 [−0,217 bis 0] |
| −25 % täglich | −0,148 [−1,016 bis +0,678] | −0,288 [−0,631 bis −0,033] | −0,013 [−0,038 bis 0] |

Beim Abfall mit festem Profil entspricht der Verlust an
Zielzeit im Mittel knapp vier Minuten am Tag. Die Zeit unter
70 sinkt um etwa sechs Minuten, die Zeit über 180 steigt
um etwa zehn Minuten. Die Signalrichtung der Zielzeit zeigt
sich auch im berechneten Modellplasma (−0,447 Punkte fest und
−0,383 Punkte täglich). Bei einzelnen Profilen gibt es
Gegenbeispiele. 007/4103 hat beim Abfall mit festem Profil
fünf Minuten mehr unter 70 über sechs Tage. Die größte
TIR-Abnahme beim Anstieg trifft 010/4102 mit −3,299 Punkten,
der größte Zuwachs 006/4102 mit +10,012 Punkten.

### Wie schnell reagiert der Faktor?

Bei festen Profilen zählt das erste abgeschlossene
Sechsstundenfenster mit mindestens 58 von 72 Messpunkten
jenseits der halben Verschiebung. Alle 32 Fälle je
Verlaufstyp bleiben im Nenner. Die Angaben vergleichen
ein neues internes Signal mit dem ursprünglichen Autosens.
Beide haben eigene Grenzen. Die Reaktion misst weder die
Abgabe noch die Glukosewirkung.

| Bedarf | Verfahren | Bis 12 h | Bis 24 h | Bis 48 h | Bis 72 h | Bis 144 h |
|---|---|---:|---:|---:|---:|---:|
| +25 % | TrioAdapt | 1 | 28 | 32 | 32 | 32 |
| +25 % | Trio | 1 | 3 | 10 | 10 | 13 |
| −25 % | TrioAdapt | 3 | 29 | 32 | 32 | 32 |
| −25 % | Trio | 16 | 18 | 26 | 27 | 30 |

Beim Abfall lag Trio nach zwölf Stunden deutlich vorne.
Nach einem Tag hatte der lernende Regler in beiden Richtungen
häufiger reagiert. Beim Anstieg konnte Autosens die verlangte
Schwelle in 15 von 32 Fällen rechnerisch gar nicht erreichen.
In den 17 für beide möglichen Fällen waren es am ersten Tag
15 gegenüber 3 Treffer. Beim Abfall blieben alle 32 erreichbar.
[Grenzen der Messung](../TA16/README.md) und [Annäherung der
Glukosewerte](../TA13/README.md) müssen getrennt gelesen werden.

Bei **konstantem Bedarf** gab es in 3 statt
13 Verläufen eine Fehlreaktion nach demselben Kriterium.
Bei festem Profil verlor TrioAdapt im stabilen Fall trotzdem
0,845 Punkte Zielzeit gegenüber Trio.

### Was passiert nach einem Tag Störung?

| Verlauf | Δ Zielzeit über 6 Tage fest / täglich | Δ unter 70 fest / täglich | Änderungen TrioAdapt / Trio |
|---|---:|---:|---:|
| +25 % für 24 h | −0,711 / −0,087 | −0,197 / −0,016 | 7 / 4 |
| −25 % für 24 h | −1,069 / −0,689 | −0,329 / −0,190 | 2 / 4 |
| Stabil | −0,845 / −0,618 | −0,316 / −0,201 | 0 / 3 |

Nach dem Mehrbedarf kehrte der Faktor bei festem Profil in
30/32 Fällen je Verfahren innerhalb eines weiteren Tages in
ein erstes passendes Fenster zurück. Von den zuvor reagierenden
Fällen waren es 26/28 bei TrioAdapt und 3/3 bei Trio. Nach
Minderbedarf waren es insgesamt 26/32 gegenüber 23/32 und
unter den zuvor reagierenden Fällen 25/29 gegenüber 15/18.
Eine unveränderte Schätzung kann das Rückkehrkriterium
erfüllen, ohne zuvor auf die Störung reagiert zu haben.

Am **ersten Tag nach Ende** des Mehrbedarfs stieg die Zeit
unter 70 trotz günstigerem Sechs-Tage-Mittel um 0,054 Punkte
bei festem und 0,065 bei täglich geprüftem Profil. Am Tag
nach Minderbedarf fiel die Zielzeit um 3,722 Punkte bei
festem Profil [−6,044 bis −1,573] und um 3,700 bei täglicher
Prüfung. Bei 009/4104 waren es im festen Versuch −16,319
Punkte, entsprechend 235 Minuten weniger an diesem Tag.

### Spätere Varianten in derselben Gruppe

Die [Kombination aus TA‑04](primary-combined-vs-trio.csv)
und das [Mahlzeitengedächtnis aus TA‑07](primary-memory-vs-trio.csv)
erreichen ebenfalls 12/14 Punktschätzungen und jeweils
9/14 Intervalle in der gewünschten Richtung. Bei Minderbedarf
verfehlen sie wieder beide Zielzeitkriterien. Mit täglicher
Prüfung beträgt der Unterschied −0,432 bzw. −0,720 Punkte.
Beim Gedächtnis liegt das Intervall vollständig unter null
[−1,506 bis −0,013]. Dies sind explorative Wiederholungen in
der bereits untersuchten Hauptgruppe.

## Welchen Unterschied macht das Lernen innerhalb von TrioAdapt?

`primary-vs-ablation` vergleicht **denselben prädiktiven Regler** einmal mit
und einmal ohne Nachlernen. Je 32 Paare, acht virtuelle Profile mit vier
Startwerten je Situation und Prüfregel. TIR und TBR unten bei festen
Einstellungen in Prozentpunkten, Änderungen mit der gemeinsamen Prüfregel
als absolute Anzahl je 32 Sechs-Tage-Verläufe. Vorzeichen beziehen sich auf
Lernen minus ausgeschaltetes Lernen. Das ist eine eigene Kontrollfrage.
Der Vergleich mit Trio 1.1.0 steht in `primary-vs-trio`.

| Verlauf | Δ TIR | Δ TBR <70 | Δ TBR <54 | Änderungen mit / ohne Lernen |
|---|---:|---:|---:|---:|
| Dauerhafter Anstieg | +6,160 | −0,013 | 0 | 5 / 11 |
| Dauerhafter Abfall | +0,365 | −0,752 | −0,056 | 6 / 13 |
| Anstieg für 24 h | +0,262 | −0,109 | −0,004 | 7 / 3 |
| Abfall für 24 h | −1,005 | −0,228 | −0,007 | 2 / 4 |
| Konstant | −0,680 | −0,163 | −0,004 | 0 / 1 |

Bei den dauerhaften Änderungen entsprechen die 14 Punktschätzungen der
vorab definierten Richtung. Fünf der 14 Intervalle lassen ungünstigere
Ergebnisse oder bei Eingriffen Gleichstand zu. Die Eingriffsdifferenzen je
Verlauf betragen −0,188 [−0,563 bis +0,125] beim Anstieg und −0,219
[−0,531 bis 0] beim Abfall. Auch weniger Änderungen in beiden Richtungen
sind durch die Intervalle nicht abgesichert. Im Fall des dauerhaften
Anstiegs haben 29 von 32 Paaren mehr und zwei weniger TIR. Beim Abfall
sind es zehn mit mehr und elf mit weniger TIR. Unter 70 mg/dl liegen beim
Abfall 18 Paare kürzer, 14 gleich lang, keines länger.

Der erste Tag nach Ende des eintägigen Minderbedarfs zeigt einen
TIR-Verlust von 3,49 Punkten. Die TBR <70 sinkt zugleich um 0,315 Punkte.
Die mögliche Nachwirkung ist relevant, auch wenn weniger Tiefs auftreten.
Nach dem eintägigen Mehrbedarf **steigt** die TBR <70 am Folgetag um
0,065 Punkte. Die Berechnung über alle sechs Tage verdeckt diesen Anstieg.

## Wann versagt die Annahme eines globalen Bedarfs?

Die Zusatzpläne haben je 16 Paare pro Kombination. Bei täglich nicht
gemeldetem Mittagessen überschreitet der gelernte Faktor in allen 16
Fällen die Schwelle für eine Verschiebung, obwohl die globale Wirkung
konstant bleibt. Bei zwei Tagen positiver Sensorabweichung sind es neun.
Bei einem alternativen Ausgangsprofil (`quest`) und anhaltendem Anstieg
gewinnt das Lernen 2,96 Punkte TIR, gleichzeitig steigt die TBR <70 um
0,036 Punkte. Die stabilen Kontrollen und abweichenden Modellannahmen
verbieten eine pauschale Aussage über den Nutzen des Lernens.

## Entwicklungsdaten

`pilot-vs-trio` ist der [bereits bekannte Pilot](../Pilot/README.md) mit
nur zwei virtuellen Profilen. Intervalle dieser Entwicklungsdaten sind
ausschließlich Rechenbeispiele. Das Ergebnis wird nicht mit den
zurückgehaltenen Profilen gepoolt.

## Übertragbarkeit

Die [zweite Modellfamilie](../TA03/README.md) ergibt ein Gegenbeispiel
bei anhaltendem Mehrbedarf. Trotz schneller Erkennung und höherer TIR
steigt unter festem Profil die Zeit unter 70 um 0,430 Punkte. Auch mit
der täglichen Prüfregel nehmen beide niedrigen Bereiche zu.

## Zwei andere Regeln zum täglichen Nachstellen

Die Schwellen der **simulierten Prüfung** beeinflussen die
mögliche Einsparung. Bei großzügigerer Auslegung und dauerhaftem
Anstieg ändert selbst Trio kein einziges Profil. Unter dieser
Annahme kann der erste Entwurf keine Änderung einsparen.

| Änderung | Tagesregel | Änderungen erster Entwurf / Trio | Δ Zielzeit | Δ unter 70 | Δ unter 54 |
|---|---|---:|---:|---:|---:|
| Anstieg | strenger | 4 / 7 | +0,966 | −0,033 | 0 |
| Rückgang | strenger | 6 / 9 | −0,148 | −0,326 | −0,007 |
| Anstieg | großzügiger | 0 / 0 | +1,002 | −0,036 | 0 |
| Rückgang | großzügiger | 0 / 4 | −0,123 | −0,470 | −0,025 |

Differenzen in Prozentpunkten über je 16 Paare aus denselben
acht Profilen mit zwei eigenen Reizfolgen. Die Intervalle der
Änderungsdifferenzen schließen überall Gleichstand ein. Beim
Rückgang unter der großzügigeren Regel stammen die vier
eingesparten Änderungen aus den zwei Durchläufen **desselben**
Profils. Zugleich sinkt die Zielzeit beim Rückgang in beiden
Regeln. Dies bestätigt die Einschränkung der Hauptgruppe unter
anderen Prüfbedingungen. Auch die spätere Kombination verfehlt
beim Rückgang das Zielzeitkriterium mit −0,311 bzw. −0,409 Punkten.

Nur die externe Tagesregel wurde geändert. Die beiden Startwerte
6101 und 6102 sind nicht die vier Startwerte der Hauptgruppe.
[Erster Entwurf](settings-vs-trio.csv) ·
[Kombination](settings-combined-vs-trio.csv) ·
[Versuchsreihen](../TA01/README.md)

## Zweites Modell · Schnellere Erkennung trifft auf mehr niedrige Werte

Im [zweiten Modell](../TA03/README.md) entfallen auf jede Zelle
16 Fallpaare. Die Differenzen der Sensorzeiten sind Prozentpunkte über
sechs Tage, die Einstellungen sind die Gesamtzahl simulierter Änderungen
über alle 16 Fälle. Positiv bedeutet einen höheren Wert für den
[ersten Entwurf](transfer-vs-trio.csv) als für das unveränderte Trio.

| Bedarf | Prüfung | Zielzeit | Unter 70 | Unter 54 | Änderungen Entwurf / Trio |
|---|---|---:|---:|---:|---:|
| steigt | aus | +0,861 | +0,644 | +0,011 | — |
| steigt | täglich | +0,521 | +0,347 | +0,011 | 10 / 12 |
| sinkt | aus | −0,984 | +0,072 | −0,047 | — |
| sinkt | täglich | −1,841 | +1,132 | +0,087 | 23 / 20 |

Vier von 14 Kriterien sind im Punktwert erfüllt. Kein Intervall
stützt eine Bedingung eindeutig. Zwei widersprechen ihr. Bei steigendem
Bedarf ohne Nachstellen steigt die Zeit unter 70 um 0,644 Punkte
(Profilintervall +0,101 bis +1,461). Bei sinkendem Bedarf unter täglicher
Prüfung fällt die Zielzeit um 1,841 Punkte (−3,617 bis −0,058).
Im letzten Feld sind 125 gegenüber 85 simulierten Rettungen nötig.

Die [Kombination](transfer-combined-vs-trio.csv) erfüllt 10/14,
das [Gedächtnis](transfer-memory-vs-trio.csv) 11/14.
Mit Gedächtnis halbiert sich bei Rückgang unter täglicher Prüfung
die Zahl der Änderungen von 20 auf 10. Die Zielzeit liegt insgesamt
um **genau einen Fünfminutenwert** zurück (−0,00362 Punkte im
Mittel). Der strikte Test bleibt auch an dieser Grenze unverändert.
Außerdem nimmt bei Anstieg mit beiden Prüfregeln die Zeit unter 70
zu. Beide Weiterentwicklungen wurden nach Einsicht in diese Modellfamilie
untersucht. Die Fälle teilen sich die gleichen Störungen.

## Modellannahmen · Niedrige Zeit und Zielzeit getrennt lesen

Je 16 Paare aus acht Profilen bei festem Profil, sechs Auswertungstage.
**Die beiden Modelländerungen sind keine Faktoren eines gekreuzten
Versuchs.** Ihre Differenz beschreibt nicht den Effekt einer einzelnen
Änderung. Die folgenden Werte gelten für den
[ersten Entwurf gegen Trio](model-vs-trio.csv), jeweils in Prozentpunkten.

| Annahme | Bedarf | Δ Zielzeit [95 %] | Δ unter 70 [95 %] | Δ unter 54 |
|---|---|---:|---:|---:|
| Empfindlichkeit aus Modellprofil | Anstieg | +0,094 [−2,456, +2,861] | −0,217 [−0,662, +0,011] | 0 |
| Empfindlichkeit aus Modellprofil | Rückgang | +0,362 [−0,568, +1,320] | −0,825 [−1,740, −0,072] | −0,109 |
| Simulierte Rettung entfällt | Anstieg | +1,432 [+0,007, +3,530] | +0,004 [0, +0,011] | 0 |
| Simulierte Rettung entfällt | Rückgang | +0,297 [−0,774, +1,751] | −0,832 [−2,206, −0,018] | −0,557 |

Bei Rückgang sind das im Mittel 71,25 bzw. 71,88 Minuten weniger
unter 70. Nur bei der ersten Annahme werden Rettungen simuliert.
Dort zählen wir bei Rückgang 18 statt 44. Bei Anstieg ohne Rettungen
entspricht die zusätzliche niedrige Zeit einem einzigen
Fünfminutenwert über alle 16 Verläufe. Bei stabilem Bedarf liegt die
Zielzeit unter beiden Annahmen niedriger (−0,293 und −0,615 Punkte).

Die [Reaktionsschwelle](model-vs-trio.json) erreichen bei Rückgang
bis Stunde 24 jeweils 15 von 16 gegenüber 6 bzw. 10. Bei Anstieg
sind es 12 gegenüber 3 und 11 gegenüber 4. Die
[spätere Kombination](model-combined-vs-trio.csv) verliert bei
Anstieg unter der ersten Annahme 0,058 Punkte Zielzeit und gewinnt
unter der zweiten 1,758 bei 0,080 Punkten mehr unter 70.
Ohne Einstellungsprüfung lässt sich die Hauptfrage nicht entscheiden.

## Sechzehn Belastungen · Größe und Dauer des Wechsels zählen

Der [erste Entwurf](stress-vs-trio.csv) liegt im Mittel bei **allen
16 Belastungen** kürzer unter 70 mg/dl als Trio. Gleichzeitig geht
in **zwölf** davon Zielzeit verloren. Bei verzögerter Aufnahme
steigt sogar die Zeit unter 54 um 0,007 Punkte, zwei Fünfminutenwerte
über alle 16 Paare. Das feste Profil erlaubt keinen Schluss auf die
Zahl späterer Profiländerungen.

| Belastung | Δ Zielzeit | Δ unter 70 | Δ unter 54 | Rettungen Entwurf / Trio |
|---|---:|---:|---:|---:|
| Anstieg über drei Tage | +0,300 | −0,119 | 0 | 1 / 2 |
| Rückgang über drei Tage | −0,676 | −0,231 | −0,054 | 9 / 18 |
| Sechs Stunden Mehrbedarf | −0,926 | −0,217 | 0 | 2 / 8 |
| Sechs Stunden Minderbedarf | −0,868 | −0,250 | 0 | 4 / 9 |
| +40 % über sechs Tage | +3,064 | −0,040 | 0 | 0 / 1 |
| −40 % über sechs Tage | +0,944 | −1,121 | −0,123 | 50 / 80 |
| Nicht gemeldete Mahlzeiten | −3,006 | −0,156 | 0 | 8 / 11 |

Differenzen in Prozentpunkten, je 16 Paare. Beim großen Anstieg
gewinnt der erste Entwurf im Mittel 265 Zielminuten, beim großen
Rückgang 82. In beiden Richtungen sind es elf von 16 Verläufen mit
mehr Zielzeit. Bei nur zwölf Prozent Änderung verliert er im Mittel
in beiden Richtungen. Die fehlenden Mahlzeitenmeldungen kosten im
Vergleich zu Trio im Mittel 260 Zielminuten. In 13 von 16 Paaren
liegt die Zielzeit niedriger.

Bei einem [sechsstündigen Impuls](stress-vs-trio.json) trifft der
erste Entwurf in keinem der 32 Fälle die Faktorschwelle während der
Störung. Trio trifft sie einmal beim Anstieg. Eine spätere Nähe zum
Ausgangsfaktor kann hier bereits durch die ausgebliebene Reaktion
entstehen. Bei den dreitägigen Rampen stehen beide nach 48 Stunden
erst bei fünf Treffern je Richtung. Bis Stunde 72 trifft der Entwurf
bei 12 Anstiegen und 16 Rückgängen, Trio bei sieben und neun.

Die nachfolgenden Varianten mit [Kombination](stress-combined-vs-trio.csv)
und [Gedächtnis](stress-memory-vs-trio.csv) erreichen in jeweils acht
der 16 Zellen zugleich mindestens die Zielzeit und höchstens die
beiden niedrigen Zeitanteile von Trio. Bei nicht gemeldeten Mahlzeiten
verlieren beide noch 2,836 Punkte Zielzeit. Die Zellen teilen sich
Profile und Zufallsfolgen. Die Anzahl ist keine Erfolgswahrscheinlichkeit.

## Zusatzvergleich · Trio mit sigmoidaler dynamischer Empfindlichkeit

**11 von 14 Mittelwertbedingungen, acht von 14 Einzelintervallen.**
Der erste Entwurf verfehlt die Änderungszahl bei Mehrbedarf und
beide Zielzeitbedingungen bei Minderbedarf. Acht Profile und
vier Startwerte je Profil sind dieselben wie im Hauptvergleich.
[Versuchsplan und Tagesmengen](../../Study/DYNAMIC.md) ·
[Vergleichstabelle](primary-vs-sigmoid.csv) ·
[Entscheidung und Zeiten](primary-vs-sigmoid.json)

| Dauerhafter Wechsel | Änderungen Entwurf / Trio | Δ Ziel fest / täglich | Δ unter 70 fest / täglich | Δ unter 54 fest / täglich |
|---|---:|---:|---:|---:|
| +25 % | 5 / 4 | +1,062 / +1,036 | −0,052 / −0,038 | 0 / 0 |
| −25 % | 6 / 9 | −0,295 / −0,260 | −0,436 / −0,248 | −0,072 / −0,011 |

Je 32 Paare, sechs Auswertungstage. Zeitdifferenzen in Prozentpunkten,
Änderungen in Summe bei täglicher Prüfung. Bei Mehrbedarf stehen
im Mittel 89,53 Minuten mehr im Ziel **einer zusätzlichen Änderung**
in der gesamten Gruppe gegenüber. Bei Minderbedarf fehlen im Mittel
22,50 Zielminuten. Die Zeit unter 70 fällt um 21,41 Minuten. Die
Intervalle für die mittlere Änderungsdifferenz schließen in beiden
Richtungen Gleichstand ein. Bei gleichbleibendem Bedarf beträgt die
Zahl der Änderungen bereits null gegenüber vier.

Nur ein Tag Anstieg führt bei täglicher Prüfung zu sieben statt fünf
Änderungen, ein Tag Rückgang zu zwei statt vier. Am ersten Tag nach
dem Rückgang liegt die Zielzeit in 23 Paaren niedriger und in zwei
höher. Der mittlere Unterschied beträgt −3,895 Punkte über diesen
einen Tag, also −56,09 Minuten.

Bei festen Profilen trifft die gemessene interne Größe dieser
Trio-Option bis Stunde 48 bei Anstieg in keinem und bei Rückgang
in einem von 32 Fällen die Schwelle. Ihre dynamische Empfindlichkeit
hängt direkt von der Glukose ab. Aus diesem Signal allein folgt
keine Aussage über den Zeitpunkt der virtuellen Abgabe oder die
Qualität der Glukoseverläufe.

## Zusatzvergleich · Trio mit logarithmischer dynamischer Empfindlichkeit

**12 von 14 Mittelwertbedingungen, acht von 14 Einzelintervallen.**
Wie im Hauptvergleich fehlen die beiden Zielzeitbedingungen beim
Rückgang. Der [Versuchsplan](../../Study/DYNAMIC.md) legt die
Annahmen über die simulierten Tagesmengen offen. Die ursprüngliche
Formel bleibt unverändert. [Tabelle](primary-vs-logarithmic.csv) ·
[Entscheidung und Zeiten](primary-vs-logarithmic.json)

| Dauerhafter Wechsel | Änderungen Entwurf / Trio | Δ Ziel fest / täglich | Δ unter 70 fest / täglich | Δ unter 54 fest / täglich |
|---|---:|---:|---:|---:|
| +25 % | 5 / 6 | +1,356 / +1,456 | −0,060 / −0,049 | 0 / 0 |
| −25 % | 6 / 10 | −0,354 / −0,192 | −0,318 / −0,237 | −0,061 / −0,022 |

Je 32 Paare, sechs Auswertungstage. Zeitdifferenzen in Prozentpunkten,
Änderungen in Summe bei täglicher Prüfung. Bei Mehrbedarf steigt die
Zielzeit mit dieser Prüfung im Mittel um 125,78 Minuten. Vier Fälle
haben weniger, drei mehr und 25 gleich viele Änderungen. Bei
Minderbedarf sinkt die Zielzeit im Mittel um 16,56 Minuten und die
Zeit unter 70 um 20,47 Minuten. Hier haben vier Fälle weniger,
28 gleich viele Änderungen. Beide Änderungsintervalle schließen
Gleichstand ein.

Beim eintägigen Anstieg sind es sieben statt vier und beim
eintägigen Rückgang zwei statt vier Änderungen. In den 24 Stunden
nach dem Rückgang fehlen bei täglicher Prüfung im Mittel 52,19
Minuten im Ziel (−3,624 Punkte). Auch ohne Änderung des Bedarfs
sind es null statt vier Änderungen.

## Was bleibt unabhängig von der Trio-Option?

Bei täglicher Prüfung liegt die Zielzeit in der Hauptgruppe mit
dem ersten Entwurf bei **jeder** der drei Trio-Konfigurationen im
Anstieg höher und beim Rückgang niedriger. Die mittlere Zeit unter
70 ist in beiden Richtungen jeweils geringer. Die Einsparung an
Profiländerungen bei Anstieg reicht dagegen von drei weniger bis
eins mehr. Alle drei Auswertungen teilen sich die identischen
TrioAdapt-Verläufe. Ihre Übereinstimmung ist keine unabhängige
Wiederholung des Versuchs.
