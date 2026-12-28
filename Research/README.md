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
betrifft genau diese vier Dateien. Ein Vergleich unter Linux kann das
Verhalten des signierten iPhone-Builds nicht belegen.

### Die vier Abweichungen eingrenzen

Im Test verwendet [ParityInputs](../TrioTests/OpenAPSSwiftTests/Parity/ParityInputs.swift)
die synthetische Tabelle `minimedGen23`. Der spätere
[Commit b1361cea7](https://github.com/nightscout/Trio/commit/b1361cea712b15e53d643ac26d5ff6b1d43ec42f)
wendet in einem weiteren Zweig die Begrenzung und die Zuordnung zum
unterstützten Raster an. Der Vergleich der Git-Objekte zeigt, dass
von 73 Quelldateien des Rechenziels bei diesem Schritt genau eine
geändert wird. Die 73 Dateien danach sind identisch zu v1.1.0.
Die vier gespeicherten Erwartungen bleiben dieselben wie im Oktober.
Alle vier Unterschiede der obigen Tabelle, einschließlich der Texte,
werden durch die Zuordnung auf das im **Test** hinterlegte Raster
bytegenau reproduziert.

Wir haben die beiden benachbarten Originalstände unter Linux
mit Swift 6.2.3 separat gebaut und den unveränderten parametrisierten
Test ausgeführt. Beim unmittelbaren Vorgänger `8d04b3341` stimmen
alle 70 Erwartungsdateien der 14 Fälle. Bei `b1361cea7` weichen
genau vier ab. Die vier Diagnosen stimmen **bytegenau** mit
denjenigen der unabhängigen v1.1.0-Prüfung überein. Dieser
Befund erklärt die Abweichung im historischen Testaufbau. Er ist
keine Bestätigung des Verhaltens eines realen Geräts. In den
Simulationsreihen gilt weiterhin das separate virtuelle Pumpenraster.

Der Vergleich ist mit folgenden Git-Objekten wiederholbar, sofern
beide Stände im lokalen Git-Verlauf enthalten sind.

```bash
python3 Research/Support/history_parity.py
```

Der [Prüfer](Support/history_parity.py) führt nur den parametrisierten
Originalvergleich in zwei getrennten Archiven aus. Er verlangt alle
14 Fälle und die 70 unveränderten Erwartungsdateien. Ein vorhandener
Lauf ist mit `--check` und dem ausgegebenen Arbeitsordner erneut
prüfbar. Die Option `--baseline` mit dem Archivordner aus
`Research/reference.sh` vergleicht auch die vier Diagnosedateien
mit der gesamten v1.1.0-Suite. Der Fehlerstatus der Originalsuite
bleibt erhalten. Keine Erwartungsdatei wird ersetzt.

Die Versuchsreihen verwenden [das eigene Raster der virtuellen
Pumpe](../Trio/Sources/APS/TrioAdapt/BenchSignals.swift). Sie
übernehmen keine Zahlen aus den 14 Testfällen und verwenden in
[Reference.swift](../Trio/Sources/APS/TrioAdapt/Reference.swift)
direkt den unveränderten v1.1.0-Code.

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
Research/swift.sh test --filter TrioAdapt --no-parallel
```

Der vollständige Debug-Durchgang unter Linux soll die Testfälle
nacheinander ausführen. Die einzelnen Fälle erzeugen weiterhin echte
konkurrierende Rückmeldungen. Ohne explizite serielle Ausführung
blockierten lange Modellläufe auf dem stark ausgelasteten Testrechner
den Fortschritt der zeitgebundenen Oberflächentests und Abfragen. Sieben
von 342 Tests meldeten zusammen 13 Probleme. Die 13 Abfragetests allein
bestanden auch parallel. Die sieben betroffenen und benachbarten
Testgruppen bestanden anschließend seriell mit 35 Tests. Im selben
unveränderten Testprogramm bestanden seriell alle 342 Tests in 95 Gruppen.
Der Parallelfehler ist damit als beobachtete Grenze dokumentiert. Die
Echtzeitgrenzen im Prüfstand und die Testfristen blieben unverändert.

Unter Linux lässt sich der serielle Lauf nach einem erfolgreichen
Debug-Bau auch direkt starten.

```bash
AlgorithmPackage/.build/debug/TrioAlgorithmPackageTests.xctest \
  --testing-library swift-testing --filter TrioAdapt --no-parallel
```

### Vollständiger Test mit den veröffentlichten Ressourcen

```bash
TRIOADAPT_COMPLETE_POOLS=1 TRIOADAPT_COMPLETE_GROUPS=1 \
TRIOADAPT_COMPLETE_LOWS=1 TRIOADAPT_COMPLETE_BANDS=1 \
Research/swift.sh test -c release --no-parallel --filter TrioAdapt
```

Der optimierte Lauf enthält vier zusätzliche Archivtests. Am
28. Dezember 2026 bestanden in der Linux-Umgebung alle **346 Tests
in 99 Gruppen**. Der Lauf nutzte das vorhandene Release-Testprogramm
mit `--skip-build`. Die geprüften Swift-Dateien haben sich seit
dessen Bau nicht geändert. Beim ersten Aufruf in einem neuen
Arbeitsverzeichnis den oben gezeigten Befehl mit Build verwenden.

Der Archivtest der niedrigen Zeiten liest alle 1.016 App-Verläufe.
Der Gruppentest zu den Profiländerungen umfasst die fünf dafür
vorgesehenen Gruppen mit festen und täglichen Vergleichen.
Die weiteren Tests prüfen die Vorhersageverfahren TA‑21 und TA‑22.
Die [separate Neuberechnung der sieben Beispiele](PHONE_REPLAY.md)
verwendet zusätzlich den gemeinsamen App-Code ohne Paketdefinition.
Die [Apple-Prüfung](IPHONE.md) bleibt eigenständig.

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

## Geschlossener virtueller Regelkreis

[Versuchsplan TA‑01](PROTOCOL.md) · [Strecke und numerische Prüfung](Model/README.md)

```bash
Research/swift.sh build -c release --product trio-study
TZ=Europe/Berlin AlgorithmPackage/.build/release/trio-study trio 1 101 up fixed 288 > Research/.build/day.csv
```

Der Shell-Aufruf erzeugt 288 Fünf-Minuten-Schritte des ersten Einlauftags,
noch ohne Störung. Für den gesamten Versuch die letzte Zahl weglassen.
Der Export ist ein reines SwiftPM-Werkzeug für das in Trio enthaltene
Experiment. Die ausführende Funktion nimmt keine eingelesenen Sensordaten
oder realen Profile an. Bei einer Ausnahme wird der Lauf verworfen und
der Prozess liefert einen Fehlerstatus. Fehler werden in der Auswertung
nicht stillschweigend entfernt.

- `Scenario.swift` erzeugt alle externen Zufallsgrößen vor dem ersten
  Schritt. SplitMix64 mit getrenntem Startzustand pro Profil und Startwert.
  Mahlzeiten um 07:30, 13:00, 19:00 Uhr ±40 min mit 65–135 % der virtuellen
  Grundmengen, zufälliger Meldefehler mit Standardabweichung 12 %, begrenzt
  auf ±30 %. Glukosesensor mit konstanter zufälliger Verschiebung (SD 2),
  AR(1)-Fehler (ρ = 0,84, stationäre SD 6 mg/dl), Ganzzahlbereich 39–400.
- `Trial.swift` läuft für jeden Regler getrennt. Erst erfolgt ggf. die
  Auswertung des Vortags. Dann werden Sensor und standardisierte
  Mahlzeitenreaktion bereitgestellt, der Regler aufgerufen und die
  virtuelle Aktion über das nächste Fünf-Minuten-Intervall integriert.
  Rettungskohlenhydrate sind in diesem Modell 15 virtuelle Gramm ohne
  Mahlzeitenbolus. Für die Bedarfsänderung bei Schritt 576 kann es noch
  keine beobachtete Reaktion im selben Schritt geben.
- Spalten `peripheral`, `hepatic`, `absorption`, `plasma`, `nadir`, `noise`
  und `grams` sind nur zur Auswertung und Fehlersuche bestimmt. Der Regler
  sieht keine davon. `nadir` enthält den kleinsten Minutenwert des
  anschließenden Fünf-Minuten-Intervalls. `rate` ist die wirksame Rate,
  ein leeres Paar `temp,minutes` bedeutet keine neue temporäre Rate.
- Review-Varianten `fixed`, `standard`, `strict`, `lenient`. Die zwei
  Varianten zur Sensitivitätsanalyse verwenden 2 bzw. 6 % für TBR unter
  70 und 20 bzw. 30 % für Zeit über 180. Sonst gilt TA‑01 unverändert.
  Nach der Schrittzahl kann `quest` zur Verwendung der originalen simulierten
  CF oder `noRescue` zum Abschalten der virtuellen Rettung stehen.
