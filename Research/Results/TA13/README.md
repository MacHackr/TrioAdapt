# TA‑13 · Wann verschwindet die Spur einer Bedarfsänderung?

Für jeden Regler gibt es eine zweite Simulation mit denselben
Mahlzeiten, Meldungen und Messfehlern. In der zweiten Simulation
bleibt der Bedarf konstant. Der Abstand der beiden Glukosekurven
zeigt, wie stark die Störung nachwirkt. Der Regler kennt diesen
Vergleich zu keinem Zeitpunkt.

[Versuchsplan](../../Study/PAIRED_TIME.md) ·
[Rechenweg, Zeitmaß und Tabellen](../../Study/PAIRED_TIME_RUN.md) ·
[Messreihen](Measurements) · [Vergleiche](Analysis)

**Explorative Simulation.** Das interne Signal, der Abstand und
die Zeit in den Glukosebereichen beantworten drei verschiedene
Fragen. Auch zwei übereinstimmende Kurven können durchgehend
zu niedrig sein. Die Zusatzmaße entscheiden daher keines der
14 ursprünglichen Kriterien. Alle Angaben gelten allein für
den technischen Modellversuch.

## Zeitmaß

Jedes vollständige Sechsstundenfenster muss in mindestens 58
von 72 Fünf-Minuten-Schritten höchstens 10 mg/dl Abstand haben.
Die rückblickende Annäherungszeit endet beim ersten gültigen
Fenster nach der letzten Verletzung. Wenn alle Fenster gültig
sind, beträgt sie null. Ein ungültiges Schlussfenster zählt
als **offen** und geht mit der ganzen Zeitspanne in das
begrenzte Mittel ein. Die Schwelle ist ein Vergleichsmaßstab.
Bei dauerhaftem Wechsel beginnen die sechs Tage mit dem Sprung.
Bei einem 24-Stunden-Puls betrachten wir die fünf Tage ab
Rückkehr zur Ausgangslage. Glukoseanteile und Rettungen
beziehen sich jeweils auf genau diesen Zeitraum.

## Gegenprobe mit und ohne Lernen

Die folgenden Tabellen vergleichen **TA‑01 mit ausgeschaltetem
Lernen desselben Reglers** bei festem Profil. Links steht in
jedem Zahlenpaar TA‑01 mit Lernen, rechts der Kontrolllauf.
Jedes Verfahren hat seine eigene ungestörte Parallelwelt.
Die Gegenüberstellung mit Trio v1.1.0 ist ein eigener Vergleich.

### Hauptgruppe · acht Modelle, je vier Reizfolgen

| Bedarf | Abstand¹ | Zeit in h² | Offen / 32 | TIR % | Unter 70 % | Unter 54 % | Rettungen |
|---|---:|---:|---:|---:|---:|---:|---:|
| dauerhaft höher | 6,54 / 19,89 | 97,72 / 144 | 12 / 32 | 91,89 / 85,73 | 0,00 / 0,02 | 0 / 0 | 0 / 0 |
| dauerhaft geringer | 10,08 / 21,30 | 139,60 / 144 | 26 / 32 | 98,37 / 98,00 | 0,48 / 1,23 | 0,03 / 0,08 | 25 / 68 |
| nach 24 h höher | 1,67 / 0,55 | 12,30 / 5,89 | 0 / 0 | 95,89 / 96,36 | 0,13 / 0,24 | 0,00 / 0,00 | 3 / 8 |
| nach 24 h geringer | 2,21 / 0,74 | 17,12 / 7,07 | 0 / 0 | 95,07 / 96,30 | 0,18 / 0,38 | 0,00 / 0,01 | 6 / 15 |

¹ Mittlere absolute CGM-Differenz zur ungestörten Welt in mg/dl.
² Begrenztes Mittel über alle Fälle. Prozentwerte sind gerundet.
Rettungen sind die Summe der simulierten Ereignisse. Eine
gerundete 0,00 kann auch einen sehr kleinen positiven Anteil
bezeichnen.

