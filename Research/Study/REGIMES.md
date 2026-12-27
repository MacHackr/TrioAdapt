# TA‑10 · Was hat sich geändert, und wie lange wird es anhalten?

Stand vor Erzeugung der Entwicklungsdaten. Ein neuer Versuch im
isolierten virtuellen System. Die Ergebnisse von TA‑01 bis TA‑09
werden nach ihren jeweiligen ursprünglichen Regeln weiter ausgewertet.

## Ausgangspunkt

Ein langsam gleitendes Fenster vermischt mindestens drei Dinge. Das
anfängliche Verhältnis zwischen Profil und virtuellem Organismus
kann ungenau sein. Eine Störung kann bald enden. Eine länger
anhaltende Verschiebung kann einen Wechsel in die Gegenrichtung
erleben. Das Modell aus TA‑04 vergleicht Stunden des Vortags und
korrigiert unter bestimmten Bedingungen den Tageswert. TA‑08 zeigte
den Preis verlorener Stunden. TA‑06 zeigte, dass unterschiedliche
Erklärungen sogar exakt dieselben Beobachtungen hervorbringen können.

TA‑10 ersetzt die Fensterentscheidung durch eine **Verteilung über
gleichzeitig mögliche Erklärungen**. Der Regler darf ein vergangenes
Ereignis für vorübergehend halten, sich aber nach jedem neuen Befund
umentscheiden. Er darf eine Unsicherheit über die Ausgangslage behalten.
Kein Zugang zu Profilnummer, Zufallsfolge, Simulationszeit seit der
Störung, wirklichem Bedarf oder Plasmaglukose. Ein wahrscheinlicher
kurzer Zustand ist keine Kenntnis der künftigen Dauer. Nur
synthetische Rechenversuche, keine Dosierung außerhalb der Simulation.

## Neue Entwicklungsgeschichten

Nur die Entwicklungsprofile 001, 002 und 901–904. Kein Fit, keine
Kalibrierung und keine Auswahl anhand früherer Prüfprofile. Eine
Geschichte umfasst acht Tage mit 2.304 Takten zu je fünf Minuten.
Der Beginn der ersten möglichen Änderung liegt zufällig zwischen 20
und 75 Stunden. Die Uhrzeit von Essen und Störungsbeginn variiert.
Die in den übrigen Versuchen vorgegebene Grenze nach 48 Stunden
gehört nicht zum Signaleingang. Folgende Formen werden gleich oft
angesetzt, mit zufälligen Stärken und Vorzeichen.

1. stabil
2. anhaltender Sprung
3. Rückkehr nach einer kurzen bis etwa eineinhalbtägigen Störung
4. direkte Umkehr
5. allmählicher Anstieg oder Abfall
6. zwei getrennte Störungen
7. durchgehend wiederkehrende Schwankung ab dem Wechsel
8. erneuter Wechsel auf ein unabhängig gezogenes Niveau

Verschiedene Größen des anfänglichen Profilfehlers, der Essensmeldungen
und der Messfehler. Auch Auslassungen, zeitlich begrenzte Abweichungen,
Druckartefakte und fehlende Werte. Die Störungsform, die Art des
Sensorfehlers und der ausführende Regler werden getrennt zugeordnet.
Keine Steuerung der Therapie, keine Erhebung personenbezogener Daten.
Verwendet werden die früheren festgelegten Verfahren ohne Lernen, mit
Tageswert, in Kombination und mit Mahlzeitengedächtnis. Die neuen
Regler erzeugen erst nach dem Einfrieren des Beobachtungsmodells
eigene Verläufe.

