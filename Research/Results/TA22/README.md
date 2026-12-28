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

## Hauptgruppe 003–010 mit fester und gelernter Prognosespanne

Die 320 Szenarien je Arm umfassen insgesamt 960 Verläufe.
Alle 320 Referenzläufe des ersten Entwurfs stimmen mit dem
früheren Versuch überein. Für die beiden zusätzlichen Varianten
wurden 1.474.560 Takte und 2.917.886 aufgelöste Prognosen geprüft.
Die Hauptgruppe ist aus früheren Untersuchungen bekannt.

### Was gewinnt das Lernen gegenüber festen Grenzen?

Auf den jeweils gleichen Daten des lernenden Arms sank der
Verlust für die drei Quantile nur in **86 von 320** Verläufen.
Im Mittel stieg er von 7,336 auf 7,438. Nach einem gemeldeten
Ereignis verbesserte sich die 150-Minuten-Prognose von 11,100
auf 8,546. Ohne solches Ereignis verschlechterte sie sich von
8,411 auf 9,199. Das erklärt, warum sich ein Erfolg nach einer
Meldung nicht auf den gesamten Verlauf übertragen lässt.

Bei **42 der 86** günstigeren Prognosen verschlechterte sich
in den getrennten Regelkreisen mindestens eine der drei
Sensorzeiten gegenüber der Variante mit festen Grenzen.
Zwei der 320 Verläufe benötigten weniger Profiländerungen.
In keinem Fall kamen eine bessere Prognose, weniger Änderungen
und mindestens gleich gute Glukosezeiten zusammen. Bei festem
Profil sind Änderungen ausgeschlossen. Für eine Einsparung
kommen daher nur die 160 täglich geprüften Fälle infrage.

Gegen feste Grenzen erreicht der lernende Arm **6/14**
Punktbedingungen. Bei dauerhaftem Anstieg verliert er 0,749
bzw. 0,613 Prozentpunkte Zielzeit mit festem bzw. täglich
geprüftem Profil. Bei täglicher Prüfung fallen fünf statt
drei Änderungen an. Beim Rückgang bleibt die Zahl bei sechs,
die Zeit unter 54 steigt geringfügig um 0,009 bzw. 0,002 Punkte.
Gegen den ersten Entwurf ohne Zusatzsuche sind es ebenfalls
**6/14**. Hier bleibt die Zahl der Änderungen in beiden
Richtungen gleich.

### Was ändert sich gegenüber Trio 1.1.0?

Je 32 Paare pro Zeile. Differenzen der Sensorzeiten in
Prozentpunkten, jeweils Zusatzsuche minus Trio. Die beiden
Zeitangaben beziehen sich auf feste und täglich geprüfte
Einstellungen in dieser Reihenfolge. Änderungen sind Summen
bei täglicher Prüfung.

| Grenzen und Bedarf | Änderungen | Δ Zielzeit | Δ unter 70 | Δ unter 54 |
|---|---:|---:|---:|---:|
| Gelernt, Anstieg | 5 / 8 | +1,260 / +1,260 | −0,033 / −0,013 | 0 / 0 |
| Gelernt, Rückgang | 6 / 9 | −0,423 / −0,307 | −0,425 / −0,307 | −0,065 / −0,009 |
| Fest, Anstieg | 3 / 8 | +2,009 / +1,874 | −0,024 / −0,018 | 0 / 0 |
| Fest, Rückgang | 6 / 9 | −0,378 / −0,316 | −0,403 / −0,246 | −0,074 / −0,011 |

Beide Varianten erfüllen **12/14** Punktbedingungen. Beide
verfehlen die Zielzeit beim Rückgang in beiden Prüfregeln.
Die Intervalle stützen zehn bzw. acht Bedingungen, schließen
bei allen vier Änderungsvergleichen Gleichstand ein.
Bei festem Profil reagiert der Faktor der lernenden Variante
bis Stunde 24 bei Anstieg in 29 und bei Rückgang in 30 der
32 Fälle. Die [unterschiedlichen Faktorgrenzen](../TA16/README.md)
sind bei der Einordnung zu beachten.

Bei nur einem Tag Mehrbedarf führen beide Varianten zu sechs
statt vier Änderungen. Beim eintägigen Minderbedarf entfällt
je eine Änderung. Am Folgetag geht mit täglicher Prüfung
trotzdem Zielzeit verloren. Die mittlere Differenz beträgt
−2,799 Punkte bei gelernten und −2,821 bei festen Grenzen.

