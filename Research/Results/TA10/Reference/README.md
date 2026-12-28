# TA‑10c · Hält der Wechselfilter auf früheren Aufgaben stand?

[Versuchsplan](../../../Study/REGIME_REFERENCE.md) ·
[Auswahl des Verfahrens](../README.md) · [Tabellen](../Comparisons/)

Diese Wiederholung ist explorativ. Die Parameter sind aus der
Entwicklung festgelegt. Kein Wechsel der ausgewählten Varianten
nach Einsicht in diese Fälle. Für jeden Versuch wird ein vollständiger
virtueller Regelkreis neu gestartet. Es gibt keine Übernahme
geschätzter Zustände zwischen den Läufen.

Die ersten beiden Vergleiche wechseln jeweils die globale
Bedarfsschätzung, bei gleichbleibender Mahlzeitenregel. Rechts
steht die frühere Kombination aus TA‑04 oder das
Mahlzeitengedächtnis aus TA‑07. Der dritte Vergleich ändert die
Mahlzeitenregel innerhalb von TA‑10. Dies sind Vergleiche **zwischen
TrioAdapt-Verfahren**. Für die Nutzerfrage ist zusätzlich jeweils
die vollständige ursprüngliche Trio-Referenz erforderlich.

Der gemeinsame Swift-Release ist
`b1b3de15dc24db874079df4c22db8416c6995e63` unter Linux mit
Swift 6.2.3. Dateien `*-verification.csv` enthalten Nachweise
für die neuen und die erneut berechneten früheren Verfahren.
Alle Unterschiede in Glukosezeiten sind Prozentpunkte.
Die Intervalle sind gepaarte 95-Prozent-Perzentilintervalle mit
10.000 Ziehungen ganzer Modellprofile. Keine klinische Aussage.

## simglucose · Hauptserie 003–010

[640 neue Verläufe](primary.csv) · [1.280 Prüfbelege](primary-verification.csv) ·
[512 Nachfenster](primary-recovery.csv) · [Herkunft](primary.json)

**Der Wechselfilter reagiert auf einen Anstieg später.** Bei
festem Profil erreicht er die Schwelle nach 24 Stunden in 2 von
32 Fällen. Die bisherige Kombination schafft es in 19 von 32.
Nach 48 Stunden sind es 16 gegen 27. Erst am Ende der sechs Tage
liegt er mit 32 gegen 31 knapp vorn. Die auf 144 Stunden
begrenzte Zeit bis zur Faktorreaktion beträgt 55,24 gegen
33,47 Stunden. Die Differenz von +21,77 Stunden hat ein
Intervall von +9,58 bis +37,86. Bei geringerem Bedarf trifft
der Filter nach 24 Stunden 22 von 32, der Vorgänger 31.
Beide erreichen hier 32 Treffer nach 48 Stunden.

| Dauerhafter Bedarf | Profil | Δ TIR | Δ unter 70 | Δ unter 54 | Eingriffe neu / bisher | Rettungen neu / bisher |
|---|---|---:|---:|---:|---:|---:|
| höher | fest | −0,132 | +0,060 | 0 | 0 / 0 | 0 / 0 |
| höher | täglich geprüft | −0,322 | +0,042 | 0 | 7 / 4 | 1 / 0 |
| niedriger | fest | +0,058 | +0,036 | +0,013 | 0 / 0 | 33 / 25 |
| niedriger | täglich geprüft | −0,107 | +0,087 | +0,002 | 6 / 4 | 31 / 21 |

Bei unverändertem Bedarf verschiebt sich der Faktor in fünf
gegen sechs Fällen fälschlich über die Schwelle. Nach dem
eintägigen Rückgang steigt die auf 120 Stunden begrenzte
Rückkehrzeit von 15,63 auf 39,34 Stunden. Das Intervall der
Differenz reicht von +6,96 bis +45,76 Stunden. Auch die
Zeit unter 70 am ersten Tag nach Rückkehr nimmt leicht zu
(+0,076 Punkte). Nach dem Tagesanstieg ist die begrenzte
Rückkehrzeit mit 11,02 gegenüber 12,84 Stunden kürzer.
Nur zwei Fälle erreichten zuvor die Reaktionsschwelle.
Eine schnelle Rückkehr allein belegt daher keinen Vorteil.

