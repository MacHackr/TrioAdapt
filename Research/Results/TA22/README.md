# TA‑22 · Was lernen die beiden Ränder einer Prognose?

Bei sinkendem Bedarf konnte der erste Entwurf gegenüber Trio 1.1.0
die Zeit unter 70 mg/dl verkürzen. Die zusätzliche Zeit über 180
war allerdings länger als diese Einsparung. Der
[Hauptvergleich](../Analysis/README.md) verfehlte deshalb das
gemeinsame Ziel. Dieser Befund ist der Anlass des neuen Versuchs.
Er ist bei der Entwicklung bereits bekannt.

[Rechenweg](../../Study/BANDS.md) · [Vorabplan](../../Study/BANDS_EVALUATION.md) ·
[Reproduktion](../../Study/BANDS_RUN.md) ·
[Swift-Prognose](../../../Trio/Sources/APS/TrioAdapt/Control/ForecastBands.swift) ·
[virtuelle Entscheidung](../../../Trio/Sources/APS/TrioAdapt/Control/BandController.swift)

## Drei verschiedene Fragen

1. **Was wird aus einer heute abgegebenen Vorhersage?** Für jede
   vollständige Beobachtungsreihe lassen sich eine und zweieinhalb
   Stunden später die beiden Grenzen und die Mitte mit der Messung
   vergleichen. Das geschieht auch dann, wenn die Vorhersage keine
   Entscheidung verändert hat. Feste Grenzen auf demselben Verlauf
   zeigen, ob die beweglichen Grenzen besser vorhersagen.
2. **Welche konkrete Entscheidung ändert sich dadurch?** Beide
   Suchvarianten erhalten in jedem Schritt einen Grundvorschlag aus
   TA‑01. Nur die Suche selbst kann diesen Vorschlag in diesem Schritt
   verändern. Eine solche Änderung ist ein Rechenschritt im Modell.
   Sie ist keine manuelle Profiländerung.
3. **Was geschieht mit der Glukose, wenn die Regel über Tage aktiv
   bleibt?** Jetzt entwickeln sich zwei virtuelle Organismen mit
   jeweils eigenen Reaktionen. Für den Beitrag des Lernens zählt
   der Vergleich mit demselben Verfahren bei festen Grenzen. Für
   den Beitrag der gesamten Erweiterung zählt der erste Entwurf.
   Der Vergleich mit Trio bezieht sich separat auf das jeweilige
   Gesamtsystem.

Die neuen Reizfolgen wiederholen bekannte virtuelle Profile. Die
früheren Gruppen sind Vergleichsrechnungen auf bekannten Fällen.
Für die beiden neuen Reihen gibt es keine zusätzliche Originalgruppe.
Die 16 Störungen erlauben nur die Auswertung bei festem Profil.

## Warum die Zählgrenze keine Sicherheitszusage ist

Bei 150 Minuten Verzögerung ist die theoretische Schranke für
die Abweichung der Unterschreitungshäufigkeit vom Ziel
`2234 / (10 × n)`. Dabei bezeichnet n die Zahl der **schon
ausgewerteten** Prognosen in einem Kontext seit dem letzten
Neustart. Bei 100 Prognosen ist die Grenze größer als eins und
sagt über die Häufigkeit nichts Nützliches aus. Selbst bei 1.000
beträgt sie noch 22,34 Prozentpunkte. Für eine Schranke von fünf
Prozentpunkten bräuchte man im ungünstigsten Fall mindestens
4.468 Prognosen in einem Abschnitt. Ein ganzer Versuch hat nur
2.304 Messzeitpunkte vor Abzug aller Verzögerungen und Lücken.

Die Gegenrechnung der Rekursion kontrolliert die Implementierung.
Für die vorliegende Frage zählen die wirklich beobachteten Fehler,
die Glukosezeiten, die Rettungen und die modellierten Änderungen.
Ein besseres Ergebnis in einer dieser Größen ist keine Garantie
für die anderen.

## Technische Kontrolle

Die 20 Pilotfälle der Profile 001 und 002 mit Startwert 101
ergeben 60 geschlossene Läufe. In allen 20 Ausgangsläufen passt
die Prüfsumme der vollständigen Rohdatei zum historischen ersten
Entwurf. In den beiden Erweiterungen wurden 92.160 Entscheidungen
mit dem unabhängigen Rechenweg kontrolliert. Das erneute Lesen des
vollständigen Rohcaches ergab denselben Ergebnisstand.

Von 184.160 ausgesprochenen Prognosen lagen für 182.480 die
jeweils späteren Messwerte vor. Am Ende jeder der 40 Reihen
fehlten die letzten 12 beziehungsweise 30 Rückmeldungen.
Diese 1.680 offenen Prognosen gehen nicht in die Fehlerrechnung
ein. Die zweite Prüfung kommt allein mit den veröffentlichten
Messreihen, Zählern und Prüfsummen aus. Die Pilotgruppe dient
der technischen Kontrolle. Beide Profile waren aus der Entwicklung
bekannt.

[Protokoll und Prüfsummen](pilot.json) ·
[Glukose und Einstellungen](pilot-measurements.csv) ·
[Entscheidungsgründe](pilot-audit.csv) ·
[Prognosen](pilot-cells.csv) ·
[Binärformat der Messreihen](../../Study/BANDS_RUN.md)