Bei dauerhaftem Mehrbedarf trifft der Faktor von TA‑01 in
28 von 32 Fällen die ursprüngliche Schwelle am ersten Tag.
Beim Vergleich mit dem zeitgleichen Faktor des ungestörten
Reglers sind es 29. Eine über die Restdauer anhaltende
Annäherung der CGM-Verläufe ist nach 24 Stunden erst in fünf
Fällen erreicht. Bei Minderbedarf sind es 29 bzw. 31
Faktortreffer und **keine** dauerhafte Annäherung am ersten
Tag. Alle 32 Verläufe erfüllen hier mindestens einmal das
Fensterkriterium und verletzen es später erneut.

Das Maß hängt stark von der gewählten Distanz ab. Wird die
Grenze auf 5 mg/dl gesenkt, bleiben am Ende 24 Fälle bei
Mehrbedarf und 31 bei Minderbedarf offen, bei 20 mg/dl
jeweils 1 und 14. Bei 10 mg/dl auf Modellplasma statt CGM
sind es 13 und 28. Auch ein kleinerer mittlerer Abstand ist
kein hinreichender Grund für eine bessere Bewertung. Bei
Mehrbedarf verringert TA‑01 den Abstand in allen 32 Fällen,
in drei Fällen verschlechtert sich gleichzeitig mindestens
eine Glukosegröße oder die Rettungszahl. Bei Minderbedarf
betrifft das elf der 32 Fälle.

Nach einem eintägigen Anstieg löst die erste tägliche
Profilprüfung unter TA‑01 in vier Fällen eine Änderung aus.
In drei davon erfolgt die nächste Änderung in die Gegenrichtung.
Ein Profil weicht am Ende weiter vom Start ab. Nach einem
eintägigen Abfall löst die erste Prüfung in keinem der
32 Fälle eine Änderung aus.

[Zeitfenster](Analysis/primary-controllers-distances.csv) ·
[Faktoren](Analysis/primary-controllers-factors.csv) ·
[Effekte und Intervalle](Analysis/primary-controllers-effects.csv) ·
[Einzelverluste](Analysis/primary-controllers-losses.csv) ·
[Profilprüfung](Analysis/primary-controllers-reviews.csv) ·
[Sechsstundenblöcke](Analysis/primary-controllers-blocks.csv)

### Hovorka · Modelle 101–108, je zwei Reizfolgen

| Bedarf | Abstand¹ | Zeit in h² | Offen / 16 | TIR % | Unter 70 % | Unter 54 % | Rettungen |
|---|---:|---:|---:|---:|---:|---:|---:|
| dauerhaft höher | 7,90 / 22,27 | 135,05 / 144 | 5 / 16 | 86,75 / 83,77 | 0,64 / 0,21 | 0,01 / 0,00 | 10 / 4 |
| dauerhaft geringer | 14,35 / 26,54 | 143,73 / 144 | 14 / 16 | 87,06 / 81,51 | 4,71 / 10,13 | 0,56 / 2,48 | 149 / 385 |
| nach 24 h höher | 2,14 / 0,49 | 17,61 / 3,67 | 0 / 0 | 88,21 / 88,39 | 1,44 / 2,07 | 0,06 / 0,11 | 36 / 46 |
| nach 24 h geringer | 2,79 / 0,99 | 21,30 / 8,27 | 0 / 0 | 88,13 / 88,27 | 1,15 / 2,15 | 0,04 / 0,11 | 26 / 47 |

Auch hier verringert sich der mittlere Abstand bei dauerhaftem
Wechsel. Bei anhaltendem Mehrbedarf kommen gleichzeitig mehr
Tiefs und Rettungen vor. Nach beiden Pulsen bleibt der Abstand
mit Lernen länger sichtbar, die Zeit unter 70 ist geringer.
Nach eintägigem Minderbedarf löst die erste Prüfung unter
TA‑01 in 13 von 16 Fällen eine Profiländerung aus. Zwölf
dieser 13 Profile weichen nach sechs Tagen noch vom
Ausgangspunkt ab. Im ersten Tag danach erhöht sich in dieser
ausgewählten Untergruppe mit täglicher gegenüber fester Regel
der Anteil unter 70 um 0,187 Punkte bei 0,294 Punkten weniger
Zielzeit. Aus der Untergruppe lässt sich kein allgemeiner
Vorteil der einen oder anderen Prüffrequenz ableiten.