Der [Filter gegen die frühere Kombination](../Comparisons/primary-regime-vs-combined.json)
erreicht 3 von 14 Bedingungen. [Mit Mahlzeitengedächtnis gegen TA‑07](../Comparisons/primary-regimeMemory-vs-memory.json)
sind es 4 von 14. Bei [unverändertem Filter mit gegen ohne Gedächtnis](../Comparisons/primary-regimeMemory-vs-regime.json)
sind es 9 von 14. In dieser letzten Paarung ergeben sich bei
geringerem Bedarf und festem Profil weniger Tiefs unter 70
(−0,056 Punkte) bei zugleich weniger Zielzeit (−0,204 Punkte).
Die Eingriffe mit täglicher Prüfung bleiben in beiden Richtungen
gleich. [Alle Einzeleffekte des Filtervergleichs](../Comparisons/primary-regime-vs-combined.csv) ·
[Betroffene Fälle](../Comparisons/primary-regime-vs-combined-losses.csv).

## Hovorka · Übertragung auf 101–108

[320 neue Verläufe](transfer.csv) · [640 Prüfbelege](transfer-verification.csv) ·
[Nachfenster](transfer-recovery.csv) · [Herkunft](transfer.json)

Bei Anstieg reagiert der Wechselfilter in 7 von 16 Fällen
innerhalb von 24 Stunden, die frühere Kombination in 12. Nach
48 Stunden sind es jeweils 14, am Ende jeweils 16. Die
mittlere Reaktionszeit beträgt 31,83 gegen 24,31 Stunden.
Bei Abfall erreicht der Filter einen zusätzlichen Treffer bis
Stunde 24 (16 gegen 15). Im Mittel über alle Endzeiten ist er
trotzdem langsamer (16,02 gegen 13,56 Stunden). Bei unverändertem
Bedarf gibt es keine falsche Verschiebung gegenüber zwei zuvor.

| Dauerhafter Bedarf | Profil | Δ TIR | Δ unter 70 | Δ unter 54 | Eingriffe neu / bisher | Rettungen neu / bisher |
|---|---|---:|---:|---:|---:|---:|
| höher | fest | +0,532 | +0,065 | 0 | 0 / 0 | 6 / 3 |
| höher | täglich geprüft | +0,383 | +0,112 | +0,004 | 10 / 10 | 10 / 5 |
| niedriger | fest | −0,380 | +0,148 | +0,033 | 0 / 0 | 113 / 107 |
| niedriger | täglich geprüft | −0,463 | −0,014 | +0,061 | 20 / 19 | 84 / 89 |

Nach einem Tag Mehrbedarf beträgt die begrenzte Rückkehrzeit
12,03 gegen 19,63 Stunden, nach einem Tag Minderbedarf 27,02
gegen 22,56 Stunden. Beide Intervalle der Differenzen umfassen
null. Beim Tagesanstieg kehrt das Signal zwar früher zurück,
die Zeit unter 70 am ersten Tag danach nimmt aber im Mittel
um 0,130 Punkte zu.

Beim [Wechselfilter gegen die Kombination](../Comparisons/transfer-regime-vs-combined.json)
sind 4 von 14 Bedingungen erfüllt. Das
[Gedächtnis innerhalb des Wechselfilters](../Comparisons/transfer-regimeMemory-vs-regime.json)
erreicht 11 von 14. Bei geringerem Bedarf sinkt die Zeit
unter 70 mit festem Profil um 1,682 Punkte. Es gibt 46
gegenüber 113 Rettungen. Mit der täglichen Prüfregel sinken
die Eingriffe von 20 auf 14. Vergleicht man das neue Verfahren
hingegen mit der [früheren Gedächtnisregel](../Comparisons/transfer-regimeMemory-vs-memory.json),
sind es bei geringerem Bedarf 14 gegenüber 10 Eingriffen und
50 gegenüber 42 Rettungen mit täglicher Prüfung. In dieser
Paarung bleiben nur 5 von 14 Bedingungen erfüllt.
[Effekte](../Comparisons/transfer-regime-vs-combined.csv) ·
[Einzelverluste](../Comparisons/transfer-regime-vs-combined-losses.csv).

## Hovorka · Prüfgruppe 201–208

[160 neue Verläufe](validation.csv) · [320 Prüfbelege](validation-verification.csv) ·
[Nachfenster](validation-recovery.csv) · [Herkunft](validation.json)

Der Filter reagiert bei dauerhaft erhöhtem Bedarf bis Stunde 24
in vier der acht Modelle, die Kombination aus TA‑04 in sieben.
Bei geringerem Bedarf sind es sechs und acht. Bis Stunde 48
erreichen beide Verfahren die Schwelle in beiden Richtungen
bei allen acht Modellen. Die Reaktionszeit bei geringerem
Bedarf steigt von 13,88 auf 19,33 Stunden. Das beschreibende
Intervall der Änderung reicht von +2,96 bis +8,33 Stunden.
Ein Fehlalarm bei konstantem Bedarf entfällt.

