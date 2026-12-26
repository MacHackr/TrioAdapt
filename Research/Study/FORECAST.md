# TA‑04 · Erkennen, Rückkehr und Vorhersagefehler

Zusatzversuch nach den Ergebnissen des Lernvergleichs von TA‑01 und TA‑03.
Die neuen Fragestellungen sind durch beobachtete Fehler motiviert. Eine
neue Auswertung der alten Fälle kann deshalb nur explorativ sein. Für die
getrennte Prüfung werden vor der Implementierung neue Varianten reserviert.
Die alte Hauptauswertung einschließlich aller Negativbefunde bleibt bestehen.

## Ausgangspunkte

1. Im ersten Modell sank nach vorübergehendem Minderbedarf die Zielzeit
   am Folgetag um 3,49 Prozentpunkte gegenüber der Variante ohne Lernen.
   Bei fehlenden Mittagsmeldungen schlug der globale Faktor in allen
   16 Fällen aus. Ein großer Teil der letzten Tagesbilanz kann nach
   Ende eines Impulses bereits veraltet sein.
2. Im Hovorka-Versuch stiegen bei anhaltendem Mehrbedarf mit dem Lernen
   die Zielzeit **und** die Zeit unter 70 mg/dl. Auch rechtzeitige
   Erkennung schützt nicht automatisch vor späteren Tiefs. Bei gleichem
   aktuellen Sensorwert kann noch sehr unterschiedliche Wirkung bevorstehen.
3. Der bisherige Regler verwendet einen vorgegebenen Prognosefehler als
   Reserve. Er lernt aus der Differenz zwischen tatsächlicher und
   vorgesehener Wirkung, aber kaum aus der wiederholten Abweichung seiner
   eigenen Glukoseprognose.

## Hypothesen und Verfahren

- **Rückkehr.** Ein kurzfristiger Gegenimpuls mit zeitlich passender
  Vorgeschichte kann eine noch einseitige Tagesbilanz relativieren.
  Auffällige Einzelstunden dürfen weniger Einfluss erhalten. Vor allem
  bei Mahlzeitenfehlern ist die Zuordnung zum globalen Bedarf unsicher.
  Ziel ist eine schnellere Rückkehr nach Impulsen ohne generelles Verlernen.
- **Prognose.** Ein zweiter Lernprozess soll Richtung und Größenordnung
  vergangener Prognosefehler nach Horizont und beobachtbarer Situation
  schätzen. Später eintretende Rückmeldungen dürfen eine Prognose erst
  nach Ablauf des vorhergesagten Horizonts korrigieren. Tatsächlich
  ausgeführte Folgeaktionen sind bei der Zuordnung zu berücksichtigen.
  Dadurch soll eine wiederholte Überschätzung späterer Glukosewerte
  zu größerer Zurückhaltung des virtuellen Reglers führen.
- **Trennung.** Die Erweiterungen jeweils einzeln und gemeinsam gegen die
  eingefrorene TA‑01-Fassung testen. Alle erhalten denselben Melde- und
  virtuellen Pumpenvertrag. Die Mahlzeitenreaktion bleibt für alle Arme
  gleich, sodass vorgegebene Mahlzeiteneingriffe allein schon zu ungünstigen
  Verläufen führen können. Kein Regler kennt den Zeitpunkt des Wechsels,
  das Versuchsprofil, den echten Faktor oder die Modellfamilie.
- Das ist ein Forschungsentwurf. Die genaue Auswahl von Beobachtungen,
  Lernumfang und Schranken wird im Entwicklungsabschnitt protokolliert.
  Auswahlverfahren und Verlust vor einer systematischen Suche festlegen.
  Erst nach eingefrorener Auswahl die unten reservierten Fälle öffnen.

## Entwicklungsdaten und getrennte Prüfung

Die Entwicklung verwendet ausschließlich simglucose 001, 002 und die vier
eigens konstruierten Hovorka-Profile 901–904. Der reguläre Versuch ist
für den neuen Regler gesperrt, bis dessen Auswahl festgeschrieben ist.

| Entwicklungsprofil | kg | Transport | Verbrauch | Produktion | Insulin | Mahlzeit | Sensor | Profil |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 901 | 73 | 0,95 | 1,15 | 0,72 | 68 | 33 | 8 | 1,03 |
| 902 | 89 | 0,72 | 0,62 | 0,94 | 49 | 51 | 14 | 0,95 |
| 903 | 67 | 1,08 | 0,98 | 1,11 | 57 | 44 | 12 | 1 |
| 904 | 81 | 0,69 | 0,83 | 0,78 | 77 | 28 | 11 | 1,06 |

