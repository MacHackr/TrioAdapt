# Wie robust ist die geringere Zahl von Änderungen?

Die [Hauptauswertung](../Analysis/README.md) zählt Änderungen
durch eine synthetische Tagesregel. Hier geht es um die Frage,
wie weit die vorhandenen Daten auch für eine leicht veränderte
Regel tragen. Alle 81 Varianten gelten immer für beide Regler.
Auf die bekannte Glukose darf nur zurückgegriffen werden, solange
die tatsächlich ausgeführten Änderungen zusammenpassen.

**Was die Grenzen bedeuten.** Eine Differenz von −3 bis −1
garantiert mindestens eine eingesparte Änderung unter den
Modellannahmen. Bei −3 bis 0 bleibt der Vorteil offen. Bei 0 bis
+1 lässt sich eine Einsparung ausschließen. Diese Grenzen betreffen
nur die Zahl der Änderungen. Sie liefern keine Ziel- oder
Niedrigzeiten für unbekannte weitere Verläufe und keine Prognose
für die Arbeitslast von Menschen.

[Fragestellung und Regeln](../../Study/REVIEW_SENSITIVITY.md) ·
[Nachrechnen](../../Study/REVIEW_SENSITIVITY_RUN.md) ·
[Kalenderstudie](../TA12/README.md)

## Kontrolle an vollständigen Versuchen

**Alternative Termine.** Jeder der 66.560 Fälle aus TA‑12
lag innerhalb der aus zwei Ausgangsverläufen abgeleiteten Grenzen.
Die Nachrechnung bestätigte zudem 322.530 Entscheidungen und
382.231 Tagesbilanzen bis zum jeweiligen Ende der bekannten
Vorgeschichte. In 59.701 Fällen war die gesamte Folge belegt,
in 63.768 die endgültige Anzahl der Änderungen. Die Summe lag
zwischen 16.859 und 19.651 bei 18.337 tatsächlich ausgeführten
Änderungen. Eingeschlossen sind auch die beiden Ausgangskalender.

**Andere Tagesregel.** Hier dient jeweils ein einziger kompletter
Lauf als Ausgangsverlauf. Ziel der Vorhersage ist die jeweils
andere tatsächlich simulierte Regel. Die strenge und die großzügige
Regel liegen weiter auseinander als die anschließend untersuchten
kleinen Verschiebungen.

| Regler und Ziel | Fälle | Verlauf vollständig | Anzahl exakt | Untergrenze | Beobachtet | Obergrenze |
|---|---:|---:|---:|---:|---:|---:|
| Erster Entwurf, streng | 32 | 26 | 27 | 6 | 10 | 15 |
| Erster Entwurf, großzügig | 32 | 26 | 26 | 0 | 0 | 11 |
| Ohne Lernen, streng | 32 | 18 | 21 | 14 | 19 | 32 |
| Ohne Lernen, großzügig | 32 | 18 | 19 | 0 | 6 | 24 |

Auch hier bestanden alle 128 Einzelkontrollen. Die 88 vollständigen
Folgen und die 93 exakten Anzahlen zeigen den Unterschied zwischen
beiden Fragen. Eine abweichende letzte Entscheidung kann weitere
Glukosewerte ändern, obwohl die Zahl der Änderungen feststeht.

[Kalender](check-calendars-groups.csv) ·
[Nachweis](check-calendars.json) ·
[Streng und großzügig](check-settings-internal-groups.csv) ·
[Nachweis](check-settings-internal.json)

## Erster Entwurf gegen Trio bei 003 bis 010

**In beiden dauerhaften Richtungen bleiben unter allen 81
Tagesregeln weniger Änderungen.** Beim eintägigen Anstieg sind
es unter allen 81 Regeln mehr. Die ursprüngliche Auswertung mit
drei eingesparten Änderungen pro dauerhafter Richtung hängt damit
in diesem kleinen Bereich der Tagesregel nicht an einer einzigen
Grenzentscheidung. Die genaue Anzahl kann sich sehr wohl ändern.

