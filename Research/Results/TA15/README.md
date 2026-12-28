# TA‑15 · Fallen die Vorteile im selben Fall zusammen?

[Ergänzungsplan](../../Study/JOINT_CASES.md) ·
[Rechenweg und Spalten](../../Study/JOINT_CASES_RUN.md)

Das Ziel pro Fall ist streng. Bei täglicher Prüfgelegenheit muss
mindestens eine tatsächliche Profiländerung entfallen. Weder bei
festem noch bei geprüftem Profil darf Zielzeit verloren gehen oder
die Zeit unter 70 bzw. 54 mg/dl steigen. **Derselbe Fall** bedeutet
dasselbe synthetische Profil mit demselben Startwert. Die zwei
Richtungen ändern nur den jeweils vorgegebenen Bedarfsverlauf.

Der Vergleich der Mittelwerte nach [TA‑01](../../PROTOCOL.md)
bleibt der primäre Maßstab. TA‑15 ist eine zusätzliche beschreibende
Auswertung. Ihre Fallanteile schätzen keine Erfolgschancen für
Menschen.

## Was ändert das Lernen in der ersten Regelung?

[32 Fälle je Szenario](Analysis/primary-controllers-cases.csv) ·
[Profilsummen](Analysis/primary-controllers-profiles.csv) ·
[Aufteilung](Analysis/primary-controllers-summary.csv) ·
[Richtungspaare](Analysis/primary-controllers-directions.csv)

Bei den dauerhaften Änderungen sind alle **14 Mittelwertbedingungen**
gegenüber dem sonst gleichen Regler mit ausgeschaltetem Lernen
erfüllt. Im selben Fall gelingt das gleichzeitig in beiden
Richtungen **3 von 32 Mal**. Alle drei Fälle stammen aus **Profil
006** mit den Startwerten 4102, 4103 und 4104. Die 32 Fälle sind
acht Profile mit je vier Startwerten. Kein Profil erreicht das
gemeinsame Ziel im Mittel seiner vier Startwerte in beiden Richtungen.

| Bedarf | Weniger Änderungen und Ziel erreicht | Weniger, aber Glukosebedingung verletzt | Beide null | Gleich viele, positiv | Mehr |
|---|---:|---:|---:|---:|---:|
| Anstieg | 5 | 2 | 21 | 2 | 2 |
| Abfall | 6 | 0 | 24 | 2 | 0 |
| 24 h Anstieg | 0 | 0 | 28 | 2 | 2 |
| 24 h Abfall | 0 | 2 | 28 | 2 | 0 |
| Unverändert | 0 | 1 | 31 | 0 | 0 |

Nur in sechs Fällen wird ohne Lernen überhaupt in beiden dauerhaften
Richtungen eine Einstellung geändert. Eine Einsparung ist sonst
rechnerisch ausgeschlossen. Das erklärt einen Teil der Differenz
zwischen Mittelwert und Einzelfall. Die Auswahl nur solcher Fälle
wäre ein Vergleich nach beobachtetem Ergebnis.

Alle drei gemeinsamen Treffer halten auch die ergänzenden Grenzen
im Modellplasma und bei den Rettungen ein. Sind zusätzlich die
Glukosebedingungen **an jedem einzelnen Tag** gefordert, bleiben
zwei Fälle. Die Reaktion des internen Faktors binnen 24 Stunden
ist deutlich häufiger als das gemeinsame Ziel. Sie gelingt bei
Anstieg 28 und bei Abfall 29 Mal.

## Übertragung und spätere Verfahren

Die Tabelle zeigt vorab untersuchte interne Vergleiche bei
**dauerhafter** Änderung. Die jeweilige Datei enthält auch die
anderen Kombinationen und beide Pulse. Die letzte Spalte zählt
Fälle, in denen der Vergleichsregler in beiden Richtungen eine
Einstellung änderte.