Für die neue Testserie werden acht unabhängige Parameterkombinationen
201–208 als lateinisches Hyperwürfeldesign aus den folgenden Intervallen
bestimmt. Gleiche Modellstruktur und Herleitung der virtuellen Eingaben
wie in [TA‑03](TRANSFER.md). Alle acht Dimensionen unabhängig stratifiziert.
`scipy.stats.qmc.LatinHypercube(d=8, seed=20261227)`, acht Punkte in
Ausgabereihenfolge. Körpermasse 60–96 kg, Transport 0,60–1,20,
Verbrauch 0,60–1,25, Produktion 0,60–1,15, Zeitkonstanten für Insulin
42–78, Mahlzeit 28–58 und Sensor 7–15 Minuten, Profilfaktor 0,93–1,07.
Masse und Minuten auf ganze Zahlen, übrige Faktoren auf drei Stellen
gerundet. Keine Auswahl nach erzielten Werten. Künstliche Kombinationen,
keine Behauptung über Häufigkeit oder physiologische Plausibilität.

- Startwert 9101. Der Zufallsstrom ist zusätzlich von der Profilnummer
  abhängig. Beginn um 01:05, 04:15, 06:40, 09:25, 12:10, 15:40, 17:35
  und 22:40 Uhr. Die Verschiebung der Mahlzeiten folgt der Tagesuhr.
- Die fünf Szenarien aus TA‑03 jeweils mit festem Profil und gemeinsamer
  Prüfregel. 80 neue Fälle je Arm, nur acht Paare pro Kombination.
  Versuchsfenster, Mahlzeiten, Sensorfehler und Bewertungszeiten wie
  in TA‑03. Die ungleich verteilten Uhrzeiten dienen als Belastungsprobe.
  Sie erlauben keine separate Schätzung des Tageszeiteffekts.
- Vier prädiktive Arme im faktoriellen Vergleich. Alter Regler, nur
  geänderte Bedarfsschätzung, nur neue Prognoseanpassung, beide zusammen.
  Zusätzlich vollständig ausgeschaltetes Lernen und der unveränderte
  Trio-Algorithmus. Wichtigster Vergleich ist die Kombination gegen
  Trio. Die beiden Einzelkomponenten dienen der Ursachenanalyse.
- Gemeinsamer [Entscheid mit 14 Bedingungen](../PROTOCOL.md) für
  dauerhafte Veränderungen. Zusätzlich Treffer und Zeitfenster, Rückkehr,
  Folgetag nach Impulsen, Fehlreaktionen, Tiefs und simulierte Rettungen.
  Keine Vermengung des neuen Tests mit früher eingesehenen Fällen.
  Kein Tausch des Hauptarms nach Kenntnis der Ergebnisse.
- Nach dem Einfrieren auf die alten Fälle zurückkehren. Die erneute
  Untersuchung der Fehlermuster von TA‑01 und TA‑03 ist eine gesondert
  markierte explorative Gegenprobe. Unverbesserte oder ungünstigere
  Ergebnisse bleiben erhalten.

## Bezug zur Literatur

Die folgenden Hinweise stützen sich auf die in Europe PMC hinterlegten
Abstracts, geprüft am 26. Dezember 2026.