[Zeitfenster](Analysis/transfer-controllers-distances.csv) ·
[Vergleiche](Analysis/transfer-controllers-effects.csv) ·
[Profilprüfung](Analysis/transfer-controllers-reviews.csv)

### Weitere Versuchsanordnungen

- [201–208](Analysis/validation-controllers-effects.csv) · Bei
  dauerhaft geringerem Bedarf sinkt der mittlere absolute Abstand
  mit Lernen von 25,64 auf 13,86 mg/dl. In beiden Verfahren bleibt
  das Schlussfenster aller acht Fälle außerhalb des Maßstabs.
  Zugleich steigt die TIR mit Lernen von 83,56 auf 88,41 % und die
  Zeit unter 70 sinkt von 9,14 auf 3,98 %. Auch eine fehlende
  Annäherung schließt verbesserte Glukosewerte nicht aus.
- [301–308](Analysis/coordination-controllers-effects.csv) ·
  Hier vergleichen wir das Gedächtnis aus TA‑07 mit der früheren
  Kombination aus TA‑04. Bei dauerhaft geringerem Bedarf fällt
  der mittlere Abstand von 14,62 auf 11,29 mg/dl. Fünf statt
  vier Schlussfenster bleiben offen. Nach einem eintägigen
  Abfall beträgt die begrenzte Annäherungszeit 17,80 gegenüber
  20,84 Stunden. Die Zeit unter 70 liegt in den fünf Folgetagen
  bei 0,02 gegenüber 0,62 %. Auch die sieben simulierten
  Rettungen entfallen in dieser Gegenüberstellung.
- [401–404](Analysis/offset-controllers-reviews.csv) · Je vier
  Modelle mit zwei Startprofilen. Bei abgesenkter Ausgangseinstellung
  löst die erste tägliche Prüfung mit dem Wechselfilter nach
  eintägigem Minderbedarf in einem von vier Fällen eine Änderung
  aus, bei erhöhter Ausgangseinstellung in drei. In beiden Gruppen
  weichen am Ende jeweils drei der vier Profile von der jeweiligen
  Ausgangseinstellung ab.
  [Vergleiche je Startwert und gemeinsam](Analysis/offset-controllers-effects.csv).

## Was war bei der ersten Prüfung erkennbar?

Im prädiktiven Teil liegen **4.160** verifizierte Verläufe vor.
Sie bilden 416 Zehnergruppen mit je zwei Richtungen und zwei
Prüfregeln für den Vergleich zwischen kurzem und dauerhaftem
Wechsel. Die Paare teilen sich jeweils die 48-stündige
Einlaufphase und den ersten Auswertungstag. Auch die nächste
Entscheidung ist in **1.664 von 1.664** Paaren identisch.
Erst danach wird die neue Bedingung im Modell wirksam. Die
erste ungleiche CGM-Messung liegt im Hauptversuch 5 bis 85
Minuten nach Pulsende. In den Hovorka-Gruppen sind es über alle
Verfahren 5 bis 40 Minuten. Die Reizfolgen und Profilpaare
werden in vielen Vergleichen wiederverwendet. Diese Zahlen sind
technische Prüfzähler, keine unabhängigen Stichprobenumfänge.

[Hauptgruppe](Analysis/primary-controllers-forks.csv) ·
[101–108](Analysis/transfer-controllers-forks.csv) ·
[201–208](Analysis/validation-controllers-forks.csv) ·
[301–308](Analysis/coordination-controllers-forks.csv) ·
[401–404](Analysis/offset-controllers-forks.csv)

## Wie schnell nähern sich die Sensorverläufe gegenüber Trio 1.1.0 an?

In TA‑01 liegt der erste Entwurf bei **jedem der 32 dauerhaften
Anstiege** und bei **jedem der 32 dauerhaften Abfälle** im
zeitlichen Mittel näher am Verlauf ohne Bedarfswechsel als Trio
an seinem eigenen ungestörten Vergleichslauf. Bei Minderbedarf
ist die Zielzeit trotzdem niedriger. Nähe zu einem Kontrollverlauf
und Lage im Zielbereich messen unterschiedliche Eigenschaften.

