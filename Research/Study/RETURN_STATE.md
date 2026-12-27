# TA‑28 · Welchen Anteil hat das Gedächtnis des Bedarfsschätzers?

**Nachträgliche mechanistische Gegenprobe in der Simulation.** Die Ergebnisse
von TA‑01, TA‑03 und TA‑27 sind bekannt. Dieser Plan steht vor dem ersten
Vergleich mit zurückgesetztem Schätzer fest. Die Ausgangsfrage stammt aus
dem [Studienverzeichnis](../ATLAS.md#welche-annahme-lohnt-sich-als-nächstes).
Der Zusatzversuch betrifft keine Auswahl, Einstellung oder Änderung des
Reglers in der App. Er ist mit Kenntnis des Störungsendes konstruiert.
Diese Information steht der Regelung in der Forschungsfrage nicht zur Verfügung.

## Eingriff

Ausschließlich der erste Entwurf mit festem Profil. Alle 32 Kombinationen
aus Profil und Start der Hauptgruppe sowie alle 16 des zweiten Modells.
Getrennt auswerten. Jeweils die beiden eintägigen Störungen und als
Negativkontrolle konstanter Bedarf. Das ergibt 144 Fälle. Weitere
Varianten, Verschiebungen oder eine Auswahl einzelner Startwerte sind
nicht vorgesehen.

- Die Kontrollrechnung muss die vollständige bestehende CSV-Prüfsumme
  des jeweiligen Lernarms reproduzieren. Alle künstlichen Einflüsse bleiben
  gleich. Ein Gegenlauf hat seine eigene geschlossene Rückkopplung.
- Zum Zeitpunkt 576, nach zwei Tagen Vorlauf, den vollständigen
  `NeedEstimator` nach Verarbeitung des gerade abgeschlossenen Intervalls
  und vor der Prognose sichern. Bei Schritt 864 nach Verarbeitung der
  Beobachtung diesen einen Zustand genau einmal zurückkopieren. Das ist
  die erste Entscheidung für die Zeit nach dem Impuls. Auf diese Weise
  bleiben die Phasen der Stundenfenster gleich. Bis zu dieser Stelle
  müssen beide Zweige denselben Verlauf haben.
- Das betrifft den intern geschätzten Faktor, seine Unsicherheit, die
  laufenden Beobachtungsfenster und das Gedächtnis des Schätzers. Die
  Messwertverarbeitung, der Verzögerungszustand des Reglers, die bisherige
  virtuelle Abgabe, das Organismusmodell, die laufende Pumpenaktion,
  die Schutzmechanismen, die Mahlzeiten und die reale Reihenfolge der
  simulierten Rückmeldungen bleiben erhalten. Ab dem nächsten Schritt
  lernt der Schätzer wieder weiter. **Kein Zurücksetzen des Organismus**.
- Derselbe Eingriff erfolgt auch bei konstantem Bedarf. Er kostet dort
  gegebenenfalls einen Tag nützliche Information. Das prüft, ob der
  Eingriff unabhängig vom Bedarfswechsel etwas verändert.
- Ein isoliertes Programm wird aus einer schreibgeschützten Fassung des
  Reglertextes und dem bereits festgelegten gemeinsamen Swift-Modul
  erzeugt. Die Diagnose gehört weder ins App-Ziel noch in das reguläre
  Swift-Paket. Keine Eingaben durch echte Geräte.

## Messung und Grenzen

Erstes Interesse ist der Tag nach einem kurzen Rückgang. Dasselbe für
den Anstieg und die konstante Kontrolle. Auswerten von Schritt 864 bis
1151 einschließlich und zusätzlich über alle fünf Tage ab 864. Jeweils
pro Fall Sensorminuten im Ziel, unter 70, unter 54 und über 180 mg/dl,
die entsprechenden Modellminuten und die Anzahl der synthetischen
Rettungen. Außerdem den Betrag der Abweichung des Faktors vom
gesicherten Ausgangswert über die Zeit beschreiben. Gleiche
Glukosezeitgrenzen wie in TA‑01.

Direkte Differenz ist der Gegenlauf minus unverändertes Lernen. Daneben
jeweils die Differenz des Gegenlaufs zum **unveränderten Trio** in diesen
Fenstern und die direkte Änderung nach Abzug der direkten Änderung unter
konstantem Bedarf, gepaart nach Profil und Startwert. Anzahl der Fälle
mit höheren, gleichen oder niedrigeren Zeiten ausweisen. Als gemeinsame
Gegenprobe alle drei Sensorbedingungen sowie die drei Modellbedingungen
und die Rettungen einzeln und zusammen prüfen. Keine Gutschrift für
gleichzeitige Verschlechterungen hinter einem günstigen Mittelwert.
Keine zusätzliche Erfolgsschwelle, kein erneuter Test der 14 Bedingungen.

Eine Verbesserung wäre ein Hinweis, dass die Erinnerung an die
zurückliegende Störung zum Ergebnis beiträgt. Ein verbleibender Abstand
kann viele Ursachen haben, darunter physische Nachwirkung, noch aktive
Aktionen, aktuelle Messungen, erneutes Lernen und die übrige
Entscheidungslogik. Er ist kein isoliertes Maß für die physiologische
Verzögerung. Auch der gespeicherte Zustand kann die frühere Lage
unzutreffend beschreiben. **Kein Echtzeitverfahren und kein Beleg für
eine sinnvolle Anwendung am Menschen.**