| Dauerhafter Bedarf | Profil | Δ TIR | Δ unter 70 | Δ unter 54 | Eingriffe neu / bisher | Rettungen neu / bisher |
|---|---|---:|---:|---:|---:|---:|
| höher | fest | +0,839 | +0,007 | 0 | 0 / 0 | 0 / 0 |
| höher | täglich geprüft | +0,810 | +0,007 | 0 | 2 / 2 | 0 / 0 |
| niedriger | fest | −0,326 | 0 | +0,043 | 0 / 0 | 55 / 56 |
| niedriger | täglich geprüft | +0,174 | −0,029 | +0,014 | 8 / 7 | 38 / 44 |

Den Zugewinn an Zielzeit bei anhaltendem Mehrbedarf und festem
Profil zeigen alle acht Modelle. Bei vorübergehendem Mehrbedarf
steigt am Folgetag die mittlere Zeit unter 70 von 0,564 auf
0,998 %. Die begrenzte Rückkehrzeit des Faktors steigt von 10,13
auf 15,75 Stunden, nach vorübergehend geringerem Bedarf von 12,25
auf 29,83 Stunden. Die Differenzen der Rückkehrzeiten streuen
stark. Die Intervalle reichen von +0,04 bis +11,60 und von +6,21
bis +31,96 Stunden.

[Sieben Kriterien](../Comparisons/validation-regime-vs-combined.json)
sind gegenüber TA‑04 erfüllt. Das [Gedächtnis im Filter](../Comparisons/validation-regimeMemory-vs-regime.json)
verringert die Rettungen bei geringerem Bedarf mit festem Profil
von 55 auf 18 und erreicht 9 von 14 Kriterien. Verglichen
mit [TA‑07](../Comparisons/validation-regimeMemory-vs-memory.json)
bleiben 5 von 14. Bei geringerem Bedarf mit täglicher Prüfung
sind es sechs statt fünf Eingriffe und 24 statt 28 Rettungen.
[Einzelne Maße](../Comparisons/validation-regime-vs-combined.csv) ·
[Verluste](../Comparisons/validation-regime-vs-combined-losses.csv).

## Hovorka · Prüfgruppe 301–308

[160 neue Verläufe](coordination.csv) · [320 Prüfbelege](coordination-verification.csv) ·
[Nachfenster](coordination-recovery.csv) · [Herkunft](coordination.json)

Bei dauerhaftem Mehrbedarf erreichen unter dem Wechselfilter
zwei von acht Modellen die Schwelle nach 24 Stunden, sieben
nach 48 Stunden. Im Modell 301 bleibt die Reaktion auch bis
Stunde 144 aus. Unter TA‑04 sind es fünf nach 24 und alle
acht nach 48 Stunden. Bei geringerem Bedarf trifft der Filter
in allen acht Modellen binnen eines Tages die Schwelle,
TA‑04 in sieben. Der achte Fall fehlt unter TA‑04 bis zum Ende.
Die begrenzten mittleren Zeiten sind 39,85 gegenüber 20,63
Stunden bei höherem und 16,46 gegenüber 31,88 Stunden bei
geringerem Bedarf. Bei konstanten Bedingungen gibt es mit
beiden Verfahren zwei Fehlalarme.

| Dauerhafter Bedarf | Profil | Δ TIR | Δ unter 70 | Δ unter 54 | Eingriffe neu / bisher | Rettungen neu / bisher |
|---|---|---:|---:|---:|---:|---:|
| höher | fest | +0,832 | 0 | 0 | 0 / 0 | 0 / 0 |
| höher | täglich geprüft | +0,781 | −0,029 | 0 | 6 / 6 | 0 / 0 |
| niedriger | fest | −0,477 | +0,159 | 0 | 0 / 0 | 82 / 79 |
| niedriger | täglich geprüft | +0,203 | −0,275 | −0,043 | 11 / 11 | 51 / 56 |

Nach nur einem Tag Minderbedarf erreichen die Modelle **303
und 305** die Reaktionsschwelle. Anschließend fehlt in beiden
Fällen ein vollständiges Rückkehrfenster in den 120 beobachteten
Stunden. Das begrenzte Mittel liegt dadurch bei 45,38 gegenüber
11,88 Stunden. Am ersten Tag nach Rückkehr sinkt die Zielzeit
um 1,172 Punkte. Nach dem Gegenpuls mit Mehrbedarf erreicht der
Filter im Mittel nach 12,21 Stunden das Rückkehrfenster, obwohl
nur zwei Modelle zuvor die Reaktionsschwelle erreicht haben.

