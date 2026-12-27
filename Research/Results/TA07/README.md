# TA‑07 · Helfen Erinnerungen an frühere Mahlzeiten?

Dieses Experiment betrifft ausschließlich den numerischen Prüfstand.
Die unveränderte Trio-Referenz und die früheren Versuche bleiben erhalten.
TA‑07 verändert zusätzlich die Steuerung des simulierten
Mahlzeitenanteils. Eine Differenz zu Trio kann hier allein noch
keinen Effekt des Gedächtnisses belegen. Dazu dienen drei getrennte
Kontrollen mit demselben übergeordneten Regler.

## Ergebnis der Entwicklung

In der zweiten Modellfamilie half die neue Komponente im Mittel
vor allem bei dauerhaft sinkendem Bedarf. Bei vorübergehend
sinkendem Bedarf fiel die Zielzeit am Folgetag. Im ersten Modell
griff die neue Komponente selten ein. Die folgenden Zahlen stammen
aus der Auswahl und sind **keine unabhängige Prüfung**.

1. Direkt vor jeder Meldung denselben künstlichen Organismus und
   alle Reglerzustände viermal weiterrechnen. Nur die erste virtuelle
   Mahlzeitenentscheidung unterscheidet sich gezielt, danach reagiert
   jeweils die bisherige Kombination mit eigener Rückkopplung.
2. Nach fünf Stunden die vier möglichen Zukünfte paarweise vergleichen.
   Für 46.142 Meldungen in 2.016 Ausgangsläufen liegen alle vier
   Fortsetzungen vor. 1.378 Meldungen hatten zu wenig verbleibende Zeit.
3. Je 48 Entscheidungsbäume mit und ohne Gedächtnis anpassen. Die
   Bäume bleiben anschließend fest. Die Erinnerung wächst aus den
   Beobachtungen und eigenen Entscheidungen des jeweiligen Verlaufs.
   Sie wird nach einer Profiländerung gelöscht. Die Auswahl darf
   nur einen Teil der bereits vorgesehenen virtuellen Eingabe
   weglassen. Es gibt keine nachträgliche Warteschlange.
4. Den kurzfristigen Lernerfolg in der Rückkopplung über acht ganze
   Tage mit anderen Zufallsfolgen prüfen. Eine kurzfristig günstigere
   Entscheidung verändert auch den Ausgangspunkt der nächsten.
   Die Regeln für die Reihenfolge der Kandidaten standen vorher fest.

Die [Rangliste](Selection/ranking.csv) beruht auf
[20.160 Versuchen](Selection/measurements.csv.gz) mit sechs
Entwicklungsprofilen. Je 1.008 Versuche pro Ausführung, darunter
je 336 in simglucose und 672 in Hovorka. Die fünf Kernverläufe und
neun zusätzliche Störungen, jeweils mit und ohne automatisierte
Prüfung der synthetischen Einstellungen. Von neun Kandidaten mit
Gedächtnis erreichen drei die Prioritätskosten null, der
anschließende Vergleich ergibt **Index 5**. Das bedeutet nur,
dass die fünf vorgegebenen mittleren Belastungen in keiner der beiden
Modellfamilien steigen. Schon die Zielzeit ist darin nicht enthalten.
Der Vergleich ohne Gedächtnis verwendet planmäßig dieselben Gewichte,
obwohl dort Index 3 in der eigenen Rangfolge vorne liegt.

### Was sich gegenüber der Kombination aus TA‑04 ändert

Differenzen pro simuliertem Verlauf über die sechs ausgewerteten Tage.
Angaben zur Glukose sind Prozentpunkte. Ein positives Vorzeichen bei
der Zielzeit ist günstig, bei Tiefs und Eingriffen ungünstig. Die
Mittelwerte enthalten beide Profilregeln. Der tatsächliche Aufwand
eines Menschen ist daraus nicht ablesbar.

| Modell und Szenario | Läufe | Zeit 70–180 | Unter 70 | Unter 54 | Modell unter 70 | Rettungen | Profiländerungen |
|---|---:|---:|---:|---:|---:|---:|---:|
| simglucose, alle | 336 | +0,003 | −0,005 | 0 | −0,008 | 0 | −0,003 |
| Hovorka, alle | 672 | +0,037 | −0,345 | −0,080 | −0,424 | −0,804 | −0,034 |
| Hovorka, Anstieg | 48 | −0,171 | −0,033 | −0,005 | −0,023 | 0 | +0,021 |
| Hovorka, Rückgang | 48 | +0,699 | −1,403 | −0,286 | −1,659 | −3,583 | −0,208 |
| Hovorka, Anstieg für einen Tag | 48 | +0,013 | −0,273 | −0,040 | −0,338 | −0,375 | −0,063 |
| Hovorka, Rückgang für einen Tag | 48 | −0,206 | −0,111 | −0,027 | −0,248 | −0,333 | 0 |
| Hovorka, stabil | 48 | −0,049 | −0,147 | −0,014 | −0,186 | −0,208 | −0,021 |

