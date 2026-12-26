# Gepaarte Ergebnisse

Die CSV- und JSON-Dateien entstehen aus dem [Auswertungsprogramm](../../Study/analyze.py).
Für Angaben pro Fall, einschließlich aller ungünstigen Verläufe, siehe
[TA‑01](../TA01/README.md) und [Pilot](../Pilot/README.md).
Die [Spaltenerklärung](../../Study/README.md#gepaarte-auswertung) enthält das
Vorgehen für die Unsicherheitsintervalle. Die gemeinsame Entscheidungsregel
ist im [Protokoll](../../PROTOCOL.md) festgelegt.

## Welchen Unterschied macht das Lernen innerhalb von TrioAdapt?

`primary-vs-ablation` vergleicht **denselben prädiktiven Regler** einmal mit
und einmal ohne Nachlernen. Je 32 Paare, acht virtuelle Profile mit vier
Startwerten je Situation und Prüfregel. TIR und TBR unten bei festen
Einstellungen in Prozentpunkten, Änderungen mit der gemeinsamen Prüfregel
als absolute Anzahl je 32 Sechs-Tage-Verläufe. Vorzeichen beziehen sich auf
Lernen minus ausgeschaltetes Lernen. Das ist eine eigene Kontrollfrage.
Der Nachweis gegenüber Trio 1.1.0 erfordert `primary-vs-trio`.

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