Der [Filter gegen TA‑04](../Comparisons/coordination-regime-vs-combined.json)
erreicht 10 von 14 Kriterien. [Mit Gedächtnis gegenüber dem Filter allein](../Comparisons/coordination-regimeMemory-vs-regime.json)
sind es 11 von 14. Bei anhaltendem Minderbedarf und festem Profil
sinken die Rettungen von 82 auf 30. Das [Gedächtnis aus TA‑07](../Comparisons/coordination-regimeMemory-vs-memory.json)
kam mit 26 aus. Bei täglicher Prüfung und Minderbedarf sind unter
dem Filter mit Gedächtnis neun Eingriffe nötig, gegenüber acht
unter TA‑07. Diese Paarung erreicht 7 von 14 Kriterien.
[Effekte](../Comparisons/coordination-regime-vs-combined.csv) ·
[Einzelverluste](../Comparisons/coordination-regime-vs-combined-losses.csv).

## simglucose · 16 Belastungsszenarien

[512 neue Verläufe](stress.csv) · [1.024 Prüfbelege](stress-verification.csv) ·
[Nachfenster](stress-recovery.csv) · [Herkunft](stress.json)

Jeweils acht Modelle und zwei Reizfolgen, festes Profil. Beim
Wechsel von TA‑04 zum Wechselfilter nimmt die mittlere Zeit
unter 70 in **allen 16 Szenarien** zu. Das gilt sowohl für die
CGM-Messung als auch für das simulierte Plasma. Unter 54 steigt
der CGM-Anteil in fünf Szenarien und bleibt in elf gleich. Die
Zielzeit verbessert sich in neun Szenarien und verschlechtert
sich in sieben. Die simulierten Rettungen steigen über die
256 Versuche je Verfahren von 184 auf 232. Die Richtungen der
16 Mittelwerte sind wegen der gemeinsam verwendeten Profile
und Reizfolgen keine 16 unabhängigen Bestätigungen.

| Störung | Δ TIR | Δ unter 70 | Δ unter 54 | Rettungen neu / bisher |
|---|---:|---:|---:|---:|
| Anstieg über drei Tage | −0,463 | +0,101 | 0 | 2 / 1 |
| Rückgang über drei Tage | +0,090 | +0,264 | +0,004 | 12 / 9 |
| Sechs Stunden Mehrbedarf | +0,130 | +0,109 | 0 | 5 / 1 |
| Sechs Stunden Minderbedarf | +0,253 | +0,090 | 0 | 7 / 3 |
| Richtungswechsel | −0,264 | +0,109 | +0,011 | 12 / 9 |
| Messlücke | −0,017 | +0,122 | 0 | 9 / 6 |
| Sensorfehler nach oben | +0,119 | +0,018 | 0 | 5 / 4 |
| Druckartefakt | +0,188 | +0,101 | +0,090 | 78 / 72 |
| Periphere Änderung | +0,004 | +0,098 | 0 | 8 / 4 |
| Hepatische Änderung | −0,159 | +0,054 | 0 | 2 / 1 |
| Verzögerte Aufnahme | +0,409 | +0,069 | 0 | 17 / 13 |
| Ausgelassene Meldung | +0,481 | +0,231 | +0,014 | 13 / 7 |
| Anstieg um 12 % | −0,076 | +0,094 | 0 | 2 / 1 |
| Rückgang um 12 % | +0,329 | +0,148 | 0 | 9 / 5 |
| Anstieg um 40 % | −0,532 | +0,029 | 0 | 1 / 1 |
| Rückgang um 40 % | −0,188 | +0,152 | +0,014 | 50 / 47 |

Die Differenzintervalle für CGM unter 70 liegen bei Druckartefakten
(+0,047 bis +0,159 Punkte) und starkem Rückgang (+0,036 bis
+0,289) vollständig über null. In den übrigen 14 Szenarien
schließen sie null ein. Beim starken Rückgang nimmt zudem die
Zeit unter 70 im Modellplasma zu (+0,145 Punkte, Intervall
+0,043 bis +0,260). Beim Druckartefakt können künstlich
zu niedrige Messungen selbst zusätzliche virtuelle Rettungen
auslösen. CGM-Tiefs entsprechen dann nicht zwingend Tiefs im Modellplasma.

Am ersten Tag nach sechs Stunden Mehrbedarf steigt die Zeit
unter 70 von 0,130 auf 0,282 %, nach sechs Stunden Minderbedarf
von 0,087 auf 0,326 %. Bei der fehlenden Mittagsmeldung
überschreitet der Filter in drei von 16 Fällen fälschlich
die Schwelle für einen globalen Wechsel.

