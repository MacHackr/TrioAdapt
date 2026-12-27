# TA‑09b · Die Grenze der Vorausplanung

Die [Herleitung und Festlegung](../../../Study/REVIEW_BOUND.md)
folgt aus der künstlichen Tagesprüfung. Es geht um alle noch
zulässigen Ergänzungen eines Messprotokolls. Auch eine extrem
unwahrscheinliche Folge bleibt eine zulässige Ergänzung.
Es wird keine biologische Veränderungsgeschwindigkeit vorausgesetzt.

## Kontrolle durch Aufzählung

In jeder der vier Restlängen genügt eine endliche Menge
gleichwertiger Zählstände. Vorher schon mindestens zwölf Messungen
unter 70, drei unter 54 oder 73 über 180 zu haben, ist für alle
möglichen weiteren Eingaben in der entsprechenden Prüfung
gleichbedeutend mit exakt diesem Zählstand. Alle übrigen
Schwellenentscheidungen bleiben auch bei dieser Begrenzung
erhalten. Als kleinste gültige Abdeckung sind 260 von 288
Messungen erforderlich. Erfasst sind alle möglicherweise
ausreichenden Abdeckungen sowie die angrenzende unzureichende
Stufe, unterhalb derer keine Änderung mehr möglich ist.

| Unbekannte Werte | Vorlauf | Frühere Zählstände | Verschiedene Enden je Stand | Geprüfte Kombinationen |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 min | 102.120 | 1 | 102.120 |
| 1 | 5 min | 102.120 | 5 | 510.600 |
| 2 | 10 min | 102.120 | 15 | 1.531.800 |
| 3 | 15 min | 102.120 | 35 | 3.574.200 |

Berücksichtigt sind Ausfälle und die vier möglichen Messbereiche
unter 54, 54–69, 70–180 und über 180. Die Reihenfolge spielt
für den Beobachter keine Rolle. Die Vereinigung aller möglichen
Änderungen stimmt in allen Fällen mit der Formel überein. Bei
Sperre sind keine Änderungen zulässig. Die Zahlen beschreiben
[die rechnerische Abdeckung](bound.json), keine Häufigkeiten im
Alltag oder im Modell.

## Frühe Priorisierung

Die [ursprünglichen Gruppen](../Training/groups.csv) ergeben
zusammen 185 Gruppen für Erhöhungen und 204 für Senkungen.
Platz 9 und Platz 10 liefern −402.398.903 und −675.523.009
in der Ganzzahlrechnung. Diese Grenzen dienen ausschließlich
dem Sechsstundenvorlauf der Folgeuntersuchung. Die spätere
Kontrolle auf eine noch mögliche Änderung bleibt verpflichtend.
Die Entscheidung des [ursprünglichen Verfahrens](../README.md)
bleibt unverändert.

```bash
OPENBLAS_NUM_THREADS=1 python3 Research/Study/review_bound.py
python3 -m unittest discover -s Research/Study -p test_review_bound.py
```

Der erste Befehl überprüft auch die Quellstände, den Prüfvermerk
der Swift-Übertragung und die [neuen Grenzwerte](../../../../Trio/Sources/APS/TrioAdapt/Generated/ReviewPriority.swift).
Für eine erstmalige Erzeugung dient `--write`.

## Vorlauf und Gesamttermine auf 301–308

[160 neue Verläufe](coordination-trials.csv) mit
[800 Prüftagen](coordination-events.csv) und
[1.540 gepaarten Kennzahlen](coordination-schedules.csv)
einschließlich der fünf ursprünglichen Kontrollen.
Zu jedem Verfahren gehören acht Profile je Zeile, 40 mögliche
Termine. Die letzte Spalte zählt die unverändert übernommenen
Profiländerungen, die anderen Spalten zählen Einladungen.

