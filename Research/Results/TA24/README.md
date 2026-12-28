# TA‑24 · Gleiche Zielzeit, andere Minuten?

[Versuchsplan](../../Study/CLOCK_OVERLAP.md) ·
[Tabellen und Prüfung](../../Study/CLOCK_OVERLAP_RUN.md) ·
[Tiefphasen und Modellplasma](../Exposure/README.md)

Zwei Regler können gleich lange im Zielbereich liegen und dabei
zu verschiedenen Zeitpunkten außerhalb des Bereichs sein. Wir
vergleichen ihre virtuellen Verläufe zur selben Modellminute
und zählen, wann genau einer der beiden im jeweiligen Bereich ist.

Die Angaben in den folgenden Tabellen sind **Minuten pro Paar**
im angegebenen Zeitraum. Die Dateien daneben enthalten die genauen
ganzzahligen Summen. Alle Vergleiche verwenden dieselben äußeren
Reize. Folgen früherer Entscheidungen können in beiden Welten
unterschiedlich sein. Das ist eine nachträgliche Beschreibung der
Simulation und keine weitere Prüfung eines klinischen Nutzens.

## Kombination bei 201–208

[Gruppen](validation-groups.csv) · [Paare](validation-pairs.csv) ·
[Lernkurven](validation-learner.json.gz) · [Prüfsummen](validation.json)

Bei dauerhaftem Rückgang und täglicher Prüfgelegenheit liegt die
Kombination laut Sensor im Mittel 9,375 Minuten weniger unter 70 mg/dl.
In **fünf von acht Paaren** gibt es jedoch sowohl Zeitabschnitte,
die nur mit der Kombination niedrig sind, als auch andere, die nur
mit Trio niedrig sind. Im Plasma liegt die Kombination im Mittel
15,625 Minuten länger unter 70. Hier sind ebenfalls fünf der acht
Paare in beiden Richtungen betroffen.

| Sechs Tage mit Rückgang | Nur Trio | Nur Kombination | Beide | Differenz |
|---|---:|---:|---:|---:|
| Zielbereich, Sensor | 210,625 | 141,25 | 7.558,125 | −69,375 |
| Zielbereich, Plasma | 230,625 | 123,125 | 7.538,125 | −107,5 |
| Unter 70, Sensor | 72,5 | 63,125 | 156,25 | −9,375 |
| Unter 70, Plasma | 54,375 | 70 | 164,375 | +15,625 |

Im [Beispiel 202 / 9101](../Exposure/README.md) mit denselben
Bedingungen betragen die niedrigen Sensorzeiten nur mit Trio
95 Minuten, nur mit der Kombination 70 und gemeinsam 145.
Im Modellplasma sind es 20, 150 und 125 Minuten. So entstehen beim
selben Paar −25 Minuten laut Sensor und +130 Minuten im Modell.
Auch das Vorzeichen der Zielzeit dreht sich von +105 auf −75.
Das Modellplasma ist ein zusätzliches Signal der Simulation.

## Mahlzeitengedächtnis bei 301–308

[Gruppen](coordination-groups.csv) · [Paare](coordination-pairs.csv) ·
[Lernkurven](coordination-learner.json.gz) · [Prüfsummen](coordination.json)

**3,75 Minuten mehr Zielzeit in sechs Tagen** stehen bei
dauerhaftem Minderbedarf mit täglicher Prüfung **543,75 Minuten
unterschiedlicher Zuordnung zum Zielbereich** gegenüber. Alle acht
Paare enthalten Abschnitte mit Vorteil für die eine und andere
Abschnitte mit Vorteil für die andere Seite. Schon der Tagesvergleich
wechselt die Richtung. Am ersten Tag sind es im Mittel +39,375,
am vierten −29,375 Minuten im Sensorziel.

| Sechs Tage mit Rückgang | Nur Trio | Nur Gedächtnis | Beide | Differenz |
|---|---:|---:|---:|---:|
| Zielbereich, Sensor | 270 | 273,75 | 7.352,5 | +3,75 |
| Zielbereich, Plasma | 267,5 | 286,875 | 7.303,75 | +19,375 |
| Unter 70, Sensor | 208,125 | 83,125 | 91,875 | −125 |
| Unter 70, Plasma | 217,5 | 73,125 | 83,75 | −144,375 |

Für Profil 308 fällt der Einzelvergleich anders aus. An
475 Sensorminuten liegt allein Trio im Ziel, an 135 allein das
Gedächtnis. An 250 Minuten ist nur das Gedächtnis unter 70,
an 55 nur Trio. Im Modellplasma betragen die entsprechenden
niedrigen Zeiten 245 und 25 Minuten. Diese Ergebnisse gehören
zum [Modellvergleich TA‑07](../TA07/README.md).