| Bedarf | Tägliche Ausgangsregel, Entwurf / Trio | Kleinste untere bis größte obere Differenz | Mindestens vollständig belegte Paare |
|---|---:|---:|---:|
| Anstieg | 5 / 8 | −4 bis −1 | 29 / 32 |
| Rückgang | 6 / 9 | −5 bis −1 | 30 / 32 |
| Eintägiger Anstieg | 7 / 4 | +1 bis +3 | 30 / 32 |
| Eintägiger Rückgang | 2 / 4 | −6 bis −2 | 30 / 32 |
| Konstant | 0 / 3 | −3 | 32 / 32 |

Die Spanne je Zeile umschließt die 81 einzelnen Bereiche. Ihre
beiden Extremwerte müssen nicht zur selben Regel gehören. Die
gemeinsame Wertung prüft jedes Mal dieselbe Regel in beiden
Richtungen. Angegeben sind Summen über 32 Sechstageversuche
mit acht unterschiedlichen virtuellen Profilen.

| Nur diese Grenze geändert | Anstieg | Rückgang |
|---|---:|---:|
| Unter 70 ab 11 Werten | −3 | −5 bis −1 |
| Unter 70 ab 13 Werten | −3 bis −2 | −5 |
| Unter 54 ab 2 Werten | −3 | −3 |
| Unter 54 ab 4 Werten | −3 | −3 |
| Über 180 ab 72 Werten | −4 bis −2 | −3 |
| Über 180 ab 74 Werten | −3 | −3 |
| Aufwärts nur bei höchstens 1 Wert unter 70 | −3 | −3 |
| Aufwärts bei bis zu 3 Werten unter 70 | −3 | −3 |

Alle Zahlen der zweiten Tabelle sind Differenzen der Anzahl
ausgeführter Änderungen. Keine der Tabellen macht eine Aussage
über eine andere Prüfhäufigkeit. Der bekannte Verlust an Zielzeit
bei dauerhaftem Rückgang unter der unveränderten Regel bleibt
bestehen. Das gemeinsame Ziel der Hauptauswertung ist verfehlt.

[Einzelfälle](primary-trio-cases.csv) ·
[Szenarien](primary-trio-groups.csv) ·
[Beide Richtungen](primary-trio-joint.csv) ·
[Nachweis](primary-trio.json)

## Kombination gegen Trio bei 201 bis 208

**In 27 von 81 Regeln bleibt ein Vorteil in beiden Richtungen.**
Er fällt ausschließlich bei einer Schwelle ab 72 hohen Werten
an. Die übrigen 54 Regeln schließen ihn aus. In der Ausgangsregel
reichen genau 72 hohe Werte bei 288 Messungen noch nicht für einen
Aufwärtsimpuls. Es sind exakt 25 % des Tages. Beim Anstieg sieht
man in der unveränderten Auswertung 2 zu 2 Änderungen. Beim
Rückgang sind es 7 zu 9 mit einer Einsparung in allen 81 Varianten.

Unter den acht einzeln veränderten Grenzen führt nur die Schwelle
ab 72 hohen Werten zu einer gemeinsamen Einsparung. Bei den
Profilen 206 und 208 genügt beim Anstieg auf der Trio-Seite dann
Tag 2 bzw. Tag 1 für eine Abweichung. Für diese beiden Verläufe
wird ab der Änderung keine weitere Glukose vorausgesetzt. Insgesamt
liegt die Differenz der Änderungen bei dieser einzelnen Verschiebung
für den Anstieg bei −5 bis −2 und für den Rückgang bei −2.

Bei eintägigem Anstieg ergeben sich 27 garantierte Einsparungen
über die 81 Regeln, bei eintägigem Rückgang bleibt es durchgehend
bei Gleichstand. Bei konstantem Bedarf ist die Differenz zwischen
0 und +3. Es gibt keinen Anlass, auf Grundlage dieser Zusatzanalyse
die geplante Regel nachträglich zu ersetzen.

[Einzelfälle](validation-trio-cases.csv) ·
[Szenarien](validation-trio-groups.csv) ·
[Beide Richtungen](validation-trio-joint.csv) ·
[Nachweis](validation-trio.json)

