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

## Neue Reizfolgen im ersten Stoffwechselmodell

**Die Grenzen lernen annähernd die gewünschte Häufigkeit von
Überschreitungen. Die Vorhersagen werden nach dem vorab
gewählten Fehlermaß in keinem der 160 Fälle besser.** Bei
identischen Beobachtungen steigt der mittlere Quantilverlust
von 5,440 auf 6,221. Ein Rand kann in der richtigen Häufigkeit
verfehlt werden und trotzdem im Einzelfall weit danebenliegen.

Die Reizfolgen 14101 bis 14108 variieren den Zeitpunkt der
Mahlzeiten. Pro Zeile der klinisch motivierten Messgrößen
stehen 16 künstliche Fälle zur Verfügung. Sie gehören zu nur
zwei bekannten Profilen 001 und 002. In jedem Fall laufen
drei eigenständige virtuelle Regelkreise.

### Vorhersage auf dem Lernverlauf

Die Prozentangaben beziehen sich auf abgeschlossene Vorhersagen.
Die beiden Fehlerwerte vergleichen gelernte und feste Abstände
auf **denselben** Messungen. Eine Meldung umfasst eine angekündigte
Mahlzeit oder eine simulierte Rettung in den letzten zwei Stunden.

| Horizont | Meldung | Messungen | unterhalb | oberhalb | Verlust gelernt | Verlust fest |
|---|---|---:|---:|---:|---:|---:|
| 60 min | nein | 274.826 | 9,85 % | 9,63 % | 3,991 | 3,908 |
| 60 min | ja | 91.504 | 9,43 % | 10,99 % | 6,514 | 6,248 |
| 150 min | nein | 272.499 | 10,27 % | 10,41 % | 8,302 | 6,402 |
| 150 min | ja | 90.861 | 10,34 % | 10,01 % | 6,427 | 6,377 |

Die natürliche Einheit des Fehlers ist mg/dl. Es handelt sich
um den Mittelwert der drei asymmetrischen Verluste pro
abgeschlossener Prognose. Von den 736.620 ausgegebenen Prognosen
des lernenden Arms wurden 729.690 bewertet. Bei 20.199 Ausgaben
war die Reihenfolge der Grenzen verletzt. Die später auswertbaren
Fälle bleiben im Fehlermaß. In 18.775 Rechenschritten verhindert
eine Überkreuzung die Zusatzsuche. Diese zwei Zählungen haben
unterschiedliche Einheiten und Vorbedingungen.

### Eigene Regelkreise mit gelernten und festen Grenzen

| Bedarf | Prüfung | Zielzeit Δ | unter 70 Δ | unter 54 Δ | Änderungen | Rettungen |
|---|---|---:|---:|---:|---:|---:|
| steigt | fest | −0,163 | 0 | 0 | – | 0 / 0 |
| steigt | täglich | −0,137 | 0 | 0 | 1 / 1 | 0 / 0 |
| sinkt | fest | +0,043 | +0,014 | 0 | – | 0 / 0 |
| sinkt | täglich | +0,043 | +0,014 | 0 | 0 / 0 | 0 / 0 |

Δ in Prozentpunkten, gelernt minus fest. Zähler jeweils
gelernt / fest. **8/14 Punktbedingungen** und acht
Intervallbedingungen. Der Zeitverlust beim Anstieg liegt bei
täglicher Prüfung im Profilintervall von −0,275 bis 0 Punkten.
Die Zeit unter 70 beim Abfall nimmt um insgesamt vier
Fünf-Minuten-Werte je Prüfregel zu. In keinem der 160 Fälle
wird eine Änderung eingespart. 48 Fälle zeigen eine
Verschlechterung mindestens einer Glukosezeit. Die zusätzliche
Suche im lernenden Arm verändert dagegen 250.964 der 368.640
virtuellen Grundvorschläge einschließlich Einlauf. Das ist
keine Zählung manueller Eingriffe.

Bei festem Profil erkennen beide Varianten bis Stunde 24 den
Anstieg 10- und den Abfall 15-mal. Bis Stunde 48 treffen alle
16 pro Richtung. Auch bei gleichbleibendem Bedarf gibt es in
beiden Varianten drei Fehlsignale. Unter den erkannten
eintägigen Störungen erreichen innerhalb von 24 Stunden nach
Ende jeweils 8/10 bzw. 11/15 Fälle die Rückkehrschwelle.