## Erster Entwurf in der Hauptgruppe

[Gruppen](primary-groups.csv) · [Paare](primary-pairs.csv) ·
[Lernkurven](primary-learner.json.gz) · [Prüfsummen](primary.json)

**Bei dauerhaftem Minderbedarf und täglicher Prüfgelegenheit**
verliert der erste Entwurf netto knapp 13 Minuten Sensorzielzeit
in sechs Tagen. Dahinter stehen rund 119 Minuten, an denen die
beiden Verfahren nicht gleichzeitig im Ziel sind. Bei 16 der 32
Paare kommen im einzelnen Verlauf **beide** Richtungen vor.
Mit Mehrbedarf trifft das sogar auf 25 von 32 Paaren zu.

| Sensor im Ziel | Nur Trio | Nur erster Entwurf | Beide | Differenz |
|---|---:|---:|---:|---:|
| Anstieg, fest | 70,94 | 176,88 | 7.762,66 | +105,94 |
| Anstieg, täglich | 72,19 | 176,25 | 7.809,38 | +104,06 |
| Rückgang, fest | 81,56 | 57,81 | 8.441,09 | −23,75 |
| Rückgang, täglich | 66,09 | 53,28 | 8.450,78 | −12,81 |
| Erster Folgetag nach kurzem Rückgang, täglich | 64,06 | 10,78 | 1.319,53 | −53,28 |

Die letzte Zeile umfasst 24 Stunden, die anderen je sechs Tage.
Alle Zeilen verwenden 32 gleich gewichtete Paare. Minuten auf zwei
Stellen gerundet. Bei einem dauerhaften Rückgang tragen mehr
hohe Werte zum Verlust bei. Die Tabelle zeigt das direkt für die
tägliche Prüfregel. Jede Zelle beschreibt dieselbe Modellminute
in beiden Welten.

| Trio ↓ / erster Entwurf → | Unter 54 | 54 bis unter 70 | 70 bis 180 | Über 180 |
|---|---:|---:|---:|---:|
| Unter 54 | 1,41 | 1,88 | 0 | 0 |
| 54 bis unter 70 | 0,47 | 24,69 | 39,06 | 0 |
| 70 bis 180 | 0,31 | 13,91 | 8.450,78 | 51,88 |
| Über 180 | 0 | 0 | 14,22 | 41,41 |

Die Zeit unter 70 sinkt im Mittel um **24,84 Minuten**. Die Zeit
über 180 steigt um **37,66 Minuten**. Zusammen ergeben sie mit
umgekehrtem Vorzeichen die verlorene Zielzeit. Alle 39,06 Minuten,
die nur mit Trio unter 70 liegen, sind beim anderen Regler im Ziel.
Umgekehrt gibt es 14,22 Minuten unter 70 nur mit dem ersten Entwurf.
An 51,88 Minuten ist Trio im Ziel, der Entwurf über 180.

Am ersten Tag nach Ende des kurzen Rückgangs ist die hohe Zeit
mit täglicher Prüfung um **55,94 Minuten** länger und die
niedrige Zeit um 2,66 Minuten kürzer. Im Modellplasma ist an diesem
Tag die Zeit unter 70 im Mittel gleich. Trotzdem sind je Seite
3,125 Minuten nur in einer der beiden Simulationen niedrig.
Diese Aufteilung erklärt die [ursprünglichen Anteile](../Analysis/README.md)
rechnerisch. Sie identifiziert keine einzelne verantwortliche
Entscheidung.

## Einzelfall 401 mit hohem Startprofil und sinkendem Bedarf

[Gruppen](offset-groups.csv) · [Paare](offset-pairs.csv) ·
[Lernkurven](offset-learner.json.gz) · [Prüfsummen](offset.json)

Bei täglicher Profilprüfung und Startwert 9302 stimmen im
Sensor 100 Minuten unter 70 mg/dl zeitlich überein. 35 Minuten
treten nur bei Trio auf, **355 nur beim Wechselfilter**. Im
Modellplasma sind es 70 gemeinsame, 70 nur bei Trio und 610
nur beim Wechselfilter. Aus 320 zusätzlichen niedrigen
Sensorminuten werden 540 zusätzliche niedrige Modellminuten.

| Zielzeit in Minuten | Nur bei Trio | Nur beim Wechselfilter | Bei beiden | Differenz |
|---|---:|---:|---:|---:|
| Sensor | 465 | 210 | 6.235 | −255 |
| Modellplasma | 725 | 250 | 6.015 | −475 |