[Messwerte](primary-measurements.csv) · [Prüfung](primary.json) ·
[Kontexte](Analysis/primary-forecast.csv) ·
[Suche](Analysis/primary-search.csv) ·
[Gemeinsame Fälle](Analysis/primary-agreement.csv) ·
[Feste Grenzen](Analysis/primary-onlineBand-vs-staticBand.csv) ·
[Erster Entwurf](Analysis/primary-onlineBand-vs-adapt.csv) ·
[Gelernt gegen Trio](Analysis/primary-onlineBand-vs-trio.csv) ·
[Fest gegen Trio](Analysis/primary-staticBand-vs-trio.csv)

## Übertragung auf 101–108

Auf der bereits bekannten Hovorka-Gruppe wurden 480 Verläufe
gerechnet. Die Nachprüfung umfasst 737.280 Takte der Zusatzsuche
und 1.452.664 aufgelöste Prognosen. Alle 160 Kontrollverläufe
des ersten Entwurfs stimmen mit dem früheren Versuch überein.

Auf der Messfolge der lernenden Variante sinkt der mittlere
Quantilverlust von 14,257 auf 12,552. **106 von 160** Verläufen
haben einen kleineren Fehler. Nach einer Meldung verringert sich
der Anteil von Beobachtungen unter der unteren 150-Minuten-Grenze
von 54,01 auf 20,67 %. Auch der zweite Wert liegt weit über den
angestrebten 10 %. Die Zahl beschreibt eine Modellprognose. Sie
ist keine Häufigkeit niedriger Glukose.

In den getrennten Regelkreisen ist bei 76 dieser 106 Verläufe
mindestens eine Sensorzeit ungünstiger als mit festen Grenzen.
In zwei der 80 täglich geprüften Fälle gingen kleinere
Prognosefehler mit weniger Änderungen einher, ohne dass
sich eine Sensorzeit verschlechterte. Ein Fall betrifft
einen dauerhaften Anstieg, der andere einen stabilen Bedarf.

**Gegen feste Grenzen** sind 8/14 Bedingungen im Mittel erfüllt,
davon vier durch Intervalle gestützt. Mit täglicher Prüfung
sinken bei Anstieg die Änderungen von zwölf auf zehn, die
Zielzeit um 0,260 Prozentpunkte und die Zeit unter 70 um
0,061 Punkte. Beim Rückgang bleiben 23 Änderungen. Zielzeit
und Zeit unter 70 sinken um jeweils 0,087 Punkte. Bei festem
Profil steigt die Zeit unter 54 beim Rückgang um 0,061 Punkte.
Am Tag nach einem kurzen Anstieg gewinnt der lernende Arm
mit täglicher Prüfung 0,130 Punkte Zielzeit, nach einem kurzen
Rückgang verliert er 0,174 Punkte.

**Gegen den ersten Entwurf** sind nur 2/14 Bedingungen erfüllt.
Bei täglicher Prüfung entfällt in keiner Richtung eine Änderung.
Die Zielzeit sinkt bei Anstieg und Rückgang um 0,597 bzw.
0,496 Punkte, die Zeit unter 70 steigt um 0,054 bzw. 0,242
Punkte. Im Rückgang werden 142 statt 125 Modellrettungen gezählt.
Das ist ein interner Vergleich mit dem ursprünglichen prädiktiven
Entwurf von TrioAdapt.

[Messwerte](transfer-measurements.csv) · [Prüfung](transfer.json) ·
[Kontexte](Analysis/transfer-forecast.csv) ·
[Suche](Analysis/transfer-search.csv) ·
[Gemeinsame Fälle](Analysis/transfer-agreement.csv) ·
[Feste Grenzen](Analysis/transfer-onlineBand-vs-staticBand.csv) ·
[Erster Entwurf](Analysis/transfer-onlineBand-vs-adapt.csv)

## Störungen und langsame Wechsel mit festen Profilen

Die 16 Störungen umfassen je 16 identische Ausgangssituationen pro
Verfahren. Über alle drei Verfahren liegen 768 Läufe vor. Bei den
beiden Verfahren mit Vorhersageintervallen konnten von 2.338.048
Vorhersagen 2.308.480 anhand des später beobachteten Wertes beurteilt
werden. Beide verwerfen je 4.608 Zeitpunkte und beginnen nach
Unterbrechungen erneut mit einer Aufwärmphase. Die Suchprüfung zählt
bei den lernenden Grenzen 16.010 ungeordnete Fälle.

Auf der eigenen Beobachtungsfolge ist der mittlere Quantilverlust
der lernenden Grenzen 7,587 gegenüber 7,373 bei festen Grenzen.
Er fällt in 49 von 256 Verläufen kleiner aus. In 28 dieser 49 ist
mindestens ein Glukosemaß im paarweisen Vergleich der geregelten
Verläufe schlechter. Im gesamten Vergleich betrifft das 165 von 256.
Die Profile bleiben durchgehend fest. Eine Einsparung manueller
Eingriffe kann in dieser Gruppe nicht beobachtet werden.