Je Zeile 32 Paare bei festem Profil. Alle Zahlenpaare bedeuten
TrioAdapt / Trio. Für die dauerhafte Annäherung gilt der Abstand
von höchstens 10 mg/dl in mindestens 58 von 72 Takten in jedem
verbleibenden Sechsstundenfenster. Bei einem eintägigen Wechsel
beginnt die Auswertung erst nach dessen Ende.

| Bedarf | Mittlerer absoluter Abstand in mg/dl | Dauerhaft angenähert bis 24 h | Am Ende noch offen | Begrenztes Zeitmittel in h |
|---|---:|---:|---:|---:|
| +25 % dauerhaft | 6,54 / 12,71 | 5 / 0 | 12 / 30 | 97,72 / 143,23 |
| −25 % dauerhaft | 10,08 / 14,29 | 0 / 0 | 26 / 32 | 139,60 / 144,00 |
| Nach +25 % für 24 h | 1,67 / 2,00 | 32 / 30 | 0 / 0 | 12,30 / 9,61 |
| Nach −25 % für 24 h | 2,21 / 2,32 | 31 / 31 | 0 / 0 | 17,13 / 12,36 |

Offene Fälle gehen mit 144 Stunden bei dauerhaften und 120
Stunden nach vorübergehenden Änderungen ein. Als Unterschied des
begrenzten Zeitmittels ergibt sich beim Anstieg −45,51 Stunden
[−79,03 bis −16,77] und beim Abfall −4,40 [−12,92 bis −0,06].
**Nach vorübergehenden Änderungen ist die mittlere Annäherung
langsamer.** Nach Mehrbedarf beträgt der Unterschied +2,70 Stunden
[−5,15 bis +10,14], nach Minderbedarf +4,77 [−3,09 bis +9,71].
Beide Intervalle lassen auch einen Vorteil zu.

Im festen Versuch bei Minderbedarf hat der Faktor nach 24 Stunden
in 29 bzw. 18 Fällen reagiert. Trotzdem ist die dauerhafte Annäherung
der Sensorwerte zu diesem Zeitpunkt in keinem Fall erreicht.
Bei halbiertem Abstand von 5 mg/dl bleibt der Abfall bis zum Ende
in 31 bzw. 32 Fällen offen, bei 20 mg/dl in 14 bzw. 23.
Der Begriff der Anpassungszeit hängt empfindlich davon ab, welche
Größe und welchen Abstand man verlangt.

[Originalwerte](Analysis/primary-trio-distances.csv) ·
[TrioAdapt](Analysis/primary-controllers-distances.csv) ·
[Gepaarte Differenzen](Analysis/primary-trio-effects.csv) ·
[Verlaufsprüfung](Measurements/primary-trio.json)

### Fällt die Antwort bei strengerer Annäherung anders aus?

**Nach einem vorübergehenden Wechsel ja.** Hier beginnen die
120 Stunden mit der Rückkehr des Bedarfs zum Ausgangswert. Jede
Änderung des Abstands betrifft ausschließlich die Auswertung.
Sämtliche Regler, Sensorwerte und Vergleichsläufe bleiben gleich.
10 mg/dl ist die Hauptgrenze dieser Zusatzanalyse. Bei 5 und
20 mg/dl werden dieselben Paare noch einmal betrachtet.