| Regler und Verlauf | Entsperrt | Früh geplant | Kurz ergänzt | Nur 10 min | Änderungen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gedächtnis, Anstieg | 35 | 18 | 0 | 6 | 6 |
| Gedächtnis, Abfall | 33 | 23 | 0 | 11 | 8 |
| Gedächtnis, Tagesanstieg | 36 | 16 | 0 | 5 | 4 |
| Gedächtnis, Tagesabfall | 33 | 18 | 0 | 9 | 7 |
| Gedächtnis, stabil | 37 | 16 | 0 | 5 | 4 |
| Kombination, Anstieg | 35 | 18 | 0 | 6 | 6 |
| Kombination, Abfall | 32 | 25 | 0 | 11 | 11 |
| Kombination, Tagesanstieg | 36 | 19 | 0 | 6 | 5 |
| Kombination, Tagesabfall | 30 | 17 | 0 | 10 | 10 |
| Kombination, stabil | 37 | 19 | 0 | 6 | 4 |

In allen 160 Verläufen ergab sich nach Wiederherstellung der fünf
Prüfmarken exakt die jeweilige tägliche Datei. **Alle Änderungen
blieben erhalten.** Messwerte, Rettungen und der Glukoseverlauf
lassen sich hier also durch die Terminwahl selbst nicht verbessern.

Bei dauerhaft steigendem Bedarf plant der Hybrid mit Gedächtnis
im Mittel 2,125 Termine weniger als die Sperrregel (Profilintervall
−3,500 bis −0,875), bei sinkendem 1,250 weniger (−2,500 bis −0,375).
Gegenüber der reinen Zehnminutenprüfung kostet der Vorlauf in
beiden Richtungen je zwölf zusätzliche Termine über acht Verläufe.
Der Hybrid benötigt in dieser Gruppe keinen kurzfristigen Zusatz,
während alle Termine der späten Regel kurzfristig entstehen.
Der Unterschied an kurzfristigen Terminen beim Anstieg ist
−0,750 pro Verlauf mit einem [Intervall](coordination-schedules.json)
bis genau null. Der vorab geforderte Rückgang beider Kennzahlen
ist als Punktwert für beide Richtungen erfüllt, im Intervall nur
beim Abfall.

Beispiel Profil 308, Abfall. Beide Regler haben je zwei Änderungen.
Der Hybrid plant vier Prüfungen, zwei davon ohne Änderung.
Die reine Schranke führt zu zwei kurzfristigen Prüfungen. Daraus
lässt sich keine persönliche Präferenz für den einen oder anderen
Aufwand ableiten. Ob ein früher geplanter leerer Termin erträglicher
wäre als eine kurzfristige Prüfung, wurde nicht gemessen.

## Gegenbeispiel zur frühen Prognose

Auf den Profilen [101–108](transfer-trials.csv) und
[201–208](validation-trials.csv) ergeben sich weitere 480
geschlossene Versuche. Alle erhalten nach Kontrolle der fünf
Ereignisfelder den exakten Hash des täglichen Verlaufs.

Die [zwei kurzfristig ergänzten Prüfungen](transfer-events.csv)
des Hybrids auf 101–108 betreffen dieselbe frühe Geschichte der
Kombination. Profil 101, Startwert 8101, erster Auswertungstag.
Dauerhafter und eintägiger Rückgang sind bis zum Tagesende identisch.
Es handelt sich um **einen** Verlauf in zwei Szenarien.

| Bekannte 5-Minuten-Werte | Minimum | Unter 70 | Unter 54 | Über 180 |
| ---: | ---: | ---: | ---: | ---: |
| 216 nach 18 Stunden | 81 | 0 | 0 | 2 |
| 286, zehn Minuten offen | 51 | 16 | 1 | 18 |
| 288, Tag vollständig | 51 | 16 | 1 | 18 |

Bei der Vorhersage erreichen beide Rangwerte ihre Schwelle nicht.
Am letzten Kontrollpunkt ist eine Senkung der Profileinstellung
bereits unvermeidbar. Die spätere Einladung stellt die Teilnahme
der Modellregel sicher. Ausschließlich dieser Modellfall zeigt,
wie ein bei der Vorplanung fehlender Anlass nachträglich erfasst
werden kann. Dasselbe Verhalten in zwei Szenarien ist kein zweiter
unabhängiger Beleg. Für die Gruppe [201–208](validation-events.csv)
war keine kurzfristige Ergänzung des Hybrids erforderlich.