## Mahlzeitengedächtnis gegen Trio bei 301 bis 308

**72 der 81 Regeln sichern eine Einsparung in beiden Richtungen.**
Darunter sind alle acht einzeln veränderten Grenzen. Beim Anstieg
bleibt es bei 6 zu 7 Änderungen unter der Ausgangsregel und genau
einer Änderung weniger unter jeder anderen Regel. Beim Rückgang
steht es ursprünglich 8 zu 12. Hier bleiben neun Varianten offen.
In diesen neun werden die Grenzen für niedrige Werte auf 11 und
für hohe Werte auf 72 gesenkt. Die beiden übrigen Grenzen ändern
dieses Ergebnis nicht.

Die offenen Bereiche entstehen aus tatsächlicher Unsicherheit über
den weiteren Verlauf. Beispielsweise weicht das Mahlzeitengedächtnis
bei 304 und 306 für die Regel `11_3_72_2` nach dem dritten bzw.
ersten Tag vom bisherigen Ablauf ab. Die Summe der oberen Grenzen
erlaubt dann auch einen Gleichstand. Ein tatsächlicher Gleichstand
ist dadurch nicht nachgewiesen.

Beim eintägigen Anstieg sind es durchgehend eine bis drei
Änderungen weniger. Beim eintägigen Rückgang reicht die Spanne
von einer weniger bis vier mehr und nur 18 Regeln sichern eine
Einsparung. Bei konstantem Bedarf ergibt sich ein Vorteil von
zwei bis vier Änderungen in der Gruppe.

[Einzelfälle](coordination-trio-cases.csv) ·
[Szenarien](coordination-trio-groups.csv) ·
[Beide Richtungen](coordination-trio-joint.csv) ·
[Nachweis](coordination-trio.json)

## Der Gleichstand bei Minderbedarf bleibt in beiden Startlagen

Bei 15 % zu niedrigem Startprofil liegen die Änderungen des
Wechselfilters beim Anstieg unter **jeder** der 81 Regeln um zwei
unter der Zahl von Trio. Bei 15 % zu hohem Startprofil ist es
jeweils eine weniger. In beiden Startlagen lassen sich bei
anhaltendem Minderbedarf alle vier Paare vollständig verfolgen.
Der Unterschied bleibt unter allen 81 Regeln exakt null. Damit
ist eine Ersparnis in beiden dauerhaften Richtungen für dieses
Verfahren in beiden Startlagen ausgeschlossen.

Beim eintägigen Anstieg hängt sogar die Richtung vom Start ab.
Bei zu niedrigem Ausgangsprofil ist es eine Änderung weniger,
bei zu hohem Profil eine mehr. Nach dem kurzen Rückgang ist
es in der ersten Lage eine Änderung mehr, in der zweiten eine
bis zwei mehr. Es bleiben dieselben vier Profile.

[Einzelfälle](offset-trio-cases.csv) ·
[Szenarien](offset-trio-groups.csv) ·
[Beide Richtungen](offset-trio-joint.csv) ·
[Nachweis](offset-trio.json)

## Gegenseitige Kontrolle der beiden vollständigen Originalreihen

Für die beiden zusätzlichen Tagesregeln liegen **echte
Neuberechnungen im Modell** vor. In jeder Richtung wurden 32
Verläufe von Trio zur Vorhersage des jeweils anderen Falls
benutzt und anschließend mit dessen unabhängig berechneter
Wirkung verglichen. Das ist eine Kontrolle der Grenzen, keine
weitere Optimierung der Regeln.

| Vorherzusagende Regel | Vollständig bestimmte Verläufe | Untergrenze der Änderungen | Tatsächlich | Obergrenze |
|---|---:|---:|---:|---:|
| Strenger | 22 / 32 | 11 | 16 | 27 |
| Großzügiger | 22 / 32 | 1 | 4 | 19 |

Beide Summen liegen innerhalb der Grenzen. Auch auf der Ebene
der 64 Einzelfälle gab es keine Verletzung. Bei jeweils zehn
Verläufen war der weitere Verlauf durch die jeweils andere
Regel allein nicht mehr bestimmt. Die Zahlen beziehen sich
auf die gesonderten Reizfolgen 6101 und 6102.