Auch [mit Gedächtnis gegenüber TA‑07](../Comparisons/stress-regimeMemory-vs-memory.csv)
steigt der mittlere Anteil unter 70 in allen 16 Szenarien.
[Innerhalb des Wechselfilters](../Comparisons/stress-regimeMemory-vs-regime.csv)
verringert das Gedächtnis diesen Anteil nur in drei Szenarien
und lässt ihn in 13 unverändert.
[Effekte mit Intervallen](../Comparisons/stress-regime-vs-combined.csv) ·
[Verluste](../Comparisons/stress-regime-vs-combined-losses.csv).

## simglucose · Empfindlichkeit gegenüber der Tagesprüfung

[128 neue Verläufe](settings.csv) · [192 Prüfbelege](settings-verification.csv) ·
[Herkunft](settings.json)

Je 16 Fälle pro Bedarfsrichtung und Regel. Die engere
Modellregel verschiebt die Schwellen für den Anteil unter 70
und über 180 auf 2 und 20 %, die weitere auf 6 und 30 %.
Alle übrigen Bestandteile der
[synthetischen Tagesprüfung](../../../PROTOCOL.md) bleiben
gleich. Die Tabelle vergleicht den Filter gegen TA‑04.

| Bedarf | Prüfung | Δ TIR | Δ unter 70 | Δ unter 54 | Eingriffe neu / bisher | Rettungen neu / bisher |
|---|---|---:|---:|---:|---:|---:|
| höher | enger | −0,467 | +0,061 | 0 | 8 / 5 | 0 / 0 |
| höher | weiter | −0,051 | +0,036 | 0 | 0 / 0 | 0 / 0 |
| geringer | enger | −0,224 | +0,083 | 0 | 6 / 6 | 13 / 10 |
| geringer | weiter | −0,090 | −0,047 | 0 | 1 / 0 | 13 / 11 |

Der Wechselfilter senkt in keiner der vier Kombinationen die
Eingriffszahl. Zugleich liegt die mittlere Zielzeit in allen
vier Fällen niedriger. Innerhalb des Filters führt das
Mahlzeitengedächtnis bei geringerem Bedarf und engerer Prüfung
zu fünf statt sechs Eingriffen. Bei weiterer Prüfung bleibt es
bei einem Eingriff, während die Rettungszahl von 13 auf acht
fällt. Diese Fälle mit den Reizfolgen 6101 und 6102 sind eine
eigenständige Sensitivitätsanalyse.
[Filter gegen TA‑04](../Comparisons/settings-regime-vs-combined.csv) ·
[Gedächtnis innerhalb des Filters](../Comparisons/settings-regimeMemory-vs-regime.csv).

## simglucose · Alternative Modellannahmen

[192 neue Verläufe](model.csv) · [288 Prüfbelege](model-verification.csv) ·
[Herkunft](model.json)

Bei festem Profil vergleichen wir getrennt die alternative
Anfangsempfindlichkeit aus der Quest-Tabelle und ein Modell
ohne zusätzliche Rettungskohlenhydrate. Jeder Vergleich umfasst
16 gepaarte Fälle. Alle Abweichungen beziehen sich auf TA‑04
unter derselben geänderten Annahme.

| Variante | Bedarf | Δ TIR | Δ unter 70 | Δ unter 54 | Treffer nach 24 h neu / bisher |
|---|---|---:|---:|---:|---:|
| Quest | höher | +0,680 | −0,058 | 0 | 5 / 7 |
| Quest | geringer | −0,018 | +0,054 | +0,022 | 14 / 16 |
| Quest | gleich | +0,268 | −0,022 | −0,004 | entfällt |
| ohne Rettungen | höher | −0,307 | +0,054 | +0,004 | 2 / 7 |
| ohne Rettungen | geringer | −0,246 | +0,206 | +0,061 | 14 / 16 |
| ohne Rettungen | gleich | +0,188 | +0,130 | +0,080 | entfällt |

Mit der alternativen Anfangsempfindlichkeit und höherem Bedarf
verbessern sich die mittleren Glukosezeiten, obwohl der
Faktor nach einem Tag in zwei Fällen weniger reagiert. Bei
geringerem Bedarf gibt es 18 statt 16 Rettungen. Ohne die
virtuelle Rettungsregel liegt der Anteil unter 70 und unter 54
in allen drei Bedingungen höher als unter TA‑04. Das betrifft
auch den konstanten Bedarf. Innerhalb des Filters verringert
das Mahlzeitengedächtnis bei geringerem Bedarf ohne Rettungen
die Zeit unter 70 um 0,264 und unter 54 um 0,022 Punkte.
[Filter gegen TA‑04](../Comparisons/model-regime-vs-combined.csv) ·
[Gedächtnis innerhalb des Filters](../Comparisons/model-regimeMemory-vs-regime.csv).