| Szenario | Zielzeit | Unter 70 | Unter 54 | Modellrettungen |
|---|---:|---:|---:|---:|
| Langsamer Anstieg | −0,669 | +0,011 | 0 | 1 / 1 |
| Langsamer Rückgang | −0,152 | +0,090 | +0,014 | 8 / 9 |
| Richtungswechsel | −0,336 | −0,072 | +0,004 | 10 / 11 |
| Kurzer Anstieg | −0,452 | +0,033 | 0 | 2 / 3 |
| Kurzer Rückgang | −0,416 | +0,036 | 0 | 4 / 5 |
| Nicht angekündigte Mahlzeit | −0,651 | −0,036 | 0 | 7 / 9 |

Die ersten drei Spalten nach dem Szenario zeigen Differenzen in
Prozentpunkten, jeweils lernend gegenüber fest. Die letzte Spalte
zählt Ereignisse in derselben Reihenfolge. In **15 von 16**
Szenarien sinkt die mittlere Zielzeit. Die Ausnahme ist der starke
Rückgang mit +0,047 Punkten. Dort steigen aber die Zeitanteile unter
70 und unter 54 um 0,018 und 0,011 Punkte. Es ergibt sich auch in
diesem Versuch kein gemeinsamer Vorteil.

[Messwerte](stress-measurements.csv) · [Prüfung](stress.json) ·
[Kontexte](Analysis/stress-forecast.csv) ·
[Suche](Analysis/stress-search.csv) ·
[Gemeinsame Fälle](Analysis/stress-agreement.csv) ·
[Feste Grenzen](Analysis/stress-onlineBand-vs-staticBand.csv) ·
[Erster Entwurf](Analysis/stress-onlineBand-vs-adapt.csv)

## Lernende Vorhersagegrenzen gegenüber Trio auf 101–108

Beim Anstieg fehlen ohne Nachstellen im Mittel 0,007 Punkte
Zielzeit. Trotz des geringen Unterschieds steigt die Zeit unter
70 um 0,691 Prozentpunkte. Bei täglicher Prüfung werden zwei
Änderungen eingespart, die Zeit unter 70 liegt 0,401 Punkte höher.

Bei Rückgang mit täglicher Prüfung verfehlt das Verfahren alle
vier Bedingungen in diesem Feld. Die Zielzeit fällt um 2,337
Punkte, die Zeiten unter 70 und 54 steigen um 1,374 und 0,094
Punkte. Die Zahl der Änderungen steigt von 20 auf 23, die Zahl
der simulierten Rettungen von 85 auf 142. Insgesamt werden vier
von 14 Punktkriterien erfüllt. Die feste Variante erreicht fünf.
Beide verfehlen die gemeinsame Anforderung.

[Lernende Grenzen](Analysis/transfer-onlineBand-vs-trio.csv) ·
[Feste Grenzen](Analysis/transfer-staticBand-vs-trio.csv) ·
[Prüfbeleg](Analysis/transfer-trio.json)

## Lernende Grenzen gegenüber Trio unter 16 Störungen

In allen 16 Belastungen liegen beide Varianten im Mittel kürzer
unter 70 als Trio. Die lernenden Grenzen kosten in zwölf Szenarien
Zielzeit, die festen in zehn. Bei verzögerter Aufnahme liegt die
Zeit unter 54 mit beiden Verfahren um 0,018 Punkte höher. Bei
fehlender Mahlzeitenmeldung verlieren die lernenden Grenzen
3,085 Punkte Zielzeit und die festen 2,434.

Bei sechsstündigem Anstieg verliert die lernende Variante 1,060
Punkte Zielzeit, bei sechsstündigem Rückgang 0,966. Für die
festen Grenzen sind es 0,608 und 0,550 Punkte. Der dauerhafte
Rückgang um 40 % ergibt ein anderes Bild. Dort gewinnt die
lernende Variante 1,027 Punkte Zielzeit, die Zeit unter 70 sinkt
um 1,143 Punkte und die modellierten Rettungen sinken von 80 auf
45. Diese Vergleiche umfassen je 16 Paare bei festem Profil.

[Lernende Grenzen](Analysis/stress-onlineBand-vs-trio.csv) ·
[Feste Grenzen](Analysis/stress-staticBand-vs-trio.csv) ·
[Prüfbeleg](Analysis/stress-trio.json)
