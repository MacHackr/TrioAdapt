# TA‑12 · Direkte Gegenproben mit vielen unterschiedlichen Verläufen

Technischer Zusatz zu [NECESSITY.md](NECESSITY.md), festgelegt
nach den ersten zwölf Kontrollen und **vor** der vollständigen
Berechnung der Terminpläne. Keine Änderung der Zielfunktion, der
Glukosegrenzen, der ursprünglichen Kontrollen oder der untersuchten
Verfahren. Die Gegenproben treffen keine Auswahl von Reglern.

## Anlass

Die [zwölf Kontrollgruppen](../Results/TA12/Schedules/controls.json)
stimmen in allen 384 direkten Verläufen mit der Rekonstruktion aus
gemeinsamen Verläufen überein. Je Modellaufgabe und Verfahren
erreichen aber alle 32 Terminpläne dieselbe Folge von
Profiländerungen. Bei unterschiedlichen Terminen können sich die
entsprechenden Einträge in der CSV-Datei unterscheiden, obwohl die
regelungswirksame Vorgeschichte gleich bleibt. Die ersten
155.716.416 verglichenen Bytes prüfen deshalb vor allem die
Wiederherstellung der Terminangaben. Ob eine frühere Änderung
auch die späteren Entscheidungen korrekt beeinflusst, braucht
eine zusätzliche Probe.

## Festgelegte Auswahl

Aus jeder der fünf vollständigen Modellgruppen je Verfahren
**einen** Fall nach dieser Reihenfolge nehmen.

1. Alle zwölf ursprünglichen Kontrollen ausschließen.
2. Größte Zahl unterschiedlicher Klassen von Profilverläufen
   innerhalb der verbleibenden Fälle.
3. Bei Gleichstand die größte Zahl tatsächlich ausgeführter
   Profileingriffe in einer der Klassen.
4. Bei weiterem Gleichstand die kleinste Profilnummer, danach den
   kleinsten Startwert und zuletzt den alphabetisch ersten
   englischen Szenarionamen nach der Python-Zeichenfolge.

Weder Zielbereich noch niedrige Messwerte oder Rettungen beeinflussen
die Auswahl. Auch ein Verfahren mit ausschließlich einer Klasse
bleibt sichtbar. In der Gruppe TA‑07 gibt es vier Verfahren, in
den vier übrigen Gruppen je sechs. Insgesamt sind das 28 neue Fälle
und 896 separat berechnete Verläufe. Das ist eine gezielte
Softwareprüfung. Die Fälle sind nicht repräsentativ für die Häufigkeit
von Profiländerungen.

## Nachweise

Die vollständige Gruppentabelle anhand der zuvor festgelegten
Fälle, Bedingungen, Ausgangskontrollen, Endpunkte und Prüfsummen
prüfen. Für jede ausgewählte Aufgabe alle 32 Pläne im direkten
Swift-Modus und ohne Übernahme eines Klassenzustands neu berechnen.
Die Klassen selbst aus dem ursprünglichen Archiv lesen, die
Protokolle und Tabellenzeilen prüfen und für jeden Plan alle
2.304 Zeitschritte bytegenau vergleichen. Zusätzlich Reihenfolge,
potenzielle und erfolgte Profiländerungen und den Vektor aller
25 Ergebniszähler prüfen. Den direkten Pfad je Plan durch eine
eigene Prüfsumme belegen. Keine teilweise akzeptierten Fälle.

Der technische Zusatz gilt nur bei voller Übereinstimmung und wenn
er mindestens eine Aufgabe mit mehr als einer Klasse umfasst.
Andernfalls die Einschränkung berichten und die Ursache prüfen.
Die ursprünglichen Ergebnisse bleiben erhalten.