Damit sind alle sieben Wiederholungen mit den prädiktiven
Verfahren abgeschlossen. Das Archiv umfasst **4.064 Verläufe**.
Die Gegenüberstellungen mit der Originalreferenz werden für
jede Gruppe nach deren vollständiger Prüfung separat erzeugt.

## Gegenüber Trio 1.1.0 in der Hauptgruppe

**Beide Varianten verfehlen die gemeinsame Bedingung.** Je 10
von 14 Punktschätzungen und 6 von 14 Intervallen erfüllen die
Vorgabe. Beim Anstieg nimmt die Zeit unter 70 mg/dl zu.
Beim Abfall geht Zielzeit verloren. Das gilt bei festem Profil
und mit täglicher Prüfung. Alle Differenzen unten sind
Prozentpunkte, Filter minus Original, in je 32 Paaren.

| Verfahren | Bedarf | Δ Zielzeit fest / täglich | Δ unter 70 fest / täglich | Δ unter 54 fest / täglich | Änderungen Filter / Trio |
|---|---|---:|---:|---:|---:|
| Filter | +25 % | +1,427 / +0,801 | +0,024 / +0,011 | 0 / 0 | 7 / 8 |
| Filter | −25 % | −0,360 / −0,539 | −0,354 / −0,259 | −0,067 / −0,013 | 6 / 9 |
| Filter mit Gedächtnis | +25 % | +1,427 / +0,792 | +0,024 / +0,011 | 0 / 0 | 7 / 8 |
| Filter mit Gedächtnis | −25 % | −0,564 / −0,703 | −0,411 / −0,295 | −0,078 / −0,020 | 6 / 9 |

Auch die Zeit unter 70 im Modellplasma nimmt bei festem
Profil und Mehrbedarf zu (+0,0054 Punkte je Variante).
Der Filter ohne Gedächtnis erreicht bei festem Profil die
Schwelle für Mehrbedarf binnen 24 Stunden in 2 statt 3
Fällen, binnen 48 Stunden in 16 statt 10 und binnen sechs
Tagen in 32 statt 13. Beim Abfall sind es nach einem Tag 22
statt 18, nach zwei Tagen 32 statt 26. Ein schnelles
Ansprechen in beide Richtungen ergibt sich daraus nicht.

Nach **nur einem Tag Minderbedarf** ist die mittlere Wartezeit
bis zum ersten passenden Rückkehrfenster auf 120 Stunden
begrenzt. Beim Filter ohne Gedächtnis beträgt sie 39,34
Stunden, bei Trio 16,94. Am ersten Tag nach Rückkehr liegen
bei festem Profil 90,918 % statt 96,105 % der Sensorwerte
im Zielbereich. Mit Tagesprüfung lösen beide Filter über
sechs Tage 6 statt 4 Änderungen aus. Bei konstantem Bedarf
sind es 4 statt 3.

[Filter](../Comparisons/primary-regime-vs-trio.csv) ·
[Filter mit Gedächtnis](../Comparisons/primary-regimeMemory-vs-trio.csv) ·
[Nachwirkungen der Referenz](../Comparisons/primary-trio-recovery.csv) ·
[Bestandsnachweis](../Comparisons/primary-trio.json)

### Gegen Trio auf den acht Hovorka-Profilen 301–308

Beide Filter erreichen unter den [Bedingungen aus TA‑07](../../TA07/README.md)
**12 von 14 Mittelwertbedingungen**. Sie verfehlen bei täglicher
Prüfung dieselben beiden Ziele. Bei Anstieg nimmt die Zeit unter
70 um 0,014 Prozentpunkte zu. Bei Abfall sinkt die Zielzeit
um 0,723 Punkte ohne und um 0,109 Punkte mit Mahlzeitengedächtnis.
Die Intervallforderung erreichen 7 bzw. 9 Einzelbedingungen.

Ohne Profilprüfung reagiert der Filter ohne Gedächtnis binnen
24 Stunden beim Abfall in allen acht Fällen, Trio in fünf.
Bei Anstieg sind es zwei statt einem Treffer, nach 48 Stunden
sieben statt einem. Die Zeit unter 70 fällt bei dauerhaftem
Abfall mit täglicher Prüfung um 0,383 Punkte ohne und 1,324 Punkte
mit Gedächtnis. Änderungen bei dauerhaftem Abfall 11 und 9 gegenüber
12, bei dauerhaftem Anstieg jeweils 6 gegenüber 7.

