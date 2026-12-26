# TrioAdapt · Labor

Die ausführbare Referenz ist der Swift-Kern von Trio 1.1.0 im
[festen Commit](https://github.com/nightscout/Trio/tree/3491b2b12894cabc5701f9b036be00e25c685485).
Das Labor verwendet synthetische Eingänge. Keine Therapieanwendung.

## Referenz prüfen

Swift 6.2.3, Python 3, Git, Bash und tar müssen verfügbar sein. Der vollständige
Commit muss im lokalen Git-Objektspeicher liegen. Im Repository-Stamm ausführen.

```bash
Research/reference.sh
```

Der Befehl erzeugt ein neues Archiv unter `Research/.build/reference.*`, prüft
alle 73 ursprünglichen Quelldateien des SwiftPM-Targets gegen den Arbeitsbaum,
setzt `TZ=Europe/Berlin` und schaltet das Aufzeichnen von Vergleichsdaten aus.
Unter Linux überbrücken zwei kleine Module die fehlenden CoreGraphics- und
Lokalisierungsimporte. Kein Rechenpfad in oref wird ersetzt. Bei einem
Unterschied schreibt der Originaltest Diagnosen in das Archiv. Die Quelldateien
und Referenzwerte im Arbeitsbaum bleiben unberührt.

### Gemessener Ausgangszustand am 26. Dezember 2026

Auf Debian x86_64 scheitert im Originalarchiv ein parametrisierter Test in
der Suite mit 234 Tests. Vier von 14 Szenarien dieses Tests unterscheiden sich
jeweils bei `rate` und derselben Zahl in `reason`. Die übrigen Bytes stimmen
überein. Alle 28 Tests von GlucoseSmoothing bestehen.

| Szenario | Gespeichert | Lauf auf Linux |
|---|---:|---:|
| autosens-resistance | 0.63 | 0.625 |
| dynamic-isf-sigmoid | 0.03 | 0.025 |
| override-active | 0.77 | 0.75 |
| post-meal-cob-active | 0.33 | 0.325 |

Das Skript behält den Fehlerstatus 1 der Originalsuite bei. Die zusätzliche
Prüfung `Support/check_parity.py` unterscheidet genau diesen Befund von neuen
Abweichungen. Die historische Änderung [547abe44b](https://github.com/nightscout/Trio/commit/547abe44b)
betrifft genau diese vier Dateien. Ursache und Übereinstimmung mit einem
Apple-Build sind damit nicht geklärt. Ein Vergleich unter Linux kann das
Verhalten des signierten iPhone-Builds nicht belegen.

## Pfad im Original

1. [APSManager](../Trio/Sources/APS/APSManager.swift) prüft den Glukoseverlauf,
   erstellt das aktuelle Profil und hält Autosens für 30 Minuten im Cache.
   Der Modus `closed` lässt die Einstellungen unverändert. `open` berechnet
   ebenfalls, führt aber keine automatische Aktion aus.
2. [OpenAPS](../Trio/Sources/APS/OpenAPS/OpenAPS.swift) bildet das Minimum der
   beiden Autosens-Auswertungen über 96 und 288 Abweichungen. Es berechnet
   Mahlzeitenwirkung und aktives Insulin, übergibt die Pumpentabelle und ruft
   `DeterminationGenerator.generate` auf. Die optionale dynamische ISF benötigt
   ausreichend TDD-Historie. Trio ist bereits adaptiv.
3. Das Ergebnis wird in Core Data abgelegt. Die automatische Ausführung liest
   die letzte Bestimmung, setzt ggf. die temporäre Basalrate und anschließend
   den Mikrobolus. Genau deshalb bleiben simulierte Ergebnisse außerhalb
   dieser Speicherung. Die im Labor genutzte virtuelle Pumpe hat keinen
   Verweis auf einen Pumpentreiber.

## Differenzieller Referenztest

```bash
Research/swift.sh test --filter TrioAdapt
```

[Reference.swift](../Trio/Sources/APS/TrioAdapt/Reference.swift) führt Trios
Generatoren direkt aus. Die virtuelle Uhr ersetzt die Systemzeit. Der Adapter
erzeugt 24 Stunden Pumpen-, Mahlzeiten- und Glukosehistorie, für Meal und
Determine Basal wird der Sensorverlauf wie in der App auf 6,5 Stunden gekürzt.
Der Mahlzeitenbolus und die Meldung werden eine Sekunde vor dem zugehörigen
Schritt registriert. SMB werden wie in `PumpEvent+helper.swift` als Bolus mit
Kennzeichen eingetragen. Bei zu wenigen oder veralteten Messungen ist keine
neue virtuelle Abgabe zulässig. Eine laufende Rate kann bis zum Ablauf wirken.
Der Adapter spart in diesem Fall die in der App zusätzlich ausgeführte
Berechnung zur Anzeige von IOB und COB.

Der SwiftPM-Test `TrioAdaptReferenceChecks` bindet über Links dieselben
14 Szenarien und Eingabefunktionen ein wie die Upstream-Tests. Verglichen
werden der Autosens-Faktor sowie das vollständige normalisierte JSON der
Entscheidung (nur die zufällige UUID wird vereinheitlicht). Hier bekommen
beide Aufrufpfade absichtlich die identischen Eingabefenster der jeweiligen
Fixture. Das prüft die Aufrufgrenze einschließlich der vier Fälle mit
abweichenden gespeicherten Werten. Es belegt keine Identität der emulierten
Eingänge mit einer realen Pumpe oder einem Sensor.