Diese Bilanz betrifft den Einzelfall mit dem größten Anstieg
niedriger Sensorminuten unter den vier Profilen dieser Startlage.
Über alle vier ist die Sensorzielzeit im Mittel 77,5 Minuten
kürzer. Bei 15 % zu niedrigem Startprofil beträgt der mittlere
Verlust 28,75 Minuten.

## Zweites Modell · Was hinter 159 verlorenen Zielminuten liegt

[Gruppen](transfer-groups.csv) · [Paare](transfer-pairs.csv) ·
[Lernkurven](transfer-learner.json.gz) · [Prüfsummen](transfer.json)

Bei sinkendem Bedarf unter täglicher Prüfung verliert der erste
Entwurf im Schnitt 159,06 Minuten Zielzeit je sechstägigem Verlauf.
Die folgende Aufteilung vergleicht dieselben Uhrzeiten beider
Verfahren in 16 Paaren. Angaben in Minuten pro Fall.

| Bereich | Nur Trio | Nur erster Entwurf | Beide | Differenz |
|---|---:|---:|---:|---:|
| Zielbereich am Sensor | 327,50 | 168,44 | 7.350,94 | −159,06 |
| Unter 70 am Sensor | 94,69 | 192,50 | 145,63 | +97,81 |
| Unter 54 am Sensor | 16,88 | 24,38 | 10,94 | +7,50 |
| Zielbereich im Modell | 312,19 | 153,44 | 7.366,25 | −158,75 |
| Unter 70 im Modell | 79,06 | 166,88 | 118,44 | +87,81 |

In 14 der 16 Paare gibt es Sensorzeiten im Zielbereich, die nur
Trio erreicht, und andere, die nur der erste Entwurf erreicht.
Beim Anstieg gewinnt der erste Entwurf netto 45 Zielminuten.
Gleichzeitig kommen 30 Minuten unter 70 hinzu. Der Vergleich
zählt Zeitpunkte zweier Simulationen mit gleichen äußeren Reizen.
Er zeigt keine kausale Zuordnung einzelner Folgen zu Eingriffen.

## Gleicher Kalender für die Profile 201 bis 208

[Gruppen](cadence-groups.csv) · [Paare](cadence-pairs.csv) ·
[Lernkurven](cadence-learner.json.gz) · [Prüfsummen](cadence.json)

Beide Verfahren haben zwei Prüftermine. Im dauerhaften Anstieg liegt
die Kombination je Verlauf im Mittel für 232,5 Minuten allein im
Sensorziel und Trio für 50 Minuten allein im Ziel. Im Saldo sind das
182,5 zusätzliche Zielminuten. Im Modell beträgt der Saldo 178,125 Minuten.

Nach einem dauerhaften Rückgang kehrt sich das Verhältnis um. In
230,625 Minuten erreicht nur Trio das Sensorziel, in 145,625 Minuten
nur die Kombination. Damit fehlen der Kombination **85 Minuten**.
Gleichzeitig verbringt sie 42,5 Minuten weniger unter 70 mg/dl.
In 99,375 Minuten ist nur Trio unter 70, in 56,875 Minuten nur die
Kombination. Fünf der acht Paare weisen beide Arten der Abweichung
auf. Die Modellwerte ergeben 89,375 Zielminuten weniger und 43,125
Minuten weniger unter 70. Angaben je Fall über sechs Tage.

## Störungen · Dieselben Uhren bei unterschiedlicher Beobachtbarkeit

[Gruppen](stress-groups.csv) · [Paare](stress-pairs.csv) ·
[Lernkurven](stress-learner.json.gz) · [Prüfsummen](stress.json)

Beim Druck auf den simulierten Sensor liegt im Mittel pro Verlauf
32,50 Minuten nur das Original unter 54 und 0,94 Minuten nur der
erste Entwurf. Weitere 32,50 Minuten betrifft das beide Sensoren
gleichzeitig. Im Modell unterschreitet **keiner** der beiden Verläufe
diese Grenze. Die Differenz von −31,56 Minuten im Sensor sagt in
diesem Versuch daher nichts über einen Rückgang entsprechend tiefer
Modellwerte aus.

Beim Ausfall fehlt je Verlauf ein ganzer Tag Sensorwerte. Der
Zeitvergleich beider Sensoren ergibt 7,50 Minuten weniger im Ziel
für den ersten Entwurf. Das entspricht −0,104 Punkten bezogen auf
7.200 beobachtete Minuten. Im Modell sind es 8,44 Minuten weniger
bei vollständigen 8.640 Minuten.

Beim Rückgang um 40 % betreffen im Mittel 140,31 Minuten unter
70 nur Trio und 43,44 Minuten nur den ersten Entwurf. In elf von
16 Paaren treten **beide** Richtungen auf. Die Bilanz von −96,88
Minuten beschreibt den Mittelwert über die gesamte Gruppe.
