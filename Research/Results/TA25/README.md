# TA‑25 · Was trägt das Lernen bei einem Bedarfswechsel bei?

[Festlegung](../../Study/LEARNING_CONTRAST.md) ·
[Dateien und Prüfung](../../Study/LEARNING_CONTRAST_RUN.md) ·
[Ursprünglicher Vergleich](../Analysis/README.md)

Wir vergleichen den ersten Entwurf mit und ohne Nachlernen und
das ursprüngliche Trio v1.1.0. Der **direkte Unterschied** betrifft
ein bestimmtes Szenario. Davon ziehen wir den Unterschied ab, der
mit den gleichen Mahlzeiten und Messstörungen bei **konstantem
Bedarf** auftritt. Das ergibt den **zusätzlichen Unterschied beim
Wechsel**. Dabei hat jeder Regler seine eigene virtuelle Pumpe
und seine eigenen Rückmeldungen.

Die Rechnungen sind nachträglich und beschreibend. Der zusätzliche
Unterschied zeigt, wie stark sich der Abstand der Verfahren mit
dem Bedarf verändert. Ob ein Regler im Szenario selbst besser
abschneidet, entscheidet der direkte Vergleich.

## Erster Entwurf in der Hauptgruppe

[Gruppen](primary-groups.csv) · [Profile](primary-profiles.csv) ·
[Fälle](primary-cases.csv) · [Prüfsummen](primary.json)

**Drei Änderungen weniger als bei Trio. Dieser Abstand besteht
bereits bei konstantem Bedarf.** Bei täglicher Prüfgelegenheit ist
er für beide dauerhaften Richtungen gleich groß wie bei konstantem
Bedarf. Der zusätzliche Abstand beim Wechsel beträgt in der Summe
jeweils null. Das bedeutet weder, dass die einzelnen Profile gleich
reagieren, noch, dass das Lernen im neuen Regler wirkungslos ist.

| Verlauf | Mit Lernen | Ohne Nachlernen | Trio | Mit Lernen minus Trio | Davon zusätzlich zum konstanten Abstand |
|---|---:|---:|---:|---:|---:|
| Konstant | 0 | 1 | 3 | −3 | Bezug |
| Anstieg | 5 | 11 | 8 | −3 | 0 |
| Rückgang | 6 | 13 | 9 | −3 | 0 |
| Ein Tag Anstieg | 7 | 3 | 4 | +3 | +6 |
| Ein Tag Rückgang | 2 | 4 | 4 | −2 | +1 |

Summen über jeweils 32 Verläufe in sechs Tagen. Beim Anstieg
tragen drei Paare zu einem zusätzlichen Rückgang und drei zu
einer zusätzlichen Zunahme gegenüber Trio bei. Beim Rückgang
gibt es je ein solches Paar. Bei Aggregation innerhalb jedes
Profils ist der zusätzliche Abstand beim Rückgang in allen
acht Profilen null. Beim Anstieg reicht die Summe nach Weglassen
eines Profils von −3 bis +3 Änderungen unter den verbleibenden
28 Verläufen.

**Innerhalb des neuen Reglers** spart das Lernen bei Anstieg sechs
und bei Rückgang sieben Änderungen. Davon bleibt nach Abzug
der einen Einsparung bei konstantem Bedarf ein zusätzlicher
Rückgang um fünf bzw. sechs. Die Fassung ohne Nachlernen erfordert
beim Wechsel ihrerseits fünf bzw. sechs zusätzliche Änderungen
gegenüber ihrem konstanten Abstand zu Trio. Die beiden Beiträge
heben sich im Gesamtvergleich exakt auf.

### Wie ändert sich die Zielzeit?

Mittlere Sensorminuten je Paar bei täglicher Prüfung. Jede Zeile
vergleicht den ersten Entwurf **mit und ohne Nachlernen**. Die
ersten beiden Zeilen umfassen sechs Tage, die letzten beiden nur Tag 2.
Der letzte Zahlenwert ist die Differenz der beiden vorherigen.
Für Tag 2 wird auch der konstante Bezug auf diesen Tag begrenzt.

| Szenario | Unterschied im Szenario | Unterschied bei konstantem Bedarf | Zusätzlicher Unterschied |
|---|---:|---:|---:|
| Anstieg | +424,53 | −51,72 | +476,25 |
| Rückgang | +9,38 | −51,72 | +61,09 |
| Ein Tag Anstieg, nur Folgetag | +7,66 | −7,50 | +15,16 |
| Ein Tag Rückgang, nur Folgetag | −49,53 | −7,50 | −42,03 |

Beim Anstieg gewinnt der erste Entwurf mit Lernen gegenüber dem
ohne Nachlernen zusätzlich 476,25 Minuten. Der zusätzliche
Unterschied der Fassung ohne Nachlernen gegenüber Trio ist
−318,75 Minuten. Zusammen ergeben sich +157,50 Minuten.
Mit dem schon bei konstantem Bedarf vorhandenen Abstand von
−53,44 Minuten bleiben gegenüber Trio direkt **+104,06 Minuten**.

Beim Rückgang beträgt der zusätzliche gesamte Abstand +40,63 Minuten.
Damit bleibt der direkte Vergleich **−12,81 Minuten**. Das
Lernen allein bessert den Abstand des neuen Reglers zu Trio,
gleicht ihn hier aber nicht vollständig aus.

