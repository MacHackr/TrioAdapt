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