- [Moscoso-Vasquez, Fabris und Breton 2023](https://doi.org/10.1177/19322968231206798)
  berichten bei geringerer Empfindlichkeit trotz verbesserter Kontrolle
  hoher Werte von vermehrten Tiefs in einem Simulationsversuch.
  Das motiviert die getrennte Prüfung beider Wirkungsrichtungen.
- [Langarica et al. 2023](https://doi.org/10.1109/JBHI.2023.3309302)
  stellen die Unsicherheit von Mahlzeitenmeldungen in den Mittelpunkt
  probabilistischer Glukoseprognosen.
- [Hajizadeh et al. 2018](https://doi.org/10.1177/1932296818789951)
  behandeln ungemeldete Mahlzeiten und körperliche Aktivität als
  Herausforderungen für die zeitvariable Systemidentifikation.
- [Resalat et al. 2019](https://doi.org/10.1177/1932296819881467)
  untersuchen getrennte Anpassungen für Empfindlichkeit, Mahlzeiten und
  Belastung. Diese Eingänge lassen sich mit der hier betrachteten
  Datenmenge nur teilweise auseinanderhalten.

Die Studien verwenden andere Methoden und Daten. Ihre Ergebnisse werden
weder auf TrioAdapt übertragen noch mit den simulierten Werten zusammengefasst.

## Eingabeprüfung vor der Entwicklung

```bash
OPENBLAS_NUM_THREADS=1 python3 Research/Model/forecast_design.py
Research/swift.sh test --filter 'ForecastDesignTests|TransferTrialTests'
```

Der Generator wurde mit SciPy 1.17.0 ausgeführt. Er prüft die acht
Schichten jeder Dimension vor der Rundung und die gespeicherten Werte
nach der Rundung. Das Entwicklungsprogramm akzeptiert ausschließlich
001–002, 901–904 und Startwerte von 9001 bis 9099. Bei 001 und 002
streuen zusätzlich Startprofil und Aufnahmegeschwindigkeit nach einer
vorab in [ForecastTraining.swift](../../Trio/Sources/APS/TrioAdapt/ForecastTraining.swift)
hinterlegten Folge. Der Tagesbeginn nimmt acht verschiedene Phasen an.
Die geprüfte Hauptserie von TA‑03 beschränkt sich weiter auf 101–108.
Die neuen Ergebnisfälle sind für die Entwicklung gesperrt.

## Erster Entwicklungstest

Vor einer Suche werden vier Verfahren auf denselben 336 Entwicklungsläufen
geprüft. Sechs Entwicklungsprofile × zwei Startwerte 9001 und 9002 × 14
Szenarien × zwei Prüfregeln. Neben den fünf Kernszenarien gehören
sechsstündige Impulse, dreitägige Rampen, Richtungswechsel, Druckartefakt,
Messlücke, Sensorversatz und fehlende Mittagsmeldung dazu. Der Mittelwert
über alle schwierigen Fälle ersetzt keine Betrachtung beider Richtungen.
Die Ergebnisse der beiden Modellfamilien getrennt ansehen.

| Arm | Bedarf | Prognose |
|---|---|---|
| `adapt` | festgelegte Tagesbilanz aus TA‑01 | festgelegte Planung aus TA‑01 |
| `reversible` | [einzeln gepaarte Stunden](../Model/RETURN.md) | festgelegte Planung |
| `calibrated` | festgelegte Tagesbilanz | [Korrektur je Horizont](../Model/CALIBRATION.md) |
| `combined` | einzeln gepaarte Stunden | Korrektur je Horizont |

Die erste Fassung verwendet ausschließlich die im Quellcode festgelegten
Startwerte von `ForecastOptions`. Veränderte Schätzungen müssen im
geschlossenen Regelkreis gegen dieselbe Architektur ohne Zusatz bestehen.
Alle Arme nutzen unverändert den ausgewählten Satz von 15 Parametern
aus TA‑01. Nur die beiden hier beschriebenen Erweiterungen variieren.

```bash
Research/swift.sh build -c release --product trio-study
python3 Research/Study/campaign.py development --jobs 1 \
  --arms adapt reversible calibrated combined --output Research/.build/forecast-first
```

## Systematische Auswahl

Der [vor der Suche festgeschriebene Plan](FORECAST_SEARCH.md) trennt
Modell- und Sensortiefs, wertet zwei feste Stufen neu aus und legt die
Rangfolge vor der Öffnung der zusätzlichen Prüfgruppe fest.

Die [Auswertung der beiden Komponenten](FORECAST_EVALUATION.md)
vergleicht alle vier prädiktiven Kombinationen und die vorab
ausgegebenen Korrekturen für sieben Zeithorizonte. Die [Frage der
Prüfhäufigkeit](CADENCE.md) erhält einen separaten Versuch.

## Freigabe und Wiederholung der neuen Gruppe

Festschreibung im Commit `54e6a861d`. Index 477 wird mit den gesicherten
Parametern in `ForecastSelection.swift` verwendet. Bei der Freigabe wurden
nur zwei verschachtelte Swift-Typnamen qualifiziert. Die acht
Profilparameterkombinationen und ihre Uhrzeiten sind unverändert aus
dem vorbereiteten Generator übernommen. Der Entwicklungspfad mit
`option=development` bleibt beim Startpunkt, damit der erste Versuch
reproduzierbar bleibt.

```bash
python3 Research/Study/forecast_freeze.py
OPENBLAS_NUM_THREADS=1 python3 Research/Model/forecast_design.py
Research/swift.sh test --filter 'ForecastTrialTests|ForecastDiagnosticTests|CadenceTests'
Research/swift.sh build -c release --product trio-study

data=Research/.build/validation
python3 Research/Study/campaign.py validation --arms adapt ablation --jobs 1 --output "$data"
python3 Research/Study/campaign.py validation --arms reversible calibrated combined --jobs 1 --output "$data"
python3 Research/Study/campaign.py validation --arms trio --jobs 1 --output "$data"
```

Alle drei Schritte nacheinander im selben Ordner mit demselben
Programm ausführen. Für die Vollauswertung müssen alle 480 Fälle
erfolgreich und paarweise auf dieselben äußeren Ereignisse zurückführbar
sein. Bei der gesonderten Untersuchung der früheren Pläne nur die drei
neuen Arme in einem eigenen Arbeitsordner rechnen. Die bisherigen
Ergebnisse sind eingefroren und werden nicht überschrieben.

Der Einzellauf `trio-study forecast-diagnostic combined 201 up` nutzt
explizit ein festes Profil. Die Standardausgabe enthält unverändert
die vollständige simulierte CSV-Datei. Der Diagnosekanal liefert sieben
JSON-Einträge auf der Standardfehlerausgabe. Der Aufrufer muss den
Erfolgsstatus prüfen und die Rohdatei mit dem zugehörigen ordentlichen
Lauf vergleichen.
