# Wenn der Schätzer das Ende der Störung kennen dürfte

**Gegenprobe mit künstlichem Zusatzwissen.** In der Hauptgruppe fehlen
dem ersten Entwurf am Tag nach einem eintägigen Minderbedarf gegenüber
Trio rund 54 Minuten im Glukoseziel. Erhält nur der Bedarfsschätzer
seinen gespeicherten Zustand vom Beginn der Störung zurück, bleiben
**20 Minuten Verlust**. Gleichzeitig nimmt die Zeit unter 70 mg/dl
im Vergleich zum unveränderten Lernverfahren zu. Das Gedächtnis des
Schätzers trägt zum Ergebnis bei. Eine vollständige Erklärung liefert
es nicht.

Der [Plan](../../Study/RETURN_STATE.md) wurde nach Kenntnis der
Ausgangsergebnisse festgelegt. Die Nachrechnung verwendet dieselben
synthetischen Profile mit festem Profilwert. Sie kennt den Zeitpunkt
der Rückkehr exakt. Das ist eine diagnostische Simulation ohne
entsprechende Funktion im iPhone-Regler. Hier werden keine
Profileinstellungen verändert. Die ursprüngliche Auswertung bleibt
unverändert.

## Was wird zurückgesetzt?

Nach zwei Tagen Vorlauf wird der Zustand des Bedarfsschätzers gesichert.
Genau 24 Stunden später erhält die Gegenrechnung diesen Zustand einmalig
zurück. Er enthält neben dem Faktor seine Unsicherheit, Beobachtungsfenster
und Lerngeschichte. Ab dann lernt das Verfahren wieder. Die zurückliegenden
virtuellen Abgaben, ihre noch ausstehende Wirkung, die Mahlzeiten, das
Glukosemodell und die aktuelle Messung bleiben erhalten. Die laufende
Pumpenaktion ist zunächst ebenfalls dieselbe. Alle späteren Entscheidungen
erhalten die eigenen Rückmeldungen des jeweiligen Zweigs.

Die 96 vollständigen Kontrollläufe der Hauptgruppe und 48 des zweiten
Modells stimmen **bytegenau** mit den bereits ausgewerteten Lernläufen
überein. Alle 144 zugehörigen Eingriffsverläufe haben vor der
Rücknahme dieselbe vollständige Vorgeschichte. Jedes Ergebnis ist mit
dem unmodifizierten Lernverfahren und dem unveränderten Trio 1.1.0 gepaart.

## Was passiert am nächsten Tag?

Mittelwerte in **Sensorminuten innerhalb von 24 Stunden**. In der ersten
Tabelle bedeutet Δ die Gegenrechnung minus unverändertes Lernen.
Die letzte Spalte zählt die zusätzlichen simulierten Rettungen in der
jeweils ganzen Gruppe. Eine Zunahme in einer niedrigen Zone ist ungünstig.
Die Zeit unter 54 ist Teil der Zeit unter 70 mg/dl.

| Gruppe | Vorheriger Bedarf | Δ Ziel | Δ unter 70 | Δ unter 54 | Δ über 180 | Δ Rettungen, Summe |
|---|---|---:|---:|---:|---:|---:|
| Hauptgruppe, 32 | niedriger | +33,59 | +1,56 | +0,16 | −35,16 | 0 |
| | höher | −16,41 | −0,94 | 0 | +17,34 | 0 |
| | konstant | −2,03 | 0 | 0 | +2,03 | 0 |
| Zweites Modell, 16 | niedriger | +16,56 | +7,19 | +0,31 | −23,75 | +3 |
| | höher | +7,50 | −12,19 | −0,94 | +4,69 | −4 |
| | konstant | +5,00 | −1,88 | −0,63 | −3,13 | 0 |

**Nach einem Rückgang** gewinnt die Gegenrechnung in der Hauptgruppe
bei 23/32 Startkombinationen Zielzeit, in acht bleibt sie gleich, eine
verliert. Bei drei steigt die Zeit unter 70 und bei einer die Zeit unter
54. Im zweiten Modell gewinnen zehn von 16 Zielzeit, drei bleiben gleich
und drei verlieren. Vier haben mehr Zeit unter 70, einer mehr Zeit unter
54. Alle drei zusätzlichen Rettungen verteilen sich auf drei verschiedene
Verläufe. Das Mittel über je acht virtuelle Profile ist kein Beleg für
den Nutzen bei einer einzelnen Person.

Bei konstantem Bedarf ist die Rücknahme selbst wirksam. Zieht man
diese Änderung gepaart von der Änderung nach dem kurzen Rückgang ab,
gewinnt die Hauptgruppe 35,63 Zielminuten und verbringt 1,56 Minuten
mehr unter 70. Im zweiten Modell sind es 11,56 und 9,06 Minuten mehr.
Nach einem **Anstieg** unterscheiden sich sogar die Vorzeichen bei
der Zielzeit zwischen den Modellen.

## Was bleibt im Vergleich zum Original?

Wieder der unmittelbar folgende Tag. Die erste Zahl zeigt die ursprüngliche
Differenz in Zielzeit. Die übrigen Spalten vergleichen den diagnostischen
Eingriff direkt mit Trio, jeweils in Minuten pro Fall.