Alle acht Profile zeigen bei Anstieg einen positiven zusätzlichen
Lernunterschied in der Zielzeit, bei Rückgang sind es fünf.
Am ersten Tag nach einem kurzen Rückgang fällt dieser Unterschied
in allen acht Profilen negativ aus. In derselben Zeit gibt es
beim Lernvergleich 2,50 Minuten weniger zusätzliche Sensorzeit
unter 70. Bei einem kurzen Anstieg sind es am Folgetag dagegen
2,81 Minuten mehr. Zielzeit und niedrige Zeiten bleiben getrennte
[Endpunkte](../../PROTOCOL.md).

## Erster Entwurf bei 201–208

[Gruppen](validation-groups.csv) · [Profile](validation-profiles.csv) ·
[Fälle](validation-cases.csv) · [Prüfsummen](validation.json)

**Ein negativer zusätzlicher Unterschied kann eine höhere Zahl
von Änderungen verdecken.** Bei täglicher Prüfung und konstantem
Bedarf liegen die beiden Fassungen des ersten Entwurfs je sechs
Änderungen über Trio. Bei Anstieg beträgt der direkte Abstand der
lernenden Fassung nur noch +1, bei Rückgang null. Damit schrumpft
der Abstand um fünf bzw. sechs Änderungen. Eine direkte Einsparung
gegenüber Trio ist in keiner dauerhaften Richtung erreicht.

| Verlauf | Mit Lernen | Ohne Nachlernen | Trio | Mit Lernen minus Trio | Davon zusätzlich zum konstanten Abstand |
|---|---:|---:|---:|---:|---:|
| Konstant | 7 | 7 | 1 | +6 | Bezug |
| Anstieg | 3 | 4 | 2 | +1 | −5 |
| Rückgang | 9 | 14 | 9 | 0 | −6 |
| Ein Tag Anstieg | 5 | 8 | 2 | +3 | −3 |
| Ein Tag Rückgang | 5 | 8 | 5 | 0 | −6 |

Je acht Fälle. Für die **Sensorzeit unter 70** bei dauerhaftem
Rückgang fällt der zusätzliche Unterschied mit gegenüber ohne
Nachlernen bei allen acht Profilen negativ aus. Im Mittel sind
es −131,25 Minuten pro Sechstagesverlauf. Der konstante Abstand
innerhalb des neuen Reglers beträgt −16,25 Minuten. Der direkte
Unterschied mit gegenüber ohne Nachlernen ist damit −147,50.
Dennoch verbringen diese Fälle mit dem ersten Lernregler im Mittel
**89,375 Minuten länger unter 70 als mit Trio**, denn die Fassung
ohne Nachlernen liegt 236,875 Minuten über Trio.

Am ersten Folgetag nach kurzem Rückgang erreicht der zusätzliche
Zielzeitunterschied mit gegenüber ohne Nachlernen −2,50 Minuten.
Fünf Profile zeigen einen Rückgang, eines Gleichstand und zwei
einen Anstieg. Nach Weglassen eines einzelnen Profils reicht der
Mittelwert der anderen sieben von −29,29 bis +12,14 Minuten.
Die [Kombination von TA‑04](../TA04/README.md) ist eine andere
Methode und gehört nicht zu diesem Dreiervergleich.

## Zweites Modell · Besser als der eigene Kontrollregler, schlechter als Trio

[Gruppen](transfer-groups.csv) · [Profile](transfer-profiles.csv) ·
[Fälle](transfer-cases.csv) · [Prüfsummen](transfer.json)

Bei täglich geprüftem Profil sind die Änderungen über jeweils 16
Fälle summiert. Der zusätzliche Lerneffekt zieht den Unterschied
mit und ohne Nachlernen bei konstantem Bedarf vom Unterschied
bei veränderlichem Bedarf ab.

| Verlauf | Mit Lernen | Ohne Lernen | Trio | Zusätzlicher Lerneffekt |
|---|---:|---:|---:|---:|
| Konstant | 9 | 12 | 9 | — |
| Anstieg | 10 | 8 | 12 | +5 |
| Rückgang | 23 | 30 | 20 | −4 |
| Ein Tag Anstieg | 13 | 11 | 10 | +5 |
| Ein Tag Rückgang | 19 | 20 | 16 | +2 |

Bei dauerhaftem Rückgang spart das Lernen sieben Änderungen
gegenüber der ansonsten gleichen Regelung, davon drei schon bei
konstantem Bedarf. Gegenüber Trio bleiben **drei zusätzliche
Änderungen**. Bei Anstieg kehrt sich die Richtung um. Hier braucht
die lernende Version zwei Änderungen mehr als ihre Kontrollversion,
aber zwei weniger als Trio.

Beim Rückgang gewinnt das Lernen je Fall 143,44 Zielminuten gegenüber
der eigenen Kontrolle. Davon entfallen 33,44 auf den Unterschied
bei konstantem Bedarf und 110,00 auf die zusätzliche Differenz.
In allen acht Profilen ist die zusätzliche Differenz positiv.
Trotzdem fehlen gegenüber Trio 159,06 Minuten, denn die Fassung
ohne Lernen liegt bereits 302,50 Minuten zurück. Unter 70 verbessert
das Lernen die zusätzliche Differenz um 146,56 Minuten. Auch hier
bleiben gegenüber Trio 97,81 zusätzliche niedrige Minuten.