| Gruppe und Reglervergleich | Fälle | Ziel bei Anstieg | Ziel bei Abfall | Beides im selben Fall | Vergleich in beiden aktiv |
|---|---:|---:|---:|---:|---:|
| [TA‑03](Analysis/transfer-controllers-directions.csv) · erster Entwurf gegen ausgeschaltetes Lernen | 16 | 1 | 7 | 0 | 5 |
| [TA‑04](Analysis/validation-controllers-directions.csv) · Kombination gegen ersten Entwurf | 8 | 1 | 1 | 0 | 2 |
| [TA‑07](Analysis/coordination-controllers-directions.csv) · Gedächtnis gegen Kombination | 8 | 0 | 3 | 0 | 2 |
| [TA‑11](Analysis/offset-controllers-directions.csv) · Wechselfilter gegen Kombination | 8 | 0 | 0 | 0 | 2 |

In [TA‑04](Analysis/validation-controllers-cases.csv) erfüllen die
Mittelwerte wiederum alle 14 Bedingungen. Der Einzelerfolg bei
Anstieg kommt von Profil 208, der bei Abfall von 202. Bei den
beiden 24-Stunden-Pulsen erreicht das Mahlzeitengedächtnis in
TA‑07 das gemeinsame Ziel in einem von acht Fällen. Die zusätzliche
Prüfung jedes einzelnen Tages besteht dieser Fall nicht.

Alle 2.080 Fallvergleiche dieser internen Stufe sind über zwei
Rechenwege geprüft und aus den zusammengefassten Messungen
reproduziert. Dieselben Verläufe gehen in mehrere Gegenüberstellungen
ein. Die Zahl ist kein Stichprobenumfang. Diese Vergleiche ersetzen
keinen Test gegen Trio 1.1.0.

## Der erste Entwurf gegenüber Trio 1.1.0

**Kein einziges der 32 Paare aus Profil und Startwert erfüllt
das gemeinsame Ziel bei dauerhaft steigendem und sinkendem Bedarf
zugleich.** Nur in drei Paaren löst die tägliche Modellregel für
Trio in beiden Richtungen überhaupt eine Änderung aus. In den
übrigen 29 Paaren wäre eine strikte Einsparung in beiden
Richtungen schon aus diesem Grund ausgeschlossen.

Die folgenden Fallzahlen enthalten je Richtung 32 vollständige
Paare. „Weniger und alle sechs“ erfordert zugleich, dass beide
Prüfregeln die drei Glukosebedingungen erfüllen. Die Spalten
zu niedrigen Werten werden einzeln beurteilt.

| Verlauf | Beide ohne Änderung | Gleich viele positive Änderungen | Mehr Änderungen | Weniger, aber Glukoseziel verfehlt | Weniger und alle sechs |
|---|---:|---:|---:|---:|---:|
| Dauerhafter Anstieg | 24 | 3 | 1 | 0 | 4 |
| Dauerhafter Abfall | 28 | 1 | 0 | 0 | 3 |
| Anstieg für 24 h | 27 | 1 | 3 | 0 | 1 |
| Abfall für 24 h | 28 | 2 | 0 | 2 | 0 |
| Stabil | 29 | 0 | 0 | 2 | 1 |

Beim dauerhaften Anstieg sind es 006/4102–4104 und 009/4104,
beim dauerhaften Abfall 009/4101–4103. Beim Anstieg erfüllen
alle vier zusätzlich die Bedingungen für Plasma und Rettungen,
beim Abfall zwei von drei. Fordert man auch für jeden
Einzeltag die drei Sensorbedingungen, bleibt beim Anstieg
ein Paar und beim Abfall keines. Dies ist eine Prüfung
tatsächlich ausgeführter Änderungen. Die [nachträgliche
Suche über alle Terminpläne](../TA12/README.md) beantwortet
eine andere Frage.

