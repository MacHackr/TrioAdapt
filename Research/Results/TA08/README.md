# TA‑08 · Warum 98 Prozent Messabdeckung zu wenig sein können

Mit zwei Ausfällen von je 15 Minuten täglich bleiben 282 von
288 Messungen pro Tag. Dennoch kann der ursprüngliche Zeitgeber
des lernenden TA‑04-Reglers nach jeder Lücke die komplette
Vergleichshistorie verlieren. Der nächste Ausfall kommt jeweils
vor Abschluss von zwölf brauchbaren Stunden.

Vier Zeitgeber erhalten je Versuch dieselben äußeren Einflüsse.
`restart` ist die bisherige Kombination, `join` rückt Beobachtungen
zusammen, `whole` behält nur vollständige Stunden an der richtigen
Zeitposition. Die vorab bestimmte Variante `partial` berücksichtigt
außerdem ausreichend belegte Teilstunden nach ihrem Beobachtungsgewicht.
Kein Verfahren ergänzt fehlende Glukosedaten. Der [Versuchsplan](../../Study/GAPS.md)
definiert Ausfälle und alle 16 Bedingungen. Es handelt sich um eine
explorative Diagnose auf den bereits verwendeten Modellprofilen.

Der interne Bedarfsfaktor, seine laufende Aktualisierung und das
Erreichen der vorgegebenen Reaktionsschwelle sind drei getrennte
Eigenschaften. Keine davon ist selbst ein Glukoseendpunkt. Der
Vergleich verwendet in allen vier Armen denselben prädiktiven
Regler von TA‑04 und liefert keine Wirksamkeitsaussage zu Trio 1.1.0.

## simglucose 003–010

[8.320 Versuche](primary-observations.csv.gz) ·
[Quellen und Prüfsummen](primary-manifest.json) ·
[alle Zeitmuster](primary-summary.csv) · [16 Bedingungen](primary-gate.csv)

Zwei tägliche Lücken, festes Profil. Pro Situation 32 geschlossene
Läufe mit vier Reizfolgen für jedes der acht Profile. Die Tabelle
zeigt `partial` gegenüber `restart`. Zeitanteile in Prozent.
Die begrenzte Reaktionszeit schließt Nichterkennung mit 144 Stunden
ein. Die letzte Spalte zählt die modellierten Rettungen über alle
32 Läufe, keine durchschnittliche Ereignisrate.

| Bedarf | Reaktion bis 72 h | Zeit begrenzt, h | Im Ziel | Unter 70 | Unter 54 | Rettungen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dauerhaft +25 % | 25 / 0 | 46,06 / 144 | 92,714 / 88,211 | 0,048 / 0,006 | 0 / 0 | 1 / 0 |
| Dauerhaft −25 % | 31 / 0 | 21,69 / 144 | 98,506 / 98,798 | 0,580 / 0,626 | 0,022 / 0,022 | 29 / 34 |

Die ursprüngliche Schätzung blieb in allen 160 Versuchen mit
diesem Lückenmuster ab der ersten Unterbrechung stehen. Mit
gewichteten Teilstunden gab es jeweils 106 Aktualisierungen.
Innerhalb von sechs Tagen reagierten 29 von 32 bei Anstieg und
32 von 32 bei Abfall. Der Median unter den Reagierenden beträgt
25 bzw. 17 Stunden. Ein Endwert auf der falschen Seite des
Ausgangswerts oder exakt darauf blieb bei beiden Richtungen aus.
Bei der ursprünglichen Schätzung betraf das 17 bzw. 15 Läufe.

**13 von 16 Bedingungen** nach Mittelwert und 12 nach den gepaarten
Profilintervallen. Bei Anstieg +4,503 Punkte Zielzeit (Intervall
+2,264 bis +7,135), jedoch mehr gemessene Zeit unter 70 und ein
zusätzliches Rettungsereignis. Bei Abfall −0,292 Punkte Zielzeit
(−0,704 bis +0,013). Während der Messlücken liegen 14 modellierte
Fünf-Minuten-Werte unter 70 gegenüber 15. Mehr erkannte Änderungen
erfüllen die gemeinsame Forderung daher nicht.

