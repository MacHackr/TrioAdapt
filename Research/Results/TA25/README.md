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