[Fälle](Analysis/primary-trio-cases.csv) ·
[Zusammenfassung](Analysis/primary-trio-summary.csv) ·
[Beide Richtungen](Analysis/primary-trio-directions.csv) ·
[Profile](Analysis/primary-trio-profiles.csv)

## Mahlzeitengedächtnis auf den acht Profilen 301–308

**0 von 8** erfüllen alle Bedingungen in beiden dauerhaften
Richtungen. In nur zwei Profilen hat das tägliche Trio überhaupt
in beiden Richtungen eine positive Zahl von Änderungen. Auf
diesen beiden Profilen wäre eine gleichzeitige Einsparung somit
rechnerisch möglich. Sie tritt nicht gemeinsam mit den sechs
Glukosebedingungen je Richtung ein.

| Verlauf | Beide ohne Änderung | Gleich viele positive Änderungen | Mehr Änderungen | Weniger, aber Glukoseziel verfehlt | Weniger und alle sechs |
|---|---:|---:|---:|---:|---:|
| Dauerhafter Anstieg | 5 | 2 | 0 | 0 | 1 |
| Dauerhafter Abfall | 1 | 4 | 0 | 1 | 2 |
| Anstieg für 24 h | 3 | 1 | 1 | 1 | 2 |
| Abfall für 24 h | 1 | 4 | 1 | 1 | 1 |
| Stabil | 3 | 1 | 1 | 0 | 3 |

Bei den dauerhaften Änderungen bleibt unter Einbezug von
Modellplasma und Rettungen die Zahl der erfolgreichen Fälle
je Richtung gleich. Bei zusätzlicher Forderung an jeden
einzelnen Tag bleiben in beiden Richtungen null.
Bei den kurzen Störungen erreicht ein Profil die gemeinsame
Vorgabe in beiden Richtungen. Unter Einschluss von Plasma
und Rettungen bleibt auch hier keines.

[Einzelfälle](Analysis/coordination-trio-cases.csv) ·
[Zusammenfassung](Analysis/coordination-trio-summary.csv) ·
[Beide Richtungen](Analysis/coordination-trio-directions.csv)

## Kombination und Trio auf 201–208

Beim dauerhaften Anstieg bleiben in sieben der acht Fälle
beide Profile unverändert. Im achten ändern beide Systeme das
Profil gleich oft. Beim dauerhaften Rückgang bleiben drei
Paare ohne Änderung, drei weitere haben dieselbe positive
Zahl, zwei haben weniger Änderungen mit der Kombination.
Nur bei **202** erfüllen die sechs Sensorzeiten gleichzeitig
die Vorgaben. Bei **204** gehen 105 bzw. 220 Minuten Zielzeit
verloren, unter täglicher Prüfung kommen zehn Minuten unter 70
hinzu. Nur bei einem Profil ändert Trio in beiden dauerhaften
Richtungen überhaupt etwas. Keines erfüllt die gemeinsame
Vorgabe in beiden Richtungen. Auch bei den beiden kurzen
Änderungen gibt es keinen Fall mit Einsparung in beiden
Richtungen.

