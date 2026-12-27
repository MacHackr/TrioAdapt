# TA‑21 · Welche Schätzung verdient mehr Gewicht?

Fünf Modelle sagen unabhängig voneinander etwas über die
nächste vollständige Stunde voraus. Eines hält seinen Schätzwert
konstant. Vier suchen mit unterschiedlichen Verfahren nach
Änderungen. Ihre Gewichte ändern sich erst, wenn die jeweils
vorhergesagte Stunde vergangen ist. Ein Modell mit früheren
Fehlern kann später wieder an Gewicht gewinnen.

[Herleitung und Grenzen](../../Study/POOLING.md) ·
[Vorher festgelegte Prüfung](../../Study/POOLING_EVALUATION.md) ·
[Reproduktion](../../Study/POOLING_RUN.md) ·
[Swift](../../../Trio/Sources/APS/TrioAdapt/Control/ForecastPool.swift)

## Zwei Fragen mit unterschiedlichen Antworten

1. **Ist die Stundenprognose besser?** Auf dem Verlauf der
   lernenden Mischung werden die jeweils fünf schon ausgegebenen
   Prognosen zusätzlich mit gleichen Gewichten nachgerechnet.
   Die Verlustsumme bezieht sich auf ein aus der Glukosebilanz
   abgeleitetes Hilfsziel. Die mathematische Obergrenze betrifft
   nur dieses Maß auf dieser Beobachtungsfolge.
2. **Ist die Regelung besser?** Dafür laufen beide Verfahren
   unabhängig im Kreis mit ihrem jeweiligen virtuellen Modell.
   Eigene Entscheidungen verändern spätere Glukosewerte. Die
   Zeitanteile und Änderungen werden deshalb nur anhand der
   wirklich entstandenen Verläufe verglichen. Der erste Entwurf
   aus TA‑01 läuft als dritter Arm mit.

## Technische Kontrolle

Die 20 Pilotfälle verwenden die Entwicklungsprofile 001 und 002
mit Startwert 101. Alle 20 Ausgaben des ersten Entwurfs stimmen
bytegenau mit ihren zuvor veröffentlichten Fingerabdrücken überein.
Für die beiden neuen Varianten ließen sich alle 7.632 vollständigen
Stunden mit den vorab geltenden Prognosen und dem jeweiligen
Ergebnis nachrechnen. Die Prüfung umfasst beide Einlauftage.
Die Pilotfälle bleiben von jedem Wirksamkeitsvergleich ausgeschlossen.

[60 Messreihen](pilot-measurements.csv) ·
[Verlust- und Pfadprüfung](pilot-audit.csv) ·
[Stundeneingänge, gzip](pilot-hours.csv.gz) ·
[Quellen und Prüfsummen](pilot.json)

## Neue Reizfolgen für zwei simglucose-Profile

**Die Mischung senkt den Vorhersageverlust geringfügig. Die Zielzeit
sinkt in allen vier dauerhaften Vergleichen.** Bei 16 Fällen je Zelle
sind 9 der 14 Punktbedingungen und 8 der Intervallbedingungen gegenüber
der festen Gleichgewichtung erfüllt. Nur zwei Profile stehen für die
Wiederholungsziehung zur Verfügung.

| Bedarf | Prüfung | Zielzeit Δ | unter 70 Δ | unter 54 Δ | Änderungen | Rettungen |
|---|---|---:|---:|---:|---:|---:|
| steigt | fest | −0,351 | 0 | 0 | – | 0 / 0 |
| steigt | täglich | −0,369 | −0,004 | 0 | 2 / 2 | 0 / 0 |
| sinkt | fest | −0,127 | −0,011 | 0 | – | 9 / 4 |
| sinkt | täglich | −0,141 | −0,004 | 0 | 1 / 2 | 8 / 5 |

Δ in Prozentpunkten, lernend minus gleich gewichtet. Paare jeweils
lernend / gleich. Bei sinkendem Bedarf ist die Plasmazielzeit ebenfalls
niedriger (−0,098 und −0,072 Punkte). Trotz der kürzeren Zeit unter
70 braucht die Simulation mehr virtuelle Rettungen. Gegenüber dem
ersten Entwurf sind nur 4/14 Bedingungen erfüllt. In dieser Gruppe
kommt dieser bei beiden dauerhaften Änderungen ohne Eingriff aus.

Der Schätzer meldet bei festem Profil den Anstieg bis Stunde 24
in beiden Fällen 11/16-mal, bis Stunde 48 jeweils 15/16-mal.
Der Rückgang wird bis Stunde 12 häufiger erkannt (8 statt 3),
nach 24 Stunden in beiden Fällen immer. Beim stabilen Bedarf gibt
es 10 statt 8 Fehlsignale. Am Tag nach dem kurzen Anstieg verliert
die Mischung 0,043 bzw. 0,065 Punkte Zielzeit. Nach dem kurzen
Rückgang sind es zweimal 1,020 Punkte weniger Zielzeit und 0,152
Punkte mehr unter 70. Bis Stunde 24 nach dem Ende kehren 15 statt
16 Schätzungen beim kurzen Rückgang zurück.

Auf den 30.556 vorab prognostizierten Stunden des aktiven Arms
sinkt der Verlust in Summe von 2.238,679 auf 2.232,945.
In 87 von 160 Verläufen fällt er kleiner aus, darunter verschlechtert
sich 25-mal mindestens eine der drei Glukosezeiten. Kein einziger
Fall vereint weniger Verlust, weniger Änderungen und unveränderte
oder bessere Glukosezeiten. Für beide Varianten wurden insgesamt
61.111 Stunden unabhängig geprüft. Diese neuen Reizfolgen stellen
keinen zusätzlichen Vergleich mit Trio dar.

[Messwerte](freshS-measurements.csv) · [Stunden](freshS-hours.csv.gz) ·
[Prüfung](freshS-audit.csv) · [Überschneidung](Analysis/freshS-agreement.csv) ·
[Gleiche Gewichte](Analysis/freshS-pool-vs-equal.csv) ·
[Erster Entwurf](Analysis/freshS-pool-vs-adapt.csv) · [Quellen](freshS.json)
