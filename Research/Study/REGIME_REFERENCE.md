# TA‑10c · Übertragung auf die früheren Aufgaben

Festlegung vor der Wahl der Eingriffsparameter von TA‑10b.
Das Hauptkriterium von [TA‑01](../PROTOCOL.md) bleibt bestehen.
Die vier Vergleichsgruppen und die drei ergänzenden Testreihen
wurden bereits mit anderen Verfahren ausgewertet und werden hier
**explorativ** wiederholt. Es wird kein Verfahren anhand dieser
Ergebnisse ausgewählt.

## Frage

Gelangt die neue Trennung zwischen anfänglicher Abweichung und
zeitlichem Wechsel unter veränderten Ausgangsbedingungen noch
rechtzeitig zum Einsatz? Bleibt der Verlauf auch bei falscher
Ursachenzuordnung vertretbar im Sinne sämtlicher vorab gesetzter
Vergleichsbedingungen? Ein günstigeres Verhalten gegenüber einem
älteren TrioAdapt-Verfahren beantwortet für sich allein keine
der Fragen zum unveränderten Trio.

## Feste Kombinationen

- `regime` verbindet die gemeinsame Schätzung und den in TA‑10b
  gewählten Ausgang mit der festgelegten Prognosekorrektur und der
  gemeinsamen virtuellen Mahlzeitenvorgabe. Der direkte Vorgänger
  ist `combined`.
- `regimeMemory` verwendet dieselbe Schätzung und zusätzlich die
  eingefrorene Mahlzeitenregel von TA‑07. Der unmittelbare
  Vorgänger ist `memory`. Der Vergleich mit `regime` schätzt
  innerhalb dieses neuen Systems den Unterschied durch diese Regel.
  Die Vergleiche mit dem ursprünglichen Trio für diesen Arm sind
  Systemvergleiche einschließlich geänderter Mahlzeitenentscheidungen.
- In beiden Fällen nur der gemeinsame Filter. Die Vereinfachungen
  ohne kurze Zustände und ohne Startabweichung bleiben in TA‑10b.
  Kein Tausch der Gewinner oder nachträgliche Gewichtung der
  Ausgänge. Jeder Arm erzeugt seinen eigenen vollständigen Verlauf.
  Jede Bedingung hat dieselbe Störungs- und Meldungsfolge wie ihr
  Vergleichsarm. Der Lernalgorithmus darf die Aufgabe nicht kennen.

| Plan | Fälle je neuem Arm | Gleichartige frühere Kontrollen |
|---|---:|---|
| primary | 320 | combined, memory |
| transfer | 160 | combined, memory |
| validation | 80 | combined, memory |
| coordination | 80 | combined, memory |
| stress | 256 | combined, memory |
| settings | 64 | combined |
| model | 96 | combined |

Die unveränderten Kombinationen aus `campaign.cases` umfassen
**2.112** neue acht Tage lange Verläufe. Vor Ausstellung der
Tabellen für eine Gruppe alle dort vorhandenen unmittelbaren
Kontrollen mit der neuen Programmfassung erneut ausführen und
ihre Kurvenprüfsummen mit den früher archivierten vergleichen.
Über die sieben Gruppen sind das 1.952 technische Wiederholungen.
Bei einer Abweichung die Ursache klären und keine Mischdaten
freigeben. Wo der passende Vorgänger fehlt, gibt es keinen
nachträglichen Ersatz. Die Referenzläufe werden in den bereits
festgelegten Reihen von Trio v1.1.0 vollständig abgeschlossen
und bleiben von diesen Wiederholungen getrennt.

## Auswertung

Die Auswertung beginnt nach zwei Tagen Vorlauf und erstreckt
sich über sechs Tage. Für alle Vergleiche die vorhandenen
Fallzähler, Nenner, individuellen Paarungen und das
Profil-Bootstrapverfahren aus `inference.py` und `analyze.py`
verwenden. Vor dem Vergleich mit dem ursprünglichen Trio alle
Fälle der jeweiligen Referenzserie verlangen. Keine Teilserien.
Für die vier ersten Gruppen alle 14 Bedingungen **je Vergleich**
und gesondert die zusätzlichen Warnungen für Plasma und Rettungen
berichten. Keine Zusammenfassung zu einer Bestenliste über die
Gruppen. Bei den übrigen Aufgaben die vollständigen paarweisen
Effekte und Einzelverluste angeben.

Reaktionszeiten und Rückkehrkriterium beziehen sich auf das
tatsächlich verwendete, begrenzte Signal relativ zum eigenen
vorherigen Stand. Verpasste Wechsel und falsche Bewegungen bei
konstantem Bedarf sichtbar lassen. Bei Pulsen den ersten
vollständigen Tag nach dem 24-Stunden-Wechsel separat prüfen.
Die 6-Stunden-Pulse im Belastungstest benötigen ein vom
üblichen Tagesraster abweichendes Nachfenster. Deshalb die
ersten 288 Takte unmittelbar ab Rückkehr des wahren Bedarfs aus
den Rohdaten auswerten. Jeweils auch Verläufe ohne erkannten
ersten Wechsel einschließen. Frühere TA‑01-Zeitkriterien nicht
mit den Kriterien von TA‑10a und TA‑10b vermischen.

Neben der Veränderung der Gruppenmittel für Messung und
Modellplasma jeweils zählen, wie viele Fallpaare weniger Zeit im
Zielband oder mehr Zeit unter 70 bzw. 54 aufweisen. Bei der
täglichen Regel die Anzahl der terminierten Prüfungen und die
Summe der ausgeführten simulierten Profileingriffe unterscheiden.
Für die zwei anderen Prüfregeln in `settings` die gleichen
Ereigniszähler getrennt betrachten. Keine klinischen Schlüsse,
keine Aussagen über erlebte Belastung oder Betriebsfestigkeit
an realen Geräten.