**Vorübergehender Bedarf.** Das neue Verfahren erkennt 13 von 32
eintägigen Anstiegen und 27 von 32 eintägigen Abfällen vor deren
Ende. Alle diese Reaktionen kehren zurück, im Mittel in 19,31
bzw. 13,30 Stunden nach dem Ende. Der bisherige Zeitgeber zeigt
keine rechtzeitige Reaktion. Bei unverändertem Bedarf entstehen vier
anhaltende Fehlverschiebungen statt null und neun statt vier Rettungen.

**Gegenproben.** Bei Anstieg reagiert die einfache Aneinanderreihung
in 28 von 32 Versuchen bis Stunde 72, die vollständigen Stunden in
20 von 32. Bei einem fehlenden Takt pro Stunde erreicht auch
`partial` keine einzige Aktualisierung nach der ersten Unterbrechung.
Vier Fälle erreichen trotzdem die Reaktionsschwelle. Die
Schwellenüberschreitung allein belegt also keinen Lernvorgang.
Ohne Ausfall sowie bei einem einzelnen Ausfall von 120 oder 240
Minuten sind die vier Rohverläufe je Fall bytegleich.

### Leseschlüssel

In `*-summary.csv` sind Treffer, Rückkehrzahlen, Fehlverschiebungen,
ausgebliebene Aktualisierungen und Ereignisse summiert.
`updates`, `factor_changes`, die Zeitanteile und Zeitangaben
bezeichnen Mittelwerte, sofern nicht als Median bezeichnet.
`missing_low` und `missing_very` zählen modellierte Zeitpunkte
während des Ausfalls. Leere Felder bezeichnen nicht anwendbare
oder nicht beobachtete Zeiten. Die Intervallrechnung erfolgt wie
in TA‑01 mit ganzen Profilen als Resampling-Einheit.
Die [Reproduktion](../../Study/README.md) erfordert für die
Kreuzkontrolle der früheren Fälle auch die TA‑06b-Messungen.

## Hovorka 101–108

[4.160 Versuche](transfer-observations.csv.gz) ·
[Quellen und Prüfsummen](transfer-manifest.json) ·
[alle Zeitmuster](transfer-summary.csv) · [16 Bedingungen](transfer-gate.csv)

Zwei tägliche Lücken, festes Profil. Je 16 Läufe, wieder mit
gewichteten Teilstunden gegenüber Neustart. Die endliche Grenze
von 144 Stunden gilt auch bei ausbleibender Erkennung.

| Bedarf | Reaktion bis 72 h | Zeit begrenzt, h | Im Ziel | Unter 70 | Unter 54 | Rettungen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dauerhaft +25 % | 15 / 5 | 31,50 / 102,50 | 86,758 / 84,848 | 0,063 / 0,011 | 0 / 0 | 2 / 0 |
| Dauerhaft −25 % | 16 / 8 | 13,81 / 77,75 | 87,973 / 87,855 | 3,746 / 3,831 | 0,425 / 0,473 | 112 / 117 |

**13 von 16** Punktbedingungen und acht Intervallbedingungen.
Beim Anstieg wächst die Zielzeit um 1,910 Punkte (+0,669 bis +3,302).
Gleichzeitig steigen gemessene und modellierte Zeit unter 70.
Die zwei zusätzlichen Rettungen betreffen beide Startwerte von
Profil 107. Beim Abfall sinkt die gemessene Zeit unter 54 um
0,048 Punkte (−0,089 bis −0,015). Trotz dieser Differenz bleiben
viele modellierte Tiefs. Profil 101 mit Startwert 8102 benötigt in
diesem Versuch 20 simulierte Rettungen in sechs Tagen.

Nach der ersten Lücke aktualisiert der alte Zeitgeber die Schätzung
in keinem der 80 Fälle. Anders als bei simglucose überquert ein Teil
trotzdem die Reaktionsschwelle. Die verschobene Uhrzeit der Lücken
lässt je nach Profil vorab schon unterschiedlich viele Messungen zu.
Die begrenzte Zeit ist deshalb hier besonders wichtig. Für die nur
fünf erkannten Anstiege liegt der Median mit Neustart bei elf Stunden,
für die 15 erkannten mit Teilstunden bei 21 Stunden.