[Genauer Tagesverlauf](short.json) ·
[Rekonstruktion aus beiden lokalen Rohverläufen](../../../Study/timing_example.py)
mit `python3 Research/Study/timing_example.py`.

## Viele Einladungen ohne Änderung auf 003–010

[640 zusätzliche Verläufe](primary-trials.csv) ·
[3.200 Prüfereignisse](primary-events.csv) ·
[Vergleiche](primary-schedules.csv) · [Kriterien](primary-schedules.json)

Regler mit Gedächtnis. Jede Zeile umfasst 160 mögliche Termine
auf 32 Verläufen. Der Hybrid plant hier alle seine Einladungen
früh. Es gibt keine nachträgliche Ergänzung.

| Bedarf | Nur Sperre | Hybrid | Davon leer | Nur 10 min | Änderungen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Anstieg | 156 | 117 | 113 | 4 | 4 |
| Abfall | 154 | 89 | 83 | 6 | 6 |
| Tagesanstieg | 156 | 100 | 96 | 4 | 4 |
| Tagesabfall | 158 | 94 | 92 | 4 | 2 |
| Stabil | 160 | 105 | 105 | 0 | 0 |

Die festgelegten beiden Terminbedingungen treffen je dauerhaftem
Wechsel für beide Regler nach den Punktwerten zu. Beim Gedächtnis
liegt der Unterschied gegenüber der offenen Sperre bei −1,219
(Intervall −1,750 bis −0,656) bzw. −2,031 (−2,781 bis −1,281)
Terminen pro Fall. Gegenüber der reinen Schranke kostet der frühe
Vorlauf dabei im Mittel 3,531 bzw. 2,594 zusätzliche Termine.
Wegen der geringen Zahl kurzfristiger Termine in der Vergleichsgruppe
schließt das Intervall ihrer Verringerung in beiden Richtungen null
ein. Gerade bei stabilem Bedarf zeigt die hohe Zahl leerer Termine
die geringe Trennschärfe der frühen Prognose in dieser Modellfamilie.

## Früh planen oder erst zehn Minuten vorher entscheiden

Für [101–108](transfer-schedules.json) und [201–208](validation-schedules.json)
bleiben in allen Vergleichen die Tagesverläufe und Änderungen der
täglichen Prüfung erhalten. Die Tabelle gilt für den Regler mit
Mahlzeitengedächtnis. In diesen vier Zeilen waren sämtliche
hybriden Termine schon sechs Stunden im Voraus bekannt.

| Profile und Bedarf | Sperre | Hybrid | Nur 10 min | Mehr Termine für Vorlauf | Änderungen |
| --- | ---: | ---: | ---: | ---: | ---: |
| 101–108 Anstieg | 71 | 40 | 11 | 29 | 11 |
| 101–108 Abfall | 72 | 44 | 11 | 33 | 10 |
| 201–208 Anstieg | 38 | 19 | 2 | 17 | 2 |
| 201–208 Abfall | 37 | 19 | 6 | 13 | 5 |

Die beiden Zielgrößen sind weniger Termine als bei der einfachen
Sperre und weniger kurzfristige Termine als bei der reinen
Schranke. Bei 101–108 schließen die Profilintervalle in beiden
Richtungen und für beide Regler null aus. Bei 201–208 trifft das
nur für den Abfall zu. Für den Anstieg reicht das Intervall der
eingesparten kurzfristigen Termine von null bis 0,75 je Fall.

Beim Regler ohne Mahlzeitengedächtnis zeigt sich auf 101–108
auch die Grenze der frühen Entscheidung. Bei dauerhaftem Abfall
entstehen 46 frühe Termine und eine späte Ergänzung. 18 Änderungen
waren früh erfasst, die 19. brauchte den späten Termin. Der
[zugehörige Verlauf](short.json) erscheint bei dauerhaftem und
eintägigem Abfall am ersten Tag zweimal, da beide Anfänge gleich
sind. Die reine Schranke benötigt hier 23 Termine bei dauerhaftem
Abfall. Aus den eingesparten Terminen gegenüber einer täglichen
Prüfung lässt sich kein Rückgang der tatsächlichen Änderungen
durch die Zeitplanung ableiten.