Nach **eintägigem Abfall** kehrt sich der Unterschied bei den
Änderungen um. Es sind 10 bzw. 9 statt 7. Bei festem Profil
beträgt die mittlere Wartezeit bis zur Rückkehr des Signals,
auf 120 Stunden begrenzt, 45,38 bzw. 34,48 statt 20,88 Stunden.
Die Zielzeit am ersten Tag danach fällt von 86,89 % auf 83,68 %
bzw. 85,20 %. Das Modell mit Gedächtnis hat an diesem Tag
keine Zeit unter 70 gegenüber 1,74 % bei Trio. Die beiden
Befunde können gleichzeitig auftreten.

[Filter](../Comparisons/coordination-regime-vs-trio.csv) ·
[Filter mit Gedächtnis](../Comparisons/coordination-regimeMemory-vs-trio.csv) ·
[Nachwirkungen der Referenz](../Comparisons/coordination-trio-recovery.csv) ·
[Bestandsnachweis](../Comparisons/coordination-trio.json)

### Originalvergleich auf den Profilen 201–208

**9/14** Punktbedingungen ohne Gedächtnis und **10/14** mit
Gedächtnis, davon sechs bzw. acht durch das Intervall gestützt.
Je acht Paare. Bei dauerhafter Zunahme steigt die Zielzeit bei
täglicher Prüfung um 2,604 bzw. 2,554 Prozentpunkte, gleichzeitig
nimmt die Zeit unter 70 um 0,022 bzw. 0,029 Punkte zu. Alle drei
Regler haben je zwei Änderungen. Bei dauerhaftem Rückgang sinken
die Änderungen auf acht bzw. sechs statt neun. Dabei sinkt die
Zielzeit um 0,629 bzw. 0,745 Punkte.

Bei festem Profil reagieren beide Erweiterungen in beiden
Richtungen binnen 48 Stunden in acht Fällen, die Referenz in
fünf. Bei stabilem Bedarf gibt es keine Fehlreaktion statt zwei.
Nach **eintägigem Rückgang** beträgt die auf 120 Stunden
begrenzte mittlere Dauer bis zur Rückkehr des Signals jedoch
29,83 bzw. 33,08 Stunden, bei Trio 10,81. Die Zielzeit am
Folgetag sinkt von 86,02 % auf 80,38 % bzw. 79,82 %. Die
Differenzintervalle von −7,51 bis −3,78 und −8,59 bis −3,82
Punkten liegen bei diesen acht Profilen vollständig unter null.

[Filter](../Comparisons/validation-regime-vs-trio.csv) ·
[Filter mit Gedächtnis](../Comparisons/validation-regimeMemory-vs-trio.csv) ·
[Nachwirkungen der Referenz](../Comparisons/validation-trio-recovery.csv) ·
[Bestandsnachweis](../Comparisons/validation-trio.json)

## Zusätzliche Tagesregeln im Vergleich mit Trio

Bei strengerer Regel und dauerhafter Zunahme benötigen beide
Filtervarianten **acht statt sieben** Modelländerungen. Die
Zielzeit steigt um 0,647 bzw. 0,622 Punkte und die Zeit unter
70 bei beiden um 0,040 Punkte. Bei großzügigerer Regel bleibt
es in allen drei Armen ohne Änderung. Die Zielzeit steigt
jeweils um 1,241 Punkte, die Zeit unter 70 um 0,004 Punkte.

Beim Rückgang mit strengerer Regel braucht der Filter sechs,
mit Gedächtnis fünf und Trio neun Änderungen. Die Zielzeit fällt
um 0,535 bzw. 0,492 Punkte. Die Zeit unter 70 fällt ebenfalls
um 0,336 bzw. 0,376 Punkte. Bei großzügigerer Prüfung zählen
beide Filter eine Änderung gegenüber vier bei Trio. Mit und ohne
Gedächtnis sinkt die Zielzeit auch hier. Die Änderung der
Prüfregel beseitigt das Spannungsverhältnis zwischen diesen
beiden Zielen bei den 16 Paaren pro Zeile nicht.

[Wechselfilter](../Comparisons/settings-regime-vs-trio.csv) ·
[Mit Gedächtnis](../Comparisons/settings-regimeMemory-vs-trio.csv) ·
[Rechenbelege](../Comparisons/settings-trio.json)

## Gegenprobe im zweiten Modell

Auf den Profilen 101–108 erfüllen Wechselfilter und Wechselfilter
mit Gedächtnis sieben bzw. elf der 14 Punktkriterien. Für jeweils
fünf Kriterien stützt das Intervall die gewünschte Richtung.
Bei Rückgang ohne Nachstellen erreichen beide in 16 von 16 Fällen
das Faktorkriterium bis Stunde 24, das Original in sechs Fällen.
Bei Anstieg sind es für alle drei Verfahren sieben.