| Zweck | Startwerte einschließlich | Geschichten |
| --- | --- | ---: |
| Reine Programmtests | 9992–9999 | höchstens 48 |
| Anlernen der Stundenindizien | 10000–10383 | 2.304 |
| Wahl des Trainingszeitpunkts | 10384–10447 | 384 |
| Abstimmung der sequentiellen Schätzung | 10448–10511 | 384 |
| Prüfung der festgelegten Schätzung | 10512–10575 | 384 |
| Entwicklung mit Rückkopplung | 10576–10639 | 384 je Kandidat |
| Spätere Überprüfung mit Rückkopplung | 10640–10703 | 384 je Verfahren |

Die letzten beiden Prüfungen beziehen sich auf andere Folgen, aber
dieselben sechs virtuellen Entwicklungsprofile. Sie sind von einer
Prüfung an weiteren Profilen getrennt auszuweisen. Es gibt keine
Übertragung eines Reglerzustands zwischen den Läufen.

## Was beobachtet und gelernt wird

Eine Stunde schließt mit der Messung am Ende der zwölften
Fünf-Minuten-Periode. Zu dieser Messung gehört die vorangegangene
Quittung. Die gerade erst gewählte Eingabe und das neue Essen dürfen
nicht rückwirkend in die Stunde gelangen. Verwertet werden
nicht überlappende Stunden. Die Verzögerung von früheren Eingaben
darf über die Grenze fortwirken. Eine unvollständige letzte Stunde
bleibt ungenutzt. Die Daten enthalten alle 191 Blockenden einer
vollständigen Geschichte, auch verworfene Blöcke.

Die Eingaben sollen Größen wie Verlauf, Schwankung und Lage der
Messwerte, gemeldetes Essen und Rettungen, frühere Quittungen,
zeitversetzte Wirkung und die Abweichung vom jeweils aktuellen
synthetischen Profil zusammenfassen. Kein Zugriff auf das verdeckte
Profilverhältnis als Eingabemerkmal. Nicht verfügbare Glukose wird
nicht ergänzt. Mindestens acht echte Messungen in der Stunde und
verwertbare Messungen in beiden Hälften sind erforderlich.

Im Trainingsgenerator ist der **künstliche** multiplikative Bedarf
bekannt. Das Ziel ist der mittlere Logarithmus dieses Faktors im
gerade abgeschlossenen Intervall, abzüglich des Logarithmus der dort
verwendeten Profilschätzung relativ zum synthetischen Ausgangsprofil.
Die Hovorka-spezifische statische Abweichung der Basisparameter bleibt
als zusätzliche unbekannte Störung bestehen. Diese Definition ist eine
Konvention des Simulators. Sie behauptet keine eindeutige Beziehung
zwischen gemessener Glukose und tatsächlichem Insulinbedarf.

Eine kleine nichtlineare Klassifikation verteilt die Information
auf elf Gitterpunkte von −0,60 bis +0,60 in Schritten von 0,12.
Zielmasse zwischen den beiden benachbarten Punkten linear aufteilen.
Außerhalb des Gitters auf den Rand setzen. Eine verdeckte Schicht
mit 24 tanh-Einheiten, elf gemeinsame Logits. Standardisierung,
Verteilung vor Beobachtung und Gewichte nur aus 10000–10383.
Jede Modellfamilie hat bei der Optimierung das gleiche Gesamtgewicht.
Der auf 10384–10447 kleinste mittlere Kreuzentropieverlust wählt
den Trainingszeitpunkt, bei Gleichstand die frühere Iteration.
Ein rein konstanter und ein linearer Ansatz dienen als Vergleiche.
Für die Netzübertragung auf Swift die Merkmale und die gerundeten
Ausgangswerte an denselben Stunden abgleichen.

## Erinnerung und Rückkehr

Eine langsame, innerhalb einer Geschichte zunächst konstante
Abweichung b auf fünf Stufen (−0,18, −0,09, 0, +0,09, +0,18)
konkurriert mit einem veränderlichen Zustand z. Er kann neutral
sein oder eine von sechs von null verschiedenen Verschiebungen
(±0,12, ±0,24, ±0,36) mit jeweils kurzer oder langer Dauer tragen.
Das ergibt **65 gemeinsame Möglichkeiten**. Die beiden Dauern haben
für dieselbe Verschiebung identische Beobachtungsmodelle und
unterschiedliche Rückkehrwahrscheinlichkeiten. Bei einer
Profileinstellung ist die bekannte relative Änderung gegenüber
dem Startprofil von b + z abzuziehen. Die reale Ursache bleibt
verborgen.

