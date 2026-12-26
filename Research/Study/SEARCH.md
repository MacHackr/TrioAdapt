# Entwicklungssuche TA‑01

Plan nach dem Vergleich der ersten drei Piloten, vor der systematischen
Suche. Die reservierten Profile 003–010 werden hier nicht verwendet.
Alle Varianten sind ausschließlich virtuelle Experimente.

## Ziel

Die 24-Stunden-Bilanz beseitigte im kleinen Pilotversuch Fehlreaktionen,
aber es gibt verbleibende Tiefs und eine relativ langsame Rückkehr.
Deshalb werden die Zeitkonstanten, die Gewichtung von Glukose, Mahlzeit,
Prognosefehler und bereits abgegebener Menge sowie die vorsichtige
Umsetzung des geschätzten Bedarfs gemeinsam geprüft.

## Auswahl

- Ausgangsregel plus 512 feste Halton-Punkte ohne Zufallsstart. Die
  Parameterspannen werden im Quellcode des Suchprogramms festgelegt. Kein
  Zugriff auf Auswertungsfälle über dieses Programm.
- Stufe 1 prüft auf den beiden Entwicklungsprofilen mit den Startwerten
  211 und 212 jeweils die fünf Kernszenarien ohne manuelle Änderung.
  Das sind 20 Läufe je Kandidat, über beide Richtungen und die Kontrolle
  gleich gewichtet.
- Stufe 2 prüft die besten 16 und den Ausgangspunkt auf beiden
  Entwicklungsprofilen mit neuen Startwerten 301–306. Neben den fünf
  Kernszenarien auch Richtungswechsel, fehlende Mahlzeitmeldung und
  Zeitverzögerung. Abweichungen des angenommenen Anfangsprofils und der
  Verzögerung simulieren schlechter passende Anfangsbedingungen.
- Die Rangfolge jeder Stufe folgt dem Mittelwert des Verlusts (60 %) und
  dem Mittel der schlechtesten 20 % der Verläufe (40 %). Der niedrigste
  Wert in Stufe 2 bestimmt die Fassung für die Erprobung. Gleichstände
  werden über die niedrigere Kandidatennummer aufgelöst.
- Pro Lauf ist der Verlust die Summe aus 100 minus TIR, siebenfacher
  TBR unter 70, vierzigfacher TBR unter 54, zehnfacher TBR der Modell-
  Plasmaglukose unter 70 (jeweils Prozentpunkte), 1,5 pro simulierte
  Rettung, dem Zehnfachen des mittleren absoluten Fehlers des geschätzten
  Bedarfs und 2 Punkten bei einer Fehlreaktion in der stabilen Kontrolle.
  Der Fehler bezieht sich auf den geschätzten Faktor relativ zum Median
  des letzten Einlauftags und den vorgegebenen Faktor. Falsche Zuordnung
  einzelner Mahlzeiten zum Gesamtbedarf soll sich nicht lohnen.
- Die Verlustfunktion dient zur Auswahl im Entwicklungssatz. Sie ersetzt
  keine der getrennten Bedingungen des [Versuchsplans](../PROTOCOL.md).
  Die eigentliche Schlussauswertung gewichtet weder Tiefs gegen TIR noch
  eine Richtung gegen die andere auf.

## Ausführen

```bash
Research/swift.sh build -c release --product trio-study
python3 Research/Study/screen.py --output Research/.build/search --jobs 1
```

Der SwiftPM-Pfad `StudyScreen.swift` kodiert die Punkte und die beiden
festen Entwicklungspläne. Er stellt keine Einstelloberfläche der iPhone-App
bereit. `screen.py` sichert jeden Punkt, prüft die Fallmenge und berechnet die
vorab definierte Sortierung. Die schlechtesten 20 % werden auf die nächste
ganze Zahl von Läufen aufgerundet. In Stufe 2 betragen die Varianten des
Anfangsprofils für die sechs Startwerte 85, 90, 100, 100, 110 und 115 %.
Die zugehörigen Multiplikatoren der virtuellen Absorptionsgeschwindigkeit
sind 1,12, 0,83, 1, 1,2, 1 und 0,9. Diese Unterschiede gelten von Beginn an.