[Kontrollsummen](check-settings-trio-groups.csv) ·
[Nachweis](check-settings-trio.json)

## Zweites Modell · Die Richtung entscheidet

Für alle 81 benachbarten Prüfregeln liegt der erste Entwurf beim
Anstieg um mindestens eine und höchstens vier Änderungen unter dem
Original. Bei Rückgang liegt er durchgehend um drei bis vier
Änderungen darüber. Für keine der 81 Regeln ist eine gleichzeitige
Ersparnis in beiden Richtungen möglich. Das gilt auch für die
acht Abwandlungen, die nur einen Parameter ändern.

Bei eintägigem Anstieg ist eine Ersparnis 63-mal ausgeschlossen
und 18-mal unbestimmt. Beim eintägigen Rückgang liegt der erste
Entwurf immer mindestens eine Änderung darüber. Bei konstantem
Bedarf gibt es dagegen für 27 Regeln eine gesicherte Ersparnis.
Die Grenzen gelten für die jeweils 16 betrachteten Fälle.
Nach einer von der Aufzeichnung abweichenden Entscheidung bleibt
die weitere Entwicklung offen.

[Einzelfälle](transfer-trio-cases.csv) ·
[Szenarien](transfer-trio-groups.csv) ·
[Beide Richtungen](transfer-trio-joint.csv) ·
[Nachweis](transfer-trio.json)

## Vergleich mit der sigmoidalen Option von Trio

Über alle **81 Prüfregeln** liegt die Zahl der Änderungen des
ersten Entwurfs bei dauerhaftem Anstieg um mindestens eine und
höchstens drei über der sigmoidalen Referenz. Bei dauerhaftem
Rückgang spart er dagegen stets mindestens drei und höchstens
fünf Änderungen. Keine der 81 Regeln spart in beiden Richtungen.

Die beiden eintägigen Änderungen zeigen dasselbe Vorzeichenmuster.
Beim Anstieg hat der Entwurf ein bis zwei zusätzliche Änderungen,
beim Rückgang zwei bis fünf weniger. Bei konstantem Bedarf sind es
über alle 81 Regeln genau vier weniger. Damit hängt das Zeichen
des Anstiegsbefunds hier an der Konfiguration der Referenz.
Die Zahlen beziehen sich auf die Summe über jeweils 32 Verläufe.
Sie schließen auch die Grenzen für von der beobachteten
Vorgeschichte abweichende Entscheidungen ein.

[Einzelfälle](primary-sigmoid-cases.csv) ·
[Szenarien](primary-sigmoid-groups.csv) ·
[Beide Richtungen](primary-sigmoid-joint.csv) ·
[Nachweis](primary-sigmoid.json)

## Vergleich mit der logarithmischen Option von Trio

Die ursprüngliche Regel zählt bei dauerhaftem Mehrbedarf fünf
gegenüber sechs Änderungen. Für 27 der 81 Regeln ist eine
Einsparung in beiden Richtungen gesichert. Für weitere 27 bleibt
sie offen und für 27 ist sie ausgeschlossen. Die Unsicherheit
kommt vom Anstieg. Beim Rückgang sichern alle Regeln im Modell
vier bis sechs Änderungen weniger.

Die acht Regeln, bei denen sich nur ein Grenzwert um einen
Fünfminutenwert verschiebt, ergeben sechsmal eine gesicherte
Einsparung, einmal einen offenen Ausgang und einmal einen
Ausschluss. Beim eintägigen Anstieg sind es unter allen 81 Regeln
mindestens eine und höchstens drei Änderungen mehr. Bei stabilem
Bedarf liegen die Grenzen bereits bei drei bis sechs Änderungen
weniger. Die Gegenprobe mit diesem stabilen Abstand steht in
[TA‑25b](../TA25b/README.md).

[Einzelfälle](primary-logarithmic-cases.csv) ·
[Szenarien](primary-logarithmic-groups.csv) ·
[Beide Richtungen](primary-logarithmic-joint.csv) ·
[Nachweis](primary-logarithmic.json)