Bei simglucose wurde in 32 von 336 Verläufen nach dem Einlauf
mindestens einmal eine andere Stufe gewählt, insgesamt 42 von
5.904 Meldungen. Bei Hovorka in 379 von 672 Verläufen, insgesamt
1.165 von 11.808 Meldungen. Die ungleiche Häufigkeit überrascht
angesichts der [früheren Beobachtungen](../TA06/README.md) wenig.
Sie schließt auch einen starken Einfluss von Modellbesonderheiten
auf das erlernte Verhalten ein.

### Was im Mittelwert verschwindet

- Von den 672 Hovorka-Verläufen hatten gegenüber der bisherigen
  Kombination 224 weniger Zielzeit, 52 mehr Sensorzeit unter 70,
  18 mehr Zeit unter 54 und 17 mehr simulierte Rettungen.
  Die Gruppen können sich überschneiden.
- Die größte Erhöhung der Zeit unter 70 lag bei **1,910 Prozentpunkten**
  für Profil 904, Startwert 9065, langsamer Rückgang und tägliche
  Prüfung. Bei nur eintägigem Rückgang verloren 24 der 48 Verläufe
  Zielzeit. Am Folgetag betrug die mittlere Abweichung −0,535 Punkte.
- Gegenüber der Entscheidung allein aus der aktuellen Situation
  stieg die Zeit unter 70 bei 92 der 672 Hovorka-Verläufe.
  Eine Erinnerung kann auch nachteilige Entscheidungen verursachen.
- Die 270 [Einzelvergleiche nach Familie, Fall und Prüfregel](Selection/development.csv)
  zeigen alle drei Kontrollen. Die Einträge mit `all` sind
  Zusammenfassungen derselben Verläufe, keine weiteren Stichproben.
  Pro Kennzahl bezeichnen `_increase` und `_decrease` die Anzahl
  größerer bzw. kleinerer Werte. `_worst` ist die ungünstigste
  Differenz einschließlich möglicher Gleichstände. `_case` ordnet
  sie dem ersten zutreffenden Fall zu.

### Reproduktion

- [Experiment und Vergleichsarme](../../Study/FORKS.md) ·
  [Merkmale und kausale Abfolge](../../Model/MEAL_MEMORY.md) ·
  [Entscheidungsregel und Rangfolge](../../Study/FORK_SELECTION.md)
- [Quellen](Training/sources.csv) · [Lernbeispiele](Training/decisions.csv.gz) ·
  [Prüfung der Übertragung](Training/forest-audit.json)
- [Befehle](../../Study/README.md) ·
  [Separater Entwicklungsbericht](../../Study/meal_development.py)

Die Auswertung der Entwicklungsunterschiede hat keinen Einfluss auf
die Wahl. Nach abgeschlossener Kontrolle von 672 Einzelverläufen
bleibt der Index für alle späteren Prüfungen unverändert.

## Neue Modellprofile 301–308