| Gruppe | Vorheriger Bedarf | Ziel vor Eingriff vs. Trio | Ziel mit Eingriff vs. Trio | Unter 70 mit Eingriff vs. Trio | Unter 54 mit Eingriff vs. Trio |
|---|---|---:|---:|---:|---:|
| Hauptgruppe | niedriger | −53,59 | −20,00 | −1,09 | −1,25 |
| | höher | −4,84 | −21,25 | −0,16 | 0 |
| Zweites Modell | niedriger | −21,25 | −4,69 | +8,44 | +0,31 |
| | höher | −24,69 | −17,19 | +8,75 | +0,63 |

In der Hauptgruppe verschiebt sich nach dem kurzen Minderbedarf ein Teil
der Zeit über 180 zurück ins Ziel und ein kleiner Teil unter 70.
Der Vergleich von Sensor und Modell ist dabei wichtig. Mit Rücknahme
liegt die Zeit unter 70 gegenüber Trio am Sensor um 1,09 Minuten
niedriger und im Organismusmodell um 0,78 Minuten höher. Der mittlere
absolute Abstand des Faktors zum gespeicherten Wert sinkt gegenüber
dem unveränderten Lernverfahren um 0,0957. Im zweiten Modell sinkt
er um 0,0856. Eine bessere Annäherung des Faktors schließt zusätzliche
Zeit in niedrigen Bereichen somit nicht aus.

**Beispiel 009/4104 aus der Website.** Am Tag nach dem Rückgang
liegen mit Trio 1.285 Minuten im Ziel, mit dem ursprünglichen Lernen
1.050 und mit der Rücknahme 1.075. Von den fehlenden 235 Minuten
kommen nur 25 zurück. Gleichzeitig steigen die Minuten unter 70
gegenüber dem ursprünglichen Lernen von 65 auf 70. Mit Trio sind
es 90. Ein Ergebnis für einen einzelnen Start der Simulation.

Bei gemeinsamer Prüfung aller drei Sensorzeiten, der entsprechenden
Modellzeiten und der Rettungen gibt es am Tag nach dem Rückgang
gegenüber dem bisherigen Lernverfahren in 28/32 und 12/16 Fällen
keine Verschlechterung. Eine strikte Verbesserung in mindestens einer
dieser Größen bei Einhaltung aller übrigen gelingt in 20/32 bzw.
10/16 Fällen. Gegenüber Trio bleiben 14/32 und 9/16 ohne
Verschlechterung, davon 6/32 und 4/16 mit einer strikten Verbesserung.

## Bleibt der Effekt über fünf Tage?

Über die fünf Tage ab Ende des Rückgangs gewinnt die Gegenrechnung
gegenüber dem ursprünglichen Lernen in der Hauptgruppe insgesamt
33,44 Zielminuten pro Fall, im zweiten Modell 14,69. Der Gewinn
am ersten Tag bleibt ungefähr erhalten. Er wiederholt sich nicht
an jedem Tag. Gegenüber Trio fehlen über dieselben fünf Tage 63,59
bzw. 53,44 Minuten. Die Zeit unter 70 ist 19,69 Minuten niedriger
bzw. 54,06 Minuten höher.

Die isolierte Rücknahme lässt keine Zerlegung in unabhängige Ursachen
zu. Nachwirkung früherer Entscheidungen, der Zeitpunkt einer
Schutzreaktion und erneutes Lernen können zusammenwirken. Eine
Verallgemeinerung auf unbekannte Dauer, unvollständige Messungen,
abweichende Profile oder Menschen ist damit nicht belegt.

## Tabellen und Nachweis

| Inhalt | Hauptgruppe | Zweites Modell |
|---|---|---|
| Alle drei Verläufe je Fall und Zeitfenster | [Werte](primary-branches.csv) | [Werte](transfer-branches.csv) |
| Gepaarte Unterschiede | [512 Zeilen](primary-differences.csv) | [256 Zeilen](transfer-differences.csv) |
| Mittelwerte und Richtung der Unterschiede | [Gruppen](primary-groups.csv) | [Gruppen](transfer-groups.csv) |
| Gemeinsame Bedingungen | [Anzahlen](primary-conditions.csv) | [Anzahlen](transfer-conditions.csv) |
| Quellen, Versionen und Prüfsummen | [Prüfbeleg](primary.json) | [Prüfbeleg](transfer.json) |

`control` bezeichnet den unveränderten ersten Entwurf, `reset` die
Gegenrechnung, `trio` das Original. Bei den Differenzen steht links
immer die Gegenrechnung. `adjusted` zieht von der Änderung gegenüber
`control` dieselbe Differenz bei konstantem Bedarf ab. `days=1` ist
der Folgetag, `days=5` die gesamte Nachzeit einschließlich dieses
Tages. Zeitangaben sind Minuten, Rettungen sind Ereignisse.
`distance` ist der mittlere absolute Abstand des Faktors zum eigenen
Wert zu Beginn der Störung, multipliziert mit 100. Diese Größe zählt
nicht zum gemeinsamen Glukosevergleich.

[Wiederholung und unabhängige Prüfung](../../Study/RETURN_STATE.md#nachrechnen)
verwenden die archivierten Sensor- und Modellzeiten aus TA‑24, die
Verläufe des [Originals](../Originals/README.md) und die verdichteten
Gegenverläufe in den beiden `*-reset.json.gz`. Der reguläre
Nachprüfmodus benötigt keine temporären Rechendateien.