Das Netz ordnet Stunden auf dem Gitter ein. Für die Kombination
mit der Vorgeschichte die trainierte Klassenhäufigkeit aus den
Logits herausrechnen, für jeden Zustand interpolieren und den
Beitrag begrenzen. Übergang, Bewertung des abgeschlossenen
Intervalls und gemeinsame Normierung werden explizit geprüft.
Aufeinanderfolgende Stunden teilen verzögerte Wirkungen und
Rückkopplungen. Eine abgeschwächte Evidenz und ihre empirische
Prüfung sind deshalb wesentlich. Die Modellgewichte sind **keine
garantiert kalibrierten Wahrscheinlichkeiten**. Ohne ausreichende
Messungen sind nur vorab festgelegte Zeitübergänge zulässig.
Fehlende Quittung, Zeitbruch, länger fehlende Unterstützung und
manuelle Profilwechsel werden gesondert geprüft.

## Auswertung in drei Schritten

1. **Indizien und Schätzung.** Nur in den genannten Entwicklungsgruppen.
   Das Lernverfahren anhand von Vorhersageverlust und systematischen
   Abweichungen prüfen. Vor Öffnung der Gruppe 10448–10511 den
   Suchraum und die Reihenfolge der Kriterien festschreiben. Für die
   anschließende Prüfung auch einen Schätzer ohne Gedächtnis, einen
   ohne gesonderte Kurzzeitkomponente und die bisherige Schätzung
   ausweisen. Reaktionszeit, verpasste und falsche Wechsel,
   Gegenrichtung, Rückkehr und Unsicherheit unter Fehlern getrennt
   prüfen. Die passive Wiederauswertung kann keine Wirkung auf TIR
   oder niedrige Bereiche belegen.
2. **Geschlossener Kreis.** Vor Beginn einen eigenen Auswahlplan
   veröffentlichen. Das neue Verfahren löst den Schätzer auf dem
   numerischen Prüfstand ab. Die Prognose und der virtuelle Planer
   von TA‑04 bilden die gemeinsame Entscheidungsumgebung. Die
   gemeinsame Mahlzeitenvorgabe und das Mahlzeitengedächtnis als
   unterschiedliche Systemvergleiche kennzeichnen. Jeder Arm
   erzeugt seine eigenen Quittungen, Messungen und Folgezustände.
   Erneut auf unerwünschtes Verhalten nach dem Ende einer Störung,
   niedrige Modellwerte, Rettungen und einzelne Gegenbeispiele prüfen.
3. **Vergleich.** Neue Auswahl vor Auswertung auf den früheren
   Vergleichsgruppen einfrieren. Experimente auf bereits bekannten
   Profilen als explorative Wiederholung ausweisen. Die etablierten
   14 Bedingungen des [ursprünglichen Versuchsplans](../PROTOCOL.md)
   unverändert lassen. Ergebnisse auf zusätzlichen, vorher
   ungesehenen Profilen gesondert behandeln. Die Referenz bleibt
   der unveränderte Trio-Code. Geringere Schätzfehler alleine
   beantworten die Hauptfrage nicht.

Vorher festgelegte Trainings- und Prüfdaten dürfen nicht nach
erzielten Ergebnissen verkleinert werden. Technische Abbrüche
mit Fallbezeichnung und Ursache ausweisen. Bei Fehlern vor
Wiederaufnahme prüfen, welche Ergebnisse neu erzeugt werden müssen.
Die Gerätegrenze des Prüfstands bleibt unverändert.