| Vorherige 24 h | Abstand bis | Mittlere Zeit in h, TrioAdapt / Trio | Differenz in h [95-%-Intervall] | Kürzer / gleich / länger | Am Ende offen |
|---|---:|---:|---:|---:|---:|
| +25 % | 5 mg/dl | 22,51 / 30,46 | −7,96 [−23,82 bis +5,36] | 10 / 0 / 22 | 0 / 2 |
| +25 % | 10 mg/dl | 12,30 / 9,61 | +2,70 [−5,15 bis +10,14] | 12 / 3 / 17 | 0 / 0 |
| +25 % | 20 mg/dl | 1,93 / 0,70 | +1,24 [−1,40 bis +4,42] | 2 / 24 / 6 | 0 / 0 |
| −25 % | 5 mg/dl | 22,53 / 45,20 | −22,67 [−44,50 bis −4,10] | 16 / 0 / 16 | 0 / 3 |
| −25 % | 10 mg/dl | 17,13 / 12,36 | +4,77 [−3,09 bis +9,71] | 4 / 0 / 28 | 0 / 0 |
| −25 % | 20 mg/dl | 6,59 / 3,43 | +3,16 [−1,83 bis +7,34] | 5 / 11 / 16 | 0 / 0 |

Je Zeile 32 Paare, bei acht Profilen mit je vier Startwerten.
Kürzer, gleich und länger beziehen sich auf die begrenzte Zeit
von TrioAdapt im Vergleich zum Original. Die Differenzen wurden
vor dem Runden gebildet. Die Intervalle gelten je Vergleich
einzeln. Die sechs Zeilen sind keine unabhängigen Wiederholungen.

Nach dem eintägigen Minderbedarf liegt die mittlere Zeit bei der
engsten Grenze gut 22 Stunden niedriger. Trotzdem ist die Zeit in
genau **16 von 32 Paaren länger**. Bei 004/4104 stehen zum Beispiel
21,5 Stunden einem offenen Verlauf mit 120 angerechneten Stunden
gegenüber. Bei 009/4104 sind es umgekehrt 46 Stunden 25 Minuten
gegenüber 21 Stunden 55 Minuten. Die Verteilung der Zeitunterschiede
erklärt, wie sich Mittelwert und Zahl der früheren Annäherungen
unterschiedlich entwickeln können. Der Vorzeichenwechsel zwischen
5 und 10 mg/dl erlaubt keine allgemeine Rangfolge der Verfahren.

[Abstände des lernenden Reglers](Measurements/primary-controllers-distances.csv) ·
[Abstände des Originals](Measurements/primary-trio-distances.csv) ·
[Paare und Intervalle](Analysis/primary-trio-effects.csv)

## Mahlzeitengedächtnis und Trio auf 301–308

Das interne Signal reagiert bei festem Profil binnen 24 Stunden
in 5 statt 1 von 8 Fällen beim Anstieg und in 7 statt 5 beim
Abfall. **Kein** Verlauf erreicht innerhalb dieser Frist die oben
definierte dauerhafte Annäherung an die jeweils eigene stabile
Simulation. Über sechs Tage ist der mittlere absolute Abstand
bei allen acht Paaren in beiden Richtungen geringer. Beim Anstieg
liegt der Gruppenwert bei 7,97 statt 14,09 mg/dl, beim Abfall
bei 11,29 statt 17,86 mg/dl. Trotzdem ist bei drei bzw. zwei
Paaren mindestens einer der drei absoluten Sensoranteile ungünstiger.

| Ereignis | Annäherung binnen 24 h | Bis zum Ende offen | Begrenztes Mittel in Stunden |
|---|---:|---:|---:|
| Dauerhafter Anstieg | 0 / 0 | 3 / 7 | 138,86 / 143,25 |
| Dauerhafter Abfall | 0 / 0 | 5 / 7 | 140,24 / 143,75 |
| Nach eintägigem Anstieg | 8 / 4 | 0 / 0 | 15,56 / 55,91 |
| Nach eintägigem Abfall | 7 / 5 | 0 / 0 | 17,80 / 30,40 |

Jeweils Gedächtnis / Trio, acht Verläufe pro Seite. Nach Ende
des eintägigen Anstiegs beträgt die Differenz der begrenzten
Mittelwerte −40,34 Stunden [−72,92 bis −6,77]. Nach dem kurzen
Abfall sind es −12,59 Stunden [−34,09 bis +5,97]. Das zweite
Modellintervall umfasst auch eine Verzögerung. Diese Erholungszeit
ist von der Rückkehr des internen Signals zu unterscheiden.