Nach dem eintägigen Anstieg nimmt am Folgetag die Zielzeit
um 0,087 bzw. 0,152 Punkte zu, die Zeit unter 70 zugleich
um 0,022 Punkte. Über sechs Tage kommt jeweils eine
Rettung hinzu. Nach dem eintägigen Rückgang sinkt die
Zielzeit am Folgetag um jeweils 0,260 Punkte. Die Zahl der
Änderungen bleibt bei einem bzw. drei Eingriffen pro Gruppe.

Gegenüber dem ersten Entwurf ohne Zusatzsuche erfüllt der
lernende Regler alle zwölf Glukosebedingungen. Die Zielzeit
nimmt beim Anstieg um 0,561 bzw. 0,590 Punkte zu und beim
Abfall um jeweils 0,351 Punkte. Bei den Änderungen bleibt es
bei Gleichstand. Dass die festen Grenzen bereits besser als
die gelernten abschneiden können, begrenzt die Aussage über
den Lernanteil. Für diese neue Reizfolge gibt es keinen Trio-Arm.

[Messwerte](freshS-measurements.csv) · [Prüfung](freshS.json) ·
[Kontexte](Analysis/freshS-forecast.csv) ·
[Suche](Analysis/freshS-search.csv) ·
[Gemeinsame Fälle](Analysis/freshS-agreement.csv) ·
[Feste Grenzen](Analysis/freshS-onlineBand-vs-staticBand.csv) ·
[Erster Entwurf](Analysis/freshS-onlineBand-vs-adapt.csv)

## Neue Reizfolgen für vier Hovorka-Profile

**Bessere Vorhersagen reichen nicht aus.** Bei 901–904 mit
den acht neuen Startwerten sinkt der mittlere Quantilverlust
der lernenden Grenzen auf derselben Messfolge von 16,513 auf
14,196. Bei 256 der 320 Verläufe ist er geringer. Davon
verschlechtert sich in 165 gleichzeitig mindestens eine
Glukosezeit in den beiden eigenen Regelkreisen. Vier verbinden
einen geringeren Verlust mit weniger Änderungen und ohne
schlechtere Glukosezeiten. Die vier Profile waren schon aus
früheren Entwicklungsschritten bekannt.

Bei 150 Minuten Horizont und kürzlich gemeldetem Ereignis
liegen **21,89 %** der späteren Sensorwerte unter der
gelernten Untergrenze und 13,77 % über der Obergrenze.
Die festen Grenzen verfehlen die Ränder auf derselben Folge
in 56,55 bzw. 20,47 %. Die nominellen 10 % pro Rand gelten
nicht automatisch in kurzen, immer wieder unterbrochenen
Abschnitten. Bei 60 Minuten ohne kürzliche Meldung sinkt
der Verlust dagegen nicht (8,10 statt 7,33). In 8.747
Schritten der lernenden Variante schließt schon die Reihenfolge
der Grenzen die weitere Suche aus.

Gegen **feste Abstände** erfüllt die lernende Variante 10/14
Punktbedingungen. Sieben werden vom Intervall gestützt. Bei
dauerhaftem Anstieg sinkt die Zielzeit um 0,566 bzw. 0,588
Prozentpunkte bei festem bzw. täglich geprüftem Profil. Unter
täglicher Prüfung 20 statt 19 Änderungen und 0,002 Punkte
mehr Zeit unter 54. Beim Rückgang steigen die Zielzeiten um
0,369 bzw. 0,195 Punkte, beide niedrigen Zeiten sinken und
zwei Änderungen entfallen (45 statt 47). Nach dem eintägigen
Rückgang sinkt bei täglicher Prüfung am Folgetag die Zielzeit
um 0,206 Punkte und die Zeit unter 70 nimmt um 0,065 Punkte zu.

Gegenüber dem **ersten Entwurf ohne Zusatzsuche** gelten nur
**2/14** Punktbedingungen. Bei täglicher Prüfung geht in beiden
Richtungen Zielzeit verloren (−0,902 bzw. −0,644 Punkte), die
Zeit unter 70 steigt (+0,092 bzw. +0,269) und es kommt jeweils
eine Änderung hinzu. Rettungen beim Rückgang 317 statt 295.
Dieser Vergleich trennt die Folgen der zusätzlichen Suche
von einem reinen Vergleich zweier Prognosegüten. Für diese
neuen Reize wurde kein Trio-Arm geplant.

[Messwerte](freshH-measurements.csv) · [Prüfung](freshH.json) ·
[Kontexte](Analysis/freshH-forecast.csv) ·
[Suche](Analysis/freshH-search.csv) ·
[Gemeinsame Fälle](Analysis/freshH-agreement.csv) ·
[Feste Grenzen](Analysis/freshH-onlineBand-vs-staticBand.csv) ·
[Erster Entwurf](Analysis/freshH-onlineBand-vs-adapt.csv)