Beim eintägigen Anstieg kehren neun von neun und beim eintägigen
Abfall 16 von 16 Reagierenden in das Ausgangsband zurück, im Mittel
nach 15,33 bzw. 15,75 Stunden. Beim Neustart kehrt keiner der fünf
bzw. acht Reagierenden im Beobachtungszeitraum zurück. Bei stabilem
Bedarf steigt die Zahl anhaltender Fehlverschiebungen von eins auf fünf.

**Regelmäßig einzelne fehlende Werte bleiben problematisch.** Bei
einem fehlenden Takt pro Stunde kommt es auch mit Teilstunden zu
keiner Aktualisierung nach der ersten Unterbrechung. Bei dauerhaft
niedrigerem Bedarf gibt es dann 243 Rettungen und 173 nicht beobachtete
Modellwerte unter 70, davon 23 unter 54. Bei den zwei täglichen
Lücken waren die entsprechenden verdeckten Werte jeweils null.

## Hovorka 201–208

[4.160 Versuche](validation-observations.csv.gz) ·
[Quellen und Prüfsummen](validation-manifest.json) ·
[alle Zeitmuster](validation-summary.csv) · [16 Bedingungen](validation-gate.csv)

Zwei tägliche Lücken. Je acht Läufe pro Richtung und Prüfregel.
Die Hauptauswertung behält das feste Profil bei. Die Angaben
zeigen Teilstunden gegenüber Neustart.

| Bedarf | Reaktion bis 72 h | Zeit begrenzt, h | Im Ziel | Unter 70 | Unter 54 | Rettungen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dauerhaft +25 % | 8 / 1 | 24,00 / 127,25 | 86,141 / 83,895 | 0 / 0 | 0 / 0 | 0 / 0 |
| Dauerhaft −25 % | 8 / 4 | 13,38 / 77,38 | 89,672 / 89,347 | 3,258 / 3,627 | 0,428 / 0,517 | 54 / 62 |

**15 von 16 Bedingungen bei den Punktwerten, 13 bei den
Intervallen.** Bei Abfall sinkt die gemessene Zeit unter 54
um 0,089 Punkte, die modellierte steigt um 0,022 Punkte.
Im Modell waren es 82 gegenüber 79 Fünf-Minuten-Werten. Bei
Profil 207 steigen diese von 23 auf 26, während der Sensor
15 statt 17 meldet. Bei 203 kommt ein Modellwert hinzu, bei
208 fällt einer weg. Die Hauptforderung bleibt damit auch in
dieser Gruppe unerfüllt. Der Unterschied ist klein, die
Fragerichtung wurde aber vorab ohne Toleranz festgelegt.

Mit Teilstunden reagieren sechs von acht auf einen Tagesanstieg
und acht von acht auf einen Tagesabfall. Alle kehren im Mittel
nach 12,17 bzw. 12,38 Stunden ins Ausgangsband zurück. Beim
Neustart kehrt keiner der einen bzw. vier Reagierenden in der
Beobachtungszeit dorthin zurück. Bei stabilem Bedarf ergibt sich
für beide Zeitgeber keine anhaltende Fehlreaktion.

Bei **täglicher Profilprüfung** statt festem Profil ist der
Eingriff des Beobachters eine weitere Einflussgröße. Die Zahl der
Änderungen sinkt bei Anstieg von vier auf zwei, bei Abfall von
neun auf acht. Die Zielzeit steigt um 1,175 bzw. 0,488 Punkte.
Unter 70 und 54 bleibt die gemessene Zeit bei Anstieg null.
Bei Abfall sinkt sie unter 70 von 3,369 auf 2,800 % und unter
54 von 0,259 auf 0,207 %. Diese Gegenprobe ersetzt die
Vorabprüfung bei festem Profil nicht.

## Bilanz über die drei Modellgruppen

Alle 16.640 Verläufe sind vollständig. In jeder Gruppe gibt
es bei beiden dauerhaften Richtungen mehr Bestätigungen bis
Stunde 72 und im Mittel kürzere begrenzte Reaktionszeiten.
**Keine der Gruppen besteht alle 16 Kriterien.** Bei 003–010
und 101–108 gibt es zudem mehr Fehlreaktionen bei stabilem
Bedarf. Ein Gewinn an Lerngeschwindigkeit rechtfertigt daher
keinen generellen Wechsel des Zeitgebers. Die unveränderten
Kontrollverfahren bleiben verfügbar.