Die folgenden Zahlen vergleichen nur die vier prädiktiven Verfahren.
Der [Originalvergleich](#hauptvergleich-mit-trio-110) folgt separat. Pro Profil ist
genau eine künstliche Reizfolge je Situation und Prüfregel angesetzt.
Je Arm gibt es insgesamt 80 Verläufe und 1.440 Meldungen während
der sechs Auswertungstage. Das Modell mit Erinnerung hat bei 161
Meldungen eine reduzierte Stufe gewählt, das ohne Erinnerung bei
66. Diese Entscheidungen im Modell sind keine manuellen Änderungen.

| Bedarfswechsel | Prüfregel | Zielzeit mit / ohne Baustein | Unter 70 mit / ohne | Unter 54 mit / ohne | Änderungen mit / ohne |
| --- | --- | ---: | ---: | ---: | ---: |
| +25 % | Keine | 86,04 / 86,13 | 0 / 0 | 0 / 0 | – |
| +25 % | Täglich | 86,47 / 86,57 | 0,04 / 0,04 | 0 / 0 | 6 / 6 |
| −25 % | Keine | 88,76 / 86,90 | 1,81 / 4,37 | 0,10 / 0,82 | – |
| −25 % | Täglich | 88,27 / 87,30 | 2,03 / 3,36 | 0,12 / 0,45 | 8 / 11 |

Zeitanteile in Prozent. Je Zelle sind acht Versuche gemittelt,
Änderungszahlen über die acht Versuche summiert. „Ohne“ bezeichnet
die Kombination von TA‑04 mit gewöhnlicher virtueller Mahlzeitenvorgabe.
Auf den acht Profilen bei dauerhaft geringerem Bedarf und fester
Vorgabe beträgt die Differenz unter 70 im Mittel −2,561 Prozentpunkte
(deskriptives Profilintervall −4,232 bis −1,071). Bei einem Profil
nimmt die Zeit unter 70 trotzdem zu. Bei zwei Profilen sinkt die
Zielzeit. Die simulierten Rettungsereignisse gehen von 79 auf 26
zurück. Auch 26 sind keine Entwarnung.

| Kontrolle | Bedingungen nach Mittelwert | Auch im Profilintervall |
| --- | ---: | ---: |
| [Kombination TA‑04](../Analysis/coordination-memory-vs-combined.json) | 11 von 14 | 11 von 14 |
| [Konstante Stufe](../Analysis/coordination-memory-vs-constant.json) | 10 von 14 | 5 von 14 |
| [Ohne Erinnerung](../Analysis/coordination-memory-vs-current.json) | 13 von 14 | 10 von 14 |

Keiner dieser vollständigen Vergleiche erfüllt die gemeinsame Forderung.
Gegenüber TA‑04 verfehlt die Zielzeit bei dauerhaft steigendem Bedarf
mit und ohne Prüftermine die Schwelle um 0,094 Prozentpunkte. Bei
steigendem Bedarf bleiben die Änderungszahlen gleich. Gegenüber
der festen Stufe nimmt bei täglicher Prüfung in beiden Richtungen die
Zeit unter 70 zu. Auch bei den niedrigeren Mittelwerten unter 70
nach einem Tagesimpuls ist die Bewertung der Folgetage nötig.

[Messwerte](coordination-combined-constant-current-memory.csv) ·
[Entscheidungen](coordination-choices.csv) ·
[Gebundene Prüfquellen](coordination-manifest.json)

## Explorative Übertragung

### simglucose 003–010

[1.280 Läufe](primary-combined-constant-current-memory.csv) ·
[aktive Entscheidungen](primary-choices.csv) ·
[Programm und Integrität](primary-manifest.json)

Nur 124 von 5.760 Meldungen während der Auswertung haben beim
Mahlzeitengedächtnis eine reduzierte Stufe. Die vier Startwerte pro
Profil bleiben bei den Intervallen zusammen. Es gibt acht Profile.

Gegenüber der [Kombination](../Analysis/primary-memory-vs-combined.csv)
bleiben bei steigendem Bedarf die Zeitanteile und Änderungen gleich.
Bei dauerhaft fallendem Bedarf sinkt die Sensorzeit unter 70 bei festem
Profil um 0,071 Punkte. Gleichzeitig fällt die Zielzeit um 0,219 Punkte.
Bei täglicher Prüfung fällt die Zielzeit um 0,288 Punkte
(Intervall −0,519 bis −0,083), es gibt **sechs statt vier**
Profiländerungen in 32 Versuchen. Trotz 0,007 Punkten weniger gemessener
Zeit unter 70 steigt die entsprechende Zeit im Plasma um 0,009 Punkte.

Der Vorteil aus 301–308 bei sinkendem Bedarf ist somit nicht allgemein
übertragbar. Von 14 Mittelwertbedingungen gelten 10 gegenüber der
Kombination, 7 gegenüber der [festen Stufe](../Analysis/primary-memory-vs-constant.json)
und 6 gegenüber der [Entscheidung ohne Gedächtnis](../Analysis/primary-memory-vs-current.json).

## Wie lange wirken Entscheidungen nach?

Die tägliche Auswertung trennt frühere Entscheidungen und Entscheidungen
des jeweiligen Tages. Ein veränderter Ausgangszustand kann am Folgetag
weiterwirken, selbst wenn dann keine einzige Mahlzeitenmeldung mehr zu
einer abweichenden Stufe führt. Daher bleiben alle gepaarten Fälle in den
Mittelwerten. Die Untergruppen beschreiben nur den zeitlichen Ablauf.

Bei einem eintägigen Abfall und festem Profil liegt am **ersten Tag nach
der Rückkehr** die Zielzeit mit Gedächtnis gegenüber der gewöhnlichen
Mahlzeitenregel in [301–308](coordination-days.csv) um 0,998 Punkte höher.
Zwei der acht Paare zeigen eine Verschlechterung mindestens einer der
drei Sensorzeiten. Bei sieben war bereits vor Tagesbeginn eine andere
Stufe aktiv gewesen, vier davon bleiben an diesem Tag ohne neue Änderung
der Mahlzeitenregel. In [003–010](primary-days.csv) fällt die Zielzeit
am entsprechenden Tag im Mittel um 0,109 Punkte.

`*-days.csv` enthält pro Situation, Regler und Prüfregel eine Zeile
`all` sowie sechs Tageszeilen. Alle Differenzen beziehen sich auf die
Kombination aus TA‑04. `reduced` zählt Meldungen, `affected` dagegen
Verläufe mit einer reduzierten Stufe im Fenster. `earlier` zählt
Verläufe mit einer solchen Entscheidung vor dem Fenster einschließlich
des Einlaufs. `prior_only` ist die Teilmenge ohne weitere Reduktion im
Fenster. `any_sensor_worse` zählt jeden Verlauf höchstens einmal, falls
Zielzeit sinkt oder eine der beiden niedrigen Zeiten steigt. Die
zusätzlichen Modell- und Rettungsmerkmale liegen nur über alle Tage vor.
Die [Nachrechnung](../../Study/meal_followup.py) verlangt bei unveränderter
Stufe über alle acht Tage die exakte Rohkurve der Kombination.

### Hovorka 101–108

[640 Läufe](transfer-combined-constant-current-memory.csv) ·
[Entscheidungen](transfer-choices.csv) · [Tage](transfer-days.csv) ·
[Messprogramm](transfer-manifest.json) ·
[gepaarte Schätzungen](../Analysis/transfer-memory-vs-combined.csv)

Je zwei Reizfolgen von acht Profilen ergeben 16 Paare je Situation
und Prüfregel. Beim Verfahren mit Erinnerung erhalten 288 von 2.880
Meldungen eine reduzierte Stufe. Bei dauerhaft sinkendem Bedarf sinkt
bei festen Einstellungen die Zeit unter 70 von 3,393 auf 1,805 %.
In 15 Paaren ist sie geringer, in einem bleibt sie gleich. Bei
täglicher Prüfung sind es 10 statt 19 Eingriffe. Bei zwei dieser
Paare steigt die Zeit unter 70. Bei steigendem Bedarf erreicht die
Erinnerung 11 statt 10 Eingriffe und die Zielzeit bei festem Profil
fällt um 0,080 Punkte.

Auch die Auswertung vorübergehender Änderungen zeigt eine Grenze.
Über alle sechs Tage mit festem Profil nach einem 24-Stunden-Abfall
steigt die Zielzeit um 0,101 Punkte und die Zeit unter 70 fällt um
0,434 Punkte. **Am ersten Folgetag** drehen sich beide Vorzeichen
(−0,456 und +0,022). Der längere Mittelwert verdeckt diesen Nachteil.
Die 14 Bedingungen sind gegen die Kombination in 10 Fällen, gegen die
konstante Stufe und die aktuelle Entscheidung in jeweils 9 Fällen
nach Mittelwert erfüllt.

### Hovorka 201–208

[320 Läufe](validation-combined-constant-current-memory.csv) ·
[Entscheidungen](validation-choices.csv) · [Tage](validation-days.csv) ·
[Messprogramm](validation-manifest.json) ·
[gepaarte Schätzungen](../Analysis/validation-memory-vs-combined.csv)

Auf acht früheren Profilen derselben Modellfamilie wählt das
Gedächtnis bei 106 von 1.440 Meldungen eine reduzierte Stufe. Bei
dauerhaftem Abfall unter festem Profil beträgt die Sensordifferenz
zur Kombination +1,049 Punkte im Ziel und −1,714 unter 70.
Bei täglicher Prüfung sinkt die Zahl der Profileingriffe von sieben
auf fünf. Der Vergleich mit der festen Stufe zeigt aber **mehr**
gemessene Tiefs und Eingriffe bei sinkendem Bedarf unter täglicher
Prüfung. Bei steigendem Bedarf liegt die Zielzeit unter der der
Kombination. Die Eingriffszahl bleibt mit zwei gleich.

Gegenüber der Kombination und der konstanten Stufe sind 11 von 14
Bedingungen anhand der Mittelwerte, gegenüber der aktuellen
Entscheidung 12 von 14 erfüllt. Bei einem 24-Stunden-Abfall unter
festem Profil gibt es in keinem der acht Paare über sechs Tage eine
Verschlechterung der drei Sensoranteile gegenüber der Kombination.
Am Folgetag allein sind zwei solche Verschlechterungen zu sehen.

## 16 Belastungsfälle, nur simglucose

[1.024 Läufe](stress-combined-constant-current-memory.csv) ·
[Entscheidungen](stress-choices.csv) · [Tage](stress-days.csv) ·
[Messprogramm](stress-manifest.json) ·
[895 gepaarte Kennzahlen je Vergleich](../Analysis/stress-memory-vs-combined.csv)

Je 16 Paare mit festem Profil. Über sechs Tage war der
Mahlzeitenbaustein in **12 von 16 Situationen vollständig inaktiv**.
Das betrifft auch den Ausfall der Mittagsmeldung, vierstündige
Messlücken, Druckartefakte, den zweitägigen positiven Messfehler
und beide sechsstündigen Impulse. Alle entsprechenden Rohkurven
sind identisch mit der Kombination. Ein identisches Ergebnis hier
zeigt keinen zusätzlichen Schutz.

Die übrigen vier Situationen erklären alle 62 veränderten Entscheidungen
unter 4.512 Meldungen. Bei der fehlenden Mittagsmeldung gab es nur
zwölf statt 18 Möglichkeiten je Fall. Differenzen in Prozentpunkten
zur Kombination, Rettungen als mittlere Zahl je Verlauf.

| Situation | Meldungen reduziert | Δ Zielzeit | Δ unter 70 | Δ unter 54 | Δ Rettungen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Langsamer Abfall | 12 | −0,014 | −0,069 | +0,004 | −0,188 |
| Richtungswechsel | 6 | −0,007 | −0,004 | 0 | 0 |
| Abfall um 12 % | 5 | −0,043 | −0,033 | 0 | 0 |
| Abfall um 40 % | 39 | +0,119 | −0,271 | −0,040 | −0,563 |

Bei langsamem Abfall und beim Abfall um 12 % steigt die Zeit
unter 70 im modellierten Plasma minimal an (+0,004 Punkte).
Beim Abfall um 40 % sinkt sie um 0,304 Punkte. Trotz des dort
günstigeren Mittelwerts ist in drei von 16 Paaren mindestens einer
der drei Sensoranteile ungünstiger.

## Kontrolle der Originalberechnung

Für den [vorab beschriebenen Ausführungsweg](../../Study/PREFIX.md)
mit gleichen Vorgeschichten wurden die [30 Einzelkontrollen](prefix-controls.json)
auf dem eigenen Studienstand `8042d9fb17a4b80fc10c981b3ceecfb6018e652d`
erneut berechnet. Alle 10.561.022 CSV-Bytes stimmen mit den
historischen Einzelläufen überein. Aus den Beobachtungen
lassen sich 25.873 unterschiedliche Aufrufe und 43.247 vermiedene
Wiederholungen rekonstruieren. Auch die Zuordnungen jedes
Zeitschritts stimmen mit denen aus der gesonderten Kontrolle
in TA‑02 überein. Keine der Kontrollen gehört zu den neuen
Profilen 301–308. Gezählt wird weiterhin jeder der 80
eigenständigen Vergleichsverläufe.

## Hauptvergleich mit Trio 1.1.0

[80 Originalverläufe](coordination-trio.csv) ·
[96.600 unterschiedliche Aufrufe](coordination-trio-history.json) ·
[Zwei nachträgliche Einzelkontrollen](prefix-spots.json) ·
[Gepaarte Kennzahlen](../Analysis/coordination-memory-vs-trio.csv) ·
[Kriterien und Zeiten](../Analysis/coordination-memory-vs-trio.json)

**13 von 14 Mittelwertbedingungen, 9 von 14 bei vollständiger
Intervallforderung.** Bei täglicher Prüfung und steigendem Bedarf
gab es sechs zusätzliche Fünf-Minuten-Intervalle unter 70 mg/dl.
Damit ist das gemeinsame Ziel verfehlt. Die acht Profile 301–308
waren [vorab reserviert](../../Study/FORKS.md). Je Situation und Regel
gibt es nur eine Reizfolge pro Profil. Die acht Modelle stammen alle
aus der Hovorka-Familie.

Je Zelle links das vollständige Verfahren, rechts Trio 1.1.0.
Zeitanteile in Prozent über sechs Tage, gemittelt über acht Paare.
Letzte Spalte als Summe der modellierten Profiländerungen.
In den täglichen Armen gab es jeweils 40 Prüftermine pro Richtung.

| Bedarf | Prüfung | Zielzeit | Unter 70 | Unter 54 | Änderungen |
| --- | --- | ---: | ---: | ---: | ---: |
| +25 % | keine | 86,039 / 84,194 | 0 / 0 | 0 / 0 | – |
| +25 % | täglich | 86,473 / 85,409 | 0,043 / 0 | 0 / 0 | 6 / 7 |
| −25 % | keine | 88,759 / 86,343 | 1,808 / 5,707 | 0,101 / 1,280 | – |
| −25 % | täglich | 88,267 / 88,223 | 2,025 / 3,472 | 0,123 / 0,586 | 8 / 12 |

Bei sinkendem Bedarf ohne Profilprüfung kommen zur höheren Zielzeit
(+2,416 Prozentpunkte, 95%-Modellintervall +0,188 bis +4,970)
weniger Zeit unter 70 (−3,899 Punkte) und unter 54 (−1,179 Punkte).
Auch die modellierten Rettungen fallen von 101 auf 26. Mit täglicher
Prüfung bleibt vom Zielzeitvorteil nur eine halbe Stunde über alle
acht Fälle zusammen (+0,043 Punkte, Intervall −1,375 bis +1,367).
Bei vier Profilen geht die Zielzeit zurück. Die mittlere Zahl der
Änderungen sinkt um 0,500 (−1,000 bis −0,125). Beim Anstieg sinkt sie
um 0,125 (−0,375 bis 0). Dieselben täglichen Angebote bleiben bestehen.

**Gegenbeispiel 308.** Die zusätzlichen 30 Minuten unter 70 beim
Anstieg stammen vollständig aus diesem Profil. Beim Abfall unter
täglicher Prüfung fehlen hier 340 Minuten im Zielbereich. Unter 70
kommen 195 Minuten hinzu, darunter 25 Minuten unter 54. Beide Systeme
ändern das Profil in diesem Fall zweimal. Diese ungünstige Entwicklung
bleibt im Nenner und in jeder vollständigen Zusammenfassung enthalten.

Bei festem Profil erreicht das interne Bedarfssignal nach 24 Stunden
5/8 gegenüber 1/8 Treffer beim Anstieg und 7/8 gegenüber 5/8 beim
Abfall. Nach 48 Stunden sind es 8/8 gegenüber 1/8 sowie 7/8 gegenüber
7/8. Bei konstantem Bedarf haben beide Verfahren zwei Fehlsignale.
Die Signalgrenzen und die Fähigkeit zur Glukoseregelung sind getrennt
zu beurteilen. Bei eintägigem Anstieg sind nach weiteren 24 Stunden
4 der 5 reagierenden Signale wieder im Rückkehrbereich, bei Trio
1 von 1. Nach eintägigem Abfall gilt das für 7 von 7 und 4 von 5.
Der Folgetag eines solchen Abfalls hat dennoch **weniger Zielzeit**
(−1,042 Punkte bei festem Profil und −1,997 mit täglicher Prüfung).
Über sechs Tage beträgt das jeweilige Plus +0,760 und +0,058 Punkte.
Bei täglicher Prüfung bleiben nach dem kurzen Abfall sieben Änderungen
auf beiden Seiten, nach dem kurzen Anstieg vier gegenüber sechs.

Die [Kombination ohne Mahlzeitengedächtnis](../Analysis/coordination-combined-vs-trio.json)
erreicht gegen Trio 12 von 14 Punktbedingungen und 6 mit Intervallen.
Die zusätzlichen 30 niedrigen Minuten beim Anstieg treten bereits
dort auf. Für die isolierte Wirkung des Bausteins zählt der
[direkte Vergleich mit der Kombination](../Analysis/coordination-memory-vs-combined.csv).
Die technische Gegenprüfung der 184.320 Originalschritte ergibt
87.720 vermiedene Wiederholungen und 690.567 übereinstimmende Bytes
in zwei gesondert berechneten neuen Einzelverläufen.