[Originalwerte](Analysis/coordination-trio-distances.csv) ·
[TrioAdapt](Analysis/coordination-controllers-distances.csv) ·
[Unterschiede](Analysis/coordination-trio-effects.csv) ·
[Messnachweis](Measurements/coordination-trio.json)

## Wie schnell nähert sich die Kombination auf 201–208 an?

Bei festem Profil beträgt der absolute Abstand zur **eigenen**
stabilen Glukosekurve beim dauerhaften Anstieg im Mittel 7,46
statt 13,35 mg/dl, beim Rückgang 13,88 statt 18,39 mg/dl. Der
Abstand sinkt in beiden Richtungen in allen acht Paaren. In zwei
bzw. vier davon ist trotzdem mindestens einer der absoluten
Sensoranteile ungünstiger als bei Trio. Die beiden stabilen
Vergleichskurven sind schließlich selbst verschieden.

| Ereignis | Annäherung binnen 24 h | Bis zum Ende offen | Begrenztes Mittel in Stunden |
|---|---:|---:|---:|
| Dauerhafter Anstieg | 0 / 0 | 5 / 6 | 141,52 / 143,20 |
| Dauerhafter Abfall | 0 / 0 | 7 / 8 | 143,55 / 144,00 |
| Nach eintägigem Anstieg | 8 / 5 | 0 / 0 | 14,17 / 43,73 |
| Nach eintägigem Abfall | 8 / 5 | 0 / 0 | 14,03 / 41,20 |

Jeweils Kombination / Trio, acht Fälle pro Seite. Das Intervall
der Zeitdifferenz nach dem kurzen Anstieg liegt zwischen −63,19
und −1,04 Stunden, nach dem Abfall zwischen −59,64 und +4,38.
Obwohl in der letzten Zeile alle acht Fälle in 24 Stunden
zurückkehren, sinkt gegenüber Trio die absolute Zielzeit am
ersten Folgetag um [4,04 Prozentpunkte](../TA04/README.md).
Die Annäherung misst daher nur einen Teil der Nachwirkung.

[Originalwerte](Analysis/validation-trio-distances.csv) ·
[TrioAdapt](Analysis/validation-controllers-distances.csv) ·
[Differenzen](Analysis/validation-trio-effects.csv) ·
[Messnachweis](Measurements/validation-trio.json)

## TA‑11 · Schnellerer Faktor und eine lange Glukosespur

Bei festem Profil bleibt nach einem dauerhaften Wechsel **kein**
Sensorverlauf mit dem Zehn-mg/dl-Kriterium schon bis Stunde 24
dauerhaft nahe am eigenen Vergleich mit konstantem Bedarf. Das
gilt für beide Richtungen und für beide Regler. Der Wechselfilter
hat beim Rückgang innerhalb dieser Frist bereits in fünf von acht
Fällen ein internes Signal, Trio in drei. Die Zahl der Fehlanzeigen
beim konstanten Bedarf beträgt eins gegenüber zwei.

| Ereignis | Zeit bis zur anhaltenden Nähe in h | Am Ende noch offen | Mittlerer Abstand in mg/dl |
|---|---:|---:|---:|
| Anstieg | 134,40 / 143,35 | 2 / 5 | 8,27 / 13,77 |
| Rückgang | 140,79 / 144,00 | 4 / 8 | 12,64 / 17,84 |
| Nach eintägigem Anstieg | 28,65 / 50,55 | 0 / 1 | 3,07 / 3,15 |
| Nach eintägigem Rückgang | 26,60 / 58,85 | 0 / 2 | 4,93 / 4,08 |

Jeweils Wechselfilter / Trio, acht Fälle aus vier Profilen mit zwei
Startabweichungen. Die Zeit ist am Ende des Beobachtungsfensters
begrenzt. Beim kurzen Rückgang beginnt sie am Pulsende. Hier ist
der durchschnittliche Abstand beim Wechselfilter trotz früherer
anhaltender Nähe größer. Die Differenz der begrenzten Zeiten
beträgt −32,25 Stunden mit einem beschreibenden Intervall von
−70,83 bis +3,17 Stunden. Ein kleinerer Abstand zum eigenen
ungestörten Verlauf garantiert keine höhere Zielzeit.