### Originalvergleich auf 003–010

Der hybride Zeitplan verwendet beim Anstieg 117 und beim
Abfall 90 Termine für die Kombination. Mit Gedächtnis sind es
117 und 89. In diesen vier Gruppen wird kein kurzfristiger
Zusatztermin benötigt. Das tägliche Trio bietet jeweils 160
Termine an. Die Änderungen und Verläufe der beiden getesteten
Regler bleiben gegenüber ihrer täglichen Prüfung erhalten.

Beide Regler bestehen die Punktbedingungen gegenüber Trio
nur beim dauerhaften Anstieg. Beim Abfall verfehlen sie die
Zielzeit um 0,432 bzw. 0,720 Prozentpunkte. Für die
[gleiche Frist bei beiden Reglern](../../TA18/README.md)
muss auch Trio dieselbe Gelegenheit zur Absage erhalten.
[Schätzungen](primary-trio.csv) ·
[Bedingungen](primary-trio.json)

### Profile 301–308 gegenüber dem täglich geprüften Trio

Mit Gedächtnis bleiben beim dauerhaften Anstieg 18 und beim Abfall
23 von je 40 Terminen im hybriden Plan. Ohne Gedächtnis sind es
18 und 25. Kein kurzer Zusatztermin in diesen vier Gruppen.
Die Zahl der tatsächlichen Änderungen entspricht dem täglichen
Versuch des jeweiligen Reglers. Beim Anstieg bleibt daher auch die
höhere Zeit unter 70 mg/dl (+0,043 Prozentpunkte) in beiden Armen
erhalten. Ohne Gedächtnis verfehlt der Abfall zusätzlich die
Zielzeitvorgabe. Beim Vergleich der Zahl der Termine mit Trio ist
die [identische Vorprüfung](../../TA18/README.md) entscheidend.
[Schätzungen](coordination-trio.csv) ·
[Bedingungen](coordination-trio.json)

### Profile 201–208 gegenüber dem täglich geprüften Trio

Der hybride Zeitplan lässt über alle fünf Szenarien 88 der
200 möglichen Termine für die Kombination und 87 für das
Gedächtnis übrig. Kein kurzfristiger Zusatztermin. Davon
entfallen 19 bzw. 19 Termine auf dauerhaften Anstieg, 20 bzw.
19 auf dauerhaften Rückgang. Die 18 bzw. 14 ausgeführten
Änderungen und die Unterschiede der Glukosezeiten bleiben im
Vergleich zur [früheren Vorprüfung](../README.md) erhalten.
Der Referenz sind hier noch alle 200 Termine mit 19 Änderungen
zugeordnet. Die [gemeinsame Frist](../../TA18/README.md)
trennt die Wirkung der Vorprüfung vom Reglerunterschied.

[Schätzungen](validation-trio.csv) ·
[Prüfergebnis](validation-trio.json)

## Zweites Modell mit dem früheren Termin und der späten Ergänzung

Für 101–108 meldet der Hybrid 190 Termine für die Kombination,
davon zwei kurzfristig, und 189 für das Gedächtnis, alle mit Vorlauf.
Die unveränderte Referenz wird an allen 400 Terminen geprüft.
Die Zahl der tatsächlichen Änderungen bleibt mit 63 bzw. 48 gegenüber
67 dieselbe wie bei der früheren Vorprüfung. Ein Teil des scheinbaren
Gewinns an freien Terminen ergibt sich aus der unterschiedlichen
Behandlung der Referenz. Die [gemeinsame Frist](../../TA18/README.md)
prüft diesen Einwand direkt.
[Paare](transfer-trio.csv) · [Kriterien](transfer-trio.json)