Beim erfolgreichen Paar 202 unter täglicher Prüfung nimmt
die Zeit unter 70 im Modellplasma um 130 Minuten zu, die Anzahl
simulierter Rettungen um zwei. Siehe die
[Aufschlüsselung nach Sensor, Plasma und Abschnitten](../Exposure/README.md#kombination-auf-den-profilen-201208).
Mit den erweiterten Anforderungen gibt es auch beim dauerhaften
Rückgang keinen Erfolg mehr.

[Einzelfälle](Analysis/validation-trio-cases.csv) ·
[Zusammenfassung](Analysis/validation-trio-summary.csv) ·
[Beide Richtungen](Analysis/validation-trio-directions.csv)

## Bei Startfehlern erreicht kein Paar beide Richtungen

Beim dauerhaften Anstieg spart der Wechselfilter in drei von
acht Fällen eine Änderung gegenüber Trio. Nur 402 und 403 mit
dem niedrigeren Startprofil 9301 erreichen zugleich die sechs
Sensorbedingungen. Beim höheren Startprofil 401/9302 gibt es
zwei statt drei Änderungen und 270 zusätzliche Minuten im Ziel
bei täglicher Prüfung. Gleichzeitig liegt der Sensor 65 Minuten
länger unter 70 mg/dl.

Beim dauerhaften Rückgang spart nur 402/9302 eine Änderung.
Die Zeit unter 70 sinkt im täglichen Versuch um 30 Minuten,
doch die Zielzeit sinkt um 85 Minuten. Beim festen Profil gehen
ebenfalls 45 Zielminuten verloren. Für 401/9302 steigt die Zahl
der Änderungen von zwei auf drei. Beide Bewegungen heben sich
in der Summe auf. Über alle acht Fälle sind es zehn gegenüber
zehn Änderungen. Kein Paar erfüllt das gemeinsame Ziel in
beiden Richtungen. Dasselbe gilt für die kurzen Störungen.

[Einzelfälle](Analysis/offset-trio-cases.csv) ·
[Zusammenfassung](Analysis/offset-trio-summary.csv) ·
[Beide Richtungen](Analysis/offset-trio-directions.csv)

## Zweites Modell · Wo fallen Ersparnis und stabile Glukosezeiten zusammen?

Über die 16 Fälle mit anhaltendem Anstieg spart der erste Entwurf
insgesamt zwei Änderungen. **In beiden Fällen mit einer Ersparnis
verschlechtert sich jedoch mindestens eine der sechs Glukosezeiten.**
In elf Fällen gibt es auf beiden Seiten keine Änderung. In drei
Fällen bleibt eine positive Zahl gleich.

Bei Rückgang sparen fünf Fälle Änderungen. Drei davon bestehen alle
sechs Zeitkriterien, zwei auch die zusätzlichen Schutzkriterien.
In sechs anderen Fällen nimmt die Zahl der Änderungen zu. Vier
Fälle hätten bei Trio überhaupt in beiden Richtungen eine Änderung
einsparen können. Keiner erfüllt die gemeinsamen Anforderungen
in beiden Richtungen. Auch bei den eintägigen Störungen gelingt es
in keiner Richtung, Zielzeiten und Ersparnis im selben Fall zu verbinden.

[Einzelfälle](Analysis/transfer-trio-cases.csv) ·
[Zusammenfassung](Analysis/transfer-trio-summary.csv) ·
[Beide Richtungen](Analysis/transfer-trio-directions.csv)

## Dynamische Referenzen · Kein gemeinsamer Erfolg in beiden Richtungen

Gegen die logarithmische Variante erreicht der erste Entwurf
in drei der 32 Anstiege und drei der 32 Rückgänge weniger
Profiländerungen ohne Verlust bei einer der sechs Sensorbedingungen.
Diese Gruppen überlappen sich nicht. Gegen die sigmoidale
Variante sind es drei Anstiege und zwei Rückgänge, ebenfalls
ohne einen gemeinsamen Fall.

Nur in einem der 32 Ausgangsfälle hat die logarithmische Referenz
in beiden Richtungen überhaupt eine Änderung. Die sigmoidale
Referenz hat keinen solchen Fall. Ein strikter Vorteil der
Änderungszahl in beiden Richtungen ist damit für die meisten
Fälle schon durch den Ausgangswert ausgeschlossen. Auch bei
eintägiger Änderung erfüllt kein Paar das vollständige Ziel in
beiden Richtungen. Diese Auswertung erfasst keine tatsächlich
wahrgenommene Entlastung.

[Einzelfälle](Analysis/primary-dynamic-cases.csv) ·
[Richtungen](Analysis/primary-dynamic-directions.csv) ·
[Zusammenfassung](Analysis/primary-dynamic-summary.csv)