[Zeitmaße](Analysis/offset-trio-effects.csv) ·
[Einzelmessungen](Measurements/offset-trio-distances.csv) ·
[Rechenbeleg](Analysis/offset-trio.json)

## Zweites Modell · Nähe zur eigenen Kontrollkurve und niedrige Werte

Je 16 Paare ohne Nachstellen. Abstände in mg/dl, begrenzte
Annäherungszeit in Stunden. Zuerst steht der erste Entwurf und
danach Trio. Die Schwelle für das Zeitmaß beträgt 10 mg/dl.

| Störung | Mittlerer Abstand | Stunden | Bis Stunde 24 dauerhaft nah | Am Ende offen |
|---|---:|---:|---:|---:|
| Anstieg | 7,90 / 13,80 | 135,05 / 143,99 | 0 / 0 | 5 / 15 |
| Rückgang | 14,35 / 18,28 | 143,73 / 143,67 | 0 / 0 | 14 / 13 |
| Nach eintägigem Anstieg | 2,14 / 3,55 | 17,61 / 46,62 | 15 / 9 | 0 / 2 |
| Nach eintägigem Rückgang | 2,79 / 3,90 | 21,30 / 39,58 | 15 / 11 | 0 / 1 |

Bei den kurzen Störungen läuft die Uhr ab dem Ende des Impulses.
Die mittlere Dauer bis zur dauerhaften Nähe fällt hier um 29,01
bzw. 18,29 Stunden. Das zweite Profilintervall schließt null ein
(−44,96 bis +1,48). Nach dem Anstieg sind 15 Verläufe des ersten
Entwurfs näher an der eigenen Kontrollkurve als die Referenz an
ihrer. Bei 14 dieser 15 Paare verschlechtert sich gleichzeitig
mindestens ein absoluter Endpunkt. Die Rückkehr zur eigenen
Kontrollkurve genügt als Ziel also nicht.

[Zeitmaße](Analysis/transfer-trio-effects.csv) ·
[Einzelmessungen](Measurements/transfer-trio-distances.csv) ·
[Rechenbeleg](Analysis/transfer-trio.json)

## Dynamische Trio-Optionen · Rückkehr nach einem eintägigen Wechsel

Für jeden Regler wird der Verlauf mit seiner eigenen stabilen
Gegenrechnung verglichen. Das feste Profil, der gleitende Abstand
über sechs Stunden und die 10-mg/dl-Grenze sind für alle gleich.
Bei dauerhaftem Anstieg bleibt die Annäherung am Ende in zwölf
von 32 Fällen des ersten Entwurfs offen, bei der logarithmischen
Option in 29 und bei der sigmoidalen in 30. Bei dauerhafter
Abnahme lauten die Zahlen 26, 32 und 32.

Der mittlere absolute Abstand nach einem dauerhaften Anstieg
beträgt 6,54 gegenüber 12,77 und 13,58 mg/dl, nach dem Rückgang
10,08 gegenüber 15,02 und 15,03 mg/dl. Trotz des kleineren
Abstands nach dem Rückgang liegt die absolute Zielzeit des
ersten Entwurfs unter beiden dynamischen Referenzen.

Nach **nur einem Tag** Bedarfsänderung erreichen alle drei
Regler in allen 32 Verläufen wieder anhaltende Nähe. Die Uhr
beginnt mit dem Ende des Impulses.

| Zeit bis zur anhaltenden Nähe in Stunden | Erster Entwurf | Logarithmisch | Sigmoidal |
|---|---:|---:|---:|
| Nach dem Anstieg | 12,30 | 9,32 | 11,00 |
| Nach dem Rückgang | 17,12 | 15,23 | 13,74 |

Bei beiden Impulsrichtungen und gegenüber beiden dynamischen
Optionen dauert die Rückkehr des ersten Entwurfs im Mittel länger.

[Zeitvergleiche](Analysis/primary-dynamic-effects.csv) ·
[Abstände](Analysis/primary-dynamic-distances.csv) ·
[Nachweise der Paarung](Measurements/primary-dynamic.json) ·
[Abweichungen](Analysis/primary-dynamic-losses.csv)