| Tägliche Prüfung | Zielzeit | Unter 70 | Unter 54 | Änderungen | Rettungen |
|---|---:|---:|---:|---:|---:|
| Anstieg, Filter | +1,074 | +0,239 | +0,004 | 10 / 12 | 10 / 0 |
| Anstieg, Filter mit Gedächtnis | +0,951 | +0,206 | 0 | 10 / 12 | 7 / 0 |
| Rückgang, Filter | −1,197 | +0,130 | −0,061 | 20 / 20 | 84 / 85 |
| Rückgang, Filter mit Gedächtnis | −0,242 | −0,864 | −0,184 | 14 / 20 | 50 / 85 |

Prozentpunkte gegenüber Trio und Ereignisse je 16 Fälle,
zuerst der neue Regler. Beim Rückgang wird der Filter mit Gedächtnis
weniger häufig angepasst. Gleichzeitig fällt die Zielzeit.
[Wechselfilter](../Comparisons/transfer-regime-vs-trio.csv) ·
[Mit Gedächtnis](../Comparisons/transfer-regimeMemory-vs-trio.csv) ·
[Prüfbeleg](../Comparisons/transfer-trio.json)

## Modellannahmen gegen Trio 1.1.0

Beide Varianten des Zustandsmodells erreichen in allen sechs
Annahme-Szenario-Kombinationen im Mittel mehr Zeit im Ziel als
Trio. Darunter sind auch zwei Kontrollen bei stabilem Bedarf.
Kein Profil wird nachgestellt.

- Bei Anstieg und einer Empfindlichkeit aus dem Modellprofil gewinnen
  beide 0,622 Prozentpunkte Zielzeit. Eine statt zwölf Rettungen wird
  simuliert. Bis Stunde 24 trifft der Faktor die Schwelle in fünf
  statt drei von 16 Fällen.
- Bei Anstieg in der getrennten Gegenprobe ohne Rettungen steigt die
  Zielzeit beider Varianten um 1,450 Punkte. Die Zeit unter 70 nimmt
  um 0,134, die Zeit unter 54 um 0,004 Punkte zu. Die Faktorschwelle
  erreichen binnen 24 Stunden zwei statt vier der 16 Fälle.
- Bei Rückgang ohne Rettungen gewinnt die Variante mit Gedächtnis
  0,322 Punkte im Ziel und spart 1,114 Punkte unter 70. Bei konstantem
  Bedarf unter derselben Annahme steigt allerdings die Zeit unter 54
  mit und ohne Gedächtnis um 0,043 Punkte gegenüber Trio.

[Zustandsmodell](../Comparisons/model-regime-vs-trio.csv) ·
[Zusätzliches Gedächtnis](../Comparisons/model-regimeMemory-vs-trio.csv) ·
[Einzelabweichungen](../Comparisons/model-regimeMemory-vs-trio-losses.csv)

## Wechselfilter und Original unter 16 Belastungen

Bei festem Profil liegen beide Filter in zehn der 16 Szenarien
im Mittel länger im Ziel. In neun davon steigen zugleich weder
die Zeit unter 70 noch die unter 54. Bei fehlender Mahlzeitenmeldung
sind alle drei Bilanzwerte schlechter. Beide Varianten verlieren
2,355 Prozentpunkte im Ziel und verbringen 0,061 Punkte mehr
unter 70 sowie 0,014 mehr unter 54. Dazu kommen jeweils 13 statt
elf simulierte Rettungen.

Die [24 Stunden nach dem sechsstündigen Impuls](../Comparisons/stress-trio-recovery.csv)
fallen je nach Richtung unterschiedlich aus. Der Filter ohne
und der Filter mit Gedächtnis verlieren nach dem Anstieg jeweils
im Mittel 5,625 Zielminuten gegenüber Trio (−0,391 Punkte).
In sechs Fällen sinkt die Zielzeit, in zehn bleibt sie gleich.
Nach dem Rückgang gewinnen beide im Mittel 10,313 Minuten
(+0,716 Punkte). In zwei Fällen sinkt die Zielzeit, in acht
bleibt sie gleich und in sechs steigt sie. Die Einzelergebnisse
für die beiden niedrigen Bereiche müssen separat gelesen werden.

[Filter](../Comparisons/stress-regime-vs-trio.csv) ·
[Abweichungen](../Comparisons/stress-regime-vs-trio-losses.csv) ·
[Mit Gedächtnis](../Comparisons/stress-regimeMemory-vs-trio.csv) ·
[Abweichungen mit Gedächtnis](../Comparisons/stress-regimeMemory-vs-trio-losses.csv)
