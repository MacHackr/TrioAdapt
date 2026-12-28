# TrioAdapt · Entwicklungsprotokoll

Fortlaufende Übergabe für den isolierten technischen Prüfstand. Alle Zeiten in UTC.
Die zugehörigen Commits findet man mit `git log --oneline -- DEVELOPMENT_LOG.md`.

## 2026-12-26 20:15 · 01 · Ausgangspunkt

- Unveränderten Arbeitsbaum geprüft. GitHub meldet für `MacHackr/TrioAdapt`
  (`baseline/v1.1.0`, `experimental/development`, `main`) und `nightscout/Trio`
  (`main`, Tag `v1.1.0`) jeweils `3491b2b12894cabc5701f9b036be00e25c685485`.
  `Config.xcconfig` nennt 1.1.0. Alle 17 Submodule stehen auf den Gitlinks.
  Lokalen Tracking-Branch für den schon vorhandenen Entwicklungsbranch eingerichtet.
- Ziel ist ein geschlossener virtueller Regelkreis **in Trio** mit getrennter
  Gerätebeobachtung. Keine Verbindung des Experiments zu einer Person oder zu
  Insulin. Verglichen werden Anpassung, Rückkehr, Zielbereich, beide niedrigen
  Bereiche und modellierte Eingriffe. Die Website folgt nach der Auswertung.
- Umgebung Debian x86_64, Swift 6.2.3, kein Xcode oder angeschlossenes iPhone.
  Vorbereitete Linux-Kompatibilität für CoreGraphics und Lokalisierung vorgefunden.
  Unveränderte Pakettests angestoßen. Nächster Schritt ist die Bestandsaufnahme
  der tatsächlichen Algorithmusaufrufe und ein reproduzierbarer Referenzlauf.

## 2026-12-26 20:18 · 02 · Unveränderte Referenz gemessen

- `Research/reference.sh` exportiert den Originalcommit in ein eigenes Verzeichnis.
  `Research/swift.sh` kapselt die Linux-Importe. `verify_sources.py` bestätigt
  73/73 identische Eingaben des originalen SwiftPM-Targets.
- Zwei Läufe mit Swift 6.2.3, Berlin, ohne Aufzeichnen der Goldens. Beide zeigen
  vier identische Abweichungen eines Paritätstests unter 234 Tests. Der
  Archivlauf hat wie das Original Exitcode 1, alle 28 Glättungstests bestehen.
  Betroffen sind nur Änderungswert und Text der Rate, siehe `Research/README.md`.
  Die Diagnose prüft die Unterschiede bytegenau. Keine Goldens überschrieben.
- Die Aufrufkette enthält bereits Autosens, optional dynamische ISF und SMB.
  Nächster Schritt ist der vorab festgelegte Versuch mit kausalen, gepaarten
  Regelkreisen. Die Versuchsergebnisse dürfen nicht in den Speicher für
  ausführbare Bestimmungen gelangen.

## 2026-12-26 20:21 · 03 · Plan TA‑01 vor dem Vergleich

- `Research/PROTOCOL.md` legt Richtungen, Eingriffsregel, getrennte
  Prüfbedingungen ohne Toleranz, Anpassung, Rückkehr und Zensierung fest.
  Getrennte virtuelle Entwicklungs- und Auswertungsprofile. Keine
  Vergleichsergebnisse zum Zeitpunkt der Festlegung.
- Literaturabgleich über Europe PMC. simglucose 0.2.11 (MIT) als externes
  Modell für numerische Vergleichswerte ausgewählt. Wheel-SHA256
  `e1313326a2ac595b17a3f3f898af999c951336eba7f0104551e8e4acad1376f7` geprüft.
- Als Nächstes Streckenmodell und unabhängigen numerischen Test aufbauen,
  anschließend Referenzregler und virtuelle Pumpe integrieren. Die geplante
  Änderung der Wirkpfade ist eine experimentelle Modellannahme.

## 2026-12-26 20:27 · 04 · 13-Zustands-Modell in Trio

- Swift-Implementierung unter `Trio/Sources/APS/TrioAdapt`, über die
  synchronisierte Xcode-Gruppe Teil von Trio. Das erweiterte SwiftPM-Manifest
  baut dieselben Dateien. Test-Symlink folgt der Struktur des Originals.
- 180 Werte gegen zwei unabhängige Integratoren geprüft. Mit einem Schritt pro
  Minute lag der Maximalfehler bei 0,088464 mg/dl. Vier RK4-Teilschritte
  verkleinern ihn auf höchstens 0,001141. Strengere Grenze 0,003, alle drei
  Modelltests bestehen in Release. Gleichgewicht für beide Änderungen und
  alle Profile bestätigt. Quellen, Lizenz und Reproduktion in `Research/Model`.
- Diese Prüfung belegt numerische Übereinstimmung bei D = 1. Neue
  Störungen und biologische Realitätsnähe sind nicht validiert.
  Als Nächstes virtuelle Befehlsgrenzen und den echten Referenzpfad testen.

## 2026-12-26 20:27 · 05 · Beobachtung und virtuelle Abgabe

- `BenchSignals.swift` trennt Reglerbeobachtung und verborgene Strecke.
  Eigene Werttypen für temporäre Raten, Bestätigungen und Aktionen. Kein
  Treiber, kein schreibbarer Therapieprofilspeicher. Gemeinsames
  Mahlzeitenmodell und diskrete virtuelle Pumpenschritte.
- `Research/swift.sh test --filter VirtualPumpTests` besteht (3 Tests).
  Ablauf, Nullrate, Abbruch, einmaliger Bolus, ungültige Werte und
  atomare Ablehnung geprüft. Für die Referenz ist insbesondere der
  Produktionspfad in `Model/Helper/PumpEvent+helper.swift` relevant.
  SMB werden dort als `.bolus` mit gesetztem Flag gespeichert.
- Nächster Schritt ist der Adapter an die unveränderten Generatoren.

## 2026-12-26 20:30 · 06 · Originaler Regler im Prüfstand

- `Reference.swift` verwendet die originalen Generatoren. Keine zweite
  Implementierung der oref-Entscheidung. Getrennter Zustand pro Regler,
  Pumpenhistorie, Mahlzeiten, Glukose, Aktualisierung von Autosens wie in Trio.
- `Research/swift.sh test --filter TrioAdapt` besteht (10 Tests in 4 Suiten).
  Direkter Vergleich mit allen 14 Originalfällen stimmt in Autosens und
  kompletter normalisierter Entscheidung überein. Das gilt auch bei den
  vier Abweichungen zwischen gespeichertem Golden und Linux-Lauf. Eigene
  Tests für Bolus/SMB im IOB, 30-Minuten-Cache und Datenalter bestehen.
- Die iOS-Persistenz, Sensor- und Pumpenhardware sind damit nicht getestet.
  Als Nächstes zeitliche Störungen, tägliche Prüfung und Messgrößen hinzufügen
  sowie die Laufzeit des virtuellen Regelkreises messen.

## 2026-12-26 20:33 · 07 · Gekoppelte Mehrtagessimulation

- Das in Trio enthaltene `Trial` verbindet Modell, kausale Beobachtung,
  virtuelle Pumpe und Regler. Vorgezogene Zufallsziehung, spezifizierte
  Störungen, tägliche Prüfung mit Sperrfrist und gesonderte Rettungsereignisse.
  `AlgorithmPackage/Study` exportiert denselben Lauf für Auswertungen.
- Vier `TrialTests` bestehen, darunter Identität der Verläufe bis zum
  Wechsel und exakte Grenzwerte. Release-Build und erster 288-Schritte-Lauf
  der Referenz (Entwicklungsprofil 001, Startwert 101) erfolgreich, ca. 11 s.
  Drei vollständige Entwicklungsläufe mit der Referenz gestartet.
- Nächste Schritte sind die reproduzierbare Auswertung und die alternativen
  lernenden Regler. Keine Sichtung der reservierten Vergleichsfälle.

## 2026-12-26 20:36 · 08 · Auswertungs- und Wiederanlaufpfad

- `Research/Study` berechnet die vorab definierten Messgrößen, prüft
  Zeilenfolge und Bilanz und sichert jeden vollständigen Lauf atomar.
  Sechs Python-Tests bestehen. Ein eigener Prozess pro Regelkreis.
- Drei erste Acht-Tage-Läufe des Referenzkerns mit dem Build aus
  `68bde860c` vollständig (135–142 s). Beispiel 001/101 ohne Eingriffe
  erreicht das definierte halbe Signal bei Mehrbedarf nach 52,5 h und
  bei Minderbedarf nach 11 h. Einzelfälle, keine Aussage zum Vergleich.
- 40 Pilotläufe der Referenz mit `campaign.py pilot --arms trio --jobs 3`
  gestartet. Bei Abbruch anhand der Anleitung in `Research/Study`
  fortsetzbar. Nächster Schritt ist der neue Prädiktor mit abgeschaltetem
  und aktivem Lernen und der Vergleich ausschließlich an Pilotfällen.

## 2026-12-26 20:40 · 09 · Zwei unabhängige Bedarfsschätzer

- Eigenes reduziertes Verzögerungsmodell mit Erhalt der virtuellen
  Eingabemengen und kausaler Sensorverfolgung. Stundenweise Aktualisierung
  über exponentiell gewichtete Bilanz bzw. Student-t-Gewichtung von 37
  Bedarfshypothesen. Zusätzlich neutrale Variante für die Ablation.
- Fünf Tests zur Massenerhaltung, Richtungsänderung, Rückkehr, fehlerhaften
  Eingängen und begrenzten Änderungen bestehen. Die Wiederholung der beiden
  ersten acht Tage langen Referenzverläufe (001/101, fest, auf und ab)
  ist über alle CSV-Bytes identisch. Pilotkampagne läuft weiter.
- Die Schätzer wurden bisher nur auf konstruierten Evidenzfenstern geprüft.
  Nächster Schritt ist der Test im rückgekoppelten prädiktiven Regler.

## 2026-12-26 20:42 · 10 · Prädiktiver Regler und negatives Pilotresultat

- Neuer Entscheidungsweg ohne oref: Modellantwort über 210 min, diskrete
  Optimierung einer virtuellen temporären Rate, asymmetrische Kosten und
  Rücksicht auf bereits abgegebene Mengen. Maximale virtuelle Rate
  begrenzt. Keine Mikroboli des neuen Reglers.
- Drei neue Tests für Aussetzer, Schutz bei niedrigen Werten und Kausalität
  bestehen. 120 Läufe aller drei Varianten abgeschlossen. Vollständige
  Fallwerte in `Research/Results/Pilot/initial.csv`, Beurteilung daneben.
- Die dynamischen Schätzer verschlechtern im Mittel die TIR bei steigendem
  Bedarf gegenüber dem gleichen Regler ohne Lernen. Häufige Fehlreaktionen
  bei stabilem Bedarf. Hypothese für die Überarbeitung ist eine verzerrte
  zeitliche Zuordnung von Mahlzeit und verzögerter Abgabe. Als Nächstes
  parallel verzögerte Referenzzufuhr und längere Zeitfenster untersuchen.

## 2026-12-26 20:45 · 11 · Zeitlich angeglichene Referenzzufuhr

- `MatchedEstimate` vergleicht bestätigte mit hypothetischer profilbasierter
  Abgabe nach derselben Verzögerung. Gewichtet fünf und 15 Stunden lange
  Gedächtnisse. Zehn Tests in drei Reglersuiten bestehen. Der alte Bayes-Lauf
  001/101/Anstieg ist nach der Ergänzung bytegleich.
- Alle 40 Pilotläufe gesichert (`Research/Results/Pilot/aligned.csv`).
  TIR bei steigendem Bedarf besser als im ersten Entwurf. 3/4 Fehlreaktionen
  bei stabilem Bedarf und eine verbleibende geringe TBR bei Anstieg sprechen
  gegen eine ungeprüfte Übernahme. Prüfregel und Endpunkte bleiben unverändert.
- Als Nächstes zeitliche Trennung von Tagesgang und bleibendem Wechsel,
  reduzierte Stellwirkung bei unsicheren Signalen und breitere Entwicklungstests.

## 2026-12-26 20:48 · 12 · Tagesvergleich und festgelegte Modellauswahl

- `DailyEstimate` kombiniert gleitende volle Tage mit dem Kontrast gleicher
  Acht-Stunden-Phasen. Bei einem Aussetzer wird die Zuordnung verworfen.
  Modell- und Reglerparameter sind für den systematischen Test getrennt.
- Alle 26 TrioAdapt-Tests bestehen. Der ältere Fall matched/001/101/Anstieg
  bleibt bytegleich. 40 neue Pilotverläufe in `Research/Results/Pilot/daily.csv`.
  Vier von vier dauerhaften Wechseln je Richtung erkannt, keine Fehlreaktion
  in den vier Kontrollfällen. Bei 24 h Dauer je ein versäumtes Signal.
- Die weitere zweistufige Modellauswahl über 513 Varianten ist vor dem
  ersten Suchlauf in `Research/Study/SEARCH.md` festgelegt. Nur 001/002.
  Die Referenzkampagne läuft weiter. Keine Aussage zu den Prüffällen.

## 2026-12-26 20:49 · 13 · Reproduzierbare Entwicklungssuche

- Suchpfad ist nur in SwiftPM enthalten. Parameterbereiche und komplette
  Fallmengen sind fest vorgegeben. `Research/Study/screen.py` wertet
  Verlust und ungünstigstes Fünftel aus und speichert jedes Zwischenergebnis.
- Der unveränderte Pilotfall daily/001/101/Anstieg ist nach Erweiterung der
  Eingänge bytegleich. Fünf der 20 Fälle des Ausgangspunkts zusätzlich mit
  dem getrennten Python-Scoring abgeglichen. Der Basispunkt braucht ca. 0,54 s.
- Als Nächstes den vorab festgelegten Lauf über beide Stufen durchführen,
  während die Referenzkampagne fortgesetzt wird. Profil- und Sensordaten
  des Prüfstands sind zu keiner Zeit Eingaben der Optimierung.

## 2026-12-26 20:56 · 14 · Festlegung für die Schlussauswertung

- Suche mit `ead3a14f9` abgeschlossen, insgesamt 11 892 Verläufe auf 001
  und 002. Beide Ranglisten und alle 96 Entwicklungsfälle des Gewinners
  unter `Research/Results/Search`. Auswahl gemäß Plan, Index 329. Zwei
  von zwölf stabilen Stufe-2-Fällen lösen trotz der Wahl eine Fehlreaktion
  aus. Keine Auswahl nach Einblick in 003–010.
- Koeffizienten aus der Gewinnerzeile in den gemeinsam genutzten Swift-Code
  übertragen. `adapt` lernt, `ablation` behält Faktor und Unsicherheit
  am Anfangswert. Die Vergleichsarme, Szenarien und Auswertungsregeln
  von TA‑01 sind mit diesem Commit festgeschrieben.
- `freeze.py` prüft Auswahl und Swift-Datei. 28 Swift- und acht Python-Tests
  bestanden, einschließlich exakter Übereinstimmung mit dem Suchpunkt.
  Zunächst den Piloten abschließen, die neue Release-Datei sichern und
  dann alle vier reservierten Pläne ausführen. Die Arbeit am iPhone-Target
  verändert diese Messfassung nicht.

## 2026-12-26 21:00 · 15 · Datensicherung der beiden prädiktiven Arme

- Festgeschriebene Release-Datei unter `Research/.build/pilot-v4/trio-study`
  vor weiteren Änderungen kopiert. Alle 80 Piloten und 1 472 reservierten
  Läufe in `Research/Results` gesichert. Je Paar stimmen die Reiz-Hashes
  überein, keine abgebrochenen Verläufe oder Ersatzberechnungen.
- Bei festem Profil mediane Erkennungszeit 16 h bei Anstieg und 18 h bei
  Abfall. In 3/32 stabilen Fällen Fehlreaktion und im Mittel 0,68 Prozentpunkte
  weniger TIR als ohne Nachlernen. Ergebnisse bleiben unverändert erhalten.
- Referenz für alle vier Pläne um 20:59 UTC mit genau derselben Binärdatei
  gestartet, zunächst `primary`. Wiederaufnahme mit den Befehlen aus
  `Research/Results/TA01` und dem bereits kopierten `--binary` möglich.
  Kein vorgezogener Schluss über den Vergleich mit Trio.

## 2026-12-26 21:02 · 16 · Zeitliche Kopplung am technischen Prüfstand

- `BenchLink` und `BenchRuntime` trennen Geräteereignisse, Rechenzustand
  und ausschließlich virtuelle Rückmeldung. Keine Treiberreferenz und
  keine Dosis, Messwerte oder Faktoren in der Statusschnittstelle.
  Alter, Reihenfolge, Wiederholungen und Sitzungswechsel sind definiert.
- Fünf neue Swift-Tests bestanden. 580 aufeinanderfolgende Takte mit
  Zeitabweichungen, ungültige Werte, Neustarts, Sensorwechsel, unklare
  Pumpenrückmeldung, Zeitfehler und 100 konkurrierende Wiederholungen.
- `Research/BENCH.md` dokumentiert Grenzen und Zeitvertrag. Nächste Schritte
  sind die Sperre der Abgabebefehle in Trio und der Anschluss der
  Gerätepfade. Noch kein iOS-Build oder Test mit physischer Hardware.

## 2026-12-26 21:05 · 17 · Abgabegrenze des iPhone-Targets

- Eigene App- und Gruppenkonfiguration. Die App hat keinen direkten
  Pumpenpfad mehr für Abgabe, Abbruch, Profil- oder Limitänderungen.
  Den bisherigen Therapiezyklus im APS-Manager durch Verbrauch eines
  bestätigten Prüftakts ersetzt. Positive und automatische Anfragen
  erhalten eine explizite Ablehnung. Push-Aufträge sind vom Eingang getrennt.
- Swift-Parser für geänderte App-Dateien und neue iOS-Hosttests erfolgreich.
  Statische Prüfung von 869 Swift-Dateien sowie zwei Tests der Suche nach
  Pumpenaufrufen bestehen. Kein Xcode-Lauf in dieser Linux-Prüfung.
- Die Sperre gilt für die untersuchten App-Pfade. Geräteinterne Abläufe
  und Einrichtung bleiben außerhalb des Nachweises. Keine Freigabe zur
  Anwendung am Menschen. Als Nächstes zeitliche Kopplung an reale
  Delegates, Prüfansicht und eigenständige Prüfung des iOS-Builds.

## 2026-12-26 21:08 · 18 · Anschluss an die vorhandenen Gerätedienste

- Lokale Messungen aus Glukosesimulator und aktuellem Plugin werden nach
  dem regulären Speicherpfad einem neuen Prüftakt zugeordnet. Die Antwort
  der Pumpenabfrage erfordert einen bekannten stabilen Zustand. Veraltete
  Rückrufe, Wechsel und der Hintergrundübergang sind berücksichtigt.
- Den automatischen Start der App-Telemetrie und von Crashlytics entfernt.
  Bestehende Geräteablagen und andere Dienste sind davon unabhängig.
- Statische Prüfung auf die neuen Übergabepunkte erweitert, zwei Python-Tests
  bestanden. Geänderte Swift-Dateien einschließlich Hosttest mit
  MockPumpManager erfolgreich geparst. Keine Ausführung der iOS-Dienste
  unter Linux. Nächste Schritte sind ein ausführbarer iOS-Buildcheck und
  die native Oberfläche für die virtuellen Paare und den Zeittest.

## 2026-12-26 21:09 · 19 · Reproduzierbare iOS-Buildprüfung

- `Research/Support/apple.sh` verwendet das originale Workspace und
  die Schemes Trio und Trio Tests. Getrennte generische Geräteprüfung
  und ad hoc signierter Simulator. Keine Teamdaten oder Verteilung.
- Bash-Syntax geprüft, aktuell zwölf iOS-Suites ausgewählt. Linux meldet
  wie vorgesehen die fehlende Xcode-Umgebung mit Status 2. Die Prüfung
  mit einem macOS-Runner folgt gesondert.

## 2026-12-26 21:10 · 20 · Einmalige Ausführung mit Xcode 27 angefordert

- Apple-Buildcheck ausschließlich auf diesem Entwicklungsbranch und an den
  exakten Vorgängercommit gebunden. Nur Leserechte, keine Zertifikate,
  Secret-Übergabe, TestFlight, Veröffentlichung oder zeitgesteuerte Aktion.
- Der Ausgang des externen Buildchecks wird separat vermerkt.

## 2026-12-26 21:14 · 21 · Auswertung direkt in Swift

- `Replay` und `Readout` berechnen die virtuellen Verläufe und Zeitanteile
  im bestehenden Target. Die reduzierte Ansicht stellt keine Pumpenbefehle
  bereit. Unterdrückung synthetischer oref-Logs nur innerhalb der jeweiligen
  Aufgabe. Kein globaler Wechsel der Protokollierung.
- Vier Swift-Tests bestanden. Fall 007/4103, 24 h Abfall, festes Profil,
  exakt 1 724 von 1 728 im Ziel, zwei unter 70, 13 h bis zur Erkennung
  und 14 h bis zur Rückkehr. Abbruch, Defekte und Messlücken geprüft.
- GitHub bestätigt Commit und Datei des Buildchecks, liefert bislang
  keinen Actions-Lauf. Abruf der administrativen Actions-Einstellungen ist
  mit der vorhandenen Verbindung nicht erlaubt (HTTP 403). Die offizielle
  Runnerliste führt xcode-27, actionlint 1.7.12 kennt das Label noch nicht.
  Keine Änderungen an Repository-Einstellungen. Nach Integration der
  Ansicht den Apple-Buildcheck erneut überprüfen.

## 2026-12-26 21:15 · 22 · Vollständiger Pilot mit Originalarm

- Referenzpilot in 2 345,4 s mit drei parallelen Prozessen abgeschlossen.
  Alle 40 Fälle vollständig, Reize in allen drei Armen identisch.
- Mit festen Profilen TIR bei beiden dauerhaften Änderungen höher, beim
  24-h-Abfall und in der Kontrolle niedriger. Profilregel insgesamt je
  ein Eingriff. Bei Adapt ein Tag nach Ende des Abfalls im Fall 001/101.
  Dieser Verlauf wird später als Gegenbeispiel betrachtet.
- Rohdaten und Tag der Änderung kontrolliert. Die Hauptserie hat zehn
  vollständige Trio-Fälle und läuft unverändert weiter. Keine nachträgliche
  Änderung von Auswahl, Schwellen oder Hauptregler.

## 2026-12-26 21:18 · 23 · Wiederholbarer direkter Vergleich auf dem Telefon

- Asynchrone Ereignisfolge mit Abbruch und expliziter Neuberechnung der
  Referenz. `app_data.py` prüft und erzeugt reduzierte Ansichtsdateien aus
  vollständigen synthetischen Fällen. Erster Block 003/4101 mit allen zehn
  Hauptfällen eingebunden. Der Algorithmus hat keinen Zugriff auf die Kopie.
- Python-Rückprüfung und zwei Swift-Tests bestanden. Die Lesefunktion
  verweigert Verwechslungen von Profil, Startwert und Version. Die beiden
  laufend berechneten Arme kommen vor der Referenzkopie an.
- Nach Abschluss der vollen Hauptserie alle Blöcke gegen die Hashwerte
  der Referenz prüfen. Nächster Schritt ist die Einbettung in Home.

## 2026-12-26 21:19 · 24 · Lebenszyklus des interaktiven Vergleichs

- Gemeinsames mit Observation beobachtbares Modell für die Ansicht.
  Wechselt der Fall, kann ein alter Bericht den neuen nicht ersetzen.
  Lokale und gespeicherte Referenzen werden getrennt gekennzeichnet.
- Zwei weitere Swift-Tests bestanden. Auswahl während eines laufenden
  Versuchs geändert, Abbruch der Referenz geprüft und ungültiges Profil
  ohne Veröffentlichung von Teilwerten verworfen. Die Schicht verwendet
  Foundation und Observation, ohne Zugriff auf Geräte oder Nutzerdaten.

## 2026-12-26 21:24 · 25 · Integration in die vorhandene iPhone-App

- Forschungs-Einführung und mittlerer Home-Tab im bestehenden Trio-Target.
  Die anderen Stacks bleiben erreichbar und tragen eine Prüfstand-Markierung.
  Keine zusätzliche App. Lokale Berechnung, 21 Szenarien, Wechsel zwischen
  Original und ausgeschaltetem Lernen, Zeitachsen mit Messlücken, Schieberegler,
  Zielbereich, beide Tiefbereiche, Rettungen und Eingriffe integriert.
- Der Gerätebereich benutzt die bestehenden Router-Ziele für CGM und Pumpe.
  Bestätigung physischer Trennung, flüchtige Zustände und Zeitprüfung. Den
  automatischen Start des klinischen Nicht-Loop-Alarms entfernt.
- Parser für alle sechs neuen und beide geänderten SwiftUI-Dateien,
  SwiftFormat für die neuen Dateien und statische Prüfung erfolgreich.
  Diese Prüfungen sind keine iOS-Typprüfung und kein physischer Test.
  Die Xcode-Verifikation und Hosttests werden erneut angefordert.

## 2026-12-26 21:25 · 26 · Tests für sichtbare App-Integration

- iOS-Hosttests für Vergleichsübersicht, Diagramm, 320/393/430 Punkte,
  helle und dunkle Darstellung sowie größere Schrift. Prüfung auf
  eindeutige Szenarioauswahl. Der Gerätebuild prüft zusätzlich arm64,
  App- und Gruppennamen sowie die mitgelieferte Referenzdatei.
- Shell-Syntax und Swift-Parsing bestanden. Die erste Buildanforderung
  erscheint nach 15 Minuten weiterhin ohne registrierten Lauf. Den zweiten
  Check auf den neuen Testquellpfad und den exakten vorigen Stand begrenzt.
  Ein erfolgreicher Xcode- oder Simulatorlauf ist weiter unbestätigt.

## 2026-12-26 21:27 · 27 · Zusatzprotokoll für dynamische Trio-Optionen

- TA‑02 vor den zusätzlichen Simulationen dokumentiert. Je 320 identische
  Fälle für die logarithmische und sigmoidale Dynamik mit Anpassung der
  Basalrate. Die historische Tagesmenge wird in beiden Armen nach
  demselben, ausschließlich virtuellen Empfangsmodell konstruiert.
- Originalcode für Historiengrenze, 2-h- und 10-Tage-Mittel, Gewichtung
  und `DynamicISF` geprüft. Die Modelleingabe aus einer künstlichen
  Vorgeschichte ist eine Einschränkung. Keine Ersetzung der Primäranalyse.
- Nächste Schritte sind Tests der Tagesbilanz, Prüfung unveränderter Aufrufresultate
  ohne Zusatzoption und die beiden Messserien.

## 2026-12-26 21:33 · 28 · Tagesbilanz und zusätzliche Referenzarme

- Aus der virtuellen Quittungshistorie die rollenden Eingaben an Trios
  Originalfunktionen berechnet. Die dynamischen Konfigurationen sind eigene
  Versuchsarme. Kein Eingriff in Oref und keine Verwendung von Patientendaten.
- Drei Tests der dynamischen Referenz samt unabhängigem 11-Tage-Summenvergleich
  und alle 14 bisherigen Paritätsbeispiele bestanden. Nach dem Release-Build
  je 2 304 Zeilen für 003/4101, Anstieg, fest, nominal in Trio, Adapt und
  Ablation bytegenau mit den eingefrorenen TA‑01-Verläufen verglichen.
- TA‑02-Binärdatei (Linux, Swift 6.2.3) SHA-256
  `55880fd08abe563671c96da880f467df3b30e08aa8d82c3a1948d1b616f86da9`.
  Nächster Schritt ist der logarithmische Vergleich parallel zur
  unveränderten Hauptreferenz. Ergebnisse erst nach vollständiger Prüfung.

## 2026-12-26 21:37 · 29 · Auswertung und Gegenprobe ohne Lernen

- Exakte Falllisten, Zeitfenster, Reizgleichheit, Quoten und tägliche Summen
  vor dem Paarvergleich geprüft. Strikte 14-teilige Regel ohne Toleranz.
  Profilweises Resampling mit 10 000 Ziehungen. Für Entscheidungsgrößen
  ganzzahlige Zeitschritte bzw. Brüche bis zur Intervallinterpolation.
- 17 Python-Tests der Mess- und Suchwerkzeuge einschließlich Fehlerfällen,
  Zensierung, Schwellen und Clusterbildung bestanden. 44 TrioAdapt-Tests
  im Swift-Paket bestanden. 2 545 aggregierte Messgrößen aus Pilot gegen
  Trio und vier vollständigen Plänen gegen die ausgeschaltete Lernfunktion.
- Die kontrollierte Abschaltung zeigt eine TIR-Differenz von −3,49 Punkten
  am Tag nach vorübergehendem Minderbedarf mit Lernen. Störungen durch
  ungemeldete Mahlzeiten und Sensorversatz sind wesentliche Gegenbeispiele.
  Die Hauptreferenz und die logarithmische Variante laufen weiter. Kein
  Wechsel der festgelegten Fassung anhand dieser Daten.

## 2026-12-26 21:38 · 30 · Wiederanlauf und Zwischenprüfungen

- Vor der ersten Teilsicherung den Export auf lückenlose Gruppen ganzer
  Profile begrenzt. Prüfung des historischen Programms, des Manifests,
  aller Reizfolgen und früherer Zwischenstände. Unvollständige Daten
  bleiben von der Auswertung ausgeschlossen. Der Abschluss verlangt die
  ganze Kampagne ohne Fehler und eine zweite identische Auswertung aus
  den Rohdaten.
- 19 Python-Tests bestanden. Auch fehlende Dateien, noch nicht umbenannte
  Teildateien, falsche Zeitzone, Binärdatei und Fallauswahl abgedeckt.
- Die Ergebnisdateien ermöglichen eine Kontrolle der späteren
  Rekonstruktion. Die großen lokalen Rohverläufe selbst bleiben außerhalb
  von Git und müssten nach einem Verlust neu berechnet werden.

## 2026-12-26 21:39 · 31 · Einstieg in den Forschungsbranch

- Projektstartseite im Repository auf die Forschungsfrage, Gerätetrennung,
  Reproduktion, Auswertung und den echten App-Pfad ausgerichtet. Direkte
  Verweise zum unveränderten Original und auf alle Lizenzhinweise erhalten.
  Die üblichen Therapie- und Distributionsanleitungen gelten hier nicht.
- Arbeitsregeln um die Wiederaufnahme angefangener Messungen und die
  getrennten Grenzen von Linux, Simulator und Gerät ergänzt. Lokale Links
  im neuen README geprüft. GitHub meldet weiterhin keine Apple-Buildläufe.
- Als Nächstes Übertragbarkeit auf eine andere Modellstruktur untersuchen
  und die ersten vollständigen Profilblöcke der Referenz sichern.

## 2026-12-26 21:43 · 32 · Zweite Modellfamilie und versetzte Tageszeiten

- Vor den zusätzlichen Reglerläufen TA‑03 festgelegt. Acht eigene
  Parameterkombinationen eines Hovorka-Modells, 160 Verläufe je Arm.
  Geänderte Elimination als zweite Art, den Bedarf zu verschieben.
  Wechsel und Prüfuhr je nach Fall zu acht verschiedenen Tageszeiten.
- Drei Publikationen zu Aufbau und Parametern abgeglichen. In der
  Gleichung für die endogene Glukoseproduktion unterscheiden sich zwei
  Quellen um Faktor zehn. Wahl, Einheitenprüfung und Begrenzung auf
  nichtnegative Produktion im Plan dokumentiert. Numerische Gegenprobe
  und stationäre Tests vor der Reglerauswertung vorgesehen.
- Die Verfahren und Koeffizienten von TA‑01 bleiben gesperrt. Die
  explorativen Änderungen an der Lernlogik erhalten eigene Testfälle.

## 2026-12-26 21:43 · 33 · Erster vollständiger Referenzblock und App-Daten

- TA‑01, 003, Startwerte 4101 bis 4104. Alle 40 Rohverläufe erneut
  ausgewertet, externe Reize gegen beide prädiktiven Arme und
  Vollständigkeit des Blocks geprüft. Teilsicherung 40/320 mit SHA-256
  `ca0237773cb8e9132c2cbd86d2b38c0c93b51e680c9b2d8fbe2b8404aef1c47f`.
- Die vier reinen Anzeigedateien für den App-Vergleich aus denselben
  40 Verläufen erzeugt und kontrolliert. Der bereits vorhandene erste
  Zehnerblock ist unverändert. Abschlussabgleich gegen die endgültige
  Falltabelle steht noch aus.

## 2026-12-26 21:44 · 34 · Unabhängige numerische Vergleichswerte für TA-03

- Stationären Zufluss über eine Nullstelle und Zwölf-Stunden-Verläufe
  separat mit Python und SciPy DOP853 berechnet. Andere Zustandsreihenfolge
  und Einheiten als im vorgesehenen Swift-Löser. Neustart an jeder
  Unstetigkeit einschließlich Mahlzeiten, Zufluss und Eliminationswechsel.
- Acht stationäre Werte und 288 Messpunkte aus Plasma und verzögertem
  Zustand erzeugt und durch eine zweite Ausführung reproduziert. Das
  Signal enthält hohe und niedrige Werte. Es ist kein Reglerlauf.
- Nächste Prüfung ist die unabhängige Swift-Integration einschließlich
  Bilanz und Rückkehr ins Nüchterngleichgewicht.

## 2026-12-26 21:49 · 35 · Zweite Stoffwechselstrecke und langsames Abklingen

- Unabhängige Swift-Integration mit elf Zuständen. 288 Glukosewerte gegen
  DOP853 mit höchstens 0,000022 mg/dl Abweichung. Bilanz über Glukose,
  Verdauung und Insulin, analytische Mahlzeitenantwort und Eingabefehler
  geprüft. Ursprungssignal nach Erweiterung der Python-Prüfung unverändert.
- Erster Test auf Gleichgewicht binnen 120 h gescheitert. Für Profil 106
  eine Halbwertszeit von 16,75 h aus der Austauschmatrix berechnet. Die
  unabhängige Integration reproduziert den Restfehler −0,18628982 mg/dl.
  Beide Zeitpunkte bleiben getestet. Nach 288 h maximaler Rest 0,000179
  mg/dl. Keine Änderung der Kriterien für den eigentlichen Reglervergleich.
- Alle fünf Modelltests in Swift und beide Python-Prüfungen bestanden.
  Anbindung an denselben virtuellen Regelkreis und Nachweis unveränderter
  Primärläufe sind die nächsten Schritte.

## 2026-12-26 21:53 · 36 · Gemeinsamer Regelkreis für beide Strecken

- Umgebungszustand und Regler durch `VirtualWorld` getrennt. Nur die
  Umgebung besitzt Modell, Reizfolge und Zeitpunkt der Störung.
  Mahlzeitenrotation gegen Tagesuhr, unveränderte Sensorfehler und
  identische Beobachtungen bis zum Wechsel mit neutralem Testregler geprüft.
- 53 Swift-Tests, 20 Python-Tests und statische Prüfung der 881
  App-Quelldateien bestanden. Die 73 ursprünglichen Eingaben des
  Algorithmus-Targets sind byteidentisch zur Referenz. SHA-256 der
  TA‑03-Release-Datei
  `767a5ffee6a3172f3486dceb428e219dfcb32a6fb5f8bea10276065bbd36b007`.
- Zusätzliche Regression mit vollständiger Neuberechnung sämtlicher
  1 472 prädiktiver TA‑01-Verläufe und einer Acht-Tage-Referenz gestartet.
  Die TA‑03-Auswertung bleibt separat. Aufbau des Modellvergleichs in
  der App und die zweite Lernvariante folgen.

## 2026-12-26 21:55 · 37 · Übertragbarkeit der Lernfunktion

- 320 vollständige TA‑03-Läufe, 160 überprüfte Paare mit identischen
  externen Reizen. Beide dauerhaften Wechsel in je 16/16 Fällen binnen
  48 h erkannt. Bei Anstieg trotz mehr Zielzeit auch mehr Zeit unter
  70 und 54 mg/dl sowie zehn statt acht modellierte Änderungen.
  Fünf der 14 Kriterien gegenüber der Kontrollfassung verfehlt.
- Bei Abfall trotz relativer Verbesserung absolut hohe Belastung.
  Beispiel 107/8101 mit 21 simulierten Rettungen und Minutenminimum
  41,9995 mg/dl im Modell. Keine Streichung oder Parameteränderung.
  Detailtabellen und Gegenbeispiel unter `Research/Results/TA03`.
- Die Originalreferenz dieses Zusatzplans wird mit derselben eingefrorenen
  Release-Datei ausgeführt. Die bisherigen Werte vergleichen ausschließlich
  die Varianten mit und ohne Nachlernen.

## 2026-12-26 21:58 · 38 · Beide Modelle im vorhandenen iPhone-Prüfstand

- Modellwechsel mit zusammengehörigen Profilen, Startwerten und Szenarien
  als eine Zustandsänderung. Zeitachse mit versetztem Beginn, Messlücken
  und Tagesauswertung beider niedrigen Bereiche. Interne Reaktionszeiten
  nur bei festem Profil. Wiederaufnahme bei unterbrochenem Datenaufbau.
- Der iPhone-Modellcode reproduziert Zeitpunkte und Anteile aus
  106/8102, kurzer Abfall. Zwölf ausgewählte Swift-Tests und 22
  Python-Tests bestanden. Alle 40 momentan gespeicherten App-Verläufe
  gegen Tabellen und Rohdaten geprüft. SwiftUI-Quellen geparst,
  Renderprüfung auf einem Apple-Host weiter offen.
- Unabhängig vom App-UI hat `replay_audit.py --sample-trio` mit dem
  TA‑03-Build **1 473/1 473** vollständige Rohverläufe exakt reproduziert.
  Alle prädiktiven TA‑01-Fälle sowie die Referenz 003/4101, Anstieg, fest.

## 2026-12-26 22:03 · 39 · Neue Lernhypothesen und separater Testbestand

- Vor der Implementierung TA‑04 festgelegt. Kurzfristige Gegenbewegung
  und Schätzung der Prognosefehler je Horizont getrennt und gemeinsam
  prüfen. Vier einschlägige Forschungsabstracts und deren Grenzen im
  Versuchsplan zusammengefasst.
- Nur vier neue technische Entwicklungsprofile und die beiden bisherigen
  Entwicklungsprofile für die Auswahl. Acht andere Varianten nach festem
  Stichprobenverfahren mit versetzten Startzeiten für eine neue Prüfung
  mit 80 Fällen je Arm reserviert. Wiederholungen früherer Ergebnisfälle
  mit einer neuen Methode sind explorativ.
- Nächste Schritte sind ein unabhängiger Eingabe- und Zeittest,
  anschließend Vergleich der isolierten Erweiterungen in der Entwicklung.

## 2026-12-26 22:06 · 40 · Stratifizierte Testprofile und Entwicklungssperre

- Acht vorab festgelegte Hyperwürfelpunkte und Tageszeiten reproduzierbar
  erzeugt. Der Entwicklungszugang kennt nur 001–002 und 901–904 sowie
  separate Startwerte. Die TA‑03-Matrix akzeptiert ebenfalls keine neue
  Testvariante. Keine geschlossenen Reglerläufe im reservierten Bestand.
- Sechs Swift-Tests der Grenzen und der zeitlichen Zuordnung beider
  Modellfamilien sowie zweite Erzeugungsprüfung mit SciPy bestanden.
  Bei neutralem Testregler unterscheiden sich die Eingangswerte bis
  zum ersten Wechselschritt nicht zwischen Anstieg und Abfall.
- Als Nächstes zeitverzögerte Zuordnung von Prognosefehlern zu den
  jeweiligen früheren Zuständen und Prüfung ihrer Kausalität.

## 2026-12-26 22:09 · 41 · Verzögertes Lernen der eigenen Prognosefehler

- Für sieben Horizonte werden nur bereits fällige Vorhersagen bewertet.
  Die spätere Zuordnung verwendet die wirkliche Folge virtueller Aktionen
  statt einer unterstellten konstanten Zufuhr. Rekursive Regression und
  einseitiges rollendes Fehlerquantil getrennt geführt.
- Fünf Swift-Tests bestanden. Bei einem exakt passenden Testmodell mit
  unvorhersehbaren Folgeaktionen über 600 Takte ist die Summe der
  absoluten Zuordnungsfehler je Horizont kleiner als 1e−8. Mahlzeit,
  Lücke, Lernzeitpunkt, Ausreißer und Quantilwechsel separat geprüft.
- Formeln und Einschränkungen in `Research/Model/CALIBRATION.md`.
  Der neue Baustein steuert noch keinen Lauf. Als Nächstes Reaktion
  auf ein Ende der Bedarfsänderung und Verwechslung mit Mahlzeiten.

## 2026-12-26 22:12 · 42 · Gegenbewegungen und mehrdeutige Anstiege

- Ergänzende Bedarfsschätzung aus überlappenden Tageswerten und einzeln
  gepaarten Stunden. Gegenläufige Stunden können eine alte Schätzung bis
  zum Neutralwert zurücknehmen. Eine auffällige Steigung ohne jüngere
  Meldung schwächt nur die Evidenz für einen Anstieg.
- Fünf isolierte Swift-Tests bestanden. Nach einem rechteckigen Impuls
  liegt der Faktor im konstruierten Signal innerhalb von sechs Stunden
  wieder höchstens 10 % von der Basis entfernt. Wiederkehrende Phasen,
  niedrige Werte, Ausfälle und einzelne Ausreißer separat geprüft.
- Weder die Erkennung eines tatsächlichen Essens noch eine Verbesserung
  der Zielzeit ist damit nachgewiesen. Die beiden neuen Komponenten
  werden jetzt im geschlossenen synthetischen Regelkreis verglichen.

## 2026-12-26 22:15 · 43 · Beide Erweiterungen in der virtuellen Planung

- Zwei unabhängige Schalter für die neue Bedarfsschätzung und die
  Prognosekorrektur. Jede Horizontkorrektur wird nur am zugehörigen
  Planungspunkt angewandt. Die zusätzliche Reserve berücksichtigt die
  bereits enthaltene Streuung. Keine Veränderung an Pumpentreibern.
- 13 Swift- und 22 Python-Tests bestanden. Bei Korrekturgewichten null
  exakt gleiche Entscheidungen, Quittungen und Modellglukose wie mit
  beiden jeweiligen Grundverfahren. Eingabesperren auch am kompilierten
  Werkzeug geprüft. Während eines früheren Builds geänderte CLI-Datei
  führte zum Abbruch, der anschließende Build und Tests waren erfolgreich.
- Den ersten 336-Fälle-Entwicklungsplan pro Arm dokumentiert. Release
  SHA-256 `60b27633367e4f6c7066fdab01fd41d48de73481c384e1bbb2d43361e066a9bf`.
  Erneute Regression der gesperrten TA‑01-Arme läuft. Neue Armnamen
  werden ausschließlich bei den Entwicklungseingaben akzeptiert.

## 2026-12-26 22:20 · 44 · Erster Vergleich der neuen Komponenten

- 1.344 Entwicklungsläufe auf vier Arme verteilt. Die 224 Gruppenergebnisse
  in `Research/Results/Forecast` lassen sich aus den Paaren bytegleich
  reproduzieren. Alle 1.472 früheren TA‑01-Verläufe mit und ohne Lernen
  blieben mit dem neuen Programm einschließlich der Dateihashes identisch.
- Die Prognosekorrektur senkt im Hovorka-Entwicklungssatz die Sensor-TBR70
  im Mittel von 2,286 auf 1,039 %. Die neue Schätzung allein verschlechtert
  diesen Wert. Bei simglucose fallen Sensor und tatsächliche Modellwerte
  in ihrer Richtung auseinander. Kein Vergleich mit dem originalen Trio.
- Die Trennung beider Werte und die Nachteile bei Tempo und Zielzeit werden
  bei der Suche berücksichtigt. Die neue Testserie ist weiter gesperrt.

## 2026-12-26 22:21 · 45 · Zweiter vollständiger Profilblock des Originalalgorithmus

- TA‑01 umfasst jetzt 80 von 320 Referenzläufen der Hauptserie, aus den
  komprimierten Verläufen neu bewertet. Die ersten 40 bleiben bytegleich.
  Der Zwischenstand bleibt als `.partial.csv` von der Auswertung getrennt.
- Vier zusätzliche lokale Vergleiche für das iPhone mit je zehn Fällen
  des virtuellen Profils 004 erzeugt. Alle acht Pakete anhand der
  Ereignisprüfsummen und Ergebnisse erneut geprüft.
- Der Referenzlauf setzt mit Profil 005 fort. Die dynamische Trio-Variante
  ist ein getrennter Versuch und bleibt von diesem Ergebnis ausgeschlossen.

## 2026-12-26 22:24 · 46 · Rückrufe im Geräteprüfstand absichern

- Unterschiede bei synchronen Rückgaben und Zwischenspeichern der sechs
  Pumpenmanager im Gerätekatalog untersucht. Asynchrone Statusprüfung nach
  dem Rückruf, getrennte Abbruchgründe und Zeitdifferenz in der iPhone-Ansicht.
  Unveränderte Schranken für Aktualität. Keine zusätzlichen Treiberaufrufe.
- Sensortausch bei gleicher Managerinstanz, unsichere Datenpakete, Ereignisse
  und Verfügbarkeitsverlust beenden den Test. Abnahmematrix und Grenzen in
  `Research/DEVICE_MATRIX.md` ergänzt.
- Sieben Swift-Tests bestanden, darunter 1.440 Minutensignale mit 288 Takten
  und eine Sechs-Minuten-Zwischenspeicherung. Einen unzulässigen mutierenden
  Aufruf in einem Swift-Testmakro in eine lokale Variable aufgelöst.
  App-Dateien geparst, statische Prüfung von 886 Swift-Dateien und zwei
  Support-Tests bestanden. Kein Xcode- oder Gerätebefund.

## 2026-12-26 22:25 · 47 · Zweite Zeitbasis für die Gerätesitzung

- Ein abrupter Vorwärtssprung der Systemuhr konnte wie ein korrektes
  Fünf-Minuten-Intervall aussehen. Die Sitzung prüft jetzt die seit
  ihrem Start vergangene Dauer zusätzlich mit `ContinuousClock`.
  Über zwei Sekunden Abweichung führen zum Abbruch. Zeitstempel von
  Geräten werden dadurch weder geändert noch ergänzt.
- Acht Swift-Tests einschließlich Sprüngen in beide Richtungen, exakten
  Grenzwerten und konkurrierenden Rückmeldungen bestanden. Statische
  Trennungsprüfung bestanden. Hardware und iOS-Laufzeit weiter offen.
- Nächster Forschungsstand ist die vorab festgelegte zweite Auswahlrunde
  mit zwei unabhängigen Modellfamilien und getrennten Tieffehlern.

## 2026-12-26 22:27 · 48 · Auswahlverfahren TA‑04 vor der Suche festgelegt

- 512 Halton-Punkte und der erste Entwurf, 42 Entwicklungsfälle in
  Stufe eins. Erste 24 plus Startpunkt in 504 neuen Entwicklungsfällen
  je Variante. Die bisherigen 15 TA‑01-Koeffizienten bleiben fest.
- Die Zunahme von Tiefs wird für Sensor und Modell sowie die zwei
  Modellfamilien getrennt bewertet und hat Vorrang. Zusätzlich Verlust
  an Zielzeit, Folgetag, Rückkehr, Erkennungszeit und schwerste Verläufe.
  Der Vergleichsregler dieser Phase ist die gesperrte TA‑01-Auswahl.
- Plan gegen den Ereigniskatalog, die Zeitfenster und die Prüfregeln
  geprüft. Noch keine systematische Suche und keine Öffnung von TA‑04.

## 2026-12-26 22:29 · 49 · Geschlossene Fallmatrix und Zählwerte für die Suche

- Festes Swift-Werkzeug für 513 Kombinationen und den getrennten
  Vergleichsregler. Kein freier Dateieingang. Pro Fall nur ganzzahlige
  Ereignisse, Messabdeckung und eine Prüfsumme über alle äußeren Eingaben.
  Bei einer Messlücke unterscheiden sich die Nenner von Sensor und Modell.
- Sieben Swift-Tests in zwei Testsammlungen bestanden. 42 und 504 Fälle
  ohne Überschneidung der Startwerte, 513 verschiedene Parametersätze,
  Grenzwerte der Zeitfenster, zensierte Zeiten und getrennte Zählwerte
  gegen eine vollständige Entwicklungsspur geprüft.
- Vor der Hauptsuche folgt der unabhängige Vergleich des neuen verkürzten
  Ergebnispfads mit der vollständigen CSV-Ausgabe. Keine neue Testgruppe
  wurde angesteuert.

## 2026-12-26 22:33 · 50 · Zweite Auswertung gegen alle 1092 vollständigen Verläufe geprüft

- Vor der Parametersuche die beiden Referenzpunkte −1 und 0 über 42 und
  504 Fälle je Verfahren auf dem normalen CSV-Weg einzeln gerechnet.
  1.092 Übereinstimmungen bei allen Zählwerten und Prüfsummen der äußeren
  Eingaben. Keine Verwechslung der 1.728 Modellpunkte mit Lückentagen.
- 29 Python-Tests bestanden. Negative Prüfungen für manipulierte Eingaben,
  alte Berechnungen und unzulässige Kommandozeilen erfolgreich. Vorrang
  der Tiefenprüfung mit exakten Brüchen umgesetzt.
- Swift-Stand `87448485d`. SHA-256 des Release-Programms
  `22ae08a311fc8b5e77af1fdefe7c69e9729bd2dac2e45baf01f57f61e35fbf87`.
  Die Prüfsummenliste bindet Parameterplan, Auswertung und Programm.
  Anschließend startet die vorab festgelegte Suche mit einem Prozess.

## 2026-12-26 22:35 · 51 · Vollständige Neuberechnung der Rangfolge vorbereitet

- `forecast_freeze.py` erzeugt die Parametersätze unabhängig aus den
  Nummern, prüft alle Zählwerte und verlangt Übereinstimmung jeder
  Tabellenzeile beider Stufen. Kein automatisches Überschreiben einer
  vorliegenden Festschreibung.
- 32 Python-Tests bestanden. Vertauschte Ränge, veränderte Zähler und
  fehlende Varianten werden in separaten Manipulationstests verworfen.
  Die erste Stufe läuft noch, bislang keine Auswahl.
- Anschließend mit `--first-only` die erste Stufe sichern. Nach der
  zweiten Stufe beide Tabellen in `Research/Results/Forecast/Search`
  prüfen und die Swift-Festschreibung erzeugen.

## 2026-12-26 22:39 · 52 · Prüfversion auch auf dem iPhone-Startbildschirm erkennbar

- Bei der Paketprüfung eine Überschreibung des Namens durch alle
  22 Lokalisierungen gefunden. Beide Namensschlüssel korrigiert, ein
  eigenes Symbol aus der Wellenform des Prüfstands erstellt und die
  Wahl eines regulären Trio-Symbols für diesen Branch entfernt.
- Neue Identitätsprüfung für Workspace, Trio-Target, Testhost, Gruppen,
  URL-Schema und Symbol. Der Apple-Lauf prüft außerdem das fertige Paket
  und alle mitgelieferten Projektionen. Die Basis bleibt im selben Target.
- Fünf Support-Tests einschließlich veränderter Testpakete bestanden.
  RGB-Export mit 1024 × 1024 Pixeln, Swift-Parser und 887 Dateien der
  statischen Trennungsprüfung kontrolliert. Kein gebautes iOS-Paket
  in der Linux-Umgebung, GitHub weiterhin ohne Apple-Lauf.

## 2026-12-26 22:42 · 53 · Apple-Prüfung mit Nachweis pro Testsammlung

- Bei der zusätzlichen Typprüfung ohne Swift-Paket-Schalter wurden
  101 gemeinsame Quellen und 21 portable Testdateien erfolgreich
  geprüft. Nur die Logging-Hilfe und zwei Linux-Hilfsmodule zugeschaltet.
  Kein SwiftUI- oder Gerätetest.
- Eigene Host-Prüfung der eingebetteten App-Identität. Der Apple-Lauf
  kontrolliert nun alle 22 Testnamen und mindestens 72 Deklarationen im
  Ergebnisbaum. Sieben Support-Tests mit künstlichen Testdaten bestanden.
- GitHub meldet weiterhin null Actions-Läufe und null Prüfläufe für beide
  einmaligen Versuche. Historisches Beispiel aus aktiven Workflows
  verschoben. Keine Änderung der GitHub-Einstellungen. Der native Build,
  seine Ergebnisprüfung und der physische Prüfstand sind weiter offen.

## 2026-12-26 22:44 · 54 · Vorabplan TA‑05 für seltenere Profilprüfungen

- Zwei Gelegenheiten statt fünf im selben sechstägigen Modell. Gleiche
  Beurteilung anhand der letzten 24 Stunden. Hauptvergleich der neuen
  Kombination gegen die tägliche Trio-Referenz und getrennte Vergleiche
  mit demselben Regler und mit identischer Terminzahl.
- Vorab acht Bedingungen festgelegt. Auch ausgelassene Anlässe, Modell-
  und Sensortiefs, Rettungen und der Folgetag werden untersucht.
  Die Prüffrequenz selbst ist im Modell vorgegeben.
- Der Zusatzplan verwendet die noch ungeöffnete Gruppe 201–208.
  Entwicklungsstufe eins von TA‑04 läuft, keine Variante ausgewählt.
  Die früheren Kampagnen und ihre Kriterien bleiben unverändert.

## 2026-12-26 22:45 · 55 · Erste Stufe vollständig rekonstruiert

- Alle 21.588 Entwicklungsfälle einschließlich Referenz pro Fall
  gespeichert. Alle 513 Ränge aus den Zählwerten und unabhängig
  erzeugten Parametern reproduziert. 497 Kombinationen erreichen P = 0.
- Die Startvariante liegt auf Rang 189. Damit treten exakt 25 Varianten
  jeweils in 504 neuen Entwicklungsfällen an. Die zweite Stufe läuft.
  Der erste Rang der Vorauswahl ist keine Festlegung für die App.
- Zur Nachprüfung dient `python3 Research/Study/forecast_freeze.py --first-only`.
  TA‑04 und TA‑05 bleiben bis zur gesicherten Auswahl ungeöffnet.

## 2026-12-26 22:47 · 56 · Seltenere Beurteilung und ausgelassene Anlässe

- Zwei festgelegte Termine als eigener Modellzustand. Ein fehlender
  Termin führt auch nicht zum nachträglichen Lesen älterer Messungen.
  Für die Kommandozeile bis zur Festschreibung gesperrt.
- Der unabhängige Python-Beobachter rekonstruiert die Regel aus dem
  vorigen Tag und betrachtet ausgelassene Gelegenheiten ohne Eingriff.
  Alle äußeren Einflüsse und die Verläufe bis zur ersten abweichenden
  Profiländerung müssen übereinstimmen.
- 13 Swift- und 35 Python-Tests bestanden. Unter anderem ein kontrollierter
  Wechsel ausschließlich an ausgelassenen Tagen und manipulierte
  Präfixe. Nach dem Freischalten werden die historischen vollwertigen
  Verläufe erneut anhand ihrer Hashwerte geprüft.

## 2026-12-26 22:49 · 57 · Getrennte Auswertungswege für Folgeversuche

- Reservierte Gruppe und drei Häufigkeitspläne im Auswertungsprogramm
  definiert. Getrennte Datenverzeichnisse und Dateinamen für alle
  zusätzlichen Verfahren. Keine Öffnung der Prüffälle.
- 38 Python-Tests bestanden. Alle sechs bisher vorliegenden vollständigen
  Paarvergleiche einschließlich des Piloten frisch berechnet. CSV und
  JSON in allen sechs Fällen bytegleich zur gesicherten Fassung.
- Die zweite Auswahlstufe läuft. Die Swift- und Eingabeprüfung der neuen
  Profilgruppe folgt erst nach vollständig rekonstruierter Auswahl.

## 2026-12-26 22:50 · 58 · Diagnose der beiden Lernprozesse vor der Prüfung

- Ergänzende Festlegung für den faktoriellen Vergleich mit und ohne
  jede Erweiterung. Zeitanteile und Änderungen innerhalb desselben
  Vierers vergleichen. Zusammenspiel und Gesamteffekt getrennt ausweisen.
- Verbindliche Auswertung der vorab ausgegebenen Prognosekorrekturen
  über alle sieben Horizonte bei festem Profil. Zeitpunkt der späteren
  Rückmeldung zählt. Rohverläufe müssen mit den regulären Läufen
  übereinstimmen. Keine Veränderung der Auswahl oder Hauptentscheidung.
- Vor Abschluss der zweiten Auswahlstufe. Profilgruppe 201–208 ist
  weiterhin ungeöffnet. Branch und Basis erneut per Remote geprüft.

## 2026-12-26 22:52 · 59 · Zweite Auswahl festgeschrieben vor der unabhängigen Prüfung

- Alle 34.692 Messreihen beider Entwicklungsstufen und die Rangfolgen
  vollständig rekonstruiert. Stufe zwei hat **keine Variante mit P = 0**.
  Nummern 477 und 451 haben gleiches minimales P = 125/1512. 477 gewinnt
  über den kleineren S-Wert. Alle 14 Koeffizienten im Swift-Code gesichert.
- 49 statt 39 Sensorwerte unter 54 mg/dl im simglucose-Entwicklungsteil.
  Betroffen sind sechs Paare mit künstlichem Druckartefakt. Die
  entsprechende Modellzeit ändert sich im Mittel nicht. Im Hovorka-Teil
  sinken die tiefen Anteile. Keine nachträgliche Anpassung der Auswahl.
- Zu diesem Commit sind die 80 regulären und 40 seltener geprüften
  Fälle der Profile 201–208 noch nicht gefahren. Der nächste Stand
  öffnet diese Gruppe und prüft auch die historischen Rohverläufe.

## 2026-12-26 22:58 · 60 · Reservierte Gruppen und unabhängige Prognosemessung

- TA‑04 und TA‑05 sind mit 80 regulären und 40 seltener geprüften
  Profilfällen in Swift verfügbar. Derselbe Profilkatalog steht dem
  iOS-Ziel zur Verfügung. Beim ersten Kompilieren fehlte die Qualifikation
  zweier verschachtelter Typen. Generator und Ausgabe korrigiert, beide
  Rangfolgen sowie alle 14 eingefrorenen Zahlen erneut bestätigt.
- Release SHA‑256 `9caf4850bfe25d3b3e7d3e62aaf8f5c59e846bbc6077d89de5c461d8019065fe`.
  Der erste Fall mit Zusatzbeobachtung liefert bytegleiches Roh-CSV.
  Neun ungültige Kombinationen wurden abgewiesen. 16 gezielte Swift-Tests,
  38 Python-Studientests, sieben Supporttests und die statische Prüfung
  von 890 Swift-Dateien bestanden. Die Rohdatenregression läuft noch.
- Nächste Schritte sind die gesondert abgelegten Paarvergleiche und
  die Analyse des selteneren Überprüfens. Original-Trio läuft für TA‑01
  und TA‑02 parallel weiter. Keine Ergebnisse aus Teilgruppen ableiten.

## 2026-12-26 23:01 · 61 · Vollständige prädiktive Matrix TA‑04 und verifizierbarer Export

- Für die acht reservierten Profile alle 400 Fälle aus fünf Varianten
  gerechnet. Zweite Auswertung aus 921.600 Rohzeilen reproduziert beide
  CSV-Dateien bytegenau. Eingaben und Abdeckung sind fallweise gepaart.
  Die 80 Original-Trio-Läufe bilden einen eigenen späteren Vergleich.
- Export prüft nun auch die Eingaben über Prüfpläne hinweg, die
  Programmfassung, Fehlerliste und Fallmatrix. Referenzsicherung und
  iPhone-Projektion um TA‑04 und TA‑05 ergänzt. Für zwei Prüftermine
  akzeptiert die Projektion nur Eingriffe zu Stunde 48 und 96.
- 42 Python-Studientests bestanden. Erste neue vollständige Referenz
  aus dem Regressionstest stimmt mit TA‑01 überein. Ausstehend sind
  die restlichen Regressionen, die faktoriellen Kontraste und TA‑05.

## 2026-12-26 23:03 · 62 · Beiträge und gegenläufige Effekte im zweiten Entwurf

- 464 faktorielle Kontraste und vier direkte Gegenüberstellungen auf den
  acht neuen Profilen. Unveränderte exakte Zählwerte, beidseitige
  Rekonstruktion des Gesamteffekts, 10.000 gepaarte Profilziehungen.
  45 Python-Studientests bestanden. Rohdatenregression bei 1.792 alten
  prädiktiven und einem Original-Trio-Verlauf vollständig bytegleich.
- Gegenüber dem ersten Entwurf 14/14 Punktbedingungen, 6/14 Intervalle.
  Mehrbedarf wird 6,875 h später erkannt. Nach eintägigem Minderbedarf
  trotz früherer Rückkehr 1,606 Punkte weniger Zielzeit am Folgetag.
  Bei dauerhaftem Abfall zwei zusätzliche Modellwerte unter 54 im
  festen Profil. Diese Befunde bleiben unabhängig vom Trio-Vergleich.
- Als Nächstes zeitversetzte Prognosemessung sowie die zwei statt fünf
  Prüftermine jeweils gegen ihren eigenen Verlauf untersuchen.

## 2026-12-26 23:05 · 63 · Vorab geschätzte Korrekturen und später eingetroffene Rückmeldungen

- Bei 80 Fallwiederholungen stimmt jeder Rohdaten-Hash. 560 Zählerstände,
  140 Gruppenvergleiche und Vierergruppe von Negativ- und Gewichtungstests
  gesichert. Erneute Auswertung aus den Zählern ist bytegleich. 49
  Python-Studientests bestanden.
- Absoluter Restfehler im Mittel in jeder Kombination gesunken. Bei
  120 Minuten und festem Profil trotz kleinerer mittlerer Fehler Anstieg
  der großen Überschätzungen in je zwei von acht Profilen bei dauerhaftem
  Mehr- und Minderbedarf. Nicht mit freier Glukoseprognose verwechseln.
- Nächste Messung trennt eingesparte Profiländerungen von ausgelassenen
  Gelegenheiten. Die TA‑01- und TA‑02-Referenzläufe dauern an.

## 2026-12-26 23:07 · 64 · Weniger angesetzte Prüfungen und ausgelassene Änderungsanlässe

- TA‑05 mit zwei statt fünf Terminen für die acht neuen Profile. 120
  prädiktive Verläufe neu bewertet und mit der täglichen Variante gepaart.
  Von 120 Paaren bleiben 77 bis auf Prüfmarken über acht Tage identisch.
  Bei den übrigen stimmt die komplette Vorgeschichte bis zur Abweichung.
- Beim Abfall unter der Kombination 4 statt 7 durchgeführte Änderungen.
  An 7 von 24 ausgelassenen Terminen wäre eine Änderung zulässig gewesen,
  an drei weiteren greift die Sperre. Nur bedingte Beobachtung.
- 52 Python-Studientests bestanden. Nächster Schritt ist der gepaarte
  Vergleich der Glukoseverteilung über beide Zeitpläne.

## 2026-12-26 23:08 · 65 · Glukoseverteilung über zwei und fünf Prüftermine

- Acht vorab festgelegte Bedingungen und zusätzliche Warnsignale für
  Modellglukose und Rettungen getrennt geprüft. Durch zwei statt fünf
  Termine in derselben Kombination nur 5/8 Bedingungen erreicht. Beim
  Abfall +0,318 Punkte Zeit unter 70 (Profilintervall +0,036 bis +0,644)
  und alle drei Warnsignale. Kein positiver Schluss aus weniger Eingriffen.
- 55 Python-Studientests bestanden. Der direkte TA‑05-Hauptvergleich ist
  an die vollständigen Original-Trio-Tabellen gebunden. Die getrennte
  Untersuchung früherer Fälle läuft mit festen Einstellungen weiter.

## 2026-12-26 23:11 · 66 · Explorative Wiederholungen in beiden früheren Modellgruppen

- 1.440 zusätzliche TA‑04- und 720 TA‑05-Verläufe in den früheren
  Haupt- und Übertragungsgruppen mit erneuter Rohdatenbewertung,
  928 Komponentenkontrasten und 3.600 kontrollierten Prüfterminen.
- Bei sinkendem Bedarf unter festem Profil geht die Zeit unter 70 in
  Hovorka um 1,320 Punkte zurück, in simglucose steigt sie um 0,020.
  Beide Gruppen erfüllen bei der Kombination mit zwei statt fünf
  Prüfterminen nur 4/8 Punktbedingungen. Kein Austausch des vorab
  definierten Hauptvergleichs.
- Die übrigen explorativen Belastungsfälle laufen weiter. Der nächste
  Referenzblock ist vollständig und wird separat für das iPhone geprüft.

## 2026-12-26 23:12 · 67 · Original-Trio TA‑01 drei vollständige Profilblöcke

- Teilstand 120/320 Fälle der primären Originalserie, SHA‑256
  `c13b6cfc34f6327546cd633d178e88884a7d9ffda3014c0258860912cd775a48`.
  Unabhängige Rohdatenbewertung und exakter Abgleich des älteren Präfixes.
  Vier zusätzliche Anzeigepakete für Modell 005, alle zwölf Projektionen
  gegen die Tabelle geprüft. Keine Auswertung des unvollständigen Arms.
- Nächste Sicherung nach 160 Fällen. Der Vergleich auf dem iPhone wird
  um die zweite Reglergeneration und zwei Prüftermine erweitert.

## 2026-12-26 23:14 · 68 · Wiederholungen mit Meldefehlern, Sensorabweichungen und geänderten Annahmen

- Übrige 1.248 prädiktive Zusatzläufe vollständig archiviert. Alle 3.928
  neuen Verläufe der jüngsten Serie wurden damit erneut aus den Rohdaten
  bewertet. Getrennte Berichte für Störungen, Prüfregeln und alternative
  Profilempfindlichkeit bzw. ausbleibende Rettungen.
- Bei fehlender Mittagsmeldung 4/16 statt 16/16 deutliche Ausschläge.
  Bei künstlichem Sensordruck 72 statt 61 simulierte Rettungen und
  +0,116 Punkte Sensorzeit unter 54, obwohl kein Modellminimum 54 erreicht.
  Bei positiver Sensorabweichung dagegen mehr verborgene Modelltiefs.
- Die neuen Beobachtungen motivieren eine eigene Störungsuntersuchung.
  Die festgelegten Algorithmen und die Referenzläufe bleiben unverändert.

## 2026-12-26 23:14 · 69 · Gemeinsamer iPhone-Kern für die zweite Entwicklung

- Der Vergleich im echten App-Ziel unterstützt die drei eingefrorenen
  Erweiterungen, den ersten Entwurf und getrennte Prüfhäufigkeiten.
  Neue Gruppe 201–208 und minutengenaue Anfangszeiten. Eindeutige
  Zuordnung der Referenzressourcen und unterschiedliche zulässige
  Zeitpunkte für Profiländerungen je Prüfrhythmus.
- 16 portable Swift-Tests bestanden. Direkter Gegencheck der Profilfälle
  201 und 208 mit den Ergebnissen auf dem Studienrechner. 104 gemeinsame
  Quelldateien und 24 Testdateien ohne Paket-Flag typgeprüft, statische
  Befehlsgrenzen in 890 App-Dateien geprüft. Kein Apple-SDK-Build.
- Nächste Änderung betrifft die Auswahl, die Kontrastbezeichnungen und
  die Zeitachse der vorhandenen SwiftUI-Ansicht im Prüfstand.

## 2026-12-26 23:20 · 70 · Prüftermine als interaktiver Vergleich in der bestehenden Trio-App

- In SwiftUI sind beide Generationen, ihre Komponenten, die drei
  Profilgruppen und verschiedene Prüftermine wählbar. Bei Belastungen
  gelten nun die vorgesehenen Startwerte 5101 und 5102. Tagesachse
  minutengenau, einschließlich der Grenze zum Folgetag. Separate Anzeige
  geplanter Termine, ausgeführter Änderungen und ausgelassener Anlässe.
- Jede mitgelieferte Originalreferenz wird anhand ihrer Messungen und der
  Prüfregel auf die gespeicherten Eingriffszeitpunkte geprüft. 20 gezielte
  Swift-Tests einschließlich aller 120 bisherigen Fälle und einer
  manipulierten Kopie bestanden. Eine Makro-Expansion mit KeyPath und
  die portable Foundation-Brücke für Paketressourcen im Test korrigiert.
- 105 gemeinsame Dateien und 26 portable Tests ohne Paket-Flag typgeprüft.
  893 App-Dateien statisch geprüft, Identität und sieben Supporttests
  bestanden. SwiftUI und zusätzliche Darstellungstests für drei Breiten
  syntaktisch geprüft. Xcode-Build und physische Prüfung bleiben offen.
- Nächste Schritte sind ein vollständiger portabler Testlauf sowie die
  getrennte Untersuchung von Sensordruck, positiven Messabweichungen
  und echten, kurzzeitigen Veränderungen im Modell.

## 2026-12-26 23:24 · 71 · Messbare Grenzen der Eindeutigkeit vorab festgelegt

- Der vollständige Swift-Lauf nach der iPhone-Integration bestand 98
  portable Tests in 29 Sammlungen. Original-Trio läuft jetzt auch für
  die acht Profile von TA‑04 und anschließend für TA‑05 mit der
  eingefrorenen Programmfassung aus `98ed19001`.
- TA‑06a hält eine konstruktive Prüfung von 1.008 Paaren fest. Unter
  vier begrenzten Zusatzstörungen wird gemessen, wie lange identische
  Eingaben trotz verschiedener Stoffwechselverläufe möglich sind. Die
  336 Ausgangsverläufe werden gegen schon vorhandene Hashes geprüft.
  Noch keine Ergebnisse dieser Prüfung.
- Literatur zur fehlerhaften Messung und ihrer Erkennung im Dokument
  eingeordnet. Keine Übernahme klinischer Häufigkeiten oder Ausgabe
  von Anweisungen für eine Person oder ein physisches Gerät.

## 2026-12-26 23:28 · 72 · Konstruktion und geschlossene Gegenprüfung identischer Eingabefolgen

- TA‑06a als ausschließlicher SwiftPM-Versuch mit enger Fallauswahl,
  Konstruktion aus beiden Modellzuständen sowie getrennten Reglern
  und virtuellen Pumpen. Jede Beobachtung, Entscheidung, Quittung und
  Rettung muss im bestätigten Zeitraum identisch sein.
- Fünf neue Swift-Tests und 59 Python-Studientests bestanden. In den
  drei exemplarischen Modellgruppen stimmen die Ausgangs-Hashes mit
  den alten Daten überein. 894 Swift-Dateien statisch geprüft.
- Release SHA‑256 `eb20741e96ff96772d273c8f776373158eabb98de8afea7287ded95c0898db77`.
  Der vollständige Durchlauf läuft. Danach Prüfung und Darstellung der
  absoluten Zeitspannen, verdeckten Modelltiefs und Zensierungen.

## 2026-12-26 23:32 · 73 · Eindeutigkeit bei entgegengesetztem Bedarf und kurzfristigen Veränderungen

- Alle 336 Ausgangsverläufe aus den drei Profilgruppen bytegleich.
  Die geschlossenen Gegenläufe bestätigen für 1.008 Paare identische
  Eingaben und Entscheidungen bis zum Abbruch. 4.032 Grenzen, 216
  Gruppen und drei Messpunktfolgen gesichert. Erneute Auswertung aus
  der Einzeldatei bestätigt die Zusammenfassung.
- In der neuen Hovorka-Gruppe bleiben entgegengesetzte Sprünge bei
  konstruierter Zusatzabweichung bis 20 mg/dl und höchstens 2 je
  Messtakt mit der Kombination im Median 82,5 Minuten gleich. Bei
  einem sechsstündigen Anstieg sind in simglucose 16/32 Fälle je
  Verfahren bei 72 Stunden noch zensiert. Keine Aussage über die
  Häufigkeit solcher Fehler.
- Vollständige Wiederholung in getrenntem Ausgabeordner läuft. Nächster
  Versuch trennt die beiden Zugriffswege auf denselben Sensor.

## 2026-12-26 23:32 · 74 · Faktorieller Plan zur Trennung beider Messkanäle

- Vorab festgelegt, welche zusätzlichen Sensorstörungen Regler und
  Rettungsregel im Modell jeweils erhalten. Sieben Störmuster, fünf
  Szenarien und zwei festgelegte Regler. Die 560 regulären Ausgangsläufe
  werden über 3.920 Vierer geteilt. Weitere 11.760 Läufe sind geplant.
- Die gewöhnliche Rettungsregel bleibt in jeder Welt aktiv. Vergleich
  über Modellzeit, Sensortiefs, Rettungen und Erkennung mit unveränderten
  Einzelprofilen. Die Effekte auf den Regler und auf die Rettungsregel
  werden getrennt und im Zusammenspiel betrachtet. Noch keine Messung.

## 2026-12-26 23:38 · 75 · Zwei virtuelle Sensorpfade und unabhängige Rekonstruktion

- Vollständige Zweitberechnung von TA‑06a in getrenntem Ordner.
  Messpunktbeispiele, Einzelwerte und Gruppenberichte bytegleich.
- TA‑06b erzeugt alle vier Zuordnungen je Störung und vergleicht die
  zwei gemeinsamen Kanäle zusätzlich mit einem einzelnen Kanal. Separater
  Pfad der Rettungsregel nur im Swift-Paket. Python prüft aus dem
  interstitiellen Zustand sämtliche Messungen, Lücken und Rettungen.
- Neun gezielte Swift- und 63 Python-Studientests bestanden. 895
  App-Dateien statisch geprüft. Release SHA‑256
  `2e525a7d8d687621879a71859ac422f4c89160233a696edc9dfc5e0c2fc54aa0`.
  Die Serie aller 560 Fälle mit je 22 Verläufen, die Typprüfung und die
  Kontrollwiederholung der älteren Läufe sind gestartet.

## 2026-12-26 23:43 · 76 · Auswertung der beiden Messkanäle

- Die Auswertung bildet aus den rekonstruierten Zählwerten je Gruppe
  3.906 Effekte mit exakten Brüchen bis zur Ausgabe und den bisherigen
  gepaarten Profilintervallen. Abgleich der ungestörten Fälle mit den
  vorhandenen Ergebnissen, einschließlich Reaktion und Folgetag.
- 66 Python-Studientests bestanden. Erste zehn Vierergruppen zu allen
  sieben Störungen probeweise mit den älteren Quellen abgeglichen.
  107 geteilte Swift- und 26 Testdateien ohne Paketbedingung typgeprüft.
- Die Matrizen und die Vollwiederholung der älteren Simulationen laufen
  noch. Erst vollständige Gruppen in die Auswertung aufnehmen.

## 2026-12-26 23:45 · 77 · Mahlzeiten und Grenzen der bisherigen Architektur

- Die vorgegebene einmalige Mahlzeiteneingabe kann nach der
  virtuellen Ausführung nicht zurückgenommen werden. TA‑06c beschreibt
  den zeitlichen Bezug der Tiefs zu früheren Meldungen, einschließlich der
  Beobachtungszeiten und der Gegenprobe an der Modellglukose.
- Fenster und Zuordnung vor der Auswertung festgelegt. Vier Abstracts
  zum Lernen bei Mahlzeiten und zur gemeinsamen Anpassung eingeordnet.
  Aus zeitlicher Nähe soll kein kausaler Effekt abgeleitet werden.
- Reiner Versuchsplan. Als Nächstes die Summen der disjunkten Zeitfenster
  gegen sämtliche vorhandenen Kernergebnisse prüfen.

## 2026-12-26 23:47 · 78 · Zeitliche Zuordnung von 967.680 Takten

- In 560 vollständigen prädiktiven Verläufen die Hashes, alle acht
  Sensor- und Modellzeitanteile und sämtliche Rettungen bestätigt.
  Kontrollfälle zum Grenzzeitpunkt, zu fehlenden Werten und leeren
  Ereignismengen. 69 Python-Studientests bestanden.
- Bei dauerhaftem Abfall liegen im kombinierten Hovorka-Versuch
  75,27 bzw. 80,54 % aller Sensorwerte unter 70 zwischen 185 und
  300 Minuten nach einer Meldung. Bei simglucose nur 3,61 %.
  Dies betrifft rund ein Viertel der beobachteten Zeit.
- Ein Mechanismus muss sich auch im jeweils anderen Modell bewähren.
  Die vollständigen Trio-Auswertungen je Gruppe erst nach deren Abschluss
  ergänzen. Nächster Schritt ist der Entwurf eines gesonderten Versuchs.

## 2026-12-26 23:50 · 79 · TA‑07 und Prüfung der bisherigen Ergebnisse

- Der Release aus Schritt 75 reproduziert alle 1.953 für diesen
  Änderungsumfang ausgewählten früheren Rohverläufe bytegenau. Davon
  eine acht Tage lange Original-Trio-Wiederholung und 1.952 Verläufe
  der bisherigen prädiktiven Paarung auf allen drei Gruppen.
- TA‑07 vor der Implementierung festgelegt. Ausschließlich
  numerische Fortsetzungen eines gemeinsamen Zustands zum Erzeugen
  von Lernzielen. Gesperrte Prüfgruppe 301–308, separate Kontrollen
  für unveränderten, konstanten und situationsabhängigen Anteil.
- Erst den Simulator schrittweise kopierbar machen, gegen bestehende
  Rohdaten prüfen und die Erzeugung der Lernfälle testen. Die genaue
  Auswahl vor dem ersten Fit separat festschreiben.

## 2026-12-26 23:54 · 80 · Kopierbare Versuchszustände und begrenzte Eingabe

- Der virtuelle Versuchsablauf besitzt jetzt einen eigenen Zustand
  pro Verlauf. Beobachter, aktive virtuelle Pumpe, Regler, Organismus
  und Rettungslogik können für die prädiktiven Varianten gemeinsam
  kopiert werden. Beobachtungen des alten Tages werden an jeder
  Tagesgrenze getrennt, auch wenn dort keine Prüfung stattfindet.
- Alle 301 Rasterwerte, Informationsreihenfolge, Fortsetzung beider
  Modelle und bisherige Prüfregeln in 21 bestandenen Swift-Tests.
  Der erste Build wurde durch gleichzeitige Formatierung ungültig.
  Alle Ergebnisse beziehen sich auf den anschließenden sauberen Lauf.
  71 Python-Studien- und acht Infrastrukturtests bestanden. 896
  App-Dateien statisch auf die erweiterte Grenze geprüft.
- Der Regressionsplan umfasst nun 5.720 prädiktive Fälle plus eine
  Originalreferenz. Die Ausführung folgt nach dem Release-Build.
  Noch keine Erzeugung oder Auswertung der neuen Lerndaten.

## 2026-12-26 23:58 · 81 · TA‑06b · Messlücken stoppen die Erkennung

- In der ersten Gruppe 320 ungestörte Quellen und 6.720 gestörte
  Verläufe vollständig abgeglichen. Die Zusammenfassung enthält 3.906
  getrennte Effekte. SHA‑256 der Einzelmatrix
  `798fd5133502a5f2dabf98a52ba7b586d34b6e778fe85c74c2d2bb4c2676c12b`.
- Zwei tägliche Lücken von je 15 Minuten lassen bei 97,92 % Abdeckung
  weniger als die nötigen zwölf Stunden ununterbrochener Evidenz zu.
  Die Kombination erkennt keinen der 32 Anstiege und keinen der
  32 Abfälle. Bei wiederholtem Druck erklärt der Rettungskanal fast
  alle zusätzlichen virtuellen Rettungen. Modell und Sensor getrennt
  berichtet. Kein Vergleich mit dem ursprünglichen Trio in TA‑06b.
- Die beiden Hovorka-Gruppen laufen weiter. Anschließend die gesamte
  Messprüfung aus dem lokalen Cache wiederholen. Die Lücken erfordern
  ein gesondertes Experiment mit einer zeitbewussten Bilanz.

## 2026-12-26 23:59 · 82 · Kausales Gedächtnis für das virtuelle Experiment

- Laufende Beobachtungsfenster, letzte brauchbare Episode und
  gewichtete Zusammenfassung von bis zu fünf Antworten. 41 ganzzahlige
  Merkmale, unabhängige Rekonstruktion aus zeitlich geordneten
  CSV-Verläufen in Python. Die neue Wahl selbst kann nicht in ihre
  Eingaben gelangen.
- Sieben Swift- und drei gezielte Python-Tests bestanden. Tests
  umfassen Überlappungen, Mindestabdeckung, die Endpunkte der Fenster,
  spätere Datenänderungen und den Neustart bei Profilwechsel. 897
  Swift-Dateien auf die Schnittstellengrenze geprüft.
- Release von Schritt 80 mit SHA‑256
  `be4a196a5ed2ccec3695e3c7a4bf64b0caeb226df0718061c20dc7143bc19e6e`
  läuft im erweiterten Wiederholungstest. Seine 108 geteilten und 27
  Testdateien auch ohne Paketflag typgeprüft. Remote-Referenz und
  main erneut unverändert auf `3491b2b12`. Als Nächstes aus jedem
  vorbereiteten Zustand vier Fortsetzungen mit geprüftem Präfix erzeugen.

## 2026-12-27 00:03 · 83 · TA‑06b · Messfehler in der ersten Hovorka-Gruppe

- 160 Ausgangsfälle, 3.520 vollständige Verläufe und 3.906 Effekte
  geprüft. SHA‑256 der Einzelmatrix
  `214ee2217c75dcf27ab4897ba126bffc8fa98bd7e2b86f54f3841734b968ab8d`.
- Bei stabiler Kombination und zweitägiger positiver Abweichung
  sinkt die Sensorzeit unter 70 um 0,105 Punkte, die Modellzeit
  unter 70 steigt um 0,427 Punkte. Bei 35 von 36 Modelltakten
  unter 54 zeigt der Sensor gleichzeitig mindestens 70.
- Bei zeitlich verschobenem Start bleiben trotz der beiden Lücken
  einige Treffer erhalten. Die zeitliche Folge der Faktoränderungen
  ab dem ersten Ausfall anhand der gespeicherten Reihen prüfen.

## 2026-12-27 00:06 · 84 · TA‑07 · Geprüfte Verzweigungen am selben Ausgangszustand

- Der Swift-Paketbefehl `forks` erzeugt zu jeder geeigneten
  Entwicklungsmeldung alle vier Fortsetzungen. Die tatsächlich
  zugeteilte Variante muss in sämtlichen Zustandsausgaben des
  Basisverlaufs übereinstimmen, auch bei überlappenden Fenstern.
  Unabhängige Python-Prüfung aller 41 Merkmale, jeder Beobachtung des
  gewählten Arms, aller simulierten Rettungen und der Zuweisung.
- Neun gezielte Swift- und 78 Python-Studientests bestanden. 898
  Swift-Dateien statisch geprüft. Vier technische Probeläufe mit 87
  vollständigen Meldungen bzw. 348 Fortsetzungen geprüft und aus dem
  Cache wiederholt. Keine Veröffentlichung dieser Teilmenge.
- Release SHA‑256
  `53c4e03189f9de1f4fa0c99cf12e40c811dfe1faa2767ec8783f7e980371c53c`.
  Nun 2.016 Basisverläufe mit diesem Programm erzeugen. Keine neue
  Prüfgruppe öffnen und keinen Fit vor Festschreibung der Auswahl.

## 2026-12-27 00:07 · 85 · TA‑06b · Alle drei Messmatrizen vollständig

- In der Abschlussgruppe 80 Quellen, 1.760 Verläufe und 3.906 Effekte
  geprüft. SHA‑256 der Einzelmatrix
  `a79a4b01f160eb6cf624bce2e3b10445e4c23f4608e548296442e382715e8752`.
- Erneut mehr Modellzeit unter 70 bei weniger Sensortiefs durch
  positive Abweichung. Hier tritt in der Kombination kein Modellwert
  unter 54 auf. Bei täglichem Druck größere Zunahme von weniger
  Ausgangsereignissen aus, trotz insgesamt geringerer Rettungszahl
  als im ersten Entwurf.
- Insgesamt 12.320 vollständige Verläufe aus 560 Quellen. Die zweite
  Prüfung aller Rohdaten und die zusätzliche Untersuchung der
  Faktorhistorie nach dem ersten Ausfall laufen noch.

## 2026-12-27 00:09 · 86 · Keine Bewegung nach der ersten kurzen Lücke

- Diagnose der 1.120 gestörten Reglerserien aus TA‑06b. Bei beiden
  Kanalzuordnungen und bei allen 280 Fällen je Zuordnung kein weiterer
  Faktorschritt der Kombination nach der ersten Lücke. Unter
  gemeinsamer Messstörung 32 von 36 Treffern erst nach dem Stillstand
  bestätigt, bei keinem der 18 erkannten Impulse Rückkehr.
- Zwei neue Grenztests. Die erste Testannahme verlangte alle 72
  Werte oberhalb der Schwelle. TA‑01 verlangt 80 %, also mindestens
  58 von 72. Test und ungenaue Kurzbeschreibung präzisiert. Bestehende
  Messwerte, Zeitregel und Berechnung unverändert. Beide Tests bestanden.
- Eine spätere Variante muss periodische Ausfälle, Impulserkennung
  und tatsächliche Fortschreibung gemeinsam prüfen. Neue Lerndaten
  von TA‑07 werden weiterhin ausschließlich in den Entwicklungsläufen
  erzeugt.

## 2026-12-27 00:11 · 87 · Vollständige Wiederholung der Messprüfung und Auswahlplan

- Alle 12.320 gespeicherten Sensorverläufe erneut geprüft. Alle 560
  Caches benutzt, keine Neuberechnung. Die drei Einzelmatrizen sind
  jeweils bytegleich mit den veröffentlichten Tabellen.
- Vor dem ersten Fit die Auswahlregel für TA‑07 festgeschrieben.
  Zwei mehrdimensionale Regressionswälder, pro Wald neun
  Entscheidungsvarianten, feste und unveränderte Kontrolle. Die
  rückgekoppelte Auswahl umfasst 20.160 Verläufe auf anderen Startwerten
  als die Lerndaten. Kein Ausgleich zusätzlicher Tiefs zwischen Modellen
  bei der vorrangigen Bewertung.
- AGENTS.md um die Trennung der Gruppen, den Geräteausschluss und
  die gebundenen Dateien ergänzt. 301–308 weiterhin gesperrt.
  Als Nächstes Übertragung in ganzzahlige Swift-Baumtabellen
  implementieren und unabhängig testen.

## 2026-12-27 00:15 · 88 · Erster Originalblock der Gruppe 201–208

- Unter TA‑04 die ersten 10 von 80 vollständigen Original-Trio-Läufen
  für Profil 201 unabhängig aus den Rohdaten neu bewertet und gegen
  die gepaarten Eingaben sowie den gespeicherten Programmstand geprüft.
  Die Teiltabelle hat SHA‑256
  `d1bcd66051e060ce9ae2a7741d28a0ee630bbc0845222bcdbf74b171f29cbadf`.
- Die zehn gekürzten virtuellen Verläufe für das iPhone-Prüfmodul als
  `TA04-201-9101.json` gegen Rohdaten und Tabelle geprüft. Kein
  vorweggenommener Gruppenvergleich. Die Referenzserie läuft weiter.

## 2026-12-27 00:16 · 89 · Übertragung der empirischen Vergleiche nach Swift

- Festgelegte Kosten aus den Zählwerten, kontrollierter Waldexport
  und ganzzahlige Inferenz für das Swift-Modul implementiert. Die
  Prüfung umfasst alle Schwellen, besuchten Blätter, sechs Werte je
  Blatt und die Entscheidung für alle neun Gewichtspaare. Das reine
  Zahlenformat prüft auch Erreichbarkeit, Wertebereiche und Baumtiefe.
- Elf gezielte Swift- und 13 Python-Tests bestanden. Die unabhängige
  Swift-Prüfroutine zusätzlich auf einer künstlichen Miniatur mit vier
  Zeilen, 48 Summen und 72 Entscheidungen ausgeführt. 900 Swift-Dateien
  statisch geprüft. Hier noch kein Fit auf den TA‑07-Daten.
- Die Hälfte der Entwicklungsläufe ist abgeglichen. Der erste Fit und
  die vollständige Übertragungsprüfung folgen auf die abgeschlossene
  und geprüfte Tabelle.

## 2026-12-27 00:18 · 90 · Nachweis gemeinsamer Vorgeschichten vor weiterem Einsatz

- Erweiterte Wiederholungsprüfung von Schritt 80 abgeschlossen.
  Alle 5.720 prädiktiven und ein acht Tage langer Original-Trio-Verlauf
  über sämtliche CSV-Bytes identisch. Keine Abweichungen gefunden.
- Vor der noch ungestarteten sigmoidalen Referenz und TA‑07 den
  technischen Plan für identische Vorgeschichten festgelegt.
  Getrennte vollständige Modellwelten und ausschließlich bei gleicher
  Gesamtgeschichte Wiederverwendung des Originalaufrufs. Kein Eingriff
  in Oref oder bereits laufende Serien. Kein Einsatz ohne positiven
  Nachweis der Übereinstimmung aller 30 Kontrollverläufe.
- Als Nächstes zehn unabhängige sigmoidale Einzelläufe aus der
  ursprünglichen TA‑02-Binärdatei als technische Kontrollen starten.

## 2026-12-27 00:23 · 91 · Erster Block der logarithmischen Trio-Option

- TA‑02 für Profil 003 vollständig über vier Saatwerte, fünf Verläufe und
  beide Prüfregeln gesichert. 40 von 320 Durchläufen, alle Rohkurven
  nachgerechnet. SHA‑256 der Teiltabelle
  `f73091071117fdd7f46940e4ccd1f4f1b6816bfb56a0195e33f34cdf8750570b`.
- Die Option ist eine ergänzende Referenz. Die Teilmenge erlaubt noch
  keine Aussage über den Effekt relativ zu Trio. Die Hauptreferenz und
  die unabhängigen Kontrollen der sigmoidalen Option laufen weiter.

## 2026-12-27 00:24 · 92 · TA‑07 · vollständige Grundlage für die zwei Vorhersagemodelle

- Alle 2.016 Ausgangsverläufe mit Binärdatei `53c4e03189f9`
  abgeschlossen, 46.142 Meldungen mit jeweils vier Fortsetzungen und
  11.074.080 beobachteten Simulationstakten. Bei 1.378 weiteren Meldungen
  war das Nachfenster unvollständig. Sie bleiben im Quellenverzeichnis
  als ausgeschlossen gezählt.
- Integritätsprüfung in `fork_runner.py` erfolgreich. Quellen, ungerundete
  ganzzahlige Merkmale und Zählwerte für die Ziele sind unter
  `Research/Results/TA07/Training` gesichert. Eine zweite Auswertung
  sämtlicher lokaler Zwischendaten mit `--cache-only` läuft.
- Die Daten stammen nur aus der Entwicklung. Vier künftige
  Handlungsfolgen pro Meldung sind voneinander abhängig. Als Nächstes
  Fit gemäß dem festgeschriebenen Plan und Prüfung des Exports.

## 2026-12-27 00:25 · 93 · Ausschließlich technische Bündelung identischer Vorgeschichten

- `trio-study prefix` hält je Welt einen unabhängigen Modellzustand
  und verwendet einen Aufruf des unveränderten Reglers nur für ein
  identisches Paar aus Vorgängerknoten und aktueller Beobachtung.
  Die Zuordnung wird für jeden Takt ausgegeben. Kein iPhone-Pfad.
- 10 Swift-Tests in drei Suiten bestanden, darunter abweichende
  Eingabefelder, keine Wiedervereinigung, vertauschte Reihenfolgen,
  ungültige Aufrufe und zehn vollständige Modellzustände über 876 Takte.
  `verify_sources.py` bestätigt alle 73 Originaleingaben. Kein Diff von
  `Reference.swift` und `DynamicReference.swift` gegenüber `4b94387c0`.
- Prüfbinärdatei `43b7b4edab54638258419bf88db4950cf2048ba50a46fceb49209d102523bdfb`
  separat gebaut. Die 30 Kontrollen aus `PREFIX.md` laufen. Noch
  keine Freigabe zur Verwendung in Ergebnisreihen.

## 2026-12-27 00:27 · 94 · Unabhängige Kontrolle aller Referenzknoten

- `prefix.py` rekonstruiert für jeden Zeitschritt die vollständige
  Historienklasse aus Vorgänger, Beobachtung, Profil, Quittung und
  laufender temporärer Rate. Prüft auch Gleichheit der Ausgaben, Reize
  beider Regeln und Aufrufzahlen. Die Variante mit 10 vollständigen
  Einzelkontrollen gehört zu `prefix_controls.py`.
- 88 Python-Tests bestanden. Zusätzliche Vorprüfung an 20 bereits
  vorhandenen Einzelverläufen für 003/4101 und 201/9101 legt je
  8.624 unterschiedliche Baumschritte von 23.040 möglichen nahe.
  Das ist eine Erwartung aus den Einzelläufen. Die Prüfung aller 30
  Kontrollen gegen die neue Binärdatei steht noch aus.

## 2026-12-27 00:28 · 95 · TA‑07 · Export beider Vorhersagemodelle geprüft

- Festgelegter Fit mit scikit-learn 1.8.0. Je 48 Bäume mit Tiefe bis
  sieben. Nur aktuelle Situation mit 6.346 Knoten, Gedächtnis mit
  5.910. Je 2.214.816 Blattzuordnungen kontrolliert. Höchster
  Rundungsfehler 0,00015605 bzw. 0,00017970 unter der Grenze 0,0005001.
- `Research/Support/meal_parity.sh` hat den Fit wiederholt und das
  generierte Swift-Archiv `acf2a0feb261` exakt bestätigt. Für 46.142 Zeilen
  stimmen alle 553.704 ganzzahligen Summen und 830.556 Entscheidungen
  über beide Modelle und alle neun Gewichte.
- Bestätigt die Übertragung des Modells. Ob dabei die geschlossene
  Regelung besser wird, muss die getrennte Erprobung zeigen.
  Nächster Schritt ist die Auswahl auf den Startwerten 9061–9066.

## 2026-12-27 00:30 · 96 · TA‑01 · Hälfte der Hauptreferenz und vier weitere iPhone-Pakete

- Referenz in der bisherigen Einzelverarbeitung mit 160/320 Läufen
  für Profile 003–006 nachgerechnet und gegen die Reize der Lernarme
  geprüft. SHA‑256 der Teiltabelle
  `375242cbe8c7e0a3855dd700db4dc5687faf3e64463b16bcc44607b25ded4deb`.
- Vier neue Prüfstandspakete direkt aus den 40 Originalverläufen
  von 006 rekonstruiert. Alle 16 Hauptpakete mit 160 Ergebnissen
  gegen die gesicherte Tabelle geprüft. Die iPhone-Ansicht vergleicht
  nur vorhandene Kombinationen. Keine Hochrechnung für 007–010.

## 2026-12-27 00:32 · 97 · TA‑07 · Entwicklungsmatrix im Swift-Modell

- Zweite vollständige Auswertung sämtlicher 2.016 lokalen
  Fortsetzungsdateien erfolgreich, alle veröffentlichten Bytes gleich.
- `trio-study meal-search` und `meal-audit` erlauben ausschließlich
  die 20 vorgesehenen Varianten und 1.008 Entwicklungskombinationen.
  Alle starten mit der ausgewählten TA‑04-Kombination 477 und leerer
  Erinnerung. Das bisherige CSV bleibt gleich. Die Simulation behält
  zusätzlich die ursprüngliche Vorgabe und die gewählte Stufe.
- 10 Swift-Tests in drei Suiten erfolgreich, darunter Vergleich mit
  der bisherigen Kombination in beiden Modellfamilien, vollständiger
  Neustart, Ausschluss von Training und späteren Prüfprofilen sowie
  unveränderte Folge der äußeren Einflüsse.
- Als Nächstes getrennte Rangfolge mit vollständiger Fallprüfung,
  anschließend unabhängige Kontrolle der Entscheidungen.

## 2026-12-27 00:32 · 98 · TA‑07 · unabhängige Prüfung und Rangfolge der 20 Varianten

- `meal_runner.py` sichert jeden vollständigen Kandidaten nach Prüfung
  mit `meal_search.py`. Strenge Reihenfolge von Profil, Saatwert,
  Szenario und Prüfung sowie alle Reizfolgen, Abdeckungen, Zeitfenster
  und Häufigkeiten der Stufen im Einlauf und danach werden geprüft.
- Kosten gemäß `FORK_SELECTION.md`. Priorität mit exakten Brüchen
  einschließlich Rettungen pro Modellfamilie. Die Entscheidung fällt
  ausschließlich unter den neun Varianten mit Gedächtnis. Die einfache
  Kontrolle bleibt unabhängig davon sichtbar.
- 93 Python-Tests erfolgreich, darunter gezielte Veränderungen der
  Exposition, künstlicher Ranggleichstand und gegenläufige Effekte.
  Die Messung soll mit dem Release aus `fdd7fc429` starten. Bis zur
  unabhängigen Prüfung der 672 Einzelverläufe bleibt die Wahl vorläufig.

## 2026-12-27 00:36 · 99 · TA‑07 · Gegenprüfung von vollständigen Entscheidungsverläufen

- Selektionslauf in `Research/.build/meal-selection` gestartet mit
  Release `a01765ee936c127e512022d5515cd5781b70b323235040a993c039e3adfd22ff`
  aus `fdd7fc429`. Bisher vollständige Kombination als Basis.
- `meal_results.py` reproduziert alle Ränge direkt aus den Zählwerten.
  `meal_decisions.py` rekonstruiert Modellgleichgewicht über eine
  quadratische Gleichung, virtuelle Vorgabe, Gedächtnis, Baumdurchlauf,
  Rettungen und Quittung. `meal_audit.py` vergleicht jeden Einzellauf
  einschließlich Zeitfenstern mit der jeweiligen Selektionszeile.
  `meal_freeze.py` verlangt alle 672 vorab festgelegten Kontrollen.
- 98 Python-Tests erfolgreich. 96 zusätzliche technische Proben mit
  allen sechs Entwicklungsprofilen, vier Szenarien und vier Methoden
  bestanden. Die eigentliche Prüfung des später ausgewählten Index
  folgt erst nach vollständiger Rangfolge.

## 2026-12-27 00:38 · 100 · Wiederaufnahme und Prüfnachweise der neuen Messreihen

- Skript `prefix_series.py` verlangt vor einer neuen Serie alle 30
  Übereinstimmungen erneut, dokumentiert jeden Takt des Gruppenbaums
  und veröffentlicht nur vollständig geprüfte Profilblöcke.
  Vorabprüfung läuft weiter. Ein technischer Kontrollfall erhält
  keinen Eintrag in einer Ergebnisreihe.
- Reproduktionswege für TA‑07 und die mögliche Bündelung von
  Referenzrechnungen in `Research/Study/README.md`. Abbruch,
  eigene Ordner für Neubauten, Archiv- und Einzelprüfung getrennt.
- 102 Python-Tests erfolgreich, darunter inkonsistente Manifeste,
  versteckte Lücken in einer Fallserie und Wiederaufnahme mit
  veränderten Nachweisen. Für die spätere TA‑07-Serie fehlen noch
  die freizugebenden Profile und die neue Planoption in `campaign.py`.

## 2026-12-27 00:43 · 101 · TA‑08 · Protokoll zum Lernen bei kurzen Messausfällen

- Vor der Implementierung Fragestellung, Zeitbehandlung, 13
  Ausfallmuster und 16.640 Versuche in `Research/Study/GAPS.md`
  festgehalten. Kein Nachtrainieren an den betroffenen Gruppen.
- Verglichen werden die unveränderte TA‑04-Kombination, ein einfaches
  Aneinanderreihen nutzbarer Stunden, vollständige Stunden mit
  Zeitausrichtung und zeitlich ausgerichtete Teilstunden.
  Hauptvergleich und acht Kriterien pro dauerhafter Richtung stehen
  fest. Ausbleibendes Lernen und ausbleibende sichtbare Änderungen
  werden getrennt erfasst.
- Kontrollanforderung vor der Interpretation ist insbesondere die
  exakte Wiederholung der früheren Befunde aus TA‑04 und TA‑06b.
  TA‑07 läuft unabhängig davon mit der gesicherten Binärdatei weiter.

## 2026-12-27 00:48 · 102 · TA‑08 · stündliche Evidenz mit eigener Zeitbasis

- `EvidenceClock` zählt verstrichene Intervalle und die Zeit seit
  einem nutzbaren Stundenblock. Leere Stunden haben Masse und
  Stimmengewicht null. Kein Glukosewert wird ersetzt. Vier Verfahren
  mit der bisherigen Behandlung als Standard. Nach drei frischen
  Messungen ist erst die nächste Differenz wieder verwendbar.
- `ReversibleEstimate` berücksichtigt bei Bedarf belegte Intervalle
  und die 24 Stunden zurückliegenden Phasen. Prognoseanpassung und
  Planung bleiben gemeinsame Komponenten. Die Diagnose trennt
  abgeschlossene Stunde, Schätzung und sichtbare Faktoränderung.
- 18 Swift-Tests in vier Suiten bestanden, darunter Grenzen von 7 und
  8 Intervallen, fehlender Endwert, Zeitpaarung, Verfall nach sechs
  Stunden und die 24. fehlende Messung. Der ungestörte vollständige
  Vergleichsfall ist einschließlich Aktionen und Modellzuständen
  identisch. Die breitere Regressionsprüfung folgt mit dem Release.

## 2026-12-27 00:54 · 103 · TA‑08 · Entzug von Messungen und voneinander getrennte Versuche

- `trio-study gaps` liefert je Ausgangsfall 52 vollständig getrennte
  Verläufe. Vor der ersten Lücke müssen alle Zustände und spätestens
  ab dem Versuchsende die vollständigen Kurven ohne Lücke und mit
  einmaliger Lücke ab 120 Minuten zwischen den Varianten übereinstimmen.
  Nur die Anzeige der Lernereignisse wird getrennt protokolliert.
- Die erste Fassung eines Fehlertests wurde durch die Formatierung
  von `any Error` ungültig. Jetzt mit konkreten Fehlertypen geprüft.
  Acht Swift-Tests in zwei Suiten bestanden, einschließlich der
  Nachbildung des fehlenden Lernens, aller 13 Kalender und
  identischer Ergebnisse mit der langen Einzelunterbrechung.
- Studienprogramm `916dd6356b2696000145eb072324fc517241c0a2d65716a04036051632ab1859`
  separat gesichert. Vier technische Proben mit 208 vollständigen
  Verläufen einschließlich unabhängiger Kontrolle erfolgreich.
  Die Messung und die Wiederholung der früheren 5.720 prädiktiven
  Ergebnisse laufen.

## 2026-12-27 00:55 · 104 · TA‑08 · Rekonstruktion des Lernkalenders und der Zielgrößen

- `gaps.py` baut jede geplante Unterbrechung und jede
  stündliche Aktualisierung getrennt aus dem Beobachtungsverlauf
  auf. Überprüft auch Sensorqualität, Rücksetzungen, Abstände,
  simulierte Rettungen, frühzeitige Abweichungen und alle Takte
  der bisherigen Unterbrechung von TA‑06b. 52 Verläufe je Fall
  werden über `gap_runner.py` nur gemeinsam übernommen.
- `gap_report.py` prüft die Nenner und wertet die 48 vorab
  definierten Bedingungen über die drei Profilgruppen getrennt
  aus. Rückkehr insgesamt und unter erkannten Impulsen haben
  verschiedene Nenner. Teilmengen bleiben ohne Endbewertung.
- 110 Python-Tests erfolgreich, nach zusätzlicher Prüfung des
  Spaltenschemas die drei Berichtstests erneut erfolgreich.
  Laufender Aufruf mit `--binary Research/.build/gaps/trio-study`
  und `--cache Research/.build/gaps` (Swift-Stand `b0a54909b`).
  Auswertung pro Gruppe nach vollständiger Sicherung.

## 2026-12-27 00:56 · 105 · TA‑07 · vollständige Rangfolge aus 20.160 Läufen

- Alle 20 Varianten abgeschlossen. Zweite Auswertung aus dem
  Messcache identisch. 3/9 Varianten mit Gedächtnis haben P = 0.
  Die festgelegte Rangregel identifiziert Index 5, w = 3 und p = 6,
  S = 30,0794. Für den Vergleich ohne Gedächtnis wird derselbe
  Index verwendet, obwohl dort Index 3 die eigene Rangliste anführt.
- Rein auf Entwicklungsdaten gegenüber TA‑04. In Modellfamilie 1
  wurden 42/5.904 reguläre Meldungen mit einer anderen Stufe bewertet,
  in Modellfamilie 2 waren es 1.165/11.808. Dort sinkt im Mittel die
  Sensorzeit unter 70 um 0,3446 Prozentpunkte und die Zahl der
  Rettungen um 0,804. Kein Ergebnis für die neuen Profile und
  kein Wirksamkeitsnachweis.
- Die Tabelle lässt sich mit `meal_results.reproduce` unabhängig
  aus allen Zählwerten nachrechnen. Die 672 separaten Kontrollen
  laufen mit dem ausgewählten Index. Profile 301–308 bleiben gesperrt.

## 2026-12-27 00:58 · 106 · TA‑07 · Mittelwerte und gegenläufige Einzelverläufe

- `meal_development.py` beschreibt die Kandidatin nach feststehender
  Reihenfolge in 270 Zusammenfassungen. Alle Zählwerte aus den
  Einzelgruppen exakt, Differenzen auf 10⁻¹² und Gesamtdifferenzen
  gegenüber TA‑04 gegen die Rangtabelle geprüft.
- Trotz günstigerer mittlerer Tiefzeit bei Hovorka 52/672
  Entwicklungsverläufe mit mehr Zeit unter 70, 224 mit weniger
  Zielzeit. Nach einem Tag mit niedrigerem Bedarf am Folgetag
  im Mittel −0,535 Prozentpunkte Zielzeit. Details und Nenner in
  `Research/Results/TA07/README.md`. Die separate Wiederholung der
  Einzelentscheidungen läuft. Keine Anpassung des gewählten Index.
- Die ersten zehn Kontrollen der Referenzbündelung (003/4101)
  stimmten bytegenau mit den Einzelverläufen überein. 8.624 Aufrufe,
  14.416 vermeidbare Wiederholungen. Weitere 20 Kontrollen stehen aus.

## 2026-12-27 01:00 · 107 · TA‑07 · Auswertung der späteren Vergleiche vorbereitet

- `campaign.py` beschreibt die 80 Fallkennungen der zusätzlichen
  Vergleichsgruppe je Verfahren. Noch keine neuen Profilparameter
  erzeugt. `analyze.py` verwendet dieselben 14 Hauptbedingungen
  für den vierfachen Vergleich und zeigt die zwölf zusätzlichen
  Warnsignale im Modell und bei den simulierten Rettungen getrennt.
- Bei Wiederholungen früherer Gruppen wird die historische Kombination
  einschließlich der gesamten Rohdatenprüfsumme verlangt. Tests nur mit
  Fallkennungen und bereits vorhandenen Ergebnissen aus TA‑04. Eine
  künstliche Gleichheit scheitert an beiden Anforderungen nach streng
  weniger Änderungen, eine zusätzliche Rettung erzeugt ein Warnsignal.
- 113 Python-Tests erfolgreich. Die Auswahlprüfung ist zur Hälfte
  durchgeführt. Keine Erzeugung der neuen Modelle vor deren Abschluss.

## 2026-12-27 01:02 · 108 · TA‑07 · Freigabebedingung und Kontrolle des Eingriffszeitpunkts

- `Research/Model/meal_design.py` prüft zuerst die vollständige
  Rangfolge, das Replay-Verzeichnis und den eingefrorenen Swift-Index.
  Erst danach kann es die neuen Profile erzeugen. Das Skript wurde
  zu diesem Zeitpunkt bewusst noch nicht ausgeführt.
- `coordination_runner.py` verlangt je Vergleich alle vier
  prädiktiven Arme, identische Außenreize, korrekte Gedächtnisbildung
  und unabhängige Rekonstruktion jeder Stufe. Die vier Wege
  dürfen bis zur ersten abweichenden Entscheidung keinen eigenen
  Glukoseverlauf oder geänderten Profilzustand haben.
- Zwei neue Rahmentests und technische Probe der vollständigen
  Auswertung aus 16 bereits gesicherten Entwicklungskurven erfolgreich.
  Die Messung erfolgt erst nach der Freigabe und Implementierung des
  gemeinsamen iPhone- und Studienpfades.

## 2026-12-27 01:03 · 109 · TA‑07 · Index 5 nach 672 Wiederholungen festgeschrieben

- Vollständige Wiederholung von vier Verfahren für Startwert 9061,
  sechs Profile, 14 Szenarien und beide Prüfregeln. Alle 15.840
  Meldungen, davon 11.808 nach dem Einlauf, einschließlich der
  virtuellen Vorgabe und Entscheidung unabhängig nachgerechnet.
  Alle Zählwerte und Reizfolgen stimmen mit den Selektionsläufen
  überein. Verzeichnis und Prüfsummen in `TA07/Selection/replay.*`.
- `meal_freeze.py --write` hat die 20.160 Zählwertzeilen und die
  Rangfolge reproduziert. P = 0, S = 30,079415461. Der festgehaltene
  Index 5 gilt in beiden Vergleichen mit den Entscheidungsbäumen.
  Vorgaben für die Weiterarbeit in `AGENTS.md` ergänzt.
- Bis zu diesem Commit keine Erzeugung der acht neuen künstlichen
  Prüfprofile. Erst im folgenden Schritt `meal_design.py --write`
  aufrufen. Keine neue Auswahl anhand dieser Ergebnisse.

## 2026-12-27 01:08 · 110 · TA‑07 · acht neue synthetische Prüfprofile

- Nach festgeschriebener Auswahl in `cbbac8d17` die acht unabhängigen
  Hovorka-Prüfprofile 301–308 gemäß Plan erzeugt. Latin-Hypercube
  mit Seed 20261228, Wechsel nach 35, 205, 385, 585, 760, 935, 1120
  bzw. 1315 Minuten des Wechseltags. Simulationsseed 9201.
- `meal_design.py --write` und unabhängiger Prüflauf ohne Schreiboption
  bestätigen die Trennung von Auswahl und Prüfung, Verteilung und
  Zeitpunkte. SHA-256 der Tabelle
  `7e0c859cb7d7100e9f245dc12fa73538917f337b9ef22f0c4fac5e0c5aacbcb9`.

## 2026-12-27 01:10 · 111 · TA‑07 · vier geschlossene Rückkopplungen und Trio als Referenz

- `Coordination.simulate` teilt nur die feste Baumtabelle. Jeder
  Eingriff startet eine eigene virtuelle Welt mit eigenem Verlauf.
  `MealTrial` verwendet dieselbe Uhr und dieselben Reize für alle
  Verfahren. Im Studienprogramm gibt `coordinated` die vier
  Verläufe und die protokollierten Entscheidungen aus. Einzel- und
  Gruppenaufrufe der Referenz für 301–308 ergänzt.
- Release SHA-256 `04b8a4a3d30182c15784c37188ec9251ba8a0ccb988f45f1261abe2a9f4e64b0`.
  Die vier Vergleichsreihen und die 30 vorgeschriebenen Kontrollen
  des Referenzprogramms sind angelaufen. Erst nach bestandener
  Prüfung die eigentlichen Trio-Läufe für 301–308 starten.
- 12 Swift-Tests in vier Suiten bestanden. Alle 73 ursprünglichen
  Paketquellen stimmen mit der Referenz überein, beide Adapter mit
  dem TA-02-Stand `4b94387c0`. Auch die gesonderte Neuberechnung
  mit der TA-08-Binärdatei bestätigte alle 5.720 gespeicherten
  prädiktiven Verläufe aus TA-01/03/04/05 bytegenau.

## 2026-12-27 01:12 · 112 · TA‑07 · vier Verfahren auf acht zurückgehaltenen Profilen

- Alle 320 Läufe der prädiktiven Arme und alle 5.760 Meldungen
  im Auswertungsfenster verifiziert. Je drei Vergleiche mit
  549 Schätzungen, 14 Bedingungen und zwölf Warnmerkmalen.
- Bei sinkendem Bedarf ohne Prüfungen −2,561 Prozentpunkte Zeit
  unter 70 gegenüber TA-04, bei einem Profil Zunahme. Bei
  steigendem Bedarf −0,094 Punkte Zielzeit und gleich viele
  Änderungen. Keine der drei Kontrollen erfüllt alle Bedingungen.
- `app_data.py` prüft für den kommenden Trio-Export die Paarung
  mit allen vier Armen. Zwei Projektionstests bestanden. Es liegen
  noch keine Trio-Referenzen der neuen Gruppe vor. Als Nächstes
  die Anzeige in der bestehenden App und die früheren Gruppen.

## 2026-12-27 01:20 · 113 · iPhone-Prüfstand · Mahlzeitengedächtnis und Messlücken

- Zwei zusätzliche Verfahren im vorhandenen Trio-Tab. Auswählbare
  Gruppe 301–308, drei Mahlzeitenkontrollen, drei Uhren und 13
  Lückenmuster mit der jeweils richtigen Tagesphase. Alte Verläufe
  werden beim Wechsel verworfen. In TA-08 bekommt auch die lokal
  ausgeführte Referenz alle Ausfälle, das Archiv bleibt gesperrt.
  Der Hardwarepfad hat keinen Zugang zu dieser Auswahl.
- 20 Swift-Tests in sieben Suiten bestanden. Alle vier Anzeigen für
  308/9201 mit fünf Prüfterminen entsprechen den separat berechneten
  TA-07-Zahlen. Für 003/4101 stimmen 36 fehlende Messungen und die
  vier Erkennungszeiten einschließlich Nichtreaktion. Beispiele in
  `Research/BENCH.md`.
- 124 gemeinsame Quellen und 31 portable Testdateien ohne Paketflag
  typgeprüft, acht Supporttests sowie Identität und Isolationsprüfung
  von 912 App-Dateien bestanden. Native SwiftUI-Quellen geparst.
  Neue Rendertests bei 320, 393 und 430 Punkten benötigen Xcode.
  Ein echter iPhone-Build und ein Geräteversuch stehen weiter aus.

## 2026-12-27 01:20 · 114 · Einzelserien · nachvollziehbare Aufteilung bei langen Vergleichen

- `prefetch.py` ermöglicht die Unterstützung einzelner laufender
  Direktvergleiche mit einem weiteren Prozess ohne Änderungen ihrer
  Eingaben, Reihenfolge im Ergebnis, Manifeste oder Binärdateien.
  Nur vollständige Fälle gelangen exklusiv in den Zwischenspeicher.
- Vier Tests für die Reihenfolge, kollidierende Veröffentlichungen,
  abweichende Historien, veränderte Pläne und die Trennung von der
  Hauptserie bestanden. Eingabeprüfung der drei laufenden Manifeste
  bestätigt 320, 320 und 80 Fälle. Noch keine zusätzliche Messung
  mit diesem Werkzeug. Die ursprüngliche Auswertung bleibt bindend.

## 2026-12-27 01:24 · 115 · TA‑09 · Vorhersage des Prüfbedarfs sechs Stunden im Voraus

- Studienplan vor Datenerzeugung und Schwellenwahl festgeschrieben.
  Tägliche Prüfung, reine Sperrlogik, zwei feste Termine,
  Vorhersage aus den ersten 18 Stunden und eine Variante mit
  kurzfristiger Nachmeldung trennen. Ausgelassene zulässige Anlässe
  und tatsächliche Änderungen werden gesondert berechnet.
- 3.024 Verläufe für das Lernen und 2.016 für die Rangschwellen.
  Geplanter geschlossener Vergleich mit 3.200 Verläufen auf den vier
  bereits verwendeten Gruppen ist explorativ. Kein automatischer
  menschlicher Kontakt oder Zugriff auf Geräte. Zuerst Erzeugung
  und Prüfung der Entwicklungsfälle, dann Festschreibung.

## 2026-12-27 01:24 · 116 · TA‑07 · eingeschränkte Übertragbarkeit auf simglucose

- Die vier prädiktiven Arme sind für 003–010 mit 1.280 Verläufen
  vollständig. Alle 320 alten Kombinationsläufe stimmen bis zur
  SHA-256 der Rohdaten überein. Drei gepaarte Analysen gesichert.
- Bei sinkendem Bedarf mit täglichen Prüfungen −0,288 Punkte TIR
  und sechs statt vier Änderungen gegenüber der Kombination.
  Die Sensorzeit unter 70 sinkt minimal, die Zeit im Plasma steigt.
  Daher keine Übertragung des Vorteils aus der Gruppe 301–308.
  Weitere Modellgruppen und unveränderte Trio-Läufe in Arbeit.

## 2026-12-27 01:30 · 117 · TA‑07 · Wirkung über die Tagesgrenze hinweg

- Tägliche Auswertung mit Prüfung der Meldungszahlen, Änderungen,
  des ersten Zeitpunkts und der Bezüge zwischen Messungen und
  Entscheidungen. Ohne je geänderte Stufe muss der gesamte
  Rohverlauf mit der Kombination übereinstimmen.
- 560 Tages- und Gesamtgruppen sowie zwei Tests bestanden. Nach
  dem eintägigen Abfall unter festem Profil am Folgetag +0,998
  Punkte Zielzeit bei 301–308 und −0,109 bei 003–010. Vier der
  acht ersten Modellverläufe hatten vorher mindestens eine und
  am Folgetag selbst keine neue Stufenänderung. Weitere Gruppen
  folgen nach Abschluss ihrer vier prädiktiven Arme.

## 2026-12-27 01:31 · 118 · TA‑07 · Übertragung auf die ersten acht Hovorka-Profile

- 640 Verläufe, alle 160 vorherigen Kontrollkurven, 280 Tages-
  und Gesamtgruppen und drei vollständige Vergleiche geprüft.
  Stufenwahl mit Gedächtnis bei 288 von 2.880 Meldungen verändert.
- Bei dauerhaftem Abfall 10 statt 19 Änderungen gegenüber der
  TA-04-Kombination. Bei Anstieg 11 statt 10. Nach dem kurzen
  Abfall am Folgetag Verlust an Zielzeit und mehr Zeit unter 70,
  obwohl die sechs Tage günstiger aussehen. Keine Neuauswahl.
  Nächste Gruppe 201–208.

## 2026-12-27 01:33 · 119 · TA‑07 · früherer Vergleichssatz 201–208

- Die vier prädiktiven Arme und alle 80 vorausgehenden
  Kombinationsverläufe bestätigt. 320 Läufe und 280 Tages- und
  Gesamtgruppen. 106 von 1.440 Meldungen mit anderer Stufe.
- Bei dauerhaftem Abfall unter fester Einstellung gegenüber der
  Kombination −1,714 Punkte unter 70. Bei täglicher Prüfung 5
  statt 7 Änderungen. Gegenüber konstanter Stufe ungünstiger.
  Über den ganzen Impulsversuch lässt sich eine Verschlechterung
  am Folgetag übersehen. Belastungsserie noch in Bearbeitung.
- Getrennte Prüfung der neuen TA-02-Gruppenausführung für Profil
  201 bestand auch im zweiten Zehnerblock. Noch keine Freigabe
  bis zum Abschluss der sigmoidalen Direktkontrolle.

## 2026-12-27 01:35 · 120 · TA‑04 · 20 von 80 direkten Trio-Referenzen

- Für 201 und 202 je zehn vollständige Einzelläufe von Trio
  1.1.0 erneut bewertet. Exogene Reize und frühere Teilergebnisse
  bestätigt. SHA-256 der Teiltabelle
  `a6f328ab85bda1425e84b9c75989d9ec5151fbb4214363a43eddcd2aa1885a38`.
- Zehn weitere geprüfte Projektionen für die App erzeugt, alle
  20 Projektionen gegen die Falltabellen kontrolliert. Für die
  Auswertung weiter nur abgeschlossene Gruppen verwenden.
  Nächster Vollblock 203/9101.

## 2026-12-27 01:36 · 121 · TA‑09 · kausale Merkmale und getrennte Rangschwellen

- `notice-training` erzeugt synthetische Tagesfenster in zwei
  geschlossenen Welten. Swift und Python rekonstruieren die
  Vorgeschichte, Sperre und 44 Merkmale unabhängig. Bei Überlauf
  oder Dimensionierungsfehler ist das Ergebnis unzulässig.
- Zwei logistische Rangfolgen, getrennte Gruppenminima und
  ganzzahlige Übertragung nach Swift festgelegt. Stand der
  Erfassung mit SHA-256
  `0cd3d165007f41c71491c9f2618f5e6111963d2367970e318d23d6b3f929bb93`.
  Erster Swift-Build mit zu komplexem Ausdruck abgebrochen, nach
  Zerlegung in Schleifen Release und Tests erfolgreich.
- Fünf Swift-Tests, neun Python-Tests sowie 40 Gelegenheiten
  aus vier Pilotpaaren bestanden. Getrennter Prüfer typgeprüft.
  Vollständige Sammlung läuft, eine Anpassung gab es noch nicht.
  Nächster Schritt ist der Abgleich der 25.200 Gelegenheiten und
  der gelernten Rangwerte vor der geschlossenen Auswertung.
- Reproduktionsbefehle für TA-07 bis TA-09 ergänzt.

## 2026-12-27 01:45 · 122 · TA‑07 · Abschluss aller vier prädiktiven Arme

- Die letzten 1.024 Belastungsversuche vervollständigen 3.584
  prädiktive Rückkopplungen. 448 zusätzliche Tages- und
  Gesamtgruppen sowie 895 Kennzahlen pro Paarung. Alle 816
  früheren Kombinationsverläufe exakt bestätigt.
- Keine Zusatzwirkung in zwölf der 16 Belastungsfälle, darunter
  beide kurzen Impulse, die Lücke und die ausgelassene Meldung.
  Nur 62 veränderte Entscheidungen unter 4.512 Gelegenheiten.
  Der starke Abfall verbessert sich im Mittel, drei Paare zeigen
  mindestens einen ungünstigeren Sensoranteil. Direkte Original-
  referenzen bleiben eigene, laufende Vergleiche.

## 2026-12-27 01:46 · 123 · TA‑08 · Messlücken in 8.320 simglucose-Läufen

- Die vier Zeitgeber über alle 13 Ausfallmuster und 160
  Ausgangsverläufe geprüft. Bei zweimal 15 Minuten Ausfall
  reagierte die neue Uhr in 25 bzw. 31 von 32 Fällen bis zur
  72. Stunde, die bisherige in keinem. 13 von 16 Punktbedingungen
  und 12 von 16 Intervallen erfüllt.
- Bei Anstieg höhere TBR70 und eine zusätzliche Rettung, bei
  Abfall geringere Zielzeit. Vier Fehlverschiebungen bei stabilem
  Bedarf. Unter stündlichen Ausfällen trotz ausbleibender
  Schätzung einzelne scheinbare Treffer. Weitere Gruppen laufen.

## 2026-12-27 01:46 · 124 · TA‑09 · fünf getrennte Terminverfahren in der Rückkopplung

- Die aktive Welt erhält lediglich eine Freigabe am bestehenden
  Prüfzeitpunkt. Die vorgelagerte Entscheidung kennt nur die
  ersten 216 Messpunkte. Nur der getrennte Kurzfristarm wertet
  für die Planung auch die letzten 72 Werte aus. Ausgelassene
  Termine haben ausschließlich Wirkung in einer Prüfkopie.
- Täglich und alle zwei Tage stimmen für beide Regler mit den
  bisherigen Einzelläufen überein. Das Auslassen gesperrter
  Termine verändert die physiologische Folge nicht. Die
  unabhängige Python-Auswertung verlangt gleiche Verläufe bis
  zum ersten tatsächlich ausgefallenen Eingriff.
- Nach Korrektur der Kodierbarkeit war ein beabsichtigter negativer
  Test ohne Änderungsanlass. Durch ein deterministisches Prüfsignal
  ersetzt, das fünf ausgelassene Anlässe garantiert. Die
  Studienpopulation bleibt unverändert. 12 Swift-Tests sowie
  134 Python-Tests erfolgreich. Die Gewichte bleiben vorerst offen.

## 2026-12-27 01:50 · 125 · TA‑09 · Auswerteplan und Vollständigkeitskontrolle

- Vor der ersten vergleichenden Rückkopplung die Prüfung der
  Ganzzahlrechnung und der Quellstände, den Serienlauf und die
  getrennten Berichte für Regler, Termine und Profiländerungen
  hinterlegt. Das Studienprogramm für die fünf Zeitpläne ist
  vorerst gesperrt. Die täglichen Lernläufe dauern noch an.
- 17 gezielte Python-Tests erfolgreich, darunter Prüfungen auf
  fehlende Zeitpläne, versehentliche Gleichsetzung von Anlässen und
  Änderungen sowie strengere Kriterien bei gleicher Physiologie.
  Als Nächstes Lerndaten prüfen, Gewichte bestimmen und die exakte
  Übertragung aller Rangwerte vor jedem Vergleich absichern.

## 2026-12-27 01:51 · 126 · TA‑09 · Rekonstruierbare Tagesfenster

- Mit dem Studienprogramm zu 5b645024c insgesamt 5.040 getrennte
  tägliche Reglerverläufe auf den sechs Entwicklungsprofilen
  abgeschlossen. Die 25.200 möglichen Tagesereignisse sind als
  komprimiertes Archiv mit Identitätsprüfung gesichert.
- 12.974 von 15.120 Lerntagen und 8.651 von 10.080 Tagen zur
  Grenzwertbestimmung erfüllen die Bedingungen für die Rangregel.
  Vorhersagedaten, Sperren, Messabdeckung und alle beobachteten
  Ereignisse aus den Messreihen rekonstruiert und nach erneutem
  Einlesen bestätigt. Die Terminregel wird im nächsten Schritt
  festgeschrieben. Hier noch kein Vergleich ihrer Wirkung.

## 2026-12-27 01:53 · 127 · TA‑09 · Rangregel mit leerer Schwelle festgeschrieben

- Zwei Modelle auf 12.974 zulässigen Tagen gelernt. Beim
  Zusammenfassen der 389 richtungsspezifischen Gruppen bleiben für
  simglucose nur zwei mit Anstieg und elf mit Abfall der simulierten
  Einstellung. Beide globalen Grenzen bleiben daher nach Plan
  uneingeschränkt. Die Regel kann nur die bereits gesperrten
  Termine einsparen. Keine Anpassung nach Sichtung dieser Zahlen.
- Erneute Berechnung einschließlich gruppierter Grenzwerte
  erfolgreich. 1.108.800 Merkmale, 50.400 Ränge und 25.200
  Einladungen in Swift unabhängig aus den Messungen bestätigt.
  Noch keine Messung der fünf Terminpläne im Vergleich.

## 2026-12-27 01:56 · 128 · TA‑09b · Grenze des zeitlichen Vorlaufs

- Vorabplan für eine eigenständige Folgeuntersuchung gespeichert.
  Drei unbekannte Messungen können das Einprozentkriterium
  überschreiten. Eine selektive Entscheidung über die offene
  Tagesprüfung wird deshalb erst bei zwei Restmessungen ohne
  weitere Annahmen möglich. Herleitung und Geltungsbereich in
  REVIEW_BOUND.md. Die ursprüngliche Rangregel bleibt unberührt.
- Die frühe Priorisierung wird nur mit späterer Prüfung der noch
  möglichen Änderungen eingesetzt. Keine Ergebnisse vorweggenommen.
  Nächste Schritte sind die Überprüfung der Schranke, die
  getrennte Rückkopplung und die Zeitmessung beider Varianten.

## 2026-12-27 01:59 · 129 · TA‑09 · Geschlossene Vergleichsläufe

- Der Studienbefehl notice-trial erzeugt zu einem Profil fünf
  getrennte Welten mit eigener Profilprüfung und identischen
  Ausgangsreizen. Pro Tag liegen Reservierung, Einladung,
  möglicher und tatsächlicher Eingriff vor. Binärstand
  d780d606bf78646744158a49a37b268a17fab144636c972604d40a519ac7accc
  vor den Messungen im Laufprogramm verankert.
- 11 Swift-Tests in vier Suiten erfolgreich, 39 stichprobenartige
  Wiederholungen früherer adaptiver Arme bytegleich. 40
  Pilotverläufe aller vier Gruppen bestanden den Vergleich von
  Messreihen, Modellregel, Terminen und vorhandenen Kontrollarmen.
  Hauptlauf gestartet, Ergebnisse erst pro vollständiger Gruppe.

## 2026-12-27 01:59 · 130 · TA‑09b · 5.718.720 mögliche Vervollständigungen

- Rechnerische Grenze anhand aller relevanten Zählstände und der
  fünf Kategorien für bis zu drei unbekannte Eingaben einschließlich
  Ausfällen geprüft. Die erreichbaren Richtungen stimmen in jedem
  Fall überein. Fünf ergänzende Python-Tests erfolgreich, darunter
  exakte Gleichheiten und die direkte Tagesprüfung an Beispielen.
- Aus den unveränderten 185 und 204 Kalibrierungsgruppen
  getrennte Grenzen nur für die frühe Planung erzeugt. Die spätere
  Kontrollregel bleibt unabhängig von den erlernten Gewichten.
  Als Nächstes Übertragung in die Swift-Simulation und Abgleich
  mit der täglichen Reglergeschichte.

## 2026-12-27 02:02 · 131 · TA‑09 · Vorlauf und Sperre auf Profilen 301–308

- 400 geschlossene Verläufe und 2.000 Prüfereignisse unabhängig
  nachvollzogen. Zu 1.400 gepaarten Kennzahlen die ursprüngliche
  Terminregel, den Vorlauf und die kurzfristige Erweiterung mit
  der Sperrregel verglichen. Alle 80 Dreiergruppen der letzten
  drei Verfahren stimmen bytegenau überein.
- Mit Gedächtnis 35 bzw. 33 statt 40 Termine bei dauerhaftem
  Anstieg bzw. Abfall, ohne zusätzlichen Nutzen der Prognose.
  Die Zweitageregel lässt jeweils vier zulässige Anlässe aus.
  Unverändertes Trio bleibt ein gesonderter Vergleich. Die
  Wiederholung auf früheren Profilgruppen läuft.

## 2026-12-27 02:03 · 132 · TA‑08 · Zusätzliche Zeitgeber auf Profilen 101–108

- 4.160 vollständige Experimente nach 13 Lückenmustern mit
  unabhängiger Kontrolle von Ausfallpositionen, Reglerzuständen
  und Referenzwerten. 13 von 16 Punktbedingungen und acht der
  16 Intervallbedingungen für Teilstunden gegenüber Neustart.
- Abfall im Hauptmuster 16 statt acht Reaktionen bis Stunde 72.
  Bei Anstieg mehr Zeit unter 70 und zwei zusätzliche Rettungen.
  Bei einer Messlücke pro Stunde bleibt die Lernaktualisierung
  nach der ersten Lücke aus. Der Abfall zeigt dann 173 verdeckte
  Modellwerte unter 70. Die Gruppe 201–208 läuft noch.

## 2026-12-27 02:07 · 133 · TA‑09b · Getrennte frühe und kurzfristige Terminwahl

- Zwei neue geschlossene Swift-Verläufe pro Quelldatensatz.
  Die reine Zehnminutenprüfung greift niemals auf den erlernten
  Rang zu. Der Hybrid entscheidet an zwei verschiedenen Takten.
  Jede ausgelassene zulässige Änderung stoppt den Versuch.
- Das Python-Audit rekonstruiert alle Zwischenentscheidungen und
  sieben Zeitraster bis zur Tagesgrenze. Nach Rücksetzen nur der
  fünf Prüfmarken muss der Originalhash des täglichen Verlaufs
  erreicht sein. 16 Pilotverläufe aus vier Gruppen bestanden.
  Release bb7060ef84307f66db848823922116ceb64675f7809ff9cfc20e704ba883978c.
- Nach Korrektur eines Arrayausdrucks im Test sind vier Swift-Tests
  und alle 151 Studienprüfungen in Python erfolgreich. Der
  vollständige Vergleich läuft. Gepaarte Berichte setzen je Gruppe
  zusätzlich die ursprünglichen TA‑09-Kontrollarme voraus.

## 2026-12-27 02:08 · 134 · TA‑09b · Tatsächlicher Preis des Vorlaufs auf 301–308

- Alle 160 zusätzlichen Verläufe einschließlich der virtuellen
  Ausgaben entsprechen nach Abgleich der fünf Prüfmarken
  bytegenau der jeweiligen täglichen Reihe. 800 Prüftage,
  1.540 gepaarte Kennzahlen und die gemeinsamen Kriterien gesichert.
- Mit Gedächtnis bei dauerhaftem Anstieg 18 statt 35 Termine
  gegenüber der Sperrregel, bei Abfall 23 statt 33. Rein
  kurzfristig genügen sechs bzw. elf Termine. Hier geht keine
  Änderung verloren. Der Vorlauf kostet in beiden Richtungen
  zwölf zusätzliche Termine. Das Intervall für weniger kurzfristige
  Anlässe berührt beim Anstieg null. Übertragung und Vergleich
  mit der täglichen Trio-Referenz stehen separat an.

## 2026-12-27 02:11 · 135 · TA‑02 · Gleichheit aller 30 Kontrollen vor der sigmoidalen Serie

- Zehn neue Einzelverläufe mit der ursprünglichen dynamischen
  Binärdatei abgeschlossen. Die zehn sigmoidalen und 20
  gewöhnlichen Referenzen stimmen über alle 69.120 Takte
  einschließlich aller Dezimalzeichen mit dem Stapel überein.
  Jede Verzweigung aus den Eingabegeschichten erneut überprüft.
- Die 25.873 tatsächlich ausgeführten und 43.247 vermiedenen
  Aufrufe betreffen nur die Kontrolle. Die vollständige
  sigmoidale Erhebung ist jetzt freigegeben, beginnend mit
  den Profilen 003–007. Die logarithmische Serie bleibt in
  ihrer ursprünglichen Einzelausführung.

## 2026-12-27 02:12 · 136 · TA‑09b · Simulationsgruppe 003–010 vollständig

- Zwei Terminvarianten für 320 Ausgangsverläufe nachgerechnet.
  640 geschlossene Verläufe und 3.200 Tagesprüfungen kontrolliert.
  Der Vergleich des gesamten Exports mit der täglichen Variante
  ist nach Normalisierung der fünf Ereignisfelder immer exakt.
- Die frühe Auswahl löst bei stabilem Bedarf und Gedächtnis
  105 von 160 möglichen Einladungen aus, sämtliche ohne Änderung.
  Mit der reinen Schranke entfallen in dieser Situation alle
  Termine. Die gepaarten Berichte folgen nach Abschluss der
  getrennt laufenden fünf TA‑09-Kontrollen für diese Gruppe.

## 2026-12-27 02:13 · 137 · iPhone · Frühe und kurzfristige Modellprüfungen in Trio

- In der bestehenden Ansicht Prüfstand stehen nun die Kombination
  und das Mahlzeitengedächtnis mit je sieben Zeitplänen zur Wahl.
  Gesperrte Prüfungen, Einladungen im Voraus, kurzfristige
  Ergänzungen, ausgelassene Anlässe und Änderungen werden aus dem
  tatsächlichen Verlauf rekonstruiert. Die Vergleichsdatei von
  Trio kann keine Termine in die Simulation einfügen. Die
  Steuerung hat keine Geräte- oder Benachrichtigungsschnittstelle.
- Profil 308/9201 reproduziert alle sieben archivierten
  Prüfverläufe und die Glukoseendpunkte. 25 Swift-Tests in acht
  Suiten erfolgreich. 133 gemeinsame Quellen und 34 portable
  Testdateien ohne Paketbedingung typgeprüft, acht technische
  Prüfungen und Quellkontrolle von 921 App-Dateien erfolgreich.
  Den zusätzlichen Darstellungstest für Xcode nur syntaktisch
  geprüft. Kein Apple-SDK, Gerät oder Prüfstand angeschlossen.

## 2026-12-27 02:16 · 138 · TA‑09b · Später Prüfbedarf auf demselben Tagesverlauf

- Die letzten 480 zusätzlichen Versuche sind abgeschlossen und
  byteweise geprüft. Insgesamt alle 1.280 Verläufe des Folgeplans
  mit erhaltener täglicher Physiologie und identischen Änderungen.
- Zwei kurzfristig ergänzte Termine im Hybrid stammen vom
  identischen ersten Tag von 101/8101 bei Abfall und Tagesabfall.
  Beide Rohverläufe nochmals geprüft, alle 288 Messungen separat
  gesichert. Nach 18 Stunden kein Messwert unter 70, vor dem
  späten Termin 16. Als ein veranschaulichendes Gegenbeispiel
  gekennzeichnet. Die Vergleichsarme von TA‑09 laufen noch.

## 2026-12-27 02:17 · 139 · TA‑09 und TA‑09b · Vollständige Terminvergleiche auf 003–010

- 1.600 Läufe der fünf ursprünglichen Prüfpläne und die Berichte für
  beide Experimente archiviert. In allen 320 Fällen ist auch hier
  der Vorlauf von TA‑09 zur Sperrregel äquivalent. 2.940 gepaarte
  Kennzahlen für die beiden Fragestellungen berechnet.
- TA‑09b mit Gedächtnis bei Anstieg und Abfall 117 bzw. 89 statt
  156 bzw. 154 Termine. 113 bzw. 83 davon führen zu keiner
  Änderung. Bei Anwendung der reinen späten Schranke genügen
  vier bzw. sechs kurzfristige Termine. Der mögliche Zusatznutzen
  des Vorlaufs hängt damit vom Wert kurzfristiger Zeit ab und
  ist keine gemessene Verringerung menschlichen Aufwands.

## 2026-12-27 02:19 · 140 · Forschungsstand und Grenzen der Vergleichbarkeit

- Methodische Einordnung mit 15 medizinisch-technischen Arbeiten
  und zwei allgemeinen Methodenquellen ergänzt. Gezielte
  Recherche über Europe PMC. Arbeiten von Shi und Battelino
  im Volltext geprüft, andere medizinische Arbeiten anhand der
  bibliografischen Angaben und Abstracts eingeordnet.
- Alle 30 Verweise auf lokale Dateien bzw. Nachweise geprüft.
  Unterscheidung zwischen wiederkehrenden Mustern und Wechseln,
  Glukoseendpunkten und beobachtbarer Entlastung präzisiert.
  Keine Änderung der früheren Auswahl oder Auswertung. Nächste
  Frage ist die Behandlung konkurrierender zeitlicher Erklärungen.

## 2026-12-27 02:21 · 141 · TA‑03 · Technische Ergänzung vor Beginn der Referenzmessungen

- Bei null Referenzdateien von TA‑03 im bisherigen Messordner
  den ursprünglich geplanten Einzellauf unter Bedingungen für
  eine weitere Ausführung mit identischen Anfängen geöffnet.
  Grund sind die nachgewiesenen Wiederholungen und die begrenzte
  Prozessorzeit. Keine weitere Messreihe ändert ihren Ablauf.
- Vorab mindestens 40 vollständige Kontrollen, 320 adaptive
  Wiederholungen und unveränderte Upstreamquellen verlangt.
  Zwei zusätzliche direkte Fälle sind vor der Schlussauswertung
  zu bestätigen. Alle Kriterien und Fallzahlen bleiben unverändert.
  Nächster Schritt ist der gesonderte Einzellauf der zehn neuen
  Kontrollen mit der historischen Binärdatei.

## 2026-12-27 02:22 · 142 · TA‑08 · Alle 16.640 Versuche und die Grenze der Teilstunden

- Letzte 4.160 Läufe auf 201–208 abgeschlossen und für feste
  sowie täglich geprüfte Profile ausgewertet. 15 von 16
  Punktbedingungen und 13 Intervallbedingungen. Der Verlauf bei
  Abfall enthält 82 statt 79 Modellwerte unter 54, obwohl der
  gemessene Anteil fällt. Profile 203, 207 und 208 aufgeschlüsselt.
- In allen drei Gruppen schnellere Reaktion beim vorab gewählten
  Lückenmuster, in keiner sämtliche Bedingungen erfüllt. Das
  Verfahren bleibt ein eigener Vergleichsarm. Keine Ersetzung
  der bisherigen Wahl von TA‑04 oder TA‑07.

## 2026-12-27 02:28 · 143 · TA‑09 · Vorlauf auf 101–108 und 201–208

- Die letzten 1.200 geschlossenen Verläufe der ursprünglichen
  Prüfung und beide Terminanalysen gespeichert. Die drei
  gleichwertigen Verfahren bleiben über alle 640 Fallgruppen
  identisch. Nur die Sperre spart Termine.
- Bei TA‑09b unterscheidet der Vergleich mit der reinen Schranke
  zusätzliche frühe Termine und gewonnene Vorlaufzeit. Das
  Gedächtnis braucht auf 101–108 bei steigendem Bedarf 40 statt
  elf Termine für sechs Stunden Vorlauf. Die elf Änderungen
  bleiben gleich. Beim Abfall ohne Gedächtnis war eine kurzfristige
  Ergänzung nötig. Die Vergleiche mit dem Original folgen
  gruppenweise nach dessen vollständigen Reihen.

## 2026-12-27 02:28 · 144 · TA‑03 · Getrennte Kontrollen und zweite Ausführung

- Im Studienprogramm die ursprüngliche TA‑03-Modellwelt für
  die gemeinsame Vorgeschichte angeschlossen. Nur der Originalarm
  ist dafür freigeschaltet. Getrenntes Skript für zehn historische
  Einzelkontrollen und zwei spätere Stichproben, ohne Zugriff
  auf die Ergebnisreihen als Quelle.
- Fünf Swift-Prüfungen zur gemeinsamen Vorgeschichte bestanden,
  73 ursprüngliche Quellen am Archiv geprüft. Die Binärdatei
  `251f6161831362591715d17f35293e90204503690ee7cba80990a6022826991a`
  wiederholt alle 320 bereits archivierten adaptiven Verläufe
  bytegenau. Vier Gruppen mit insgesamt 40 Originalkontrollen
  befinden sich in Arbeit. Noch keine Messreihe des Originalarms
  für TA‑03 begonnen.

## 2026-12-27 02:29 · 145 · TA‑01 · Fünf vollständige Referenzprofile

- Die ersten 200 von 320 Primärfällen der unveränderten
  Einzelberechnung nachgerechnet und mit den äußeren Reizen
  der Kandidaten abgeglichen. Reihenfolge und frühere Daten
  unverändert. SHA-256 des Zwischenstands
  `6de0b4fb6c5816c9687185072b3e1a258986b3d033084a87fdda2c0cb81f177f`.
- Vier neue iPhone-Datensätze für 007 aus den vollständigen
  Rohdaten erzeugt und alle 20 Dateien an der Tabelle geprüft.
  Die Teilmenge bleibt von der Vergleichsauswertung ausgeschlossen.

## 2026-12-27 02:31 · 146 · TA‑03 · Getrennte Nachweise vor Messung und Abschluss

- Die Vorprüfung bindet ein frisches Archiv der Vergleichsrevision,
  sämtliche Eingabeprogramme und die Hashwerte der 320 Wiederholungen
  an die Binärdatei. Erst alle 40 identischen Kontrollen zusammen
  erlauben den Start. Für Zwischenstände werden vollständige
  Profile geprüft, vor Abschluss zwei neue Einzelläufe verglichen.
- 156 Python-Studienprüfungen erfolgreich, darunter fünf neue Tests
  für falsche Reihenfolge, fehlende Nachweise und abweichende
  Einzelkontrollen. 73 Quellen und 320 Hashwerte in der neuen
  Vorprüfung erneut bestätigt. Der 40er-Abgleich läuft weiter.

## 2026-12-27 02:36 · 147 · TA‑10 · Kurze und anhaltende Veränderungen gemeinsam modellieren

- Neuer Plan vor Datenerzeugung. Über 65 konkurrierende
  Möglichkeiten werden Anfangsabweichung, Richtung und Dauer
  gemeinsam verfolgt. Eine verdeckte Änderung kann nicht aus
  einem einzelnen Messwert sicher erkannt werden.
- Getrennte Gruppen zum Lernen, Festlegen der Gewichte, Prüfen
  der Schätzung und für den späteren Regelkreis. Acht Formen
  mit veränderlicher Stärke, Uhrzeit und Dauer. Bislang keine
  TA‑10-Daten. Nächster Schritt ist der Abgleich der kausalen
  Stundenbeobachtungen mit unabhängig ausgewerteten Verläufen.

## 2026-12-27 02:43 · 148 · TA‑10 · Kausale Stunden und synthetische Verlaufsmuster

- Im gemeinsamen Swift-Modul erfassen 25 Merkmale jeweils zwölf
  vergangene Quittungen und die zugehörigen späteren Messungen.
  Ausfälle werden nicht ergänzt. Steigungen nutzen echte
  Zeitabstände. Offene Stunden mit Profilwechsel werden verworfen.
- Der nur im Studienprogramm verfügbare Entwicklungsversuch
  kombiniert acht Verlaufsformen mit vier eingefrorenen Reglern,
  sechs Störungsmustern und wechselnden Uhrzeiten. Die Speicherung
  verändert die ursprünglichen Steuerentscheidungen nicht.
- Ein Swift-Testmakro mit Schlüsselpfad wurde korrigiert, ein
  durch eine parallele Änderung abgebrochener Build wiederholt.
  Alle sieben neuen Tests bestanden. Darunter zwei vollständige
  Acht-Tage-Vergleiche mit und ohne Aufzeichnung. Weiter mit
  unabhängiger Stundenprüfung und 48 technischen Vorversuchen.

## 2026-12-27 02:45 · 149 · TA‑10 · Unabhängige Kontrolle aller Stundenmerkmale

- Die Gegenrechnung erzeugt Zuteilungen, Störungsverlauf und
  Ausfallfolge erneut. Aus früheren Quittungen, Meldungen und
  Messungen berechnet sie die Verzögerungsketten, die Regression
  mit Lücken und das vollständige Eingabefeld. Studienordner und
  Programme sind an Hashwerte gebunden.
- 161 Python-Prüfungen erfolgreich. Nach Behebung eines doppelten
  Spaltennamens alle 48 technischen Fälle mit der Debug-Fassung
  verglichen. 9.168 Stunden, davon 9.162 verwertbar, alle
  ganzzahligen Eingaben identisch. Keine dieser Geschichten
  wird zum Lernen benutzt. Nächster Schritt ist der Abgleich
  der Release-Fassung vor Erzeugung der Lerngruppe.

## 2026-12-27 02:47 · 150 · TA‑10 · Vorabwahl der Lernmethode und Genauigkeitsprüfung

- Vor Nutzung der Lerndaten das Training, zwei Kontrollen,
  die Gewichtung beider Modellfamilien und die ganzzahlige
  Übertragung festgelegt. Die Auswahl erfolgt ausschließlich
  über die vorher reservierten Startwerte für den Trainingsstopp.
- Eine Veränderung der mittleren Kreuzentropie durch Rundung um
  mehr als 0,001 in ungünstiger Richtung oder ein einziger
  unterschiedlicher ganzzahliger Netzausgang sperrt die Nutzung
  bis zur technischen Klärung. Der neue Release-Build ist
  abgeschlossen. Erste Prüfung weiter nur auf dem Pilotbereich.

## 2026-12-27 02:48 · 151 · TA‑07 · Alle dreißig Originalkontrollen stimmen überein

- Die eigene TA‑07-Fassung stimmt auf 30 vorab festgelegten
  Originalfällen mit den getrennten früheren Programmen überein.
  Alle 10.561.022 Bytes und alle Zuordnungen der Vorgeschichten
  geprüft. Unveränderte Kontrollzahlen gegenüber TA‑02.
- Den Originalarm für 301–308 mit dieser Fassung nach Bestehen
  der Bedingungen gestartet. Weiterhin eigenständige Welten,
  getrennte Prüfdaten und gesonderte Referenzserie. Ergebnisse
  erst bei vollständiger Reihe gegenüberstellen.

## 2026-12-27 02:53 · 152 · TA‑10 · Kleine Klassifikation und ganzzahliger Ausführungsweg

- Die Release-Fassung des Datenerzeugers zu `68046dfe7` hat
  SHA-256 `a0675fddac951bf1989f476bbbb101559b093f06c022d3eecbb70dae09d698f9`.
  Alle 48 Pilotgeschichten bestanden erneut. Erzeugung der
  vollständig getrennten Lerngeschichten begonnen.
- Implementiert sind Datenprüfung, lineares und nichtlineares
  Lernen, numerische Gradientenprüfungen, Übertragung und
  unabhängiger Swift-Abgleich. 166 Python-Prüfungen und zwei
  neue Swift-Prüfungen erfolgreich. Bei untrainierten Gewichten
  stimmen alle 210.782 Ausgaben für 9.162 Pilotstunden und 10.000
  künstliche Grenzvektoren überein. Das ist allein ein Test des
  Rechenwegs. Wiederholung nach Auswahl mit sämtlichen zulässigen
  Stunden beider Gruppen erforderlich.

## 2026-12-27 02:55 · 153 · TA‑10a · Festlegung der sequentiellen Schätzprüfung

- Vor Erzeugung der Abstimmungsgruppe 120 Übergangs- und
  Gewichtungsvarianten festgelegt. Die größere Abweichung
  der zwei Modellfamilien entscheidet vor dem Mittelwert.
  Zusätzliche Kontrollen entfernen die Kurzzeitannahme,
  die Ausgangsunsicherheit oder die Erinnerung.
- Eigene Zeitmessung für variable Wechselpunkte, Rückkehr mit
  und ohne vorherige Erkennung und Gegenrichtung festgelegt.
  Die Hauptmessung im geschlossenen Kreis bleibt unverändert.
  Die Hälfte der Lerngeschichten ist geprüft, keine Ergebnisse
  aus den beiden späteren Gruppen wurden erzeugt.

## 2026-12-27 02:57 · 154 · TA‑04 · Originalreferenz vollständig bis Profil 203

- Die ersten 30 von 80 vollständigen Originalfällen anhand der
  Rohdaten nachgerechnet. Hash des Zwischenstands
  `51db1fe8a3859f85272f5e82b8364407a9a62ccfd94d7f2ba1da582c8a2d60af`.
  Die frühere Teilmenge und die jeweiligen externen Einflüsse
  stimmen überein. Zehn Referenzverläufe für 203 als
  reine Anzeigedaten exportiert, drei App-Pakete geprüft.
- Kein vorgezogener Gruppenvergleich. Die historische
  Einzelberechnung wird auf 204–208 fortgesetzt.

## 2026-12-27 03:03 · 155 · TA‑10a · Zustandsmodell mit getrennten Kontrollen

- Die vektorisierte Schätzung, die unabhängige Swift-Fassung,
  die Auswahl und die Auswertung neuer Startwerte sind
  implementiert. Die erste Beobachtung trägt bei gleicher Stärke
  für beide Dauern dieselbe Information. Nur Übergänge können
  zwischen ihnen unterscheiden.
- 175 Python-Studienprüfungen und vier neue Swift-Prüfungen
  bestanden. Bei zufälligen Prüfeingaben 794.560 gemeinsame
  Zellen verglichen. Größte absolute Abweichung unter 2 × 10⁻¹⁵.
  Die eigentliche Abstimmungsgruppe ist weiterhin ungeöffnet.
  Der Vergleich wird mit den ausgewählten Werten und beiden
  vollständigen Gruppen wiederholt.

## 2026-12-27 03:05 · 156 · TA‑10b · Versuchsplan für die Rückkopplung

- Vor Auswahl der Stunden- und Zustandsmodelle die 36 zulässigen
  Übertragungen auf den rein virtuellen Planer festgelegt. Jeweils
  mit zwei Mahlzeitenpfaden und zwei Prüfregeln. Über acht Gruppen
  gehen Zielzeit und beide Niedrigbereiche auf dem Sensor und im
  Modell getrennt ein, zusätzlich Rettungen und Änderungen.
- 56.832 Läufe für die Auswahl, danach vollständige Rückrechnung
  der Kontrollen und des vorläufigen Gewinners. 6.144 neue
  Rückkopplungsversuche erst nach deren Prüfung und Sicherung.
  Keine Änderung der früheren Referenz oder ihrer Kriterien.

## 2026-12-27 03:06 · 157 · TA‑10 · 2.304 vollständige Lerngeschichten gesichert

- Die Lerngruppe mit 10000–10383 ist abgeschlossen.
  440.064 vollständige Stunden, davon 439.778 mit jeweils
  25 unabhängig reproduzierten ganzzahligen Merkmalen. Unter
  den 286 unverwertbaren Stunden gehören 220 zum Muster zufällig
  verteilter Messausfälle. Keine Ersetzung fehlender Felder.
- Herkunftstabellen, Hashwerte und komprimierte Stundentabelle
  gesichert. Archiv und zulässige Felder nach dem Export
  erneut kontrolliert. Der Trainingsstopp benutzt eine andere
  Gruppe und die beiden späteren Tests bleiben getrennt.

## 2026-12-27 03:08 · 158 · TA‑10 · Gruppe für den Trainingsstopp vollständig

- Die 384 getrennten Folgen mit 10384–10447 ergeben 73.344
  Stunden. 73.293 Stunden unterstützen die Klassifikation.
  Die vollständigen Aufzeichnungen und die Integritätsprüfung
  entsprechen exakt demselben Studienprogramm wie in der
  Lerngruppe. Alle Spalten nach dem Entpacken geprüft.
- Beide Lernverfahren auf der ersten Gruppe gestartet.
  Die zweite Gruppe bestimmt ausschließlich den gewählten
  Trainingsdurchgang. Vor Öffnung der nächsten Gruppe müssen
  alle ganzzahligen Ausgänge der Swift-Version geprüft sein.

## 2026-12-27 03:11 · 159 · TA‑10 · Gewählte Klassifikation und vollständiger Swift-Abgleich

- Beide Lernverfahren haben im 35. Durchgang den kleinsten
  Verlust in der Gruppe für den Trainingsstopp. Absoluter
  Fehler der geschätzten logarithmischen Größe 0,148753
  bei reiner Häufigkeit, 0,118995 linear und 0,101163 mit
  dem Netz. Fehler nach Störungsmuster separat dokumentiert.
- Die Zunahme der Kreuzentropie durch Quantisierung liegt in
  beiden Gruppen unter der festgelegten Grenze. Sämtliche
  5.643.781 ganzzahligen Ausgaben der übertragenen Swift-Funktion
  sind identisch. Auswahl und Parameter jetzt unverändert
  lassen. Die nächste getrennte Gruppe stimmt die Erinnerung ab.

## 2026-12-27 03:13 · 160 · TA‑10b · Getrennte Schätzung am bestehenden virtuellen Planer

- Die neue Zustandsschätzung kann den virtuellen Planer mit
  der eingefrorenen Prognose aus TA‑04 nutzen. Der bisherige
  Eingang bleibt der Standard für frühere Versuche. Kein
  Anschluss an Einstellungen, Bestimmungen oder physische
  Ausgaben. Die bisherigen beiden Mahlzeitenpfade bleiben
  getrennt verfügbar.
- Drei neue Swift-Prüfungen erfolgreich. Sie erfassen die
  Neutralisierung nach Profilwechseln, den Neustart nach
  sechs ungestützten Stunden, den Umgang mit niedrigen
  Stundenwerten und die Beschränkungen aller 36 Varianten.
  Vollständige Wiederholung der früheren Kurven ist vor
  Freigabe der nächsten Studienfassung noch ausstehend.

## 2026-12-27 03:15 · 161 · TA‑10a · Getrennte Gruppe zur Abstimmung der Erinnerung

- Die festgelegten 384 Geschichten mit 10448–10511 ergeben
  73.344 Stunden. Für 73.305 liegt ein gültiges Eingabefeld
  vor. Bei 39 Stunden läuft statt einer neuen Beobachtung
  ausschließlich die zeitliche Fortschreibung.
- Kontrolle aus den vollständigen Quittungen durchgeführt,
  archivierte Matrix vor dem Beginn der 120 Versuche geprüft.
  Die folgenden 384 Testgeschichten bleiben bis zur gesicherten
  Auswahl und zum Abgleich mit Swift ungeöffnet.

## 2026-12-27 03:16 · 162 · TA‑10a · Wahl 31 vor neuen Testverläufen festgeschrieben

- Alle 120 Varianten auf der Abstimmungsgruppe geprüft. Filter 31
  hat den kleinsten maximalen Verteilungsfehler der beiden
  Modellfamilien. 29 hätte den kleinsten Mittelwert und 65
  den kleinsten mittleren absoluten Fehler. Das vorab bestimmte
  Kriterium bleibt entscheidend.
- Die skalare Berechnung in Swift und das Python-Verfahren über
  19.069.440 Zellen und acht zusätzliche Ausgänge abgeglichen.
  Sämtliche absoluten Abweichungen liegen unter 7 × 10⁻¹⁵.
  Erst nach der Sicherung dieses Stands wird 10512–10575
  für die passive Prüfung erzeugt.

## 2026-12-27 03:23 · 163 · TA‑10b · Rückkopplung mit vier parallelen Versuchsbedingungen

- Der Swift-Prüfstand bewegt für jede Entwicklungsgeschichte zwei
  Mahlzeitenregeln mit festem und täglich prüfbarem Profil.
  Technische Versuche, Parametersuche und zurückgehaltene Fälle
  bleiben getrennt. Nur virtuelle Aktoren sind angeschlossen.
- Drei neue Swift-Tests und die 179 Studientests bestanden.
  Release-Prüfsumme für die Versuche und den erneuten historischen
  Abgleich ist `1c86b5af419c6266502c86a02e837329d00051acdadd46ffd0e108e77d8668b1`.
  Unabhängige Nachrechnung einzelner Schritte und Wahl des Reglers
  stehen noch aus.

## 2026-12-27 03:25 · 164 · TA‑10a · Getrennte Prüfung der 384 neuen Verläufe

- Modell 31 nach der Wahl ohne Nachjustierung auf 10512–10575
  ausgewertet. Für die vier Swift-Abgleiche über je 4.767.360
  Zustandsgewichte liegen die Abweichungen aller Ausgänge unter
  7,2 × 10⁻¹⁵. Die 50 nicht hinreichend gestützten Stunden
  blieben mit ihren Vorhersagen in der Auswertung.
- 71/96 und 151/192 erste Reaktionen, davon 43 und 101 binnen
  24 Stunden. Geringster Verteilungsfehler der verglichenen
  Schätzer, weniger Erkennungen als ohne kurze Zustände.
  6/16 und 2/32 Fehlreaktionen bei stabilem Bedarf. Alle Fälle
  mit gestörten Meldungen oder Signalfehlern mitgeführt.
- Die geschlossene Versuchsreihe auf anderen Startwerten
  mit der Fassung `d9e63abd8` ist nach 296 technischen Versuchen
  und einem Probelauf mit 32 vollständigen Kurven angelaufen.
  Der Vergleich passiver Signale ist kein Glukoseergebnis.

## 2026-12-27 03:29 · 165 · TA‑10b · Unabhängige Prüfung der einzelnen Rückkopplungsschritte

- Für jede Kurve werden die virtuellen Quittungen, die Begrenzung
  der simulierten Mahlzeit, Lücken, unterliegende Änderung, die
  täglich mögliche Profilkorrektur, Rettungen und Zielbereiche
  rekonstruiert. Der separate Filter prüft die neuen Lernsignale
  auch nach einem Wechsel des Profils. Am Prüfzeitpunkt liegen
  nur frühere Beobachtungen zugrunde.
- In den 32 technischen Proben zweimal identische Daten und
  größte Signalabweichung 1,39 × 10⁻¹⁵. Die beiden Kontrollpaare
  eines Verfahrens stimmten bis zum ersten Prüftermin überein.
  184 Studientests bestanden. Die Bindung der veröffentlichten
  Eingänge auch ohne archivierte ausführbare Datei geprüft.
- Vor der Wahl bleiben die Einzelprüfungen für alle Kontrollen
  und die vorläufige Wahl vorgeschrieben. Der neue Testbereich
  wird erst nach der festgeschriebenen Auswahl geöffnet.

## 2026-12-27 03:30 · 166 · TA‑10b · Reproduzierbare Freigabe und Wiederaufnahme

- Vor Ende der Suche die Voraussetzung für den Swift-Export
  festgehalten. Sämtliche 3.072 Kontroll- und Kandidatenkurven
  müssen in ihrer vorgesehenen Reihenfolge geprüft sein. Die
  archivierte Auswahl lässt sich anhand der Eingangsprüfsummen
  auch ohne lokale Binärdatei nachprüfen.
- 187 Studientests bestanden. Gegenproben umfassen abgeschnittene
  und überzählige Reihen, falsche Wahl, falsche Prüfsummenform,
  unterschiedliche äußere Aufgaben, zeitliche Vorwegnahme und
  unzulässige oder nicht endliche Rechenabweichungen.
  Vorgehen zur Wiederaufnahme im Studienindex ergänzt.

## 2026-12-27 03:31 · 167 · TA‑10b · Berichtskriterien für den Rückkopplungstest

- Vor Ende der Parametersuche und vor Öffnung von 10640–10703
  die Darstellung der Einzelverluste, Vergleichsarme, Zeitfenster
  und Teilgruppen festgehalten. Insbesondere Reaktionen nur bei
  festen Profilen messen und Erholung nie auf erkannte Impulse
  allein beschränken. Die Auswahlregel bleibt unverändert.
- Aktuell 40 vollständige Auswahlgeschichten. Die technische
  Probe ist von der Auswahl und der späteren Probe getrennt.

## 2026-12-27 03:34 · 168 · TA‑10b · Paarweiser Bericht und getrennte Rückkehrfenster

- In der Testauswertung prüft jeder Arm seine individuelle
  Zielzeit, niedrige Werte, Änderungen und Ereignisse gegen
  die passenden Vorgänger. Bei mehreren Verschlechterungen
  zählt die Vereinigung eine Geschichte nur einmal. Beide
  Vereinfachungen werden auch direkt mit dem gemeinsamen
  Verfahren verglichen.
- Die erste technische Ausgabe hatte keine Pulsfenster. Der
  Bericht weist unvollständige Zusammenstellungen jetzt explizit
  zurück. Zusätzlich 32 technische Verläufe auf 1/9994 und
  904/9997 mit je einer Art von Puls geprüft. Beide erzeugten
  vollständige Rückkehrberichte. 191 Studientests bestanden.
  Die Eingänge der Parametersuche bleiben unverändert.

## 2026-12-27 03:41 · 169 · TA‑10c · Geplanter Vergleich mit Vorgängern und Trio

- Vor Wahl der Reaktionsparameter die Bedingungen für die
  Übertragung auf die sieben bereits untersuchten Aufgaben
  festgehalten. Kein Training oder erneute Auswahl auf diesen
  Fällen. Die Kontrollen je Gruppe bleiben unabhängig voneinander.
- Direkt aus den Fallmatrizen 2.112 neue Verläufe und 1.952
  vollständige Kontrollwiederholungen gezählt. Für die spätere
  Referenzanalyse sind ausschließlich vollständige Messreihen
  zulässig. Zweite technische TA‑03-Probe auf 201/9101 abgeglichen.
  Alle zehn vollständigen Referenzverläufe identisch.

## 2026-12-27 03:42 · 170 · iPhone · Stundenansicht mit Ursachen und Unsicherheit vorbereiten

- Der vorhandene Verlaufsregler kann in virtuellen TA‑10-Läufen
  die zuletzt abgeschlossene Stunde zeigen. Richtung und Dauer
  werden getrennt dargestellt, ebenso fehlende Beobachtungen
  und der Neustart nach einer künstlichen Profiländerung.
  Die Angaben bleiben flüchtig und können nicht aus einer
  Referenzdatei oder einer Gerätesitzung stammen. Der Menüeintrag
  folgt erst mit der festgeschriebenen Auswahl.
- Mit und ohne Aufzeichnung identische 2.304 Schritte in zwei
  technischen Welten, einmal mit und einmal ohne Gedächtnis.
  Fehlende Stunden, verschobene Werte, nicht normierte Angaben,
  Randzeiten und fremde Felder getestet. 144 gemeinsame Dateien
  und 40 portable Testdateien ohne Paketflag typgeprüft.
  933 Swift-Dateien auf Isolation geprüft. Neue SwiftUI-Ansicht
  und Apple-Bildtests bei 320, 393 und 430 Punkten geparst.
  Ein iOS-Build und die Darstellung im Simulator stehen aus.

## 2026-12-27 03:45 · 171 · TA‑07 · Referenzprofil 301 und erster Vergleich im iPhone-Bestand

- Zehn vollständige Original-Trio-Läufe für 301/9201 mit fünf
  Aufgaben und zwei Prüfregeln unabhängig rekonstruiert.
  13.222 Originalberechnungen und 9.818 nachgewiesen identische
  Wiederholungen in den anfänglichen gemeinsamen Verläufen.
- Alle 30 technischen Kontrollen erneut verglichen. Das erste
  iPhone-Paket dieser Gruppe gegen Rohdaten und Tabelle geprüft.
  Zwischenstand 10/80, keine vorläufige Gruppenwertung.

## 2026-12-27 03:45 · 172 · TA‑10c · Eingabegrenzen des Vergleichs auf den sieben Reihen

- Der Paketbaustein für die späteren Vergleiche akzeptiert nur
  die bisherigen Fallkombinationen. Alle Verläufe erhalten ihren
  eigenen Reglerzustand und das zugehörige Profil. Für die
  zwei ergänzenden Reihen ohne früheren Gedächtnislauf gibt es
  keine künstlich hinzugefügte Vorgängerkurve.
- Zwei Swift-Tests bestanden. Vollständige Fallzählung über
  Szenarien, Prüfregeln und Optionen ergibt die festgelegten
  sieben Gruppen. Trainingsprofile, falsche Startwerte und
  Kombinationen werden abgelehnt. Noch keine neuen Auswertungen.
- Die logarithmische Vergleichsserie erhält einen zweiten
  Arbeitsprozess auf derselben archivierten Version. Die
  Fallliste und sämtliche Referenzparameter bleiben erhalten.

## 2026-12-27 03:48 · 173 · TA‑10c · Unabhängige Nachrechnung für alle sieben Aufgaben

- Zur Nachprüfung der geplanten Vergleichsreihen die 1.952
  vollständigen Vorgängerdatensätze geladen. Der Prüfer fordert
  gleiche SHA-256-Werte ihrer Kurven, die identischen äußeren
  Aufgaben aller Arme und Übereinstimmung der beiden neuen
  Verläufe bis zur ersten verschiedenen Mahlzeitenentscheidung.
- Für jede neue Kurve sind der frühere Profilstand, strenge
  und großzügige Prüfregeln, virtuelle Quittungen, die künstlichen
  Rettungen und der aktive Stundenfilter separat nachzurechnen.
  Zusätzliche Auswertung des vollständigen Folgetags bei
  6- und 24-Stunden-Störungen. 197 Studientests bestanden.
  Export der neuen Läufe erst nach der festgelegten Auswahl.

## 2026-12-27 03:50 · 174 · TA‑10 · Historischer Abgleich und Vergleichsberichte

- Release `1c86b5af…` über `replay_audit.py` mit
  `--plans primary stress settings model transfer validation`
  und `--sample-trio --forecasts` erneut geprüft. Alle 5.720
  früheren prädiktiven Kurven und der vollständige einzelne
  Trio-Lauf 3/4101/up/fixed stimmen bytegenau überein.
- TA‑10c verwendet die ursprüngliche Auswertung mit getrennten
  Zählern der Einzelverluste, zusätzlichen Plasma-Warnungen,
  Rettungen und Rückkehrfenstern. Auf den vorhandenen TA‑07-
  Vergleichen coordination und stress alle gewöhnlichen
  Tabellenzeilen bytegenau reproduziert und die Zusatzfenster
  aus den ursprünglichen Kurven bestimmt. 200 Studientests
  bestanden. Ergebnisveröffentlichung nur für vollständige
  Vergleichsgruppen nach der späteren Auswahl.

## 2026-12-27 03:52 · 175 · Chronologische Einzelläufe bei frei werdender Rechenzeit ergänzen

- Für noch nicht berechnete Fälle dürfen zusätzliche Prozesse
  auf derselben Binärdatei weiter vorn in der festgelegten
  Reihenfolge rechnen. Der Hauptlauf und seine Zugangskontrollen
  bleiben unverändert. Drei getrennte Sperrpositionen und
  exklusive Ablage fertiger vollständiger Rohkurven erhalten.
- Die frühere Hilfsposition bei acht Fällen ist unverändert.
  Neue Positionen lassen mindestens 24 oder 40 Fälle frei.
  Kollisionsprüfung, gleichzeitige Ausführung mit Testdaten und
  vollständiger Schutz von Manifesten und Kurven geprüft.
  202 Studientests bestanden. Keine Umstellung der laufenden
  Programme oder der bereits gesicherten Vergleiche.

## 2026-12-27 03:56 · 176 · TA‑11 · Anfangsfehler vom späteren Wechsel trennen

- Vor Ende der Parametersuche und vor Erzeugung der neuen Modelle
  einen unabhängigen Gegenversuch festgehalten. Vier neue
  synthetische Physiologien, je zwei gegensätzliche Anfangsprofile
  bei gleicher Reizfolge. Die 80 Originalvergleiche bilden vier
  unabhängige Gruppen, keine acht Profile.
- Acht eingefrorene Verfahren einschließlich zweier Kontrollen
  ohne geschätzten Anfangsfehler und eines zusätzlichen neutralen
  Starts. Exakte Auszählung der 256 möglichen Profilziehungen
  für die 14 Hauptbedingungen ergänzen. Unveränderte Schwellen
  und keine Nachwahl. Erzeugung erst nach gesicherter Wahl
  des Rückkopplungsparameters.

## 2026-12-27 03:58 · 177 · TA‑11 · Gemeinsame Wiederholungen und exakte Unsicherheitsrechnung

- Um die vier Falllisten und die exakte Auszählung der 256
  gleich wahrscheinlichen geordneten Profilziehungen ergänzt.
  Die beiden Anfangsbedingungen bleiben in der Hauptauswertung
  zusammen. Die späteren Modelle werden erst nach dem gesicherten
  und geprüften Swift-Export generiert.
- 206 Studientests bestanden. Je einen vollständigen bisherigen
  Bericht für Pilot, Hauptreihe, Übertragung, Prognoseprüfung,
  Mahlzeitenprüfung, Belastungen, Einstellungsregeln und
  Modellvarianten aus den archivierten Zählern neu berechnet.
  Alle acht CSV-Dateien bytegleich und zugehörige JSON-Berichte
  inhaltsgleich. Keine bisherigen Fälle geändert.

## 2026-12-27 04:06 · 178 · TA‑11 · Gemeinsame Umwelt bei unterschiedlichen Anfangsprofilen

- Acht geschlossene virtuelle Regelkreise, getrennte Zustände und
  stündliche Schätzwerte mit vorab definierten Stichprobenzeiten.
  Der Aufrufer übergibt das erst nach der Wahl zu bindende Verfahren.
  Weder neue Parameter noch Ergebnisse der Prüfgruppe vorweggenommen.
- Unabhängige Kontrolle des rechnerischen Ausgangsbedarfs, der
  Profilrundung und der Eingangsfolgen. An allen 320 früheren
  Hovorka-Vergleichsläufen aus TA‑03, TA‑04 und TA‑07 Mahlzeiten,
  Sensorstörungen und Lücken auf 737.280 Schritten nachvollzogen.
- Drei neue Swift-Tests und alle 213 Python-Studientests bestanden.
  Der spätere Export prüft Rohdaten und Zeitpunkte vor der Auswertung.

## 2026-12-27 04:08 · 179 · TA‑11 · Referenzserie und Rückprüfung

- Die Referenz benötigt vorab 20 vollständige, bytegleiche
  historische Einzelverläufe, den Vergleich aller 73
  Originalquellen und die gemeinsame Referenzklasse des
  TA‑02-Standes 4b94387c0. Dort kam der optionale dynamische
  Pfad hinzu. TA‑01 hatte noch den älteren Adapter. Der Aufruf
  ohne Zusatzwerte bleibt durch die historischen Kontrollen
  gegen beide Stände abgesichert.
- Nur vollständige Paare von Anfangsprofilen zulassen. Je
  Stapel die Entscheidungshistorien rekonstruieren, Reizfolgen
  überprüfen und je Puls den Folgetag erfassen. Zwei zusätzliche
  Einzelkontrollen nach Beginn sind vor dem Abschluss zwingend.
- 217 Studientests bestanden. Die gemeinsame Referenzklasse
  lokal byteidentisch mit 4b94387c0. Die neue Messung beginnt
  erst mit gesichertem Filter und gesondertem Release.

## 2026-12-27 04:13 · 180 · TA‑11 · Auswertung der Startbedingungen und des Folgezeitraums

- Die 24 internen und 15 ursprünglichen Paarungen getrennt
  auswerten. Festgelegte Hauptbedingungen exakt nachrechnen.
  Zusätzliche Tabellen für Schätzfehler, Prüftermine,
  Einzelverschlechterungen und gepaarte Unterschiede bei
  verändertem Profileingang. Dokumentation in OFFSET_RUN.md.
- 223 Studientests bestanden. In einem reinen Auswertungstest
  vier ältere TA‑07-Modelle mit identischen Repliken anstelle
  unterschiedlicher Eingangslagen eingesetzt. Alle 2.800
  Lagevergleiche einschließlich der ersten Tage nach einem Puls
  ergaben wie gefordert null. Die 546 exakten Bedingungen der
  39 Testvergleiche stimmten mit der Hauptrechnung überein.
- Das ist ein Funktionstest ohne TA‑11-Ergebnisse. Er wurde
  weder für die Reglerwahl noch für die Messung verwendet.
  Als Nächstes Rückprüfung der laufenden Entwicklungsserie.

## 2026-12-27 04:17 · 181 · TA‑01 · Fehlende Zeitpunkte in den mobilen Belastungsfällen

- Für die Belastungsreihe separate Projektionen mit exakt
  16 festen Szenarien je Profil und Startwert zulassen. Fehlende
  Werte sind nur an den vorgegebenen Zeitpunkten des vierstündigen
  Ausfalls zulässig. Keine Wiederverwendung dieser Referenz bei
  den anderen Ausfallmustern von TA‑08.
- 224 Studientests und fünf fokussierte Swift-Tests bestanden.
  Auf allen 768 früheren Belastungsläufen von drei prädiktiven
  Armen 1.327.104 Zeitpunkte bestätigt. Ein bei gleichem Umfang
  um fünf Minuten verschobener Ausfall wird abgewiesen.
  Die Originaldateien folgen erst aus der vollständigen
  Neuberechnung der jeweiligen Profile.
- Die dritte Vorkontrolle für TA‑03 stimmt mit allen zehn
  sigmoidalen Einzelverläufen überein. 8.625 Originalaufrufe und
  14.415 identische weitere Anfragen. Die vierte Kontrolle läuft.

## 2026-12-27 04:22 · 182 · iPhone · Abweichungen zwischen lokalem Trio und dem Archiv

- Die Anzeige behält für die jeweilige Auswahl die ursprüngliche
  Referenz. Auch bei mehrfacher Neuberechnung bleiben Zeitpunkte,
  fehlende Messungen, Grenzübertritte, Rohfaktoren, Profiländerungen
  und Rettungszahlen mit derselben Quelle vergleichbar. Die
  archivierten Daten gelangen weiterhin nicht an einen Regler.
- Fünf Swift-Tests zu Abweichungen und Lebenszyklus bestanden,
  einschließlich verschobener Änderungen bei gleichen Summen und
  gleicher Abdeckung mit verschobenen Lücken. Vor diesem Zusatz
  147 gemeinsame Quellen und 41 Testdateien ohne Paketflag
  typgeprüft. Neue SwiftUI-Ansicht und kompakter Renderingtest
  geparst. Keine Ausführung gegen das Apple SDK auf diesem Host.
- Origin direkt geprüft. Basis und main unverändert bei
  3491b2b12894cabc5701f9b036be00e25c685485. 17 passende
  Submodule. Als Nächstes eine getrennte Gegenprobe zur
  Erforderlichkeit ausgelöster Profileingriffe festlegen.

## 2026-12-27 04:23 · 183 · TA‑07 · Zweites vollständiges Referenzprofil

- Die 30 Kontrollen erneut geprüft. Für 302/9201 sind 8.911
  Berechnungen und 14.129 Wiederholungen in 23.040 Zeitschritten
  vollständig rekonstruiert. Beide iPhone-Dateien anhand der
  gespeicherten Tabellen kontrolliert, neue Datei auch gegen
  die Originalverläufe.
- 20 von 80 Fällen gesichert. Prüfsumme der Teiltabelle
  528559295be586d7f805a037270c7ed8ecabf5e5ccf66b106f5eb28e6457c0ae.
  Weiter mit Profil 303. Keine vorzeitige Kohortenwertung.

## 2026-12-27 04:24 · 184 · TA‑12 · Erforderlichkeit im Modell vorab präzisieren

- Die Zahl der Eingriffe einer täglichen Regel ist kein Nachweis
  für ihre Erforderlichkeit. Ergänzenden Vergleich im selben
  virtuellen Modell mit festem und täglich geprüftem Profil
  festgelegt. Zwei getrennte Zielvorgaben, drei Bedingungen
  unterschiedlicher Strenge und explizite Grenzen für offene Fälle.
- Zweiter Teil mit sämtlichen 32 möglichen Terminmengen je
  prädiktivem Ausgangsfall. Die rückblickende Auswahl bleibt
  ausschließlich eine rechnerische Untergrenze. Keine Auswahl
  anhand der späteren Ergebnisse und keine Nutzung im AID-Pfad.
- Einige Vorläuferdaten sind bereits bekannt, die vollständigen
  Originalvergleiche und zusätzlichen Terminfolgen noch nicht.
  Keine Änderung der früheren Kriterien oder der gesperrten
  Eingaben von TA‑10. Als Nächstes Rechen- und Gegenproben.

## 2026-12-27 04:26 · 185 · TA‑12 · Paarweise Grenzen und Beweis der Vollständigkeit

- Ganze Fünf-Minuten-Zähler für die drei Bedingungen,
  nachgewiesene Unter- und Obergrenzen, ausdrücklich offene
  und unerreichbare Ziele sowie disjunkte Klassen von
  Terminmengen. Sekundäre Auswahl bei Gleichstand nach
  Terminzahl, danach aufsteigender Bitmaske.
- 229 Python-Studientests bestanden. In einem Extremtest mit
  Änderung an jedem entsperrten Termin alle 32 Pläne und 13
  möglichen Änderungsmuster erfasst. Überlappungen und Lücken
  werden abgewiesen.
- Bei 1.200 früheren prädiktiven Paaren die Reizfolge und
  Tageszähler geprüft. Bei null ausgeführten Änderungen
  stimmen alle Ergebnisgrößen des festen und des täglichen
  Laufs überein. Das Ereignisprotokoll selbst unterscheidet
  sich erwartungsgemäß. Noch keine gemeinsame Zielwertung.

## 2026-12-27 04:28 · 186 · TA‑04 · Vier von acht Referenzprofilen

- Die ersten 40 von 80 ungeänderten Vergleichsläufen aus der
  getrennten Prognoseprüfung mit den gespeicherten Reizfolgen
  abgeglichen. Der letzte Kontrollstand schließt 204/9101
  vollständig ein. Alle vier App-Datensätze gegen die Tabellen
  überprüft und den neuen Datensatz aus den vollständigen
  Rohverläufen erstellt.
- 8e7e85fb944823c28b725cd898e79cb7b5c3ba4af5bda08d6ff15ed4c1757f2b.
  Keine Auswertung bis zum Abschluss der übrigen 40 Fälle.

## 2026-12-27 04:30 · 187 · TA‑10b · Alle 56.832 Entwicklungsverläufe und die vorläufige Wahl

- Von 36 Varianten erfüllt keine alle 48 Glukosebedingungen.
  Index 1 hat mit P = 475/2064 die kleinste gewichtete
  Verschlechterung. Die CGM-Zeit unter 54 steigt auf simglucose
  trotz günstiger mittlerer TIR und günstiger Modellplasma-Werte.
  Unter täglicher Prüfung außerdem mehr Eingriffe bei simglucose
  und weniger bei Hovorka. Vergleich jeweils mit TA‑04 bzw. TA‑07.
- Alle 1.536 Paarungen der erstplatzierten Variante zusätzlich
  direkt aus den Auswahlzählern mit exakten Brüchen nachgerechnet.
  Die unabhängige Wiederholung von 3.072 vollständigen Kurven
  läuft. Vor erfolgreichem Abschluss kein endgültiger Swift-Export,
  keine Erzeugung der neuen Modelle und keine erneute Auswahl.

## 2026-12-27 04:31 · 188 · TA‑01 · Drei Viertel der ursprünglichen Hauptserie

- Die Profile 003–008 vollständig gegen die Reizfolgen und
  Rohdaten der Hauptreihe geprüft. 240/320 Originalverläufe
  aus unverändertem Release, Prüfsumme der Teiltabelle
  512fa5d9670550614e50c227215dd8ffc72cabe96984eda4928ecf8d57814f40.
- Vier neue App-Datensätze für 008 aus den Rohverläufen
  erzeugt und alle 24 Datensätze gegen die Tabellen geprüft.
  Die Serie wird mit 009 und 010 fortgesetzt. Auswertung
  und sämtliche Gruppenvergleiche erst nach Vollständigkeit.

## 2026-12-27 04:31 · 189 · TA‑12 · Terminmengen in der virtuellen Welt ausführen

- Ausschließlich im Studienpaket. Jeder Lauf erhält einen
  frischen Modell-, Mahlzeiten- und Reglerzustand und eine
  feste Liste zugelassener Termine. Alle sechs prädiktiven
  Verfahren werden unterstützt. Die hypothetische Prüfung
  arbeitet auf einer separaten Kopie. Kein Ändern der
  Beobachtungen, der Eingriffsregel oder des Lernverfahrens.
- Drei Swift-Tests bestanden. Alle Samples der drei früheren
  Ausführungen ohne, mit fünf und mit zwei Prüfterminen
  stimmen im Testfall einschließlich virtueller Quittungen
  und physiologischer Zustände mit den Masken 0, 31 und 10
  überein. Alle 13 Muster und unzulässige Kombinationen geprüft.
- Als Nächstes jede Maskenklasse unabhängig rekonstruieren
  und die vollständigen Einzelläufe aus beiden Modellfamilien
  als technische Vorbedingung prüfen.

## 2026-12-27 04:33 · 190 · TA‑12 · Unabhängige Rekonstruktion der angebotenen Prüfungen

- Die zweite Implementierung stellt aus den fünf zurückliegenden
  Tagesfenstern alle hypothetischen und tatsächlichen Prüfungen
  wieder her. Sie kontrolliert jeden Profilwechsel, jede virtuelle
  Quittung, Rettung und Messung sowie die Betroffenheit der
  Glukosebereiche und die äußere Reizfolge. Wirkungslos geänderte
  Angebote dürfen lediglich den Ereigniseintrag ändern.
- 232 Studientests bestanden. In einem konstanten Testfall alle
  32 Bytefolgen rekonstruiert und Verfälschungen des Profils,
  der Termine, des Messverlaufs und der Quittungsprüfung abgewiesen.
  Die vollständigen numerischen Modellläufe der Kontrollen werden
  erst mit gesichertem TA‑10b-Ausgang möglich.

## 2026-12-27 04:34 · 191 · TA‑02 · Erstes vollständiges Profil der sigmoidalen Option

- Die vier Gruppen des Profils 003 umfassen 40 vollständige
  Verläufe. 34.497 ursprüngliche Berechnungen und 57.663
  Wiederholungen in 92.160 Schritten rekonstruiert. Die 30
  vorherigen technischen Kontrollen erneut bytegleich.
- Prüfsumme des Zwischenstands
  7e11f9820dff7ef598f8abccf0b971979ace47aab18c9f164e5439db25db2310.
  Die Erhebung läuft mit Profil 004 weiter. Logarithmische
  und sigmoidale Verläufe bleiben getrennt von der
  Hauptreferenz und bis zur Vollständigkeit ungemittelt.

## 2026-12-27 04:40 · 192 · TA‑12 · Fallbindung und nachweisbare Eingriffsgrenzen

- Für fünf Gruppen 2.080 prädiktive Ausgangsfälle mit 66.560
  möglichen Terminplänen und 384 vorgeschaltete Einzelkontrollen
  festgelegt. Die Archivprüfung bindet jede wirksame Klasse an
  den Programmstand, die Reizfolge und die bisherigen Endpunkte.
- Die tabellarische Auswertung trennt eigene von gemeinsamen
  Vorgaben. Bei unbekannter Erreichbarkeit bleiben Summen leer.
  Vergleiche mit der Referenz unterscheiden gesicherte
  Einsparungen, Mehraufwand, Gleichstand, überlappende Grenzen
  sowie offene und unerreichbare Ziele.
- Alle 242 Studientests und vier Swift-Tests bestanden. Die
  Falllisten der vier früheren Modellgruppen einschließlich
  der zwei Termine von TA‑05 stimmen mit den bisherigen
  Datensätzen überein. Noch keine neuen Studienprofile geöffnet.
  Freischaltung der Kommandozeile nach erfolgreichem TA‑10b-Audit.

## 2026-12-27 04:42 · 193 · TA‑12 · Reproduzierbare Gruppenberichte

- Die Auswertung rekonstruiert aus dem Archiv alle Klassen
  und prüft feste, tägliche und frühere zweitägige Endpunkte
  gegen ihre Prüfsummen und Ganzzahlzähler. Der Vergleich mit
  dynamischen Varianten bleibt eine gesonderte Ausführung.
  Befehle und Feldbedeutungen in NECESSITY_RUN.md.
- 244 Studientests bestanden. In einem konstanten Prüffall die
  gesamte Struktur der beiden Startabweichungen mit 1.560
  Einzelvergleichen und 585 Gruppenzeilen erprobt. Die
  kombinierte Auswertung zählt weiterhin vier Profile.
- Noch keine neuen Ergebnisse der Modellsuche. Als Nächstes
  die laufende Verifikation von TA‑10b abschließen und den
  gesicherten Quellstand für alle drei Studienprogramme nutzen.

## 2026-12-27 04:46 · 194 · TA‑02 und TA‑07 · Weitere Einzelkontrollen nach Freigabe

- Die zusätzliche Prüfung aus PREFIX.md konkretisiert, bevor
  die betreffenden Stapel vorliegen. Feste und täglich geprüfte
  Variante auf jeweils zwei weiteren Profilen. Direkte Aufrufe
  der dokumentierten Binärdateien ohne gemeinsame Historien.
  Die Originalmessordner und ihre Programme bleiben unverändert.
- 246 Studientests bestanden. In jeder Gruppe die ursprüngliche
  Freigabe mit allen 30 Kontrollen und die Unabhängigkeit
  der neuen Fallkennungen geprüft. Auch abweichende
  Dezimalschreibweisen werden abgewiesen. Der abschließende
  Beleg setzt die vollständige Tabelle und Rohdaten voraus.

## 2026-12-27 04:52 · 195 · TA‑10b · Regelauswahl nach vollständiger Prüfung sichern

- Alle 3.072 Einzelverläufe der Kontrollen und des vorläufigen
  Index 1 unabhängig rekonstruiert. 7.077.888 Zeitschritte,
  maximale Signaldifferenz 4,58 × 10⁻¹⁵. Je Fall gleiche äußere
  Vorgeschichte und innerhalb eines Verfahrens identischer
  Verlauf vor dem ersten Prüftermin.
- Regel, mit Quellstand und Nachweisen verknüpfte Entscheidung
  und alle Einzelbelege unter TA10/Feedback. Die erneute
  Berechnung der Rangfolge mit dem historischen Swift-Programm
  bestätigt Index 1. Keine der 36 Varianten erreicht alle
  48 vorab definierten Glukosebedingungen. Kein Austausch.
- Nächste Schritte nach Sicherung dieses Stands sind die getrennte
  TA-10b-Testgruppe und das erstmalige Erzeugen der vier vorab
  definierten TA-11-Modelle.

## 2026-12-27 05:00 · 196 · TA‑10c bis TA‑12 · Gemeinsame Studienfassung

- Nach Sicherung der Auswahl 1ceb6a483 vier synthetische
  Hovorka-Profile 401–404 erzeugt und neu überprüft. TA-11
  teilt die äußere Reizfolge über alle drei Startbedingungen.
  9300 bleibt auf die prädiktiven Arme beschränkt.
- Gesonderte Befehle für die TA-10c-Vergleiche, TA-11 und die
  rückblickende TA-12-Terminsuche. Der virtuelle Einzel- und
  Stapelpfad für das unveränderte Trio akzeptiert ausschließlich
  die beiden vorab bestimmten TA-11-Abweichungen.
- 12 Swift-Tests in fünf Gruppen bestanden. 30 unzulässige
  Aufrufe in Debug und Release ohne Teilausgabe abgewiesen.
  Swift 6.2.3 unter Linux, Release für alle drei Studien in
  Research/.build/regime-reference/trio-study, SHA-256
  233c921b07a042ec4fdd4e98dc393da6299c0a4d2aa3160e207606f64700b2ff.
- Für die Trio-Referenz müssen vorab 20 vollständige
  historische Einzelkontrollen übereinstimmen. Auch für die
  beiden prädiktiven Messreihen und die Terminplanung gelten
  die jeweils getrennten Kontrollen der Protokolle.

## 2026-12-27 05:05 · 197 · Bedarfswechsel im bestehenden iPhone-Prüfstand

- In der vorhandenen Trio-App zwei virtuelle Varianten mit der
  gesicherten zeitlichen Auswahl 31 und der Reaktionsregel 1.
  Die Ansicht erklärt die letzten abgeschlossenen Stunden und
  unterscheidet den Vergleich mit Trio, den bisherigen Methoden
  und den zwei ergänzenden lokalen Filterproben.
- 27 Swift-Tests in acht Gruppen bestanden. In einem
  Hovorka-Fall stimmen alle angezeigten Werte und Prüftermine
  der zwei neuen Verfahren und ihrer Vorgänger mit separaten
  Simulationen überein. Beide vereinfachten Filter verlieren
  genau die vorgesehene Modellkomponente.
- Swift-Parser, 943 Anwendungsdateien einschließlich der
  Befehlssperren, Projektidentität und 22 lokalisierte Namen
  geprüft. Kein Apple-SDK oder physischer Prüfstand vorhanden.
  Die vier neuen Startprofile folgen als eigener Schritt.

## 2026-12-27 05:06 · 198 · TA‑03 · Alle vier Kontrollgruppen bestätigt

- Vor Serienbeginn alle 40 vollständigen Verläufe bytegenau
  verglichen, einschließlich der zehn gesondert berechneten
  Fälle 101/8101. 37.371 tatsächliche und 54.789 nachweislich
  identische wiederholte Aufrufe. Zusätzlich 320 gesicherte
  prädiktive Verläufe und 73 Quelldateien bestätigt.
- Die 16 getrennten Gruppen der TA-03-Referenz sind gestartet.
  Nach der ersten vollständig geprüften Gruppe folgen die
  zwei vorgeschriebenen Einzelproben. Kein vorzeitiger Mittelwert.
- Für die spätere Mahlzeitenanalyse die drei Rohdatenquellen
  getrennt zugeordnet und die Prüfsummenpflicht je Pfad getestet.
  Sieben Projektions- und Auswertungstests bestanden. Die neue
  Zuordnung der Referenz für die App folgt mit der nächsten
  Erweiterung der Modellgruppen.

## 2026-12-27 05:07 · 199 · TA‑12 · Direkte Kontrollen und gezielte Prüfung zusätzlicher Fälle

- Alle 384 unabhängigen Terminpläne der zwölf vorgeschriebenen
  Kontrollen sind bytegleich mit ihren Rekonstruktionen.
  155.716.416 Bytes geprüft. Release b1b3de15d, Identität und
  Einzelbelege unter TA12/Schedules/controls.json.
- Einschränkung entdeckt. Jede Kontrollgruppe hatte nur eine
  Folge von Profiländerungen. Die korrekte Trennung nach einer
  folgenreichen Entscheidung ist damit nicht direkt geprüft.
- Vor der vollständigen Terminberechnung eine technische
  Ergänzung festgelegt. In fünf Gruppen je Verfahren die
  stärkste Verzweigung außerhalb der Kontrollen auswählen,
  28 Aufgaben und 896 unabhängige Verläufe. Keine Auswahl
  anhand der Glukoseergebnisse, keine Änderung der Zielgrößen.

## 2026-12-27 05:10 · 200 · TA‑11 · Zwei virtuelle Anfangsprofile im selben Diagramm

- In beiden Wechselverfahren alle vier TA-11-Modelle mit
  nominal −15 und +15 Prozent Anfangsabweichung integriert.
  Ein zusätzlicher Vergleich berechnet denselben Regler mit
  der jeweils anderen Anfangseinstellung. Der Wechsel der
  Haupteinstellung vertauscht beide unabhängigen Kurven.
  Geeignete Vergleiche bleiben beim Profilwechsel ausgewählt.
- Reiter Beginn trennt die geschätzte Abweichung vom Startprofil
  und den späteren Wechsel mit je eigener Bezugsgröße. Geometrische
  Rücktransformation und Verteilungsgrenzen geprüft. Der neutrale
  Eingang bleibt aus der App ausgeschlossen. Projektionsprüfung
  für vier vollständige Profilblöcke und Referenzherkunft TA-03
  und TA-11 angepasst.
- 34 Swift-Tests und sieben Python-Tests bestanden. Identität,
  943 Swift-Dateien, Befehlsgrenzen und Syntax der nativen
  Ansichten geprüft. Neue Renderingprüfungen für drei Breiten
  vorbereitet, Ausführung weiter nur auf einem Apple-Rechner.
  Die zusätzliche Typprüfung ohne Paketbedingung läuft.

## 2026-12-27 05:12 · 201 · TA‑12 · Direkte Gegenproben mit vielen unterschiedlichen Eingriffen

- Ergänzungsprüfung anhand der beibehaltenen Gruppen und
  Auswahllogik 95c0aef83 implementiert. Die spätere Berechnung
  liest alle ursprünglichen Klassen unverändert ein, verwendet
  für die neuen Einzelverläufe einen anderen Ordner und prüft
  jede Zuordnung, Eingriffsfolge und den vollständigen CSV-Inhalt.
- Sechs gezielte Python-Tests bestanden. Auswahl bei Gleichstand,
  Unabhängigkeit von Zielgrößen und Ablehnung von geänderten
  Zuordnungen oder Prüfsummen erprobt. Eine der vorhandenen
  32er-Gruppen in einer isolierten Kopie erneut verarbeitet.
  Die Prüfsummen stimmen, die Gruppe allein deckt erwartungsgemäß
  keine Verzweigung ab.
- Die eigentlichen 28 Gegenproben setzen die fünf vollständigen
  Terminmatrizen voraus. Der Vergleich der Rohdaten und die
  eingeschränkte Prüfung aus dem Repository sind getrennt beschrieben.

## 2026-12-27 05:15 · 202 · TA‑07 · Referenzprofil 303 und gemeinsame Typprüfung

- 30 von 80 vollständigen Trio-Verläufen auf den Modellen
  301–303. Letzte Gruppe mit 12.935 eindeutigen Regleraufrufen
  für zehn unabhängige Welten geprüft. Die Teiltabelle bleibt
  von der vergleichenden Auswertung ausgeschlossen.
- Drittes iPhone-Paket direkt gegen die Verläufe überprüft,
  alle drei gegen die archivierten Tabellen. Die Typprüfung
  zu cd70074e1 ist abgeschlossen. 153 gemeinsame Swift-Dateien
  und 44 portable Testdateien ohne Paketbedingung bestanden.
  Linux mit Protokollierungsersatz, kein Apple-SDK.

## 2026-12-27 05:15 · 203 · TA‑13 · Zeitvergleich mit ungestörten Parallelverläufen festlegen

- Ergänzungsplan für eine gemeinsame Messgröße unabhängig
  von der internen Bedeutung der Reglerfaktoren. Dieselbe
  Modellwelt je Verfahren mit und ohne Störung zum gleichen
  Zeitpunkt vergleichen. Ausschließlich bereits definierte
  Rohdaten, keine neue Parameterwahl oder Prospektivbehauptung.
- Identische Vorgeschichte bis zum ersten prüfbaren Unterschied,
  Glukoseabstand mit drei technischen Maßstäben, erneutes
  Abweichen, Zeitgrenze, absolute Zielzeiten und die
  Nachwirkung der ersten Profilprüfung nach einem Puls
  vor Ausführung der neuen Analyse festgelegt.
- Nur vollständige Gruppen auswerten. Kein Ergebnis einer
  ungestörten Welt darf in eine Entscheidung zurückfließen.

## 2026-12-27 05:17 · 204 · TA‑11 · Drei Anfangsbedingungen je Modell und erste Modellgrenze

- 960 vollständige prädiktive Verläufe erzeugt und die
  Kennzahlen, alle Quittungen, Prüftermine und Nachfenster
  kontrolliert. 1.728 gesonderte Schätzpunkte. 480 geprüfte
  Filterverläufe mit maximaler Abweichung 4,82 × 10⁻¹⁵.
  Wiederholung der Kontrollen aus dem Rohdatenbestand läuft.
- Nominelle und tatsächliche Abweichungen für alle zwölf
  Kombinationen berechnet. Bei 401/9301 unterschreitet das
  Startprofil den stationären Wert um 17,98 Prozent.
  Der zu schätzende Logarithmus von 0,19816 liegt oberhalb
  der größten zugelassenen Anfangskomponente 0,18. Beibehalten.
- Die 24 internen Vergleiche folgen getrennt. Die 80
  Referenzverläufe sind für die eigentliche Trio-Frage erforderlich.

## 2026-12-27 05:20 · 205 · TA‑11 · 24 interne Vergleiche bei unterschiedlichen Startprofilen

- Alle 336 Einzelbedingungen mit vollständiger Aufzählung
  der 256 Stichproben auf Basis von vier Modellen rekonstruiert.
  Prüfsummen aller zehn Vergleichstabellen und Berichte geprüft.
  Die Anzahlen bei 10.000 zufälligen Ziehungen stimmen mit der
  exakten Aufzählung überein. Kein Vergleich erreicht 14 von 14.
- Bei gesunkenem Bedarf und festem Profil gegenüber TA-04
  +0,130 Prozentpunkte unter 70. Bei täglicher Prüfung zehn
  statt acht Eingriffe. Das Mahlzeitengedächtnis halbiert bei
  festem Profil die simulierten Rettungen im Vergleich innerhalb
  von TA-10. Gegenüber TA-07 verbleibt ein Nachteil.
- Gegenbeispiel 403/9301 bei konstantem Bedarf dokumentiert.
  Der Filter schreibt nach 143 Stunden einen Wechsel von
  +33,82 Prozent zu. Bei einem 24-Stunden-Abfall ist die
  begrenzte Rückkehrzeit im Mittel 20,35 Stunden länger als
  beim Vorgänger. Keine neue Auswahl. Die Originalreferenz
  ist ein gesonderter Schritt.

## 2026-12-27 05:23 · 206 · TA‑10c · Hauptgruppe und die früheren TrioAdapt-Verfahren

- 640 neue Verläufe und 640 bestätigte frühere Kontrollen
  auf 003–010 mit je vier Reizfolgen. 1.280 Prüfbelege,
  512 Pulsnachfenster und drei gepaarte Vergleiche. Alle
  zwölf Nutzdatendateien gegen die beiden Manifeste geprüft.
- Der Wechselfilter verfehlt mehrere Bedingungen beider
  Richtungen. Bei Mehrbedarf nach 24 Stunden zwei von 32
  Faktortreffern gegenüber 19 bei TA-04. Bei Tagesabfall
  39,34 gegenüber 15,63 Stunden begrenzte Rückkehrzeit.
  Die Zahl der Eingriffe steigt bei beiden dauerhaften
  Richtungen gegenüber TA-04. Kein Austausch des Verfahrens.
- Vergleiche mit der später vollständigen Trio-Referenz und
  die anderen Gruppen werden unabhängig gesichert.

## 2026-12-27 05:25 · 207 · TA‑13 · Gemeinsame Vorgeschichte und rückblickende Zeitmessung

- Alle 960 prädiktiven TA-11-Verläufe aus dem Rohdatenbestand
  unabhängig nachgerechnet. 120 von 120 Gruppen wiederverwendet,
  archivierte Tabellen und Schätzpunkte ohne Abweichung.
- TA-13 vergleicht pro Zeitschritt das gleiche Verfahren mit
  und ohne Störung. Gleitende Sechsstundenfenster, späteste
  Verletzung, wiederholte Abweichung, zu niedrige Messungen
  und Ereignisse bei der Rückkehr eines Tagespulses implementiert.
  Der erste unterschiedliche Messwert muss jeder abweichenden
  Entscheidung vorausgehen oder mit ihr zusammenfallen.
- Neun Tests einschließlich einer expliziten Fensterauszählung
  und identischer stark zu niedriger Verläufe bestanden. Zwei
  technische Proben mit je zehn bereits archivierten Kurven
  aus TA-01 und TA-11 haben den Vergleich der Eingänge,
  Ereignisse und alten Zeitmaße bestanden. Vollständige
  Auswertung und Provenienz folgen getrennt.

## 2026-12-27 05:27 · 208 · TA‑13 · Vollständige Zehnergruppen aus früheren Studien rekonstruieren

- Messverfahren, Datenschema und Archivzuordnung für die fünf
  Modellgruppen und beide zusätzlichen dynamischen Vergleichsarme.
  Jeder Verlauf muss an die frühere Einzelprüfung gebunden sein.
  Eine Kombination aus Profil, Startwert und Regler wird nur mit
  allen zehn erforderlichen Verläufen ausgewertet.
- Zwölf Tests bestanden. Fallzahlen, Wiederherstellung einzelner
  Exportbestandteile, falsche Gruppen, fehlende Fälle und veränderte
  Verläufe geprüft. Technische Verarbeitung jeweils erst nach dem
  vollständigen Vorliegen einer Gruppe und Verfahrensstufe.

## 2026-12-27 05:29 · 209 · TA‑10c · Hovorka-Übertragung der beiden Verfahren

- 320 neue Verläufe auf 101–108 mit 320 früheren
  bytegleichen Kontrollen. Alle zwölf Ausgabedateien
  gegen ihre Prüfsummen kontrolliert.
- Bei sinkendem Bedarf ein zusätzlicher Treffer nach 24 Stunden,
  gleichzeitig eine um 2,46 Stunden längere mittlere
  Reaktionszeit als bei der früheren Kombination. Keine
  falsche Verschiebung im konstanten Szenario.
- Unter der täglichen Prüfung reduziert die Gedächtnisregel
  im neuen Filter 20 auf 14 Eingriffe bei sinkendem Bedarf.
  TA-07 kommt hier mit zehn aus. Sämtliche Paarungen und beide
  Nachfenster separat dokumentiert.

## 2026-12-27 05:36 · 210 · TA-10c Wiederholung auf den acht TA-04-Modellen

- 320 Verläufe und alle zwölf Ausgangsdateien gegen die
  Belege geprüft. Größter Unterschied in den nachgerechneten
  Signalen unter 5,4 × 10⁻¹⁵.
- Bei Mehrbedarf in allen acht Modellen mehr Zielzeit mit festem
  Profil als unter TA-04, doch nur vier statt sieben Treffer in
  24 Stunden. Nach eintägigem Mehrbedarf nimmt der Anteil
  unter 70 am ersten Folgetag von 0,564 auf 0,998 % zu.
- Alle drei Verfahrensvergleiche und Pulsfolgen archiviert.
  Der Vergleich mit dem ursprünglichen Trio bleibt offen.
  Nächste Gruppe sind die Profile 301–308.

## 2026-12-27 05:37 · 211 · TA-10c Zwei ausbleibende Rückkehrfenster nach Minderbedarf

- 320 Verläufe, alle Signale und zwölf Dateien geprüft.
  Größte Abweichung im nachgerechneten Signal unter 4,9 × 10⁻¹⁵.
- Bei dauerhaftem Anstieg fehlt die Reaktion im Modell 301.
  Nach eintägigem Abfall fehlt die Rückkehr bis zum Ende
  in den Modellen 303 und 305, obwohl beide zunächst reagieren.
- Trotz 10 von 14 Punkten gegenüber TA-04 bleibt die Zahl der
  modellierten Profiländerungen für beide Richtungen gleich.
  Die Belastungsfälle laufen weiter.

## 2026-12-27 05:37 · 212 · TA-13 Prüfer für die gepaarten Zeitverläufe und erste 480 Kurven

- Die vier TA-11-Modelle mit je zwei Profilbedingungen und
  sechs Verfahren liefern 48 vollständige Zehnergruppen.
  Jeweils die Anfangsphase, beide störungsfreien Gegenläufe,
  192 Abzweigungen und 96 erste Tagesprüfungen verglichen.
- Die erneute Prüfung über das gesicherte Archiv rekonstruiert
  auch die späteren Eingriffe aus den Tageszählern der früheren
  Auswertung. Vier weitere Tests einschließlich beschädigter
  Zeitfenster, falscher Reihenfolgen und Prüfsummen bestanden.
- Die übrigen vier prädiktiven Serien werden getrennt
  nachgerechnet. Danach Auswertung für jedes Verfahren und
  jede Startbedingung. Keine erneute Auswahl.

## 2026-12-27 05:40 · 213 · TA-13 Zeitfenster und 1.920 Kurven der Hauptgruppe

- Die Hauptgruppe umfasst sechs Verfahren, acht virtuelle
  Profile und vier Reizfolgen. Alle 192 Zehnergruppen anhand
  der ursprünglichen Kurven und der archivierten Zähler geprüft.
  In 768 von 768 passenden Paaren unterscheidet sich die erste
  Sensormessung frühestens fünf, spätestens 85 Minuten nach
  Pulsende. Dieselbe Entscheidung zu Pulsende bestätigt.
- Die Darstellung trennt Zeitfenster, Erstabweichung,
  Faktoränderung und Rückkehr. Geänderte Teilgruppen werden mit
  ihren eigenen Nennern beschrieben. Vier zusätzliche Tests
  bestanden. Die drei Hovorka-Gruppen laufen getrennt weiter.

## 2026-12-27 05:43 · 214 · TA-13 Paarvergleiche und 1.440 weitere Kurven

- Die Hovorka-Profile 101–108 und 201–208 liefern 144
  vollständige Zehnergruppen mit 576 gleichen Vorgeschichten
  bis zur Entscheidung am Pulsende. Die jeweils erste
  abweichende Messung lag fünf bis 40 Minuten danach.
- Paarung auf identischen äußeren Reizen, 10.000
  Wiederholungen mit Resampling vollständiger Profile. Neben
  Zeiten und Glukosewerten auch nachteilige Einzelfälle bei
  früherer Annäherung. Keine neue Reglerauswahl.
- Fünf neue Tests für Paarung, Zeitbegrenzung, Abweichungen,
  abhängige Startwerte und Originalstufen bestanden. Probelauf
  der Auswertung für die Haupt- und Profilfehlergruppe erfolgreich.
  Noch ausstehend sind 301–308 und die Originalreihen.

## 2026-12-27 05:45 · 215 · TA-13 Alle fünf prädiktiven Serien auf gemeinsamer Zeitachse

- Die letzten 320 Verläufe und alle 40 Auswertungstabellen
  der fünf Gruppen archiviert. Zweite Berechnung aus den
  vorhandenen Messungen vollständig identisch.
- 4.160 Kurven, bei 1.664 von 1.664 Pulspaaren dieselbe
  Entscheidung am Rückkehrzeitpunkt. Die erste abweichende
  CGM-Messung liegt fünf bis 85 Minuten danach.
- Hauptgruppe, TA-01 gegen ausgeschaltetes Lernen. Bei
  dauerhaftem Mehrbedarf trifft der Faktor 28 von 32 Fällen
  binnen 24 Stunden, die dauerhafte Annäherung erst fünf.
  Bei Minderbedarf sind es 29 und null. Absolute Zielzeiten,
  Tiefs und Rettungen sowie alle Vergleichsmaßstäbe mitberichtet.
- Auch die drei Hovorka-Prüfgruppen und TA-11 separat eingeordnet.
  Die Vergleiche mit Trio warten jeweils auf die vollständige
  frühere Serie. Die 32 Terminpläne je Prüffall laufen.

## 2026-12-27 05:46 · 216 · TA-02 logarithmische Vergleichsserie bei 80 von 320

- Die zweite vollständige Profilgruppe der logarithmischen
  Swift-Referenz ist nachgerechnet und zusammen mit der ersten
  Gruppe gegen den gebundenen Messordner geprüft.
- SHA-256 der Teiltabelle
  `302f001a5957251cdb4a222ed94423c63d1acde6f6e4ed8d9a16b2fea5bbe344`.
  Die Serie ist unvollständig. Kein Vergleich aus Teilwerten.
- Alle vier zusätzlichen direkten Kontrollläufe für TA-07 und
  die sigmoidale Serie sind lokal abgeschlossen. Der Vergleich
  ihrer vollständigen CSV-Bytes folgt nach Abschluss der
  jeweiligen gemeinsamen Referenzserie.

## 2026-12-27 05:51 · 217 · TA-10c Mehr Tiefs in allen 16 Belastungsszenarien

- Die 1.024 Kurven der vier Verfahren und zwölf Ausgabedateien
  sind geprüft. Größter Signalfehler unter 5,3 × 10⁻¹⁵.
- Gegenüber TA-04 steigt das Mittel unter 70 in allen 16
  Aufgaben am Sensor und im Modellplasma. Zwei der 16
  CGM-Differenzintervalle liegen vollständig über null.
  232 statt 184 simulierte Rettungen.
- Dasselbe Vorzeichen in allen 16 Aufgaben beim Vergleich
  des neuen Filters mit Gedächtnis gegen TA-07. Geteilte
  Profile und Messfehler als Einschränkung ausgewiesen.
  Nächste Auswertung betrifft die geänderten Profilprüfregeln.

## 2026-12-27 05:53 · 218 · TA-10c Empfindlichkeit gegenüber zwei Profilprüfregeln

- Die Prüfprotokolle der 192 Kurven und acht Ausgabedateien
  sind bestätigt. Größter Unterschied in den nachgerechneten
  Signalen unter 2,7 × 10⁻¹⁵.
- Bei engerer wie weiterer Tagesregel und in beiden
  Richtungen liegt die mittlere Zielzeit niedriger als bei
  TA-04. Die Eingriffszahl sinkt in keiner dieser Paarungen.
- Innerhalb des Filters ergibt die Gedächtnisvariante in
  einer Paarung einen Eingriff weniger. Die Modellvarianten
  und alle ursprünglichen Trio-Vergleiche folgen gesondert.

## 2026-12-27 05:57 · 219 · TA-13 Gegenprobe direkt im Modellvergleich von Trio

- Die iPhone-Ansicht vergleicht auf Anforderung je Verfahren
  zwei eigene geschlossene Welten. Die ungestörte Simulation
  ist getrennt und erreicht den Regler nicht. Archivierte und
  lokal berechnete Trio-Fälle werden niemals gemischt.
- Sechs Swift-Tests einschließlich sechs Messbeispielen aus
  allen fünf Gruppen, Schwellenwechsel, Abbruch, Neuaufbau und
  Verwerfen unvollständiger Paare bestanden. 154 gemeinsame
  Swift-Dateien und 45 Testdateien auch im App-Modus geprüft.
  945 App-Dateien in der Isolationsprüfung, Identitätsprüfung
  und Syntax der neuen Ansicht bestanden.
- Eine während der Erstkompilation bearbeitete Datei und
  die Formatierung einer Fehlertypangabe erforderten den
  erneuten Build. Die abschließende Testserie ist grün.
  Der Apple-Renderfall für drei Breiten ist ergänzt, mangels
  Xcode bleibt die native Ausführung offen.

## 2026-12-27 05:57 · 220 · TA-12 Hauptgruppe mit 30.720 Terminplänen

- 960 Aufgaben und 1.199 verschiedene Verläufe. Alle
  30.720 Terminmengen vollständig und ohne Überschneidung
  erfasst. Bei 104 Aufgaben treten mindestens zwei Klassen
  auf. Zwei Aufgaben erreichen elf.
- Alle 2.400 zuvor ausgewerteten Endpunkte aus den jeweiligen
  Verfahren wurden verglichen. Die Nachprüfung aus dem
  Archiv stimmt mit den früheren Ergebniszählern überein.
- Keine Interpretation einer rückblickend ausgewählten Regel
  als real umsetzbare Terminplanung. Vier Gruppen und die
  gezielten direkten Zusatzkontrollen folgen noch.

## 2026-12-27 05:58 · 221 · TA-10c Abschluss aller sieben prädiktiven Wiederholungen

- Die letzten 288 Kurven und acht zugehörigen Tabellen und
  Belege geprüft. Größter Unterschied in den nachgerechneten
  Signalen unter 2,6 × 10⁻¹⁵. Insgesamt 4.064 Kurven.
- Unter alternativer Anfangsempfindlichkeit bei höherem
  Bedarf mehr Zielzeit und geringere Zeit unter 70 als bei
  TA-04, aber weniger Faktortreffer nach einem Tag. Ohne
  Rettungsregel in allen drei Szenarien höhere mittlere
  CGM-Anteile unter 70 und 54.
- Ergebnisse nach Modellannahme und Vergleichsregel getrennt.
  Für die ursprünglichen Trio-Reihen gilt die bestehende
  Bedingung vollständiger Daten weiterhin.

## 2026-12-27 06:00 · 222 · TA-10b Rückkopplungstest mit 384 weiteren Störungsfolgen

- Die festgelegten Verfahren in 6.144 geschlossenen Läufen
  geprüft. 14.155.776 Takte, maximale Abweichung im nachgerechneten
  Signal unter 3,89 × 10⁻¹⁵. Drei Tabellen und Auswertungsbeleg
  in der erneuten Berechnung identisch.
- Mehr Treffer als bei den beiden Vorgängern, aber bei simglucose
  weniger Zielzeit und mehr Eingriffe. Bei Hovorka mehr Zielzeit
  und weniger Eingriffe im Gruppenmittel. Beide Richtungen,
  Gegenreaktionen, nicht erreichte Rückkehr und Einzelverluste
  aufgeschlüsselt. P bleibt für alle drei Varianten positiv.
- Keine neue Auswahl. Die Kontrollläufe hier sind TA-04 und TA-07
  auf den Entwicklungsprofilen mit neuen Folgen. Für die
  Originalvergleiche werden die gesonderten Reihen fortgeführt.

## 2026-12-27 06:05 · 223 · TA-12 Sämtliche Terminpläne der Gruppe 101–108

- 480 Aufgaben, 15360 Terminmengen und 1376
  verschiedene Verläufe. 248 Aufgaben mit einer Klasse,
  maximal 13 Klassen für eine Aufgabe. 1200 frühere
  Endpunkte vollständig überprüft.
- Archiv erneut aus den gesicherten Tabellen und früheren
  Eingaben geprüft. Die direkten Zusatzprüfungen folgen
  nach Abschluss aller fünf Gruppentabellen. Bis zur
  vollständigen Originalreferenz kein Schlussvergleich.

## 2026-12-27 06:07 · 224 · TA-14 Vorabfestlegung einer einmaligen Aufschubentscheidung

- Die Terminwahl soll aus zwei unabhängig fortgesetzten
  virtuellen Verläufen lernen, ob eine mögliche Änderung in
  der Tagesregel bis zur nächsten Gelegenheit warten konnte.
  Nur die erste geeignete Gelegenheit in vier Tagen. Eine
  mögliche Absenkung schließt den erlernten Aufschub aus.
- Eingänge, Score, Regressionsgewichte als Rechenvorschrift,
  Verlustfunktion, Grenzwahl und getrennte Entwicklungsbereiche
  vor dem ersten Versuch dokumentiert. Keine Änderung der
  eingefrorenen Verfahren oder früheren Kriterien.
- Die 1.040 Wiederholungen auf den früheren Modellreihen sind
  eine getrennte Exploration nach der Auswahl. Nächster Schritt
  ist die Umsetzung der kausalen Messgrenze und der beiden
  Gegenläufe in Swift.

## 2026-12-27 06:08 · 225 · TA-04 und TA-07 Je zehn weitere geprüfte Trio-Verläufe in der App

- Die ursprünglichen Trio-Reihen umfassen nun 50 von 80
  Fällen auf 201–208 und 40 von 80 auf 301–308. Die
  Kurven für 205/9101 und 304/9201 sind mit den bisherigen
  archivierten Projektionen abgeglichen. Die Nachprüfung
  aller 90 Tabellenprojektionen bestand.
- Die Teiltabellen sind Sicherungen, keine fertigen Vergleiche.
  Die zweite Hälfte von TA-07 und die drei verbleibenden
  Profile von TA-04 folgen. Nach dem ersten abgeschlossenen
  Stapel von TA-03 laufen auch die unabhängigen Einzelproben.

## 2026-12-27 06:08 · 226 · TA-12 Sämtliche Terminpläne der Gruppe 201–208

- 240 Aufgaben, 7680 Terminmengen und 538
  verschiedene Verläufe. 148 Aufgaben mit einer Klasse,
  maximal 13 Klassen für eine Aufgabe. 600 frühere
  Endpunkte vollständig überprüft.
- Archiv erneut aus den gesicherten Tabellen und früheren
  Eingaben geprüft. Die direkten Zusatzprüfungen folgen
  nach Abschluss aller fünf Gruppentabellen. Bis zur
  vollständigen Originalreferenz kein Schlussvergleich.

## 2026-12-27 06:14 · 227 · TA-12 Sämtliche Terminpläne der Gruppe 301–308

- 160 Aufgaben, 5120 Terminmengen und 464
  verschiedene Verläufe. 79 Aufgaben mit einer Klasse,
  maximal 13 Klassen für eine Aufgabe. 320 frühere
  Endpunkte vollständig überprüft.
- Archiv erneut aus den gesicherten Tabellen und früheren
  Eingaben geprüft. Die direkten Zusatzprüfungen folgen
  nach Abschluss aller fünf Gruppentabellen. Bis zur
  vollständigen Originalreferenz kein Schlussvergleich.

## 2026-12-27 06:15 · 228 · TA-12 Sämtliche Terminpläne der Gruppe 401–404

- 240 Aufgaben, 7680 Terminmengen und 764
  verschiedene Verläufe. 124 Aufgaben mit einer Klasse,
  maximal 13 Klassen für eine Aufgabe. 480 frühere
  Endpunkte vollständig überprüft.
- Archiv erneut aus den gesicherten Tabellen und früheren
  Eingaben geprüft. Die direkten Zusatzprüfungen folgen
  nach Abschluss aller fünf Gruppentabellen. Bis zur
  vollständigen Originalreferenz kein Schlussvergleich.

## 2026-12-27 06:24 · 229 · TA-12 Direkte Prüfung der verzweigten Verläufe

- Alle 896 vorab festgelegten Einzellaufproben stimmen über je
  2.304 Takte bytegenau mit den Terminplänen überein. Alle 28
  Aufgaben verzweigen tatsächlich, vier bis 13 Klassen je Aufgabe.
  Zusatzvergleich über insgesamt 353.493.598 Bytes.
- Vollständige Terminmatrix mit 66.560 Plänen, 4.341 verschiedenen
  Verläufen je Aufgabe aufsummiert, 5.000 früheren Endpunkten.
  Bei 1.455 der 2.080 Aufgaben bleibt jeder mögliche Terminplan
  ohne tatsächliche Profiländerung. Das ist keine zusätzliche Ersparnis.
- Reproduktion aus dem Repository und erneute Rohdatenprüfung
  gestartet. Der Abgleich mit den getrennten Originalreferenzen
  erfolgt nach deren jeweiligem Abschluss.

## 2026-12-27 06:27 · 230 · TA-14 Vorausschauende Terminwahl im virtuellen Regelkreis

- In Swift geteilter Entscheidungsbaustein für 286 bereits
  vorliegende Messfelder und die erste zulässige Gelegenheit.
  Ganzzahlige Merkmale, Fortschrittsanzeige, Abbruch und
  Rückkopplung mit TA-01, TA-04 und TA-07 im bestehenden Simulator.
  Keine Geräteverbindung und keine reale Benachrichtigung.
- Nur im Paket zugängliche geschlossene Aufgabenliste und
  Studienexport. Der bisherige Export bleibt unverändert.
  Die Gewichtsdefinition ist noch leer. Der neue Programmeinstieg
  öffnet weder die reservierte Testserie noch die Wiederholungen.
- Erste Prüfung erkannte bei abweichender Startskala einen falschen
  Vergleich der relativen Tagesänderung mit der absoluten Skala.
  Die Kontrollrechnung verwendet jetzt das zugehörige Ausgangsprofil.
  Alle fünf geteilten Swift-Tests einschließlich vollem Rücklauf
  bei 0,85 und 1 bestanden. Drei reine Pakettests ins eigene
  Prüfziel verschoben und gestartet. Der erste bedingte Einbau
  in die geteilten Tests hatte diese drei Tests nicht ausgeführt.
- TA-12-Nachweis mit 896 Verläufen zusätzlich aus dem Repository
  bestätigt. Neuerlicher vollständiger Rohvergleich noch in Arbeit.
  Nächster Schritt ist die unabhängige Prüfung der TA-14-Paare.

## 2026-12-27 06:29 · 231 · TA-01 Rechenplan für Störungen und alternative Prüfschwellen

- Vor der ersten Originalmessung für 5101/5102 und 6101/6102
  Änderung des technischen Rechenwegs dokumentiert. Im bisherigen
  Bestandsordner liegen hierfür null Originalverläufe. Bei Erfolg
  bleiben alle Produkte vom bisherigen Originalordner getrennt.
- 20 neue vollständige Einzellaufkontrollen vor dem Einsatz,
  zehn frühere Einzelläufe aus der Hauptstudie sowie drei spätere
  Zusatzprüfungen. Keine Änderung der Kriterien oder der
  Gruppenzuordnung. Historische SHA-256 erneut geprüft.
- Der automatische Übergang vom laufenden primären Einzelversuch
  in die Zusatzserien ist angehalten. Die bisherige Hauptstudie
  läuft weiter. Die 96 Modellfälle bleiben Einzelläufe und
  werden mit dem ursprünglichen Programm separat gestartet.
- TA-12 auch in der erneuten Rohdatenprüfung bestätigt, alle
  896 zusätzlichen Einzelläufe vollständig gleich. Die beiden
  vorab festgelegten TA-03-Zusatzkontrollen sind als getrennte
  Einzellaufdateien für den späteren Gesamtvergleich vorhanden.

## 2026-12-27 06:29 · 232 · TA-11 Kontrolllauf vor dem Originalvergleich der Starteinstellungen

- Alle 20 historischen Einzelverläufe stimmen vollständig
  überein, insgesamt 6.856.496 Bytes für 003/4101 und 201/9101.
  73 ursprüngliche Eingabedateien und die Referenzanbindung
  gegen die vorab festgelegten Stände geprüft.
- Die Messung der 80 Originalverläufe von 401–404 darf jetzt
  beginnen. Zwei zusätzliche Gegenproben mit separatem
  Einzelprogramm folgen nach der ersten Gruppe und vor dem
  Abschluss. Die beiden Startbedingungen bleiben verbunden.

## 2026-12-27 06:30 · 233 · TA-01 Unabhängige Einzelfälle mit dem historischen Programm

- Geschlossener Einzelprüfer für 16 Störungen und vier
  Prüfungskombinationen sowie die drei festgelegten späteren
  Stichproben. Eigene Rohdatenordner und getrennte Manifeste.
- Alle 256 bzw. 64 Eingaben mit den zwei früheren Armen
  abgeglichen. Gruppengröße und Erreichbarkeit der späten
  Stichproben geprüft. Der vorzeitige Spätaufruf wurde abgelehnt.
- Frühkontrollen mit der historischen Binärdatei gestartet.
  Die vollständigen Referenzserien sind noch gesperrt. Die
  TA-11-Messung 401/9301 läuft nach beiden Kontrollgruppen.

## 2026-12-27 06:34 · 234 · TA-14 Unabhängige Kontrolle und abgeschlossene Programmproben

- Release 905ff6dbd, SHA-256
  e412625445f2edec028a727b17fea18a8d9aa084af1a4d2376d92cc930e18b18.
  Drei reine Swift-Pakettests und sieben Python-Tests bestanden.
  Die fünf gemeinsam verwendeten Swift-Tests waren bereits grün.
- 48 Aufgaben mit 144 Paaren und 288 vollständigen Probeläufen.
  Erneute Erzeugung der Reize und Entscheidungen aus den
  Rohdaten und zweiter Abgleich der gespeicherten Tabellen.
  Kein vorzeitiger Zugriff auf reservierte Testergebnisse.
- Nächste Schritte sind die 768 Lern- und 384 Auswahlaufgaben.
  Ihre Berechnungen verwenden die alte Definition ohne Gewichte.
  Das neue Verfahren bleibt auf den virtuellen Prüfstand begrenzt.

## 2026-12-27 06:39 · 235 · TA-01 Exakte Vorgeschichten für 16 Störungen und vier Prüfvarianten

- Zwei geschlossene Befehle im Paket für die noch ungeöffneten
  Referenzserien. Gemeinsame Historien nur bei vollständiger
  Eingabegleichheit, eigene Welten und Ausgaben pro Fall.
  Reine Programmtests auf allen 20 Zellen mit einfachem
  zustandsbehaftetem Testregler über je 2.304 Zeitschritte.
- Beide Swift-Tests und fünf Python-Tests bestanden. Expliziter
  Quellabgleich der nominalen Referenzanbindung nach Einsetzen
  der Nichtverwendung optionaler Variablen rekonstruiert den
  historischen Stand von 40664087d vollständig.
- Separate Prüf- und Veröffentlichungswege mit Belegen für
  jede Gruppe. Die eigentliche Referenzprüfung der ersten zehn
  Hauptverläufe folgt nach dem Releasebau. Diese Programmtests
  zählen nicht zum Vergleich. Keine gesperrte Datenserie genutzt.

## 2026-12-27 06:42 · 236 · TA-14 Exakte Auswahlrechnung vor Abschluss der Lernläufe

- Bruchrechnung der regulierten Normalgleichungen und
  Rückeinsetzen. Ganzzahlige Berechnung aller sechs
  Schwellenpositionen mit gleicher Behandlung von Bindungen.
  Getrennte Kontrollen für nie und immer bei Gelegenheit.
- Auswahl nach der schlechtesten Modell- und Reglergruppe,
  Rettungen, Eingriffen und nachteiligen Fällen. Alle
  Aufgaben einer Gruppe gehen in den Nenner ein.
- Acht Tests bestanden, einschließlich zu geringer Stützung
  einer Modellfamilie, Gleichständen, Nichtverwendung von
  Programmproben und der ganzzahligen Swift-Ausgabe. Weder
  Gewicht noch Schwelle sind bisher gewählt. Die laufende
  Datenerzeugung bleibt vom Auswahlprogramm unabhängig.

## 2026-12-27 06:44 · 237 · TA-14 Getrennter mathematischer Prüfweg vor Auswahl

- Unabhängige Rekonstruktion der Zielgrößen und ein zweiter
  Gewichtsvergleich über ein rechteckiges Ausgleichsproblem.
  Alternative Aggregation über 8.640 gemeinsame Zeiteinheiten
  bei vollständiger oder lückenhafter Messreihe.
- Drei Tests bestanden, einschließlich unterschiedlich großer
  Domänen und strikter Beschränkung auf die zwei Entwicklungsserien.
  Die eigentliche Gegenrechnung erfolgt erst nach deren Abschluss.
  Datengruppen für die reservierte Untersuchung bleiben ungeöffnet.

## 2026-12-27 06:46 · 238 · iPhone Getrennte Prüfung der Originalarchive bei Störungen

- App und Generator verlangen bei Störungen die Revision
  7c408bf463f7cc1ee4555cd7ea96012b1351b482. Ein falsch als
  Störprofil ausgegebenes Paket der normalen Hauptserie
  wird zurückgewiesen. Die Hauptserie behält ihre eigene
  Revision. Der Störfall liest aus einem separaten Archiv.
- Drei Swift-Tests der Anzeige und drei Python-Tests der
  Erzeugung bestanden. Kein neuer iOS-Build. Noch keine
  Störfallarchive veröffentlicht.
- Eine Überschneidung zwischen der Bearbeitung von ReplayStream
  und dem Paketbau aus dem Arbeitsverzeichnis führte zum
  erwarteten Abbruch dieses Bauversuchs. Kein Versuchsergebnis
  aus diesem Programm. Der überprüfbare Referenzbau erfolgt
  separat mit vollständig aus Git extrahierten Paketquellen.

## 2026-12-27 06:48 · 239 · TA-14 Zählregeln für spätere Eingriffe und Richtungswechsel

- Vor Abschluss der Lernreihe und vor der Auswahl die
  Auswertung für die reservierten Reizfolgen und früheren
  Gruppen konkretisiert. Eigene Vergleiche für die
  Erreichbarkeitsregel, erste Gelegenheit, Auswahl, tägliche
  Prüfung und Kombination mit unverändertem Trio.
- Spätere Änderungen, entfallene Termine ohne Eingriff,
  ungünstige Einzelpaare und Glukosezeiten der beiden Quellen
  getrennt ausweisen. Keine zusätzliche zählbare Person durch
  Mehrfachausführung desselben virtuellen Profils.
- Technische Prüfungen der Anwendungsidentität und Isolation
  mit 951 Swift-Dateien bestanden. Der isolierte Releasebau von
  7c408bf46 ist fertig. Die zehn Zusatzkontrollen laufen.

## 2026-12-27 06:49 · 240 · TA-01 Reproduktion und Trennung der Rohdatenbestände

- Der archivierte Releasebau von 7c408bf46 ist unter
  a22fc1182bbe6bd38d1f5bd98ad561b72018ccbb30436008b9c5cfb2666ea180
  gebunden. Die Kontrolle bestätigte alle 73 Eingangsdaten
  des unveränderten Algorithmus. Die vollständigen direkten
  Verlaufsvergleiche stehen noch aus.
- Reproduktionsweg der Kontroll- und Studienprogramme mit
  getrennten Ordnern dokumentiert. Die unveränderte TA-10c-
  Auswertung kann bei der späteren Prüfung der kurzzeitigen
  Störungen eine isolierte Sicht des neuen Archivs verwenden.
  Der Test für Ordnertrennung, veränderte Nachweise und
  fehlende Stichproben bestand. Keine neuen Ergebniswerte.

## 2026-12-27 06:53 · 241 · TA-14 Paarweise Auswertung und gesonderter Systemvergleich

- Vier interne Vergleiche und ein eigener Weg für den späteren
  Vergleich mit jeweils vollständigem Trio. Einzelwirkungen,
  Ausführungen, ausgefallene und zusätzliche Folgetermine,
  Profilspannweiten, Glukosezeiten und Rettungen getrennt.
- Vier Auswertungstests bestanden, darunter eine sehr kleine
  Verschlechterung vor Rundung, spätere Gegenänderungen und
  eine abweichende Reizfolge. Nur Programmproben und künstliche
  Tabellenformen, keine Nutzung reservierter Testergebnisse.
- Auch die Typprüfung ohne Paketbedingung bestand mit 160
  geteilten und 46 Testdateien. Kein Nachweis eines Xcode-Baus.

## 2026-12-27 06:56 · 242 · TA-01 Siebtes vollständiges Profil der direkten Originalserie

- 280 von 320 Originalverläufen der Hauptstudie für 003–009
  vollständig und ohne Lücken über alle vier Reizfolgen.
  Erneute Auswertung der Rohdateien und Überprüfung der
  Paarung. SHA-256 des Zwischenstands
  366c1dd55cbd66824b4721b22a8bd35160d37a3079c3c1674a7061e438cdcff4.
- Vier neue Anzeigepakete für 009 und alle 28 bisher verfügbaren
  Pakete gegen die Tabellen geprüft. Noch kein Schlussvergleich.
  010 läuft mit unverändertem Einzelprogramm.

## 2026-12-27 06:57 · 243 · Prüfstand Korrektur der verankerten Fristen und des Messalters

- Vor der Korrektur schlugen alle drei neuen Grenztests fehl.
  Der vorige Messpunkt verschob die Auslauffrist um bis zu
  45 Sekunden. Ein Signal konnte bei gültiger Folge 0, 255,
  645 und späterem Eingang zu früh verfallen. Der umgekehrte
  Fall hielt die Sitzung zu lange offen. Zudem blieb ein
  bestätigtes und inzwischen zu altes Feld bis zur APS-Prüfung
  noch als wartend sichtbar.
- Vor der nächsten Messung gilt jetzt dieselbe verankerte
  Sollzeit wie bei der Aufnahme. Bis zum APS-Takt gelten sowohl
  60 Sekunden seit Eingang als auch 120 Sekunden seit Messung.
  Die Abgabegrenze des Prüfstands bleibt unverändert.
- 13 Tests bestanden, darunter alle 8.281 Kombinationen von
  zwei ganzzahligen Abweichungen zwischen −45 und +45 Sekunden.
  Die Tests arbeiten mit lokalen Daten und virtueller Uhr.
  Ein Hardware- oder Funknachweis steht weiterhin aus.

## 2026-12-27 07:03 · 244 · Lokale Beispiele für den Sensor- und Pumpentakt

- In BenchDiagnostic bildet jede der 16 festen Folgen die Eintrittspunkte
  des echten BenchLink mit eigener virtueller Uhr ab. Ergebnis und Schritte
  enthalten weder Treiberreferenzen noch eine Verbindung zu BenchRuntime.
- 3 Swift-Tests bestanden. Alle 16 Ergebnisse reproduzieren sich, davon
  11 beabsichtigte Stopps. Alte Antworten nach Wiederholung oder Neustart
  ändern den Zustand nicht. Drei Fristen trennen Annahme und Ablehnung
  beim letzten erlaubten Zeitpunkt und eine Sekunde später.
- Nur lokale Ereignisse. Als Nächstes sollen sie im Prüfstand inspizierbar
  sein. Die Referenzen main und baseline/v1.1.0 stehen auf 3491b2b12.

## 2026-12-27 07:06 · 245 · Lokale Signalkette im Gerätetest nachvollziehen

- Vor der Gerätebestätigung kann die Ansicht mit einer lokalen Uhr
  dieselben 16 Signalfolgen wiedergeben. Jeder Schritt zeigt Ereignis,
  Phase, Taktzähler und übersprungene Messwerte. Die Anzeige trennt
  erwartete Abbrüche von abweichendem Verhalten.
- Zusätzliche Quellprüfung auf Gerätemanager, gemeinsame Sitzungen und
  Funkzugriffe im lokalen Test, inklusive Mutationstest. 953 Swift-Dateien
  geprüft, neun Python-Tests und die Syntaxprüfung der SwiftUI-Dateien
  bestanden. Die neue Renderprüfung über alle 16 Beispiele benötigt
  den weiterhin ausstehenden Apple-Testlauf.
- Research/BENCH.md dokumentiert Bedienung, Beispiele und Grenzen.
  Die Terminplanung aus TA‑14 wird als nächstes getrennt in den
  virtuellen Modellvergleich eingebunden.

## 2026-12-27 07:10 · 246 · TA‑03 Referenz für das erste vollständige Profil

- Zum zweiten Stoffwechselmodell liegen 20 von 160 Trio-Verläufen vor.
  Beide Gruppen des Profils 101 neu ausgewertet, die 40 früheren
  Vergleichsverläufe erneut bytegenau bestätigt. Stand der Teiltabelle
  7089c3827e57d3ed02e12c8fb13d95e33aaae59a18ff7b9972cb1fbe6f230a42.
- Zwei iPhone-Archive mit je zehn Darstellungen aus den Rohdaten erzeugt
  und gegen die Tabelle geprüft. Keine Auswertung der Teilgruppe.
  Weiter mit sieben Profilen und der abschließenden Gegenprobe.
- Die Typprüfung ohne Paketflag für den vorigen Selbsttest erfasste
  161 gemeinsame Dateien und 48 portable Testdateien. Ohne Apple-SDK.

## 2026-12-27 07:12 · 247 · TA‑14 Auswahl und Nachrechnung im vorhandenen iPhone-Modellvergleich

- Der Prüfaufschub ist als weiteres Verfahren im Trio-Tab eingebunden.
  Fünf frühere Profilgruppen und ihre zulässigen Regler ergeben 1.040
  Kombinationen. Die ursprüngliche tägliche Trio-Referenz bleibt getrennt.
  Keine Übernahme von Studien- oder Gerätewerten für die Terminentscheidung.
- Vor der Anzeige rekonstruiert der Prüfstand alle fünf Angebote aus
  den jeweiligen 286 Messplätzen und vorigen Änderungen. Der unabhängige
  Tagesprüfer überprüft danach ausgeführte und ausgelassene Anlässe.
- Zehn Swift-Tests in drei Suiten bestanden, einschließlich zu kurzer,
  doppelter und vertauschter Verläufe. SwiftUI-Syntax und Anwendungsgrenze
  über 954 Swift-Dateien geprüft. Kein Apple-SDK. Ohne eingebettete
  Auswahl ist der Eintrag unsichtbar und der gelernte Arm gesperrt.
  Bis zum Einfrieren der Auswahl bleiben die Testfälle geschlossen.

## 2026-12-27 07:16 · 248 · TA‑14 vollständige Messung für die Regressionsgewichte

- 768 Aufgaben, 4.608 vollständige Verläufe mit der vorab
  gesicherten Erhebungsfassung 905ff6dbd. Alle 2.304 Paare nach
  Veröffentlichung der Messdateien nochmals mit deferral_archive.py
  geprüft. 373 mögliche Lernbeispiele, davon 43 aus simglucose.
- 338 dieser Termine hätten nach Abschluss der Tagesmessung
  tatsächlich einen Änderungsanlass ergeben. Keine Auswahl aus diesen
  Trefferzahlen. Die nachfolgenden 384 Aufgaben zur Schwellenwahl
  laufen getrennt. Test- und Wiederholungsreihen bleiben geschlossen.

## 2026-12-27 07:17 · 249 · TA‑15 gemeinsame Erfüllung der Bedingungen im Einzelfall

- Ergänzungsplan vor der ersten gemeinsamen Fallauswertung
  und dem Abschluss der Originalgruppen festgehalten. Frühere
  Ergebnisse eigener Regler und Teilmessungen sind bekannt.
- Unterscheide Mittelwerte, Profilmittel und strikte Einzelfälle
  über beide Richtungen mit allen Startwerten. Null Änderungen
  in der Referenz, ein einziges ungünstiges Feld sowie verschobene
  Tage dürfen im Vergleich nicht verloren gehen.
- Deskriptiv, keine Änderung der Hauptentscheidung. Nächster Schritt
  ist ein numerischer Gegencheck mit konstruierten Grenzfällen.

## 2026-12-27 07:17 · 250 · TA‑14 eine entfallene Änderung mit ihrem Folgetag vergleichen

- Bei der Gegenprobe mit jeder möglichen Änderung unterscheidet die
  App fehlende Gelegenheit, beibehaltenen Termin, Aufschub ohne Anlass
  und tatsächlich ausgelassene Änderung. Die Anzeige verifiziert den
  gemeinsamen Verlauf, einschließlich früherer Eingriffe, und trennt
  die Glukosezeiten der folgenden 24 Stunden von der Gesamtbilanz.
- Drei portable Swift-Tests bestanden. Der Pilot 001/10992 mit fester
  Testentscheidung reproduziert eine Änderung weniger, 15 Minuten
  weniger Zielzeit am Folgetag und insgesamt 265 Minuten weniger.
  Kein Befund zur später ausgewählten Regel.
- 956 Swift-Dateien und die SwiftUI-Syntax geprüft. Renderprüfung für
  320, 393 und 430 Punkte ergänzt. iOS-Test weiter offen.

## 2026-12-27 07:18 · 251 · TA‑07 Originalgruppe bis Profil 305 sichern

- Für die Profile 301–305 stehen nun 50 von 80 ursprünglichen
  Trio-Verläufen vollständig zur Verfügung. Zwischenstand der
  nachgerechneten Tabelle mit Prüfsumme
  74048915a9a002168302dccfe01535aa5418c8ee681371f6e4d29c4426718e11.
- Neues iPhone-Archiv 305/9201 und alle fünf gespeicherten
  Projektionen geprüft. Drei weitere Gruppen und die endgültige
  Gegenprobe fehlen. Keine Interpretation der Teilmessung.

## 2026-12-27 07:20 · 252 · TA‑15 exakte Differenzen und Gegenbeispiele

- Vier vollständige Verläufe pro Fall, identische äußere Anregung,
  zwei Prüfregeln und jeweils 1.728 Messungen. Erzeuge die sechs
  Hauptdifferenzen, zusätzliche Plasma- und Rettungszahlen und
  alle 36 Tagesdifferenzen als ganze Zahlen.
- Sechs Python-Tests bestanden. Im konstruierten Zwei-Fall-Beispiel
  erfüllt der Mittelwert alle Bedingungen, aber keiner der beiden
  Fälle. Ein einziges ungünstiges Fünf-Minuten-Feld und das Fehlen
  einer vorigen Reaktion werden erkannt. Keine echten Vergleichsdaten
  eingelesen. Als Nächstes folgen Profile und Richtungszuordnung.

## 2026-12-27 07:21 · 253 · TA‑15 gemeinsame Richtungen je Profil und Startwert

- Separate Fall-, Profil- und Gruppensummen sowie richtungsübergreifende
  Häufigkeiten für dauerhafte und vorübergehende Änderungen. Mittel über
  die Startwerte und Erfüllung unter jedem Startwert bleiben getrennt.
- Vier weitere Python-Tests mit künstlichen Zahlen bestanden. Ein
  Treffer in der Gegenrichtung bei einem anderen Startwert wird nicht
  als gemeinsamer Erfolg gewertet. Zwei Startbedingungen eines
  TA‑11-Profils bleiben ein Profil. Eine dritte wird verworfen.
- Vor der Anwendung auf Messreihen folgt der zweite Rechenweg.

## 2026-12-27 07:24 · 254 · TA‑15 Gegenprüfung und unveränderliche Ergebnistabellen

- Zweiter Rechenweg direkt aus den vier nominellen Messzeilen.
  Unabhängige Rekonstruktion mit Dezimalzahlen, Masken der
  ungünstigen Vergleichsrichtungen und Mengen gemeinsamer Fälle.
  Prüfung jeder Zelle vor Veröffentlichung. Kein Ersetzen einer
  bestehenden abweichenden Tabelle.
- Alle 14 Python-Tests bestanden. Auch jede einzeln manipulierte
  Tabellenspalte, zusätzliche Zeilen und fehlende Werte führen
  zum Abbruch. Vorgehen in JOINT_CASES_RUN.md beschrieben.
- Nun zuerst die bereits veröffentlichten eigenen Verfahren auswerten.
  Direkte Originalvergleiche benötigen jeweils die vollständige Reihe.

## 2026-12-27 07:26 · 255 · TA‑15 interne Vergleiche aller fünf vollständigen Gruppen

- 2.080 Fallvergleiche in 28 internen Gegenüberstellungen, zweimal
  erzeugt und über die zweite Berechnung zellenweise geprüft.
  TA‑01 gegen ausgeschaltetes Lernen erreicht bei dauerhafter
  Änderung alle 14 Mittelwertbedingungen. Nur 3/32 Fälle erfüllen
  sie zugleich in beiden Richtungen. Alle drei stammen aus Profil 006,
  zwei halten die zusätzlichen täglichen Bedingungen ein.
- Bei TA‑04 stammen die Erfolge für Anstieg und Abfall aus verschiedenen
  Profilen. Vollständige Tabellen, Nenner und Grenzen in TA15/README.md.
  Direkte Originalvergleiche folgen nach Abschluss der jeweiligen Gruppen.

## 2026-12-27 07:27 · 256 · TA‑02 sigmoidale Vergleichsoption bis Profil 004

- Acht vollständige Gruppen und 80 von 320 Verläufen nachgerechnet.
  Die ersten 40 bleiben bytegleich. Neue Teilprüfsumme
  d1a7e3385e8360f5a8edab36c26babba1f46b91277e98b8a334b745da99e804c.
- Beide dynamischen Vergleichsoptionen laufen weiter getrennt.
  Keine Auswertung der Teilgruppe und keine Vermischung mit Autosens.

## 2026-12-27 07:34 · 257 · TA‑15 Gegenprobe in beiden Richtungen im iPhone-Tab

- Bei geeigneten Paaren acht Welten auf ausdrückliche Auswahl
  rechnen. Je Regler zwei Richtungen, jeweils festes oder täglich
  geprüftes Profil. Die vier Originalprojektionen kommen entweder
  alle aus dem iPhone-Archiv oder alle aus lokaler Berechnung.
- Die Anzeige prüft die sechs Glukosezeiten und die Zahl der
  tatsächlich geänderten Profileinstellungen pro Richtung. Auch
  Einzeltage und Fälle ohne Einsparmöglichkeit bleiben sichtbar.
  Sie ersetzt keine Plasmaauswertung.
- Sieben portable Swift-Tests bestanden. Profile 006 und 208
  reproduzieren die Zahlen von TA‑15. Ein Auswahlwechsel verwirft
  einen laufenden Auftrag. SwiftUI-Syntax und Grenze über 958 Dateien
  geprüft. Renderprüfung hinzugefügt, Apple-Ausführung offen.

## 2026-12-27 07:36 · 258 · Aktive Pumpenabfrage an genau einen Messbeleg binden

- Bei der Gegenprüfung fiel auf, dass übernommene Heartbeat-Pfade
  auch ohne lokale Prüfsitzung einen Statusabruf und eine
  Schleifenmeldung auslösen konnten. Die App fordert keine dauernden
  BLE-Wecksignale mehr an. Nur eine angenommene lokale Messung
  ermöglicht einen Abruf. Vor und nach der Abfrage werden Manager,
  Beleg und Eignung geprüft. Eine gültige Antwort darf genau einmal
  an die APS-Warteschlange melden.
- 20 portable Swift-Tests in vier Suiten bestanden, einschließlich
  100 konkurrierender Rückrufe, Ablehnung nach Sitzungswechsel und
  aller 8.281 Zeitversätze. 958 Dateien im Quellcheck, zehn
  Python-Tests und Swift-Syntax bestanden. Messvorgaben in BENCH.md
  und DEVICE_MATRIX.md aktualisiert.
- Keine vollständige Funkisolation behauptet. Bereits ausgelöste
  Operationen und interne Treiberabläufe bleiben außerhalb der
  App-Sperre. Apple-System und Hardware weiterhin ungeprüft.

## 2026-12-27 07:37 · 259 · TA‑14 getrennte Auswahlreihe und zusätzliche Programmgrenzen

- 384 weitere Aufgaben und 1.152 zusammengehörende Reglerpaare
  mit der identischen ungewichteten Erhebungsfassung abgeschlossen.
  Alle Paare nochmals aus dem Archiv geprüft. 178 geeignete
  Gelegenheiten, 150 tatsächliche Änderungsanlässe.
- Negativprüfungen der Aufrufgrenzen um 26 Fälle für Aufschub
  und Sensitivitätsreihen erweitert. 56 unzulässige Eingaben mit
  dem archivierten Programm 7c408bf46 ohne Verlauf abgelehnt.
- Gewichte aus den 373 geeigneten Trainingspaaren bestimmen und
  Schwellen nur an der abgeschlossenen zweiten Reihe vergleichen.
  Reservierte Messungen noch nicht begonnen.

## 2026-12-27 07:38 · 260 · TA‑14 Auswahl vor Testzugriff unveränderlich festlegen

- 15 Gewichte aus 373 geeigneten Trainingspaaren mit exakter
  Bruchrechnung bestimmt. Position 100 mit Grenze −90.918.900
  erfüllt als einzige der sechs Grenzen die Mindestzahl tatsächlicher
  Änderungsanlässe beider Modellfamilien. Die zweite Berechnung
  bestätigt alle Alternativen und fünf Zielgrößen. Wiederholungen
  beider Rechenwege reproduzieren die Dateien.
- Die feste Regel verhält sich in der Auswahlreihe wie das Auslassen
  jeder ersten Gelegenheit. 21 günstige und 126 ungünstige Fälle bei
  31 neutralen. Fünf der sechs Gruppen verlieren mittlere CGM-Zielzeit.
  Keine Anpassung an diesen Befund.
- Prüfsumme der Auswahl 90aa93df719686a98e0c5b601e480d0542a02c7762de2e7646241ad0eda0de88.
  Keine reservierten Fälle geöffnet. Erst nach diesem Push die neue
  Fassung aus diesem Git-Stand bauen und die Testreihe beginnen.

## 2026-12-27 07:44 · 261 · TA-01 · Zehn direkte Hauptkurven als Rechenkontrolle

- Die unveränderten zehn Einzelmessungen für 003/4101 stimmen mit
  der gemeinsamen Berechnung überein. 3.422.450 Ausgabebytes,
  8.624 ausgeführte und 14.416 gemeinsam genutzte Aufrufe.
  Der Quellabgleich mit der festen Basis und der Vergleich des
  Einzeleinstiegs gingen der Prüfung voraus.
- Unabhängiger erneuter Aufruf ohne Schreibschalter bestätigt
  8ed5d16d54828b531612ed1c7f2e2eddacb9fb1501e84af742baa3dbbceea8dc.
  Hauptgruppe bleibt in ihrem eigenen Einzelmessordner.
- Nächster Schritt sind die direkten Prüfungen je Zusatzgruppe.
  Keine Freigabe der Störfälle vor allen 16 Direktvergleichen.

## 2026-12-27 07:46 · 262 · TA-14 · Release für reservierte Modellverläufe

- Aus dem gepushten Archiv f5d3dd7e0 gebaut. Eigener Ordner und
  SHA-256 df48d171028e482e56420ad98c72473291b3a247e96fbc346b3ab174b8012576.
  Die ursprüngliche Fassung ohne Gewichte bleibt für Entwicklung
  und Auswahl erhalten.
- 56 unzulässige Befehle ohne Simulationsausgabe zurückgewiesen.
  Nächster Schritt ist der vorher festgelegte Test mit 576 neuen
  Aufgaben. Bis zum vollständigen Abschluss keine Wiederholung
  in den fünf früheren Messgruppen.

## 2026-12-27 07:54 · 263 · Sieben nachvollziehbare iPhone-Beispiele

- Im vorhandenen Prüfstand lädt ein Menü sieben bewusst
  ausgewählte Experimente. Alle Bedienelemente und der passende
  Gegenarm wechseln zusammen. Eine manuelle Änderung entfernt
  den Hinweis. Kein Einfluss auf Gerätedaten oder Profile.
- Die Fragen unterscheiden unter anderem die beiden Tiefschwellen,
  eine frühe Reaktion von einer dauerhaften Annäherung sowie
  gleichzeitigen Nutzen in beiden Richtungen vom Tagesergebnis.
  Zahlen, Fallnummern und Quellen in Research/BENCH.md.
- Acht portable Tests einschließlich der ausgewählten TA-14-Regel
  bestanden. Die Fälle reproduzieren auch die ungünstigen
  Einzelbefunde. Dashboard und Darstellungstest vom Swift-Parser
  geprüft. Der 320-Punkt-Test mit großer Schrift benötigt Xcode.
  Nächster Schritt ist der Verbindungszustand der lokalen Treiber.

## 2026-12-27 07:58 · 264 · Treiberbereitschaft vor und nach der Statusabfrage

- Die simulierte LoopKit-Pumpe kann bei gemeldetem Signalverlust
  im aktiven Zustand bleiben und einen neuen Zeitpunkt liefern.
  Ergänzt sind die drei unabhängigen Treibermerkmale Einrichtung,
  Signalverlust und Betriebsbereitschaft. Lokale Plugins brauchen
  zusätzlich eine gültige Sensorsitzung außerhalb der Aufwärmphase.
- Vor der Abfrage und bei ihrer Rückmeldung sowie in der Oberfläche
  gilt dieselbe Prüfung. Sperrgründe je Gerät und Unterschiede der
  eingebundenen Treiber in der Gerätematrix. Keine automatische
  Abfrage, um eine fehlende Verbindung wiederherzustellen.
- Sechs portable Tests einschließlich aller 128 Kombinationen sowie
  zehn Python-Tests und die statische Prüfung über 962 App-Dateien
  bestanden. Die Apple-Tests für MockKit und CGMManagerStatus sind
  vorbereitet, die Hardwareprüfung bleibt offen. Als Nächstes den
  Übergang über die asynchrone Glukosespeicherung absichern.

## 2026-12-27 08:01 · 265 · TA-01 · Direkte und gruppierte Nachrechnung eindeutig trennen

- Im Ergebnisordner stand noch die frühere Anweisung, alle vier
  Originalgruppen mit campaign.py in confirm zu berechnen.
  Korrigiert auf die festgelegten zwei Einzelserien und zwei
  separat kontrollierten Gruppen. Kein Fall oder Messwert geändert.
- Getrenntes Archivbeispiel für einen Neubau ohne Branchwechsel.
  Bash-Syntax, Existenz der historischen Paketdateien und beide
  aufbewahrten Binärprüfsummen geprüft. Alle vier prädiktiven
  Ergebnistabellen stimmen bytegenau mit confirm überein.
- Die Zuordnung zu den alten Messungen muss auch ohne Zugriff auf
  genau diese Binärdatei unabhängig überprüfbar bleiben. Als
  Nächstes eine Nachrechnung kompletter Originaleinzelfälle
  anhand der im Repository gespeicherten Signaturen ergänzen.

## 2026-12-27 08:05 · 266 · Einzelfälle ohne historischen Binärstand gegenprüfen

- original_replay.py nimmt nur vorab registrierte Fälle aus einer
  vollständigen Tabelle. Direkter Einzelaufruf oder Prüfung alter
  komprimierter Rohdaten, abweichende Signaturen und ungerundete
  Feldwerte führen zum Abbruch. Keine Ausgabe in Messordner.
- Fünf Tests zur Fallauswahl, Vollständigkeit, Einzelrechnung,
  Feldprüfung und Unveränderlichkeit bestanden. Alle 40 alten
  Pilotverläufe mit 92.160 Schritten und sämtlichen Tabellenfeldern
  neu bewertet und bestätigt. Prüfsumme der Tabelle
  7d08209697fd1044ec3bf3cc094a9f0a54acb593388237cccf07f13b014186df.
- Ein zusätzlicher neuer Einzellauf aus f5d3dd7e0 für den ersten
  Pilotfall läuft separat. Noch kein Ergebnis dieser Neuberechnung.
  Die direkte Prüfung ersetzt keine Chargenfreigabe.

## 2026-12-27 08:08 · 267 · TA-04 · Sechs von acht vollständigen Referenzprofilen

- Die unveränderte Trio-Einzelrechnung für 206/9101 ergänzt
  zehn vollständige Acht-Tage-Verläufe. 60/80 Fälle aus den
  Rohdaten nachbewertet, gegen Reize und früheren Tabellenanfang
  geprüft. SHA-256 der Zwischenfassung
  36fe13163ba381ad3e23164282868538d779d6fb822b1f51e9277ddb44c0d1b3.
- Das sechste iPhone-Paket wurde erzeugt. Alle sechs Pakete stimmen
  mit den gemessenen Tabellen überein. 207 und 208 bleiben offen.
  Keine Auswertung gegen die Teilgruppe.

## 2026-12-27 08:09 · 268 · Erst nach gültiger Speicherung die Zeitprüfung fortsetzen

- Die lokale Zuordnung von Sensorquelle und CGM-Manager wird
  nach Speicherung und Glättung erneut geprüft. Die Sitzung
  verwirft veraltete Rückrufe vor der Prüfung des Treiberstatus.
  Nur die Annahme eines neuen Messpunkts benachrichtigt aus diesem
  Pfad die Gerätewarteschlange.
- 20 portable Tests für Sitzung, Freigabe und Diagnose bestanden.
  Bei 100 nebenläufigen gleichen Speicherantworten genau eine
  Annahme, 99 übersprungen. Acht nicht verfügbare Zustände
  verhindern die Abfrage. Eine alte Antwort mit Verbindungsverlust
  kann die neue Sitzung nicht beenden.
- Statischer Quellen- und Identitätsabgleich sowie elf Python-Tests
  bestanden. Der Swift-Parser deckt die nativen App-Änderungen ab.
  Keine Ausführung im iOS-Testhost oder mit Hardware. Nächster
  Schritt ist die Einordnung der internen Reaktionszeit.

## 2026-12-27 08:10 · 269 · TA-16 · Vorab festgelegte Prüfung der Faktorskala

- Fehlende Erkennung wird nach einer notwendigen Bedingung
  aufgeteilt. Die äußere Grenze kann bereits relativ zum
  Einlaufmedian jeden Treffer ausschließen. Eine offene Grenze
  garantiert weder Erkennung noch Nutzen.
- Auswertungsplan für 2.816 reguläre und 720 zusätzliche
  gerichtete Paare. Die nominelle Originalreferenz und die
  lernenden Verfahren werden anhand ihrer dokumentierten
  Grenzen geprüft. Keine Veränderung der bisherigen Kriterien
  oder der Nenner. Die Auswertung ist explorativ.
- Quellstellen und Fallzahlen überprüft. Keine Teilvergleiche
  mit Trio. Nächster Schritt ist der unabhängige Prüfer für
  Ausschluss, Zeitgrenzen und die additiven Beiträge.

## 2026-12-27 08:16 · 270 · TA-16 · Zeitmesser und Extremwertprüfung

- Implementiert sind Einzelbelege, zwei Zeithorizonte, vier
  paarweise Möglichkeiten und eine Zerlegung mit ganzzahligen
  Zählern. Der zweite Prüfer benutzt den TA-01-Zeitmesser auf
  konstanten Extremwerten und die gemeinsame Vorgeschichte aus
  TA-13. Kein Eingang in die Regelung.
- Beim Trockenlauf zunächst fälschlich das vollständige Ereignis
  einschließlich Wechsel mit dem stabilen Fall gleichgesetzt.
  Korrigiert auf Gleichheit innerhalb von Ereignis und Paar sowie
  gemeinsamen Einlauf über die Szenarien. Die Störfälle haben
  eine eigene Gruppenzuordnung. Keine Messdaten geändert.
- Sieben Tests bestanden, darunter Grenzwerte und benachbarte
  Gleitkommazahlen, Tabellenmanipulation, Nullnenner und beide
  Startbedingungen. Trockenlauf über 3.536 gerichtete Fälle.
  Nächster Schritt ist die unabhängige Bestätigung der Tabellen.

## 2026-12-27 08:17 · 271 · TA-16 · Acht rechnerische Ausschlüsse bei demselben Profil

- Die unabhängige Gegenrechnung bestätigt alle 3.536 gerichteten
  Fallkombinationen. Die acht Fälle mit unzugänglicher Schwelle
  betreffen nur 305/9201 bei Abfall, mit oder ohne Rückkehr,
  zwei Verfahren und je zwei Eingriffsregeln.
- In der Hauptgruppe erklärt die Skala den Unterschied beim
  kurzen Anstieg nicht. Der erste Entwurf erreicht in 28 von 32,
  der Wechselfilter in 2 von 32 Fällen die Messgrenze binnen
  24 Stunden. Bis zum Ende des dauerhaften Anstiegs jeweils
  32 von 32. Gilt für das feste Profil.
- Keine Auswertung gegen unvollständige Referenzen. In der
  iPhone-Anzeige als Nächstes unzugängliche Schwellen von
  ausbleibenden Treffern bei offener Skala unterscheiden.

## 2026-12-27 08:25 · 272 · Alternative Prüfregeln gegen vier Einzelrechnungen bestätigt

- Die vier Kontrollfälle 003/6101 für Anstieg und Abfall
  mit strenger und lockerer Prüfung sind in allen 1.363.162
  Bytes der ursprünglichen Zeitreihen identisch. 5.469 statt
  9.216 Aufrufe durch 3.747 gemeinsam berechnete Schritte.
- `sensitivity_batch.py settings --write` und zweite Prüfung
  aus den Dateien ohne Schreibrecht auf das Ergebnis bestanden.
  Damit ist gemäß SENSITIVITY_EXECUTION nur die Reihe
  `settings` freigegeben. Getrennte Kontrolle am Reihenende
  weiter erforderlich. Die Störreihe hat eigene Kontrollen.

## 2026-12-27 08:27 · 273 · Virtuelle Tagesreaktion als ergänzende Messung festgelegt

- TA‑17 vergleicht bei festem Profil die Quittungen eines
  virtuellen Tages mit denen der ungestörten Gegenwelt.
  Tagesdifferenzen werden in die Beiträge aus Rate, Mikro-
  und Mahlzeitenanteil zerlegt. Sechs ganze Tage mit einer
  eigenen Zeitachse nach Pulsende. Identische 24 Stunden
  bei Puls und Dauerwechsel werden explizit geprüft.
- Vor der Gruppenrechnung in ACTUATION.md und AGENTS.md
  festgehalten. Frühere TA‑13-Resultate bereits bekannt.
  Die Höhe einer Reaktion bleibt eine Beschreibung, kein
  Therapieziel und kein nachträgliches Erfolgskriterium.
- Nächste Schritte sind Ausleser, separate Nachrechnung,
  Grenztests und danach ausschließlich vollständige Gruppen.

## 2026-12-27 08:31 · 274 · Tagesquittungen im virtuellen Regelkreis rekonstruieren

- `actuation_measure.py` liest aus den von TA‑13 geprüften
  Kurven die verbuchten Anteile einer Rate, der Mikroabgaben
  und des Mahlzeitenanteils aus. Drei ganze Differenzen und
  ein gemeinsamer positiver Nenner pro Störung und Tag.
  Quellhash, Mittelwert, Raster, Einzelsummen und gemeinsame
  erste 24 Stunden werden vor der Ausgabe kontrolliert.
- `actuation_tables.py` definiert relative Tageswerte, die
  getrennten Uhren und die gemeinsamen Zählungen. Keine
  Änderung einer Simulation. Elf synthetische Tests bestanden,
  inklusive aller 96 möglichen Trefferfolgen über fünf bzw.
  sechs Tage und der negativen Fälle für unzulässige Eingaben.
- Als Nächstes Gruppenberichte und unabhängige Prüfung der
  gekürzten Beiträge vor der Auswertung der Kohorten.

## 2026-12-27 08:34 · 275 · TA‑07 Originalgruppe bis Profil 306 sichern

- Die erneute Prüfung aller historischen Vergleichsserien und
  der ersten sechs vollständigen Profilgruppen bestätigt 60
  von 80 Kurven. SHA-256 der Zwischentabelle
  7deb1845231c2d33e399b6100f0edbf5a3def138fd9d81c026d0820eee8e1892.
- Das iPhone-Paket 306/9201 wurde aus den Originalkurven
  abgeleitet und alle sechs Pakete gegen die Tabelle geprüft.
  Profile 307 und 308 und abschließende Einzelkontrollen
  vor Interpretation erforderlich.

## 2026-12-27 08:35 · 276 · TA‑17 zweite Nachrechnung und Gruppenberichte

- Die Berichte machen pro Profil und Gruppe den Unterschied
  zwischen erster Reaktion, Nähe nach Pulsende und erneutem
  Verlassen sichtbar. Kennungen der drei binären Tests, Tage,
  Nenner und Einheiten in ACTUATION_RUN.md dokumentiert.
- Die zweite Implementierung summiert die Werte je Tag vor
  dem Runden und rekonstruiert aus den dimensionslosen
  Anteilen sämtliche Berichtsfelder ohne Import eines
  TA‑17-Moduls. Beide nutzen dieselbe belegte TA‑13-Eingabe.
- Vier zusätzliche Tests der Gruppenachse, getrennter
  Startfehler, der Kontrollrechnung und der Ablehnung
  verschiedener Eingänge bestanden. Nun 15 Tests. Nächster
  Schritt ist die Messung der fünf vollständigen Gruppen.

## 2026-12-27 08:40 · 277 · Neue TA‑17-Ausgabeordner vor der ersten Speicherung anlegen

- Bei der ersten Speicherung nach Auslesen der Hauptgruppe
  fehlte der übergeordnete Ordner. Der atomare Schreibvorgang
  brach vor Erstellung der ersten Datei ab. Keine Datensätze
  veröffentlicht. Die Quellkurven blieben unverändert.
- `save` erzeugt das benötigte Verzeichnis nur bei `--write`.
  Der neue Test prüft leere Verzeichnisse, spätere
  Kontrolllesung und Zurückweisen abweichender Inhalte.
  12 Tests der Tageswerte bestanden. Vollständiger Neustart
  des Auslesens mit aktualisierter Prüfsumme.

## 2026-12-27 08:42 · 278 · Pilotfall mit gespeichertem späterem Programmstand wiederholen

- Die vom ursprünglichen Messordner unabhängige Neuberechnung
  001/101/Anstieg/fest mit dem Release aus f5d3dd7e bestätigt
  die Originalkurve 78a3af39… über 2.304 Takte und alle
  Felder der Fallauswertung. Ablauf und vollständige
  Fingerabdrücke in Results/Pilot/README.md nachgetragen.
- Eine frische Einzelrechnung neben der früheren Prüfung
  von 40 gespeicherten Fällen. Keine zusätzlichen
  Beobachtungen, keine Veränderung des Referenzprogramms.

## 2026-12-27 08:46 · 279 · TA‑16 im iPhone-Vergleich sichtbar machen

- `FactorClock` verwendet dieselbe Definition von Richtung,
  Nenner und Messfenster wie bisher. Die Karte trennt
  „Grenze“, „offen“, „fix“ und ungültige Daten. Ein eigener
  Hinweis erklärt die unzugängliche Schwelle. Messplan,
  Regler und Gerätepfad sind davon unabhängig.
- Alle 27 ausgewählten portablen Tests in sieben Gruppen
  bestanden. Die Fälle 305/9201 und 003/4101 reproduzieren
  die ausgeschlossene Schwelle bzw. 13 Stunden bis zum
  Treffer. Alle 21 Szenarien und die beiden benachbarten
  Seiten der Skalen geprüft. Ein erster Build wurde wegen
  einer gleichzeitigen Textänderung verworfen und wiederholt.
- Typprüfung für 167 gemeinsame Dateien und 55 Testdateien
  ohne Paketflag bestanden. Neuer 320-Punkte-Hosttest bleibt
  mangels Apple-SDK offen. Die letzte Formulierung der
  Frage in der Beispielauswahl wird mit der folgenden
  Swift-Prüfung erneut abgedeckt.

## 2026-12-27 08:48 · 280 · TA‑17 gegenläufige Anzeichen am ersten Tag

- Die Tagesrechnung und unabhängige Kontrolle der Hauptgruppe
  bestätigen 960 Kurven, 4.608 gepaarte Tage und 528 Zeilen.
  Erster Entwurf bei steigendem Bedarf 29 von 32 Faktortreffern
  gegen die parallele Kontrolle, Wechselfilter 2 von 32.
  Beide überschreiten die Mengenschwelle in 30 von 32 Fällen.
  Beim Filter liegt nur ein Treffer in beiden Kategorien.
- Einen Tag nach vorübergehendem Minderbedarf mit Wechselfilter
  30 von 32 Mengen innerhalb des Kontrollbereichs, 11 von 32
  mit in der Folge dauerhaft kleinem CGM-Abstand.
  Unter 70 mg/dl 48 von 9.216 statt 16 von 9.216 Messwerten
  gegenüber derselben stabilen Welt. Keine therapeutische
  Interpretation und kein Vergleich mit unvollständigem Trio.
- Siehe Results/TA17/README.md. Die unabhängige Kontrolle der
  vier weiteren Gruppen folgt getrennt.

## 2026-12-27 08:51 · 281 · TA‑17 über beide Modellfamilien gegenprüfen

- Die vier weiteren Gruppen sind aus Rohdaten und aus den
  Anteilen separat bestätigt. Zusammen mit der Hauptgruppe
  2.080 feste Kurven, 9.984 Tagespaare und 3.232
  geprüfte Berichtszeilen in 25 Tabellen.
- Beim Wechselfilter tritt der Mengenausschlag bei Anstieg
  in jeder Gruppe häufiger auf als der Faktorausschlag,
  bei Abfall in den ersten drei Hovorka-Gruppen seltener.
  Im Fall 404/9302 mit Mahlzeitengedächtnis heben sich
  Beiträge teilweise auf. Der Grenzwert wird allein mit der
  Rate erreicht und bei der Gesamtsumme verfehlt.
- Jede weitere Messung mit Trio setzt die entsprechende
  vollständige TA‑13-Stufe voraus. Befehle und Einheiten in
  Study/ACTUATION_RUN.md. Keine Neuabstimmung des Reglers.

## 2026-12-27 08:53 · 282 · Prüfbeleg durch beide Warteschlangen bis zum APS binden

- Ein später Geräteabruf und eine in Combine verzögerte
  APS-Benachrichtigung konnten bisher eine neuere Messung
  derselben Signalphase beanspruchen. Der von der Annahme
  bis zum APS durchgereichte Beleg identifiziert nun sowohl
  die Sitzung als auch den einzelnen Takt. Einmalige
  Beanspruchung vor der Geräteabfrage, erneute Prüfung im APS.
- Der Startseitenzug ist nur ein Hinweis. Der manuelle
  Basalstatus löst keinen Takt mehr aus. Der bisherige
  ungebundene Heartbeat und der zusätzliche Loop-Aufruf
  wurden entfernt. Keine reale Abgabe oder Profiländerung.
- Die Quellprüfung von 963 Swift-Dateien, die Identitätsprüfung
  und zwölf Python-Tests bestanden. Nach Korrektur von vier
  mutierenden Ausdrücken in Swift-Testmakros bestehen alle 38
  portablen Tests der sieben ausgewählten Gruppen. Getrennte
  Sitzungen, derselbe frühere Takt, verschiedene Instanzen,
  100 konkurrierende Sensoraufnahmen, Abrufe und Antworten
  jeweils geprüft. iOS-Testhost und echte Funkstrecke offen.

## 2026-12-27 08:58 · 283 · Referenztabellen und die iPhone-Daten ohne Rohcache prüfen

- `reference_index.py` unterscheidet ausstehende,
  teilweise und endgültige Reihen. Die erste Prüfung las
  620 gespeicherte Fälle aus zwölf geplanten Gruppen und
  rekonstruierte die Anzeigen in 42 Paketen mit 420 Fällen.
  Externe Reize passen zu den zugeordneten Vergleichsreihen.
- Fünf Tests insbesondere für vertauschte Fälle, unvollständige
  Profile, geänderte Gerätepakete und frühzeitigen Abschluss
  bestanden. Die Übersicht prüft auch den Nenner 1.856
  Referenzverläufe und 1.016 geplante iPhone-Projektionen.
- Bei vollständigem Stand `--strict`, danach einmalig
  `--seal`. Erst dann die JSON-Übersicht sichern. Die
  Einzelwiederholung der Rohkurven bleibt davon getrennt.

## 2026-12-27 08:59 · 284 · TA‑14 reservierte Testreihe nach gesicherter Regelwahl

- Release df48d171…, ohne Zwischenspeicher alle 576
  festgelegten Testaufgaben berechnet. 1.728 Fallpaare
  bei drei Reglern und vier Abläufen je Kombination.
  Insgesamt 6.912 Kurven. Die Nachprüfung aus test.csv
  und test-links.csv hat alle Paare bestätigt.
- Die 16 Szenarien und die neuen externen Reizfolgen
  betreffen sechs bereits zur Entwicklung verwendete
  Modellprofile. Keine neuen unabhängigen Personen.
  Alle Ergebnisse der Schwellenwahl sind unverändert.
- Ergänzend die vier vorab festgelegten Vergleiche je
  Regler und Modellfamilie auswerten. Die Nachrechnung
  der fünf früheren Gruppen ist ebenfalls gestartet.

## 2026-12-27 09:06 · 285 · TA-14 – Ergebnis der reservierten Terminwahl

- 6.912 Vergleichspaare, 408 Gruppen und 306 Profilmittel aus den
  vier Terminplänen geschrieben und mit einer erneuten Auswertung
  vollständig abgeglichen. Die Schwelle blieb unverändert.
- Die reine Zehn-Minuten-Prüfung spart 7.424 von 8.640 Angeboten
  ohne geänderte Kurve. Die gelernte Auswahl unterscheidet sich
  bei keinem der 1.728 Fälle von der einfachen Erstauslassung.
  Aus 1.013 Eingriffen werden 851. Der strenge Vergleich der
  277 Auslassungen ergibt 46 günstige und 175 ungünstige Fälle.
- Keine Evidenz für zuverlässige individuelle Entlastung aus
  der gelernten Terminwahl. Die Wiederholungen mit TA-12 und
  die getrennten vollständigen Vergleiche mit Trio folgen.

## 2026-12-27 09:07 · 286 · TA-01 – erste Referenzwerte für geänderte Prüfkriterien

- Beide Durchläufe zu Profil 003 mit 6101 und 6102 sind
  vollständig. Vier direkte Kontrollen stimmen auf 1.363.162
  Bytes mit dem gemeinsamen Ablauf überein. Acht von 64
  Fällen mit strenger und großzügiger Tagesregel gesichert.
- Die Serie wird fortgesetzt. Kein Vergleich vor dem Abschluss
  der acht Profile und dem Abgleich der späteren Kontrollen.

## 2026-12-27 09:09 · 287 · TA-18 – gleiche Gelegenheit für beide Seiten

- Ergänzungsplan vor der neuen Messung festgelegt. Eine
  Terminregel kann auch bei Trio v1.1.0 Arbeit vermeiden.
  Identische Vorlaufbedingungen sollen diesen Anteil vom
  Reglerunterschied trennen.
- Für die künstliche normale Tagesregel die Bedingungen für
  eine unumgängliche Änderung einschließlich Ausfallrisiko
  hergeleitet. Technische Zusage nur über diese Modellregel.
- Als Nächstes getrennte Berechnungen und Überprüfung aller
  Tagespräfixe. Keine neue Wirksamkeits- oder Sicherheitsgrenze.

## 2026-12-27 09:12 · 288 · TA-18 – Endzustände unabhängig bestimmen

- Vorwärtsrechnung aus Präfixzählern und getrennte
  Rückwärtsrechnung über erreichbare Anzahlen gültiger Werte.
  Zwei Bits je Fünf-Minuten-Klasse genügen für den Tagesbeleg.
- Sechs Tests bestanden. 210.600 Kombinationen aus Zählständen
  nahe den Schranken und vollständig aufgezählten Restfolgen
  von null bis drei Messungen einschließlich Ausfällen stimmen
  überein. Grenzwertgleichheit, Sperre und Zeitrichtung geprüft.
- Noch keine Aussagen über die Häufigkeit im Vergleich.
  Als Nächstes Uhr und Prüfsummen an die vollständigen
  Tagesverläufe und die frühere Richtungsprüfung binden.

## 2026-12-27 09:14 · 289 · TA-18 – Tagesbelege an frühere Prüfungen binden

- Aufnahme aus den Vollverläufen mit Rohprüfsumme, Abgleich
  der fünf wirksamen Tagesentscheidungen und erneute Rechnung
  aus den Messklassen allein vorbereitet. Die überlappenden
  frühen und späten Prüfungen müssen mit TA-09b übereinstimmen.
- Probelauf für alle vorgesehenen internen Regler in allen
  fünf Gruppen einschließlich beider Startbedingungen im
  Versuchsplan. Drei weitere Tests für Sperre, abweichende
  Klassedaten und eine manipulierte frühere Maske bestanden.
- Nun die vollständigen internen Reihen erzeugen und
  ausschließlich aus den gespeicherten Klassen wiederholen.

## 2026-12-27 09:15 · 290 · iPhone – Dauer und Restzeit jedes Prüfschritts

- Der integrierte Geräteprüfstand unterscheidet Messalter,
  Wartezeit bis zur Abfrage, Treiberantwort und Wartezeit bis
  zum APS-Eingang. Die Übersicht behält nur den letzten und
  den knappsten vollständigen Takt. Abbruch erhält die Diagnose,
  bewusstes Beenden löscht sie. Keine Weitergabe an die Pumpe.
- Alle 7.381 ganzzahligen Kombinationen aus Alter und Latenz
  im Prüfraster sowie Bruchteile, Rücksprünge und Ablauf geprüft.
  32 portable Tests in sechs Gruppen und 12 Isolationsprüfungen
  bestanden. 168 gemeinsame Dateien und 56 Testdateien auch
  ohne das Swift-Paketflag typgeprüft.
- Apple-spezifische Darstellung mit 320 Punkten Breite als
  Test ergänzt und geparst. Keine Ausführung im iOS-Simulator
  oder auf einem iPhone möglich. Für den Geräteversuch weiter
  strikt die Bedingungen in Research/BENCH.md beachten.

## 2026-12-27 09:17 · 291 · TA-18 – Terminauswahl und Reglervergleich trennen

- Bei neun Fristen dieselbe verlustfreie Terminwahl auf
  beiden Seiten. Berichtet werden Termine, leere Prüfungen,
  tatsächliche Änderungen und die Schnittmenge der Fälle mit
  beiderlei Entlastung und erfüllten Glukosebedingungen.
- Vier zusätzliche Tests zu exakter Zerlegung, Grenzfrist,
  Paarung und einem einzelnen ungünstigen Fünfminutenwert
  bestanden. Die Sperre kann einen scheinbaren Vorteil beim
  Vergleich mit fünf festen Referenzterminen aufheben.
- Ausführungsanleitung und Datenwörterbuch ergänzt. Die
  Messreihen werden zuerst mit den 2.080 internen Kurven
  vervollständigt. Noch kein Vergleich mit der Referenz.

## 2026-12-27 09:21 · 292 · TA-14 – Wiederholung mit 003 bis 010

- 480 Fälle mit je vier vollständigen Abläufen geprüft.
  Die Zuordnung zu den früheren TA-12-Ergebnissen stimmt.
  Nach dem Schreiben alle drei Analysetabellen reproduziert.
- Die Zehn-Minuten-Regel belässt 60 von 2.400 Angeboten.
  Bei 25 zusätzlichen Auslassungen bleiben 33 Angebote,
  23 statt 50 Änderungen und weniger mittlere CGM-Zielzeit
  bei allen drei Reglern. Keine der 22 Einsparungen pro
  Fall erfüllt alle sechs Tage lang die Summenkriterien.
- Das ist die Gegenprobe innerhalb der adaptiven Regler.
  Wiederholungen für Hovorka und der separate Vergleich
  mit der vollständigen Referenz folgen.

## 2026-12-27 09:22 · 293 · TA-18 – Vorlauf kann die Rangfolge umkehren

- Für 003–010 je 289 Zeitpunkte an 4.800 Tagen aus
  Rohverläufen geprüft und aus den abgelegten Klassen
  reproduziert. 3.200 Übereinstimmungen mit TA-09b.
- In der ersten Fassung mit Lernen 20 statt 32 Änderungen
  auf 160 Aufgaben. Mit 15 Minuten Vorlauf 782 statt 772
  Angebote, mit zehn Minuten 23 statt 47. Davon erfüllen
  zwölf Fälle gleichzeitig beide Entlastungsziele und die
  zusätzlichen Bedingungen. Vergleich mit abgeschaltetem
  Lernen, keine Aussage zum Original.
- Nachträgliche Folgerung für vollständige Tage dokumentiert
  und über alle 53 möglichen Paare geprüft. Ab 15 Minuten
  schließen die Modellregeln weniger Angebote zusammen mit
  weniger Änderungen aus. Weitere Gruppen getrennt prüfen.

## 2026-12-27 09:25 · 294 · TA-18 – alle internen Uhren im Gegenvergleich

- Die vier Hovorka-Gruppen aus den vollständigen Rohkurven
  abgeleitet und die Auswertung zweimal aus dem archivierten
  Stand reproduziert. Zusammen mit 003–010 nun 3.005.600
  übereinstimmende Präfixe und 6.400 Kontrollen gegen TA-09b.
- Von 1.000 ausgeführten Änderungen stehen zehn Minuten
  vorher 963 fest. Bei mindestens 15 Minuten Vorlauf in allen
  1.188 Vergleichszeilen keine gleichzeitige Einsparung von
  Angeboten und Änderungen. Gleiche Versuche mehrfach geprüft.
- Die iPhone-Ansicht wird am Beispiel 006/4102 geprüft.
  Nach Abschluss jeder unveränderten Gruppe die symmetrische
  Terminwahl gegenüber Trio v1.1.0 ergänzen.

## 2026-12-27 09:27 · 295 · TA-19 – Sensitivität gegenüber Profilgewichten

- Ergänzende Prüfung auf den vier Gruppen mit je acht
  Modellprofilen festgelegt. Die ursprünglichen Intervalle
  erneut aus den Einzelfällen bestimmen und mit allen
  16.777.216 geordneten Profilziehungen vergleichen.
- Die 14 Bedingungen sollen bei jeder Ziehung dieselben
  Profilgewichte erhalten. Zusätzlich jedes Profil einmal
  weglassen. Die primäre Bewertung bleibt unberührt.
- Kontrollen bereits bekannt. Hauptreferenz für 003–010
  noch unvollständig. Erst das eigenständige Prüfprogramm
  umsetzen und an kleinen vollständigen Mengen testen.

## 2026-12-27 09:29 · 296 · TA-14 – Bestätigung der einfachen Vergleichsregel auf 101 bis 108

- Alle 960 Abläufe über 240 Fälle gegen TA-12 und die
  ursprüngliche Tagesprüfung verifiziert. Gruppenanalysen
  aus den veröffentlichten Zahlen zweimal identisch erzeugt.
- Die gelernte Regel lässt wiederum alle 39 Gelegenheiten
  aus. Ausgangspunkt sind
  1.200 Termine, nach Prüfung der Erreichbarkeit 203 mit
  185 Änderungen, nach Auslassung 169 mit 143 Änderungen.
- Zwei der drei Mittelwertvergleiche erfüllen die Bedingungen.
  26 von 39 Auslassungen sind im Einzelfall ungünstig.
  Weitere Gruppen und Originalvergleiche bleiben getrennt.

## 2026-12-27 09:29 · 297 · TA-19 – kombinatorische Häufigkeiten vollständig geprüft

- Zwei unabhängige Berechnungen ergeben für acht Profile
  dieselben 6.435 Gewichtsvektoren und 16.777.216 geordneten
  Ziehungen. Endpunkte bleiben vor der Perzentilbildung
  ganzzahlige Summen, die Interpolation ist rational.
- Fünf Tests bestanden. Bis zu fünf Profilen jede geordnete
  Stichprobe direkt aufgezählt, für vier Profile die linearen
  Perzentile und den gemeinsamen Vergleich geprüft, auch auf
  Grenzgleichheit und unsinnige Frequenzen getestet.
- Die Prüfung der eigentlichen Falltabellen und der Bezug zu
  den ursprünglichen Ergebnisdateien werden getrennt ergänzt.

## 2026-12-27 09:30 · 298 · TA-11 – Originalreferenz bei unterschiedlichem Profilstart

- Für 401 beide Startbedingungen 9301 und 9302 vollständig.
  15.236 und 14.948 tatsächliche Referenzaufrufe, die
  beiden Kontrollgruppen unverändert nachgeprüft.
- Die ersten 20 von 80 Fällen als Teilstand gesichert.
  Zwei iPhone-Pakete mit zehn Verläufen je Startbedingung
  aus den vollständigen Verläufen erzeugt und zusätzlich
  gegen die veröffentlichte Falltabelle geprüft.
- Weitere Profile separat fortsetzen. Nach Abschluss der
  Gruppe einschließlich der beiden direkten Nachprüfungen
  folgen die vorgesehenen Vergleiche.

## 2026-12-27 09:32 · 299 · TA-04 – ergänzende Kontrolle des ersten Entwurfs

- Bei der unabhängigen Nachrechnung für TA-19 fiel auf,
  dass auf 201–208 die Läufe der ersten Fassung mit und
  ohne Lernen vorlagen, aber noch kein eigener Vergleich
  dieses Paars. Die fehlenden 549 Schätzungen mit dem
  ursprünglichen Programm nachgetragen.
- 12 von 14 Punktkriterien erfüllt. Bei Anstieg beide
  Zeiten unter 70 erhöht. Alle 14 Mittel, Grenzen und
  Urteile wurden unabhängig aus den Fällen reproduziert.
- Explorative Ergänzung nach Kenntnis der übrigen Daten.
  Keine Änderung der Auswahl, der anderen Vergleiche oder
  der eingefrorenen Hauptkriterien.

## 2026-12-27 09:34 · 300 · TA-14 – Ergebnis der Wiederholung auf 201 bis 208

- Alle 480 Verläufe in den früheren Terminplänen bestätigt.
  Zwei identische Auswertungen für 120 vollständige Fälle.
- 61 auf 50 Änderungen und 74 auf 63 Angebote durch die
  Erstauslassung. Bei allen drei Reglern sinkt sowohl die
  mittlere Zeit unter 70 als auch die mittlere Zielzeit.
  Eine neutrale und neun ungünstige Auslassungen.
- Die Folgereihen 301–308 und 401–404 stehen noch aus.
  Keine Auslassung wird in der Geräteanbindung verwendet.

## 2026-12-27 09:34 · 301 · TA-19 – eigenständige Rekonstruktion aus den Falltabellen

- Separate Fallwahl ohne Import der ursprünglichen
  Auswertung. Kontrollen für Reizfolge, Abdeckung,
  Tageswerte und Zählstände. Alle 14 Schwellen, Punktwerte
  und Intervallgrenzen müssen gegen beide historischen
  Berichtsformate stimmen.
- Fünf weitere Tests und Probelauf an allen 18 internen
  Paaren erfolgreich, einschließlich der ergänzten Kontrolle
  auf 201–208. Kein lokaler Swift- oder Rohdatenstand nötig.
- Jetzt Berichte der vollständigen Neugewichtung erzeugen und
  erneut prüfen. Keine Vermischung mit der ursprünglichen
  Entscheidung oder den noch laufenden Referenzgruppen.

## 2026-12-27 09:36 · 302 · TA-19 – Vollzählung und Auslassungen aller internen Vergleiche

- In 18 Vergleichen die früheren 252 Bedingungen und alle
  Intervallgrenzen der 10.000 Ziehungen unabhängig bestätigt.
  Alle Tabellen durch erneute Berechnung identisch erhalten.
- Auf 003–010 mit Lernen gegen ohne Lernen gelten die 14
  Punktaussagen nach Entfernen von 006 oder 009 nicht mehr
  gemeinsam. 5.697.602 der 16.777.216 Neugewichtungen
  erfüllen hier gemeinsam alle 14 Bedingungen.
- Bei 301–308 zeigen zwei Zielzeitintervalle bei Vollzählung
  einen kleinen Nachteil statt einer offenen Grenze. Der
  Grund ist mit den fünf Gleichständen direkt prüfbar.
  Originalurteil unverändert. Später gleiche Gegenrechnung
  für die vollständigen Trio-Datensätze.

## 2026-12-27 09:37 · 303 · TA-14 – 301 bis 308 mit und ohne Mahlzeitengedächtnis

- 320 Verläufe unter vier Terminregeln und zwei Reglern
  vollständig an die frühere Terminmatrix angebunden.
  Fallpaare und Berichte durch Wiederholung bestätigt.
- 65 auf 45 Änderungen bei Verlust mittlerer Zielzeit in
  beiden Verfahren. Unter 54 mit Mahlzeitengedächtnis
  in CGM und Modellplasma mehr Tiefzeit. Zehn von elf
  Auslassungen bei eintägigen Änderungen ungünstig.
- Noch die Ausgangsabweichungen 401 bis 404 prüfen und
  die Vergleiche mit der jeweiligen Originalgruppe ergänzen.

## 2026-12-27 09:42 · 304 · Wiederholbare Prüfung der veröffentlichten Zahlen

- Recherche und Auswertung ohne App, Netzwerk oder lokale
  Rohdaten ermöglicht. Der neue Prüflauf kontrolliert
  Referenzinventar, manifeste Ausgaben, zusammengehörige
  JSON- und CSV-Berichte sowie den unveränderten Datenstand.
- Frische Kopie von 36b6b105c mit dem Prüfprogramm.
  665 Dateien, 314 Ausgaben in 79 Manifesten, 44 App-Pakete,
  alle vier internen Neugewichtungsreihen und 31 gepaarte
  Berichte mit 17.657 Kennzahlen bestätigt. Fünf Tests zur
  Vollständigkeit und Erkennung abweichender Daten bestanden.
- Die Simulationen selbst wurden dabei nicht wiederholt.
  Erst nach Fertigstellung aller Gruppen den Referenzindex
  und danach den vollständigen Ergebnisindex erstellen.

## 2026-12-27 09:42 · 305 · TA-14 – 401 bis 404 und Bilanz der Wiederholungen

- Alle 120 Fälle mit je vier Abläufen aus der Gruppe mit
  Startabweichungen gegen die früheren Terminpläne geprüft.
  Die Auswertung einschließlich beider Startbedingungen
  aus den abgespeicherten Messreihen reproduziert.
- In den 1.040 Wiederholungsfällen bleibt die Auslasswahl
  stets gleich der einfachen ersten Gelegenheit. Insgesamt
  461 auf 347 Änderungen. Von 117 Auslassungen sind nur
  15 günstig und 91 ungünstig. Gruppen getrennt erhalten.
- Der experimentelle Aufschub bleibt auf die Simulation
  begrenzt. Je vollständiger Gruppe die Vergleiche mit
  dem anderen Regler und täglichem Trio ergänzen.

## 2026-12-27 09:43 · 306 · iPhone – Vorlauf gemeinsam umschalten

- In der bestehenden Terminkarte alle neun Fristen für
  geeignete tägliche Modellvergleiche ergänzt. Beide Seiten
  zeigen Angebote, Änderungen und die erste Gewissheit je
  Prüftag. Keine zweite Simulation und kein Zugang zu
  Gerätezeit oder externen Mitteilungen.
- Ein Formatierer entfernte Klammern um den allgemeinen
  Fehlertyp in vier Tests. Die Tests erwarten jetzt explizit
  den richtigen Fehler. 16 Tests in fünf Gruppen bestanden,
  einschließlich 35.000 Restfolgen und 006/4102 mit Wechsel
  der Angebotsrangfolge zwischen 15 und zehn Minuten.
- Identitäts- und Isolationsprüfung sowie zwölf Hilfstests
  bestanden. Die neue Ansicht und der Test mit 320 und 393
  Punkten Breite sind geparst. Keine Ausführung im iOS-SDK.
  Die zusätzliche Typprüfung ohne Paketflag läuft.

## 2026-12-27 09:50 · 307 · TA‑07 sieben Referenzprofile vollständig

- Die Kontroll- und Serienprüfung liefert jetzt 70 von 80 Kurven,
  bis einschließlich 307/9201. SHA-256 der Zwischentabelle
  cc5a300fafd8dde0ceb5361712f957cefd2ff60b48a201fce79f93140062a4c2.
- Alle sieben iPhone-Pakete gegen die Tabelle geprüft. Die letzte
  Gruppe und die abschließenden Einzelprüfungen stehen noch aus.
  Keine Auswertung eines Ausschnitts.
- Die Typprüfung nach Stand 306 ist abgeschlossen. 169 gemeinsame
  Quellen und 57 portable Testdateien ohne Paketflag bestanden.
  Dies schließt SwiftUI und Treiber aus.

## 2026-12-27 09:56 · 308 · Wegweiser zu den Versuchen und Prüfung lokaler Links

- Die Einstiegspunkte verweisen jetzt auf Research/ATLAS.md.
  Alle 19 Versuche, zwölf geplante Originalgruppen, Vergleiche,
  unterschiedliche Zeitmaße, Prüfangebote und modellierte
  Eingriffe sind mit Plänen, Daten und Programmteilen verbunden.
- Der lokale Prüfer findet 820 gültige Inline-Verweise in 88
  Markdown-Dateien im Arbeitsbaum einschließlich der parallel
  ergänzten Beschreibung der Geräteansicht. Er prüft einfache
  lokale Links und die verwendeten Abschnittsanker ohne Netz.
  14 Hilfstests bestanden, darunter zwei für die Linkprüfung.
- Die Schreibweise der Abschnitte bei künftigen Erweiterungen
  prüfen. Die Haupttabelle bleibt bis zum Abschluss der
  Originalgruppe von der Auswertung ausgeschlossen.

## 2026-12-27 09:57 · 309 · iPhone zeigt die laufende Frist und den ausgebliebenen Schritt

- Die bestehende Sekundenansicht liest Phase und technischen
  Zeitrest atomar. Vor der ersten Messung und bei späterer
  Funkstille gilt die verankerte Frist. Danach zeigt die App
  die kürzere Restzeit in Warteschlange, Treiberaufruf und APS.
  Der erste verpasste Abschnitt bleibt zur Fehlersuche sichtbar.
  Keine zusätzliche Abfrage eines Geräts und kein Export.
- Die lokalen Signalfolgen zeigen dieselbe Zeitrechnung. Ein
  Zeitstempel außerhalb des Rasters bleibt vom zeitbedingten
  Abbruch getrennt. Das Prüfen der lokalen Ansicht liest nur
  eine Kopie. Bestehende Signale und Zeitgrenzen sind unverändert.
- 37 Swift-Tests in sieben Gruppen bestanden. Darin 5.551
  zulässige Zeitpaare an allen drei Abschnitten und 8.281
  Rasterkombinationen. Identität, Isolation und 14 Hilfstests
  bestanden. Geänderte SwiftUI- und Rendertestdateien geparst,
  unter Linux kein iOS-SDK. Zusätzliche Typprüfung läuft.

## 2026-12-27 10:02 · 310 · TA‑01 zweite vollständige Gruppe für veränderte Prüfkriterien

- Die vier historischen Kontrollen sind bytegenau bestätigt.
  16 von 64 Fällen mit beiden Tagesregeln einschließlich 004/6102
  sichern. SHA-256 der Zwischentabelle
  e7eab36f780c23dec08fc23acd8991dac3b1be61be3b820a1c75bdb58c3a9459.
  Weiterhin keine Auswertung der Teilgruppe.
- Zur Geräteansicht aus Stand 309 wurden 169 gemeinsame Quellen
  und 58 portable Tests auch ohne Paketflag typgeprüft. Kein
  Apple-SDK. Für die App entsteht jetzt ein Gruppenvergleich,
  der nur vollständige Referenzgruppen ausgeben darf.

## 2026-12-27 10:08 · 311 · TA‑03 zweite vollständige Referenzgruppe

- Die Originalserie umfasst jetzt 40 von 160 Fällen, beide
  Startwerte von 101 und 102. Die 40 historischen Kontrollläufe
  der Ausführung mit gemeinsamer Vorgeschichte wurden nochmals
  bestätigt. SHA-256 der Zwischentabelle
  9cf04087bba1056c0201d7ea21325d4a5db60ddad8d32f3a78b09cdb769262f2.
- Zwei weitere iPhone-Pakete erzeugt und vier gegen die Tabelle
  geprüft. Keine Interpretation bis zum vollständigen Abschluss.
- Alle 320 direkten TA-01-Hauptläufe sind ohne Fehler beendet.
  Den wartenden alten Serienstart nach dem letzten Lauf beendet,
  damit die separat kontrollierten Pläne getrennt bleiben.
  Die 96 direkt berechneten Modellvarianten verwenden dieselbe
  historische Binärdatei. Abschlussprüfung der 320 Verläufe läuft.

## 2026-12-27 10:11 · 312 · TA‑01 vollständiger Vergleich mit Trio 1.1.0

- Die 320 neu aus den Rohkurven bewerteten Originalfälle ergeben
  die exakte Exporttabelle mit SHA-256
  eb6b46c9f21d0f102c2d5b676ca045a1b35ab09f5e618e35b89f17f2269ae8ee.
  Alle Zwischenstände und 320 Reizpaare bestätigt. Keine Fallbacks
  oder Wartezustände im Auswertungsfenster. Je 549 Kennzahlen für
  den ursprünglichen Vergleich und zwei explorative Wiederholungen.
- 12/14 Punktschätzungen, 7/14 Intervalle in der gewünschten
  Richtung. Bei täglicher Prüfung 5 statt 8 Änderungen bei +25 %
  und 6 statt 9 bei −25 %. Beim Abfall beide TIR-Kriterien verfehlt
  (−0,275 Punkte fest, −0,148 täglich). Unter 70 und 54 keine
  mittlere Zunahme bei den dauerhaften Änderungen. In keiner der
  32 Profil-Startwert-Kombinationen weniger Änderungen in beiden
  Richtungen. Die beiden Intervalle für Änderungen enthalten null.
- Nach nur einem Tag Mehrbedarf 7 statt 4 Änderungen. Am Folgetag
  bei festem Profil +0,054 Punkte unter 70. Nach einem Tag
  Minderbedarf am Folgetag −3,722 Punkte TIR. Die späteren
  Varianten ohne Neuauswahl ebenfalls 12/14 Punktkriterien.
- 831 lokale Dokumentationsverweise geprüft. Die iPhone-Pakete
  und die vorher festgelegten Zusatzprüfungen folgen getrennt.

## 2026-12-27 10:14 · 313 · TA‑01 vollständige 32 iPhone-Pakete

- Die vier Pakete für Profil 010 vervollständigen die
  Hauptgruppe. Alle 32 Pakete mit 320 Referenzprojektionen
  aus den gesicherten Originalkurven erzeugt und vollständig
  gegen Rohverläufe, Prüfsummen und Tabelle geprüft.
- Die Dateien enthalten ausschließlich synthetische Ergebnisse.
  Die Gruppenansicht wird getrennt weiter getestet. Die
  320 Originalverläufe für die unabhängige zeitliche Prüfung
  aus TA-13 sind ebenfalls ausgelesen.

## 2026-12-27 10:14 · 314 · TA‑10c Wechselmodell und Original bei 320 gemeinsamen Fällen

- Die beiden Varianten erreichen je 10 von 14 Punkten und
  6 von 14 Intervallen. Der Anstieg kostet Zeit unter 70 mg/dl
  (+0,024 Punkte fest und +0,011 täglich), der Abfall Zeit im
  Zielbereich. Zusätzlich bei Mehrbedarf ein Warnsignal im
  Modellplasma. Der Filter ohne Gedächtnis braucht nach dem
  eintägigen Abfall im begrenzten Mittel 39,34 gegenüber 16,94
  Stunden für das erste Rückkehrfenster.
- Sieben Vergleichsdateien gegen das Manifest geprüft und
  die Original-Nachwirkungen aus den Rohkurven neu berechnet.
  Explorative Wiederholung, keine geänderte Auswahl. Die
  weiteren Originalgruppen folgen nach vollständiger Prüfung.

## 2026-12-27 10:15 · 315 · TA‑19 Gewichte aller acht Profile im Hauptvergleich

- Die fünf vollständigen Vergleiche mit Trio liefern 70
  Einzelentscheidungen. Die exakten und die ursprünglichen
  Intervallurteile stimmen für alle überein. Alle 14
  Punktschätzungen erfüllen sich beim ersten Entwurf in
  2.312.634 der 16.777.216 geordneten Ziehungen. Sensitivität
  der ausgewählten Profile, keine klinische Wahrscheinlichkeit.
- Nur beim Auslassen von Profil 004 würden 14/14 erreicht.
  Ohne Profil 009 wären es 10/14. Keine Änderung der Kohorte.
  Erzeugen und unabhängiges erneutes Prüfen bestanden. Die
  weiteren vollständigen Acht-Profil-Gruppen folgen.

## 2026-12-27 10:16 · 316 · TA‑13 Zeit bis zur anhaltenden Annäherung gegenüber Trio

- Die 320 Originalverläufe der Hauptgruppe sind vollständig
  verarbeitet. Acht Ergebnistabellen und die Eingaben nach
  Berechnung erneut geprüft. Bei festem Profil liegen beide
  dauerhaften Änderungen bei allen 32 Paaren im Mittel näher
  am eigenen ungestörten Vergleichsverlauf als bei Trio.
- Beim Abfall trotzdem nach 24 Stunden keine dauerhafte
  Annäherung in beiden Armen. Am Ende des sechsten Tages 26
  gegenüber 32 Fälle noch offen. Nach eintägigen Änderungen
  verlängert sich das Zeitmittel um 2,70 bzw. 4,77 Stunden.
  Beide Intervalle schließen einen Vorteil ein. Die
  Zeitkriterien und die Zielzeit bleiben getrennte Ergebnisse.
- Als Nächstes Rückmeldungen, Faktorgrenzen und die gemeinsamen
  Bedingungen mit Änderungen im selben Fall prüfen.

## 2026-12-27 10:17 · 317 · TA‑16 obere Autosens-Grenze im Hauptvergleich

- Die Originaltabellen wurden mit 1.280 Einzelnachweisen und
  80 Vergleichen kontrolliert. Beim Anstieg ist die relative
  Schwelle für Trio in 15 von 32 Fällen unerreichbar. Bei 17
  beidseitig erreichbaren Fällen treffen bis 24 Stunden
  15 statt 3. Beim Abfall steht die Grenze in keinem Fall
  im Weg. Keine nachträgliche Umwertung der offenen Fälle.
- Den Hinweis zur Vergleichbarkeit direkt zur Zeitmessung des
  Hauptberichts hinzugefügt. Im iPhone-Gruppenvergleich auch
  beidseitig erreichbare Fälle ausweisen.

## 2026-12-27 10:19 · 318 · TA‑12 Mindestzahl an Änderungen in der Hauptgruppe

- Die Ergebnisdateien für alle Verfahren der Hauptgruppe
  sind geschrieben und erneut berechnet. Beim ersten Entwurf
  gegenüber täglich geprüftem Trio sind die drei Sensorziele
  in 10/32 Anstiegen und 13/32 Abfällen mit keinem der 32
  zugelassenen Pläne gleichzeitig erreichbar.
- In vier bzw. drei Fällen gelingt das gemeinsame Ziel mit
  nachweisbar weniger Änderungen als die untere Trio-Grenze.
  Bei zusätzlichen Kriterien für Plasma, Rettungen und einzelne
  Tage verbleiben ein bzw. null Fälle. Keine Vorhersage des
  persönlichen Prüfaufwands. Die weiteren Gruppen folgen.

## 2026-12-27 10:20 · 319 · TA‑15 Vergleich der Entlastung im selben Fall

- Die Berechnung und erneute Prüfung über 960 Fälle in sechs
  Vergleichen sind abgeschlossen. Beim ersten Entwurf gegenüber
  Trio haben vier Paare beim Anstieg und drei beim Abfall
  weniger Änderungen bei mindestens erhaltenen Sensorzeiten.
  Ihre Schnittmenge ist leer. Trio löst nur in drei Paaren
  bei beiden dauerhaften Änderungen einen Eingriff aus.
- Auch die beiden vorübergehenden Änderungen und die stabile
  Kontrolle sind dokumentiert. Die Prüfung aller 32 möglichen
  Terminpläne im Nachhinein bleibt eine andere Fragestellung.

## 2026-12-27 10:22 · 320 · iPhone vergleicht vollständige Gruppen und öffnet Einzelfälle

- Im mittleren Trio-Tab sind Einzelfall, Gruppe und Geräte
  getrennt. Fünf feste Zuordnungen für 720 Fallpaare. Eine Gruppe
  startet nach bewusster Auswahl und prüft zunächst alle Archive.
  Pro Fall rechnet der neue Regler lokal. Bei Abbruch, falschem
  Profil oder fehlenden Paketen gibt es keine Teilergebnisse.
  Die Gruppenansicht merkt sich nur fertige Zähler im Speicher.
- 14 Kriterien ohne Rundung, Profilwahl, Reihenfolge nach
  Unterschied, beide niedrigen Bereiche, Rettungen, Reaktions-
  und Rückkehrzeiten, Fehlreaktionen und erreichbare Skalen.
  Das Öffnen eines Falls lädt die entsprechende Originalkurve.
- Ein Test nahm nach Hinzufügen von Profil 010 alphabetisch
  die falsche Datei. Nun wird explizit das untersuchte Paket
  ausgewählt und vor der gezielten Änderung geprüft. Ein durch
  die gleichzeitige Teständerung abgebrochener Build wurde
  wiederholt. Zwölf Tests in drei Gruppen bestanden. Der neue
  Teil für gemeinsame Faktorgrenzen und die vollständige
  Reproduktion laufen mit den optimierten Pakettests.
- 971 App-Quellen auf Befehlsgrenzen geprüft. Identität,
  14 Hilfstests und 858 lokale Verweise bestanden. SwiftUI und
  Rendertests geparst. Keine Ausführung im iOS-SDK. Später
  TRIOADAPT_COMPLETE_GROUPS=1 nach allen fünf Originalgruppen.

## 2026-12-27 10:28 · 321 · TA‑04 · Originalreferenz 207

- Die unveränderte Trio-Einzelrechnung für 207/9101 ergänzt
  zehn vollständige Acht-Tage-Verläufe. 70/80 Fälle aus den
  Rohdaten nachbewertet, gegen Reize und früheren Tabellenanfang
  geprüft. SHA-256 der Zwischenfassung
  990e2cbf0e68dd9e1e98329a2e567c4f1704a9873c080462fac03505d0a5d187.
- Das siebte iPhone-Paket wurde erzeugt. Alle sieben Pakete stimmen
  mit den gemessenen Tabellen überein. 208 bleibt offen.

## 2026-12-27 10:28 · 322 · TA‑18 · Gleiche Vorprüfung gegenüber Trio

- Alle 800 Tage mit täglich geprüftem Original der TA‑01-Gruppe
  bis zu jeder der 289 Zeitgrenzen ausgewertet, mit den Reglern
  gepaart und die Dateien nochmals geprüft. Für den ersten Entwurf
  20/28 Änderungen. Bei je 15 Minuten Vorlauf bleiben 782/776
  Termine, bei zehn Minuten 23/36. Die übrige Differenz zu 800
  ist überwiegend schon mit der Vorprüfung bei Trio erreichbar.
- 13/160 Fälle mit beiden strikten Reduktionen und erhaltenen
  CGM-Kriterien im täglichen Verlauf bei zehn Minuten. Elf mit
  zusätzlichen Schutzkriterien. Kein Maß für reale Beanspruchung.
  Ergebnis im Einstieg ergänzt. 863 lokale Verweise geprüft.

## 2026-12-27 10:29 · 323 · TA‑17 · Virtuelle Tagesmenge und Faktor bei Trio

- Die Originalkurven der Hauptgruppe mit festem Profil jeweils mit
  dem eigenen zeitgleichen stabilen Verlauf verglichen. Auch die
  unabhängige Neuberechnung aus den Rohdaten ist bestanden.
- Anstieg binnen eines Tages mit Faktortreffer in 29/7, passender
  Tagesmenge in 30/26 Fällen für ersten Entwurf / Trio. Nur 5/0
  erreichen die dauerhafte CGM-Nähe. Bei Minderbedarf 31/16,
  31/29 und 0/0. Alle Nenner 32. Die ursprüngliche Uhr in TA‑01
  mit eigenem Vorwert bleibt unverändert.

## 2026-12-27 10:29 · 324 · TA‑14 · Gesamtsystem gegenüber täglichem Trio

- Die drei festgelegten Verfahren mit Terminwahl gegen die
  tägliche Originalrechnung der TA‑01-Gruppe ausgewertet und
  nochmals geprüft. Erster Entwurf 9/28 Änderungen, 10/800
  Angebote. Bereits die reine Schranke lässt bei Trio 36 übrig.
- 18/160 Fälle mit weniger Änderungen, elf davon erfüllen alle
  zusätzlichen Sechs-Tage-Bedingungen. Der dauerhafte Anstieg
  besteht im Mittel. Dauerhafter Abfall und beide kurzen Wechsel
  verfehlen die Zielzeit. Kein Gesamterfolg der drei Systeme.

## 2026-12-27 10:30 · 325 · TA‑05 · Zwei gegen fünf Termine im früheren Modell

- Die Kombination mit zwei Prüfungen explorativ gegen die
  tägliche Originalrechnung der TA‑01-Gruppe verglichen. Über
  alle fünf Szenarien 5/28 Änderungen. Sieben von acht strikten
  Punktschätzungen der dauerhaften Richtungen. Zielzeit bei
  Abfall −0,458 Prozentpunkte. Beide Änderungsintervalle reichen
  bis zum Gleichstand. Die reservierte TA‑05 bleibt getrennt.

## 2026-12-27 10:30 · 326 · TA‑06c · Zeitfenster des Originals im ersten Modell

- Die 276.480 Takte der 160 gemessenen Trio-Verläufe bei festem
  Profil in vier Fenster aufgeteilt. In der Hauptgruppe fallen
  82/1.191 niedrige Messungen auf Minute 185–300, 1.058/1.191
  auf die Zeit nach Minute 300. Dort liegen auch 92/92 Werte
  unter 54 und 104/114 modellierte Rettungen.
- Ereigniszahl und Zahl aufeinanderfolgender niedriger Messungen
  sind zu unterscheiden. Die Zeitlage belegt keine Ursache.

## 2026-12-27 10:31 · 327 · TA‑09 und TA‑09b · Vollständige Trio-Gegenprobe

- Die Vorlaufregel und die hybride Planung separat gegen die
  tägliche Originalrechnung im ersten Modell verglichen.
  Zwei Regler, je 270 Schätzungen pro Planung. Beim hybriden
  Plan 117/160 Angebote bei Anstieg und 90 bzw. 89/160 bei
  Abfall ohne kurzfristige Ergänzung.
- Beide Planungen verfehlen bei Abfall die Zielzeit. Die
  symmetrische Gegenprobe bleibt TA‑18 vorbehalten. 880 lokale
  Verweise geprüft.

## 2026-12-27 10:31 · 328 · TA‑02 · Drittes logarithmisches Profil

- Die vier Startwerte für Profil 005 mit fünf Bedarfsmustern
  und jeweils zwei Profilregeln sind abgeschlossen. 120/320
  direkt gemessene Verläufe aus den Rohdaten nachbewertet
  und gegen den bisherigen Tabellenanfang geprüft.
- SHA-256 der Zwischenfassung
  131b7a852bd739d7a89f82cf284b9496a5d576acc5848b7b56e08179a967419c.
  Die Referenz mit optionaler logarithmischer Einstellung
  wird erst nach Abschluss als Gruppe ausgewertet.

## 2026-12-27 10:43 · 329 · TA‑20 · Preis einer unbekannten Dauer vorab festgehalten

- Die ersten 24 Stunden eines dauerhaften und eines eintägigen
  Wechsels sind beobachtungsseitig gleich. TA‑20 prüft, wie oft
  die getrennt optimalen Terminpläne an der ersten Grenze
  unvereinbar sind. Vor der ersten Kopplung der Terminpläne
  sind Paare, Ziele, drei Informationsstände, Zeugen und Prüfung
  anhand aller 1.024 geordneten Planpaare festgelegt.
- Nur die fünf vorhandenen Termine eines festgehaltenen Reglers.
  Spätere freie Termine liefern eine optimistische Untergrenze.
  Frühere Einzelbefunde sind bekannt, daher explorativ. Nächster
  Schritt ist die Implementierung mit unabhängiger Gegenrechnung.
- Remotevergleich um 10:40 UTC. Hauptzweig und Referenz bleiben
  auf 3491b2b12894cabc5701f9b036be00e25c685485. GitHub meldet
  für das Repository weiterhin keinen Actions-Lauf.

## 2026-12-27 10:46 · 330 · TA‑20 · Ausführbare Prüfung der zwei Welten

- Die Berechnung ermittelt pro Welt die zulässigen Terminpläne
  und ihre ganzzahligen Eingriffszahlen. Getrennte Minima, je
  ein gemeinsamer erster Beschluss und vollständig gemeinsame
  Kalender nutzen dieselben unveränderten Verläufe.
- Sieben Tests bestehen. Die getrennte Minimierung und die
  vollständige Aufzählung aller geordneten Planpaare stimmen
  unter anderem auf 120 reproduzierbaren Kostenpaaren überein.
  Unerreichbar bleibt von null Eingriffen unterscheidbar.
  Als Nächstes folgt der Abgleich der Nachweise aus TA‑12
  und TA‑13 vor der Verbindung mit den Ergebnissen.

## 2026-12-27 10:48 · 331 · TA‑01 · Dritte Gruppe für zwei abweichende Tagesregeln

- Die vier historischen Kontrollen sind vor und nach der
  Rekonstruktion bytegenau bestätigt. Zu 003 und 004 kommen
  beide Startwerte von Profil 005 hinzu. 24/64 vollständige
  Szenarienläufe mit paarweise gemeinsamen Eingangsdaten.
- SHA-256 der Zwischentabelle
  1195e5e7615c14389a2ec47c1a36c30d3788de5d48a294a35d0eee27d19aab4e.
  Kein vorzeitiger Gruppenvergleich. Es folgen 006–010.

## 2026-12-27 10:52 · 332 · TA‑20 · Auswirkung der ersten Entscheidung in fünf Gruppen

- Die Tageszähler und die möglichen ersten Änderungen aus
  TA‑12 mit den Verlaufsidentitäten aus TA‑13 verbunden.
  832 Paare über drei Zielabgrenzungen. 2.555.904 geordnete
  Terminpaare in der direkten Prüfung. Alle Dateien ein zweites
  Mal neu berechnet und bytegenau bestätigt. Neun Tests und
  905 lokale Dokumentverweise bestanden.
- Gegen das eigene Tagesergebnis bei den drei CGM-Kriterien
  erzwingt die gleiche erste Entscheidung in 76 Paaren insgesamt
  88 zusätzliche Änderungen. Die Gruppenergebnisse und zwei
  Gegenbeispiele sind getrennt dokumentiert. Kein Einsatz von
  Vorwissen am Regler. Der Vergleich mit den täglichen
  Originalergebnissen wird gruppenweise ergänzt.

## 2026-12-27 10:52 · 333 · TA‑20 · Tagesergebnis von Trio als gemeinsames Ziel

- Die Tageszähler aus den vollständigen 320 Originalverläufen
  der Hauptgruppe sind mit 384 Paaren der sechs prädiktiven
  Verfahren verbunden. Alle Ergebnisse erneut berechnet und
  bytegenau bestätigt. Je Welt ein eigenes Glukoseziel.
- Beim ersten Entwurf in beiden Welten erreichbare Sensorziele
  bei 9/32 Anstiegen und 8/32 Abfällen. Davon 1 und 3 auch mit
  beidseits weniger Änderungen. Die gleiche erste Entscheidung
  kostet in dieser Gruppe keine erreichbare Lösung. Die übrigen
  Paare verfehlen mindestens ein Ziel schon bei freier Terminwahl.
  Für die anderen Modellgruppen bleibt die Prüfung offen.

## 2026-12-27 10:55 · 334 · TA‑01 · Alle 16 direkten Störkontrollen identisch

- Die Berechnung mit zusammengefassten identischen Vorgeschichten
  reproduziert für 003/5101 jeden der 16 vollständigen historischen
  Einzelläufe exakt. 5.534.572 verglichene Bytes. 27.946 getrennte
  Aufrufe und 8.918 vollständig identische Vorgeschichten.
- Nachweis einmal geschrieben und erneut bestätigt. SHA-256
  c8e1758fb790306e2af73161b436a7dd633621df43003ec94e78979879723c2d.
  Jetzt die übrigen 15 Gruppen mit derselben Fassung rechnen.
  Die beiden späten Kontrollen für 010/5102 stehen noch aus.

## 2026-12-27 10:59 · 335 · TA‑21 · Fünf Bedarfsschätzer mit lernender Gewichtung

- Vor der ersten Simulation eine neue Konkurrenz zwischen fünf
  bestehenden Schätzern festgelegt. Die Gewichtung lernt innerhalb
  jedes Laufs, wie häufig der besser erklärende Schätzer wechselt.
  Auch der Gegenversuch mit unverändert gleichen Gewichten wird
  in seinem eigenen virtuellen Regelkreis berechnet.
- Verlustfunktion und logarithmische Vergleichsgrenze hergeleitet.
  Drei Literaturverweise zu Aggregation und Wechselmodellen per
  Crossref abgeglichen. Die Aussage gilt nur für die nachträglich
  beobachtete Bilanz, ohne Folgerung für Glukosezeiten.
- Keine Parametersuche. Technische Vorprobe, neue Reizfolgen für
  die sechs Entwicklungsprofile und getrennte Wiederholungen auf
  TA‑01 und TA‑03 einschließlich aller bisherigen Endpunkte
  festgehalten. Als Nächstes Implementierung und Gegenrechnung.

## 2026-12-27 11:02 · 336 · TA‑21 · Sequentielle Gewichtung und quadratische Verlustgrenze

- Die Swift-Mischung bewertet nur eine zuvor festgeschriebene
  Prognose pro Stunde, nachträgliche Ersetzung und doppelte
  Wertung werden abgewiesen. Gleichgewichtete Kontrolle ohne
  Gewichtsaktualisierung. Fünf neue Swift-Prüfungen typgeprüft.
- Separater optimierter Test des Rechenkerns gegen das gebaute
  Trio-Modul. 10.201 Kombinationen aus Ziel und Gewicht,
  größte numerische Abweichung zur Schranke 1,11 · 10⁻¹⁶.
  Beim Richtungswechsel nach 96 von 192 Stunden geht das höchste
  Gewicht vom ersten auf das zweite Modell über. Gesamtverlust
  4,036736 unter der logarithmischen Grenze 5,173145 und dem
  Pfadvergleich 5,379743. Das betrifft nur künstliche Zahlen.
  Als Nächstes folgt die Kopplung an den virtuellen Regler.

## 2026-12-27 11:04 · 337 · TA‑21 · Kausale Weitergabe an den virtuellen Planer

- Die fünf Schätzer sehen nur dieselben vollständig beobachteten
  Stunden. Das Verfahren bündelt ihre Vorschläge vor der Bewertung,
  unterbricht bei einer Datenlücke und gibt nur den begrenzten
  Schätzwert an den unveränderten virtuellen TA‑01-Planer weiter.
  Alle Balanceterme stehen im nachgelagerten Prüfnachweis.
- Drei neue Swift-Tests typgeprüft. Separater optimierter Prüflauf
  gegen das vorhandene Trio-Modul. Keine Wirkung der aktuellen
  Beobachtung auf die vorher ausgestellte Prognose. Unterbrechung
  bei Lücke, Profilwechsel, fehlender Quittung oder Zeitsprung.
  Für beide Varianten je 240 Takte mit verschobenen Zeitstempeln
  entscheidungsgleich, je 19 abgeschlossene Stunden. Noch kein
  Gruppenvergleich. Als Nächstes eigener Ausgabepfad und Pilot.

## 2026-12-27 11:07 · 338 · TA‑21 · Geschlossene Versuchsreihen und Ausgabe

- Die Ausführung verwendet je drei getrennte virtuelle Welten
  mit denselben äußeren Reizen. Der erste Entwurf, die adaptive
  und die gleichgewichtete Mischung liefern vollständige Verläufe.
  Der Beobachter hält die vorab ausgestellten Stundenprognosen
  getrennt vom Steuereingang fest.
- Die iPhone-Rechenfunktion ist auf die 480 ursprünglichen
  Aufgaben der beiden festgelegten Gruppen begrenzt. Zusätzliche
  Entwicklungsfälle sind ausschließlich im Paket verfügbar.
  Eigenes Kommando trio-pool im bestehenden AlgorithmPackage,
  keine Änderung an den früheren Programmen.
- Alle neuen Quellen und zwei Tests gegen das vorhandene
  Swift-Modul typgeprüft. Der Messdatenexport stimmt Quelltext
  für Quelltext mit TA‑01 überein. Jetzt aus diesem Git-Archiv
  optimiert bauen und die getrennte Pilotgruppe kontrollieren.

## 2026-12-27 11:09 · 339 · TA‑21 · Unabhängige Verlust- und Zeitprüfung

- Die zweite Implementierung verwendet vollständige
  Übergangsmatrizen und ermittelt den günstigsten Modellpfad
  einschließlich Wechselkosten mit dynamischer Programmierung.
  Die Sensorvorverarbeitung rekonstruiert aus den Zeitreihen
  auch die Abschnitte und die auswertbaren Stunden.
- Fünf Tests bestanden. Für die ersten vier Schritte den Wert
  sämtlicher 4 · 5⁴ Modellpfade explizit geprüft. Der beste
  Pfad und die normalisierte Mischung stimmen mit den beiden
  Rekursionen überein. Dazu Symmetrie, Eingangsgrenzen,
  unveränderliche Kontrolle und zeitliche Unterbrechungen.
  Als Nächstes auf die von Swift protokollierten Reihen anwenden.

## 2026-12-27 11:16 · 340 · TA‑21 · Stunden, Unterbrechungen und Nachrechnung im Archiv

- Zweiter Prüfer rekonstruiert aus dem Messstrom alle gültigen Stunden und prüft Profilwechsel, fehlende Werte, Sprünge, fortlaufende Modelleingaben, Label, Gewicht, Schranke und begrenztes Signal. Er akzeptiert keine nachträglich ersetzten Einzelwerte, auch wenn sie dasselbe Mittel haben.
- Das kompakte Format hält die nötigen Eingänge für die unabhängige Verlust- und Pfadrechnung fest. Für den Abgleich mit Sensor, Faktoren und Folgewerten sind zusätzlich die vollständigen lokalen Messdateien nötig.
- Zehn Python-Tests für Mathematik und Archiv bestanden. Darunter ein getrennter Kontrollarm und ein künstlicher Verlauf mit vier Abschnitten. Keine Änderung der eingefrorenen Swift-Implementierung.

## 2026-12-27 11:19 · 341 · TA‑21 · Messprogramm mit getrennter Roh- und Archivprüfung

- Die Matrix umfasst 20 technische Kontrollen, 480 neue Reizfolgen und 480 Wiederholungen mit je drei geschlossenen Modellläufen. Unabhängige Wiederholung der Verlustrechnung auch ohne Swift und lokalen Cache möglich.
- Skripte und Vorabplan werden pro Serie gebunden. Unterbrochene Läufe schreiben nur vollständige, geprüfte Einträge. Vier weitere Tests einschließlich Reihenfolge, Messfingerabdruck und Zuordnung der Arme bestanden. Insgesamt 14 Python-Tests für TA‑21.
- Noch keine Auswertung der drei neuen Arme. Der Release-Build aus dem festgelegten Quellstand läuft. Bei einer unabhängigen Vorberechnung der logarithmischen TA‑02-Option wurde ein Lauf nach 1.200 Sekunden verworfen. Dieselbe Vorberechnung speichert anschließend weiterhin ausschließlich vollständige Läufe.

## 2026-12-27 11:19 · 342 · TA‑02 · Drittes Profil mit der sigmoidalen Option

- Zwölf vollständige Gruppen und 120 von 320 nachgeprüften Originalverläufen mit der separaten dynamischen Option. Die bisher gespeicherten 80 Verläufe bleiben bytegleich. Teilprüfsumme ad5e23e6d2e4b4cf7c3023e13e1f6be749346ef81283295033bb68a75f1bd093.
- Die Teilgruppe bleibt von der Ergebnisauswertung ausgeschlossen.

## 2026-12-27 11:23 · 343 · TA‑07 · Hauptvergleich mit 80 Originalverläufen und acht iPhone-Paketen

- Studienarme der vorab ausgeschlossenen Hovorka-Profile 301–308 vollständig. 184.320 Originalschritte, 96.600 individuelle Aufrufe, 87.720 identische Wiederholungen vermieden. Zwei weitere Einzelläufe aus der neuen Gruppe mit 690.567 Bytes ohne Differenz. SHA256 der Originaltabelle 09bbfe879e3e5edeacdc01fd580cee53b47f123f1f91fe1f6febdb284074eedf. Alle 80 iPhone-Verläufe aus den Rohdaten und gegen die Tabellen geprüft.
- Vollständiges Verfahren gegen Trio 13/14 Punktkriterien, 9/14 Intervalle. Anstieg 6 gegenüber 7, Abfall 8 gegenüber 12 Änderungen. Bei Profil 308 während des Anstiegs 30 Minuten mehr unter 70 mg/dl, beim Abfall mit täglicher Prüfung zugleich weniger Zielzeit und mehr niedrige Zeit. Der Gesamtnachweis scheitert. Kombination ohne Baustein 12/14 und 6/14.
- Beim eintägigen Abfall mit täglicher Prüfung je sieben Änderungen und 1,997 Prozentpunkte weniger Zielzeit am Folgetag trotz kleiner positiver Sechstagesdifferenz. Die 80 Läufe der Hauptgruppe TA‑07 und ihre Ergebnisse bleiben von TA‑01 getrennt.

## 2026-12-27 11:24 · 344 · TA‑02 · Zeitlimit der getrennten Vorberechnung bei ausgelastetem Rechner

- Nach zwei verworfenen Teilläufen der zusätzlichen logarithmischen Einzelprozesse ist für prefetch.py optional eine Wandzeit von 3.600 statt 1.200 Sekunden möglich. Keine Änderung der historischen Kampagne, ihres Manifests, der Modellzeit, der festen Versuchsmatrix oder des Binärprogramms. Bereits laufende Prozesse behalten ihre Zeitgrenze.
- Acht Tests bestanden. Zusätzlich exakt dieselben Kennzahlen und 97.757 identische komprimierte Bytes bei erneuter Auswertung des 373.203 Byte langen vollständigen Ausgabestroms 003/4101, Anstieg mit festem Profil. Dieser Vergleich prüft den Datenweg. Er zählt nicht als weitere unabhängige Simulation.

## 2026-12-27 11:25 · 345 · TA‑10c · Hovorka-Gruppe 301–308 gegen die Originalreferenz

- Beide Filter gegen unverändertes Trio mit 12/14 Punktbedingungen und 7 bzw. 9 passenden Intervallen. Mit täglicher Prüfung bei Mehrbedarf etwas mehr Zeit unter 70 und bei Minderbedarf weniger Zielzeit.
- Bei eintägigem Minderbedarf 10 bzw. 9 Änderungen gegenüber 7. Der Filter allein erreicht bei festem Profil in allen acht Fällen die Richtungsschwelle, braucht nach der Rückkehr mit begrenzter Beobachtungszeit im Mittel aber 45,38 statt 20,88 Stunden.
- Alle sieben Ausgaben und die zugehörigen Quellnachweise geprüft. Die Ergebnisse bleiben von der primären Gruppe und dem vorher festgelegten TA‑07-Vergleich getrennt.

## 2026-12-27 11:25 · 346 · TA‑09 · Vorlauf und spätere Absage auf 301–308 gegen tägliches Trio

- Die Vorlaufregel mit Gedächtnis bietet bei Anstieg und Abfall 35 bzw. 33 von je 40 Prüfterminen an. Die hybride Vorprüfung benötigt 18 bzw. 23 mit denselben tatsächlichen Änderungen. Referenz hier jeweils 40 Termine.
- Der Unterschied bei der Zeit unter 70 im Anstieg bleibt bestehen. Für die Zählung mit identischer Gelegenheit zur Absage auf beiden Seiten folgt TA‑18. 440 bzw. 600 vollständige Verläufe in den beiden Auswertungen.

## 2026-12-27 11:26 · 347 · TA‑12 · Mindeständerungen des Mahlzeitengedächtnisses auf 301–308

- Die eigenen Sechstagesziele könnten rückblickend mit je drei Änderungen statt sechs und acht erreicht werden. Unter den täglichen Anforderungen steigen die Minima auf sechs und sieben.
- Bei gemeinsamen Sechstagesvorgaben gegenüber täglichem Trio drei sichere Vorteile beim Anstieg und fünf beim Abfall. Je drei Ziele sind mit keinem der 32 Pläne erreichbar. Unter der täglichen Forderung beim Abfall alle acht unerreichbar. Keine Vorabverfügbarkeit der günstigen Termine.
- Falltabelle, Zusammenfassung und Eingangsbeleg unabhängig erneut erzeugt und geprüft.

## 2026-12-27 11:28 · 348 · TA‑13 · Reaktion und Annäherung auf den Hovorka-Profilen 301–308

- Die Originalmessungen und acht Tabellen für dieselben künstlichen Verläufe mit und ohne Störung geprüft. 80 komplette Referenzläufe. Bei dauerhafter Störung keine Annäherung binnen 24 Stunden in beiden Gruppen, obwohl beim Minderbedarf 7/8 interne Signale der Mahlzeitenregel reagiert haben.
- Nach dem Ende des eintägigen Anstiegs 8 statt 4 Annäherungen binnen 24 Stunden, nach Ende des eintägigen Abfalls 7 statt 5. Durchschnittliche Abstände und Zeitanteile des jeweiligen ungestörten Vergleichs bleiben getrennt.

## 2026-12-27 11:29 · 349 · TA‑14 · Verdeckter Zielkonflikt bei zusammengefassten Ergebnissen

- Gegen tägliches Trio 19 statt 38 Änderungen beim Modell mit Gedächtnis und Aufschub. Im Mittel über fünf Situationen +0,239 Prozentpunkte Zielzeit und weniger Zeit in beiden niedrigen Bereichen.
- Alle vier Bedarfswechsel einzeln verfehlen mindestens eine Anforderung. Beim dauerhaften Abfall entspricht der Verlust an Zielzeit über acht Paare einem einzigen Fünf-Minuten-Schritt. 17/40 mit weniger Änderungen, 8/40 erfüllen auch die zusätzlichen Verlaufsanforderungen.
- 80 Paare gegen das vorab festgelegte Programm geprüft, zwölf Zusammenfassungen und 96 Profilzeilen erneut berechnet.

## 2026-12-27 11:30 · 350 · TA‑15 · Kein gleichzeitiger Vorteil in beiden dauerhaften Richtungen bei 301–308

- Die Mittelwertbetrachtung der Mahlzeitenregel auf Einzelfälle aufgeschlüsselt. Trotz geringerer Zahl modellierter Änderungen erfüllt ein Profil beim Anstieg und zwei beim Abfall die sechs Glukoseziele und die Einsparung. Kein Profil erfüllt beides zugleich. Nur zwei von acht haben dafür bei Trio überhaupt positive Änderungszahlen in beiden Richtungen.
- Bei den kurzen Störungen ein Profil in beiden Richtungen, mit den zusätzlichen Plasma- und Rettungskriterien keines. Vollständige Tabellen nochmals berechnet.

## 2026-12-27 11:31 · 351 · TA‑21 · Vorhersagequalität und Rückkopplung getrennt prüfen

- Die festgelegten Kontraste verwenden die komplette Fallmatrix und das bekannte Modellintervall mit 10.000 Ziehungen auf Profilebene. Die technische Pilotgruppe ist für Wirksamkeitsberechnungen gesperrt. Die beiden neuen Reizgruppen besitzen keine eigene Originalreferenz.
- Historische Testdaten in einem getrennten Test auf die neue Tabellenform abgebildet. Der ursprüngliche Auswerter und der neue Weg stimmen bei allen 549 Messgrößen, Zeitfenstern und 14 Entscheidungen überein. Vier neue Tests bestanden, einschließlich einer ungünstigen Glukosebilanz trotz besserer Hilfsvorhersage.
- Unter den neuen Messungen keine Auswahl nach Ergebnissen. Alle drei Varianten werden mit dem zuvor eingefrorenen Swift-Programm simuliert.

## 2026-12-27 11:32 · 352 · TA‑16 · Gegensätzliche Grenzen in der Gruppe 301–308

- Die Schwelle ist beim Anstieg für Trio auf 306 und beim Abfall für die Mahlzeitenregel auf 305 nicht erreichbar. In jeweils sieben Paaren sind beide Seiten offen. Alle vier zusätzlichen Treffer beim Anstieg und beide beim Abfall am ersten Tag liegen dort.
- 256 Einzelbelege und 64 Gruppenvergleiche geprüft. Ursprüngliche Nenner sowie Grenzen unverändert.

## 2026-12-27 11:32 · 353 · TA‑17 · Wie stark reagiert der gesamte virtuelle Regelkreis auf 301–308

- 40 vollständige Kurven und 192 gepaarte Tage mit der Roh- und Archivprüfung verifiziert. Bei Anstieg erreichen beide Regler achtmal die Schwelle der virtuellen Tagesmenge, der zeitgleiche Faktor 8 bzw. 2 Mal. Beim Abfall für die Tagesmenge 8 gegenüber 4.
- In beiden Richtungen keine dauerhafte CGM-Annäherung am ersten Tag. Die zeitgleichen Vergleiche bleiben von der ursprünglichen Vortagsmessung getrennt.

## 2026-12-27 11:33 · 354 · TA‑18 · Identische Absagefrist für Mahlzeitenregel und Trio

- Die Tagesregel über 57.800 Eingangsfolgen der 200 Referenztage überprüft. Bei 29 statt 38 Änderungen mit 15 Minuten Vorlauf trotzdem 174 statt 170 Termine. Bei zehn Minuten 36 statt 45.
- In acht von 40 Fällen bei zehn Minuten weniger Termine und weniger Änderungen ohne Verschlechterung der drei Sensoranteile. Unter Einbezug von Plasma und Rettungen bleiben fünf. Keine Änderung der simulierten Entscheidungen durch die Vorprüfung.

## 2026-12-27 11:33 · 355 · TA‑19 · Abhängigkeit der vier Vergleiche von Profil 308

- Die Auslassung genau eines der acht Profile würde das Urteil des Mahlzeitengedächtnisses und des Wechselmodells mit Gedächtnis auf 14/14 ändern. Profil 308 bleibt in allen Auswertungen enthalten.
- Mahlzeitengedächtnis 3.047.976 von 16.777.216 geordneten Neugewichtungen mit allen Punktzielen. Alle 56 Entscheidungen zu den Intervallen mit der exakten Zählung übereinstimmend. Die vier Auswertungen erneut verifiziert.

## 2026-12-27 11:34 · 356 · TA‑20 · Ein unauflösbarer erster Termin beim Abfall in Profil 307

- Die Kombination ohne Gedächtnis hat bei 307 im dauerhaften Fall 16 erreichbare Pläne, sämtlich mit erstem Termin. Beim eintägigen Abfall ebenfalls 16, sämtlich ohne ersten Termin. Keine gemeinsame erste Entscheidung trotz zweier einzeln erreichbarer Vorgaben und beliebiger späterer Wahl.
- Bei 301 ist für zwei Regler bei Anstieg der gemeinsame erste Termin möglich, kostet aber eine zusätzliche Änderung gegenüber getrennter rückblickender Wahl. Für das Gedächtnis bei dauerhaftem und kurzem Abfall sind drei von acht Paaren mit weniger Änderungen in beiden Welten erreichbar. Beide Rechnungen über die 64 Paare identisch.

## 2026-12-27 11:37 · 357 · TA‑21 · 60 technische Pilotläufe und unabhängige Stundenkontrolle

- Die technische Gruppe 001 und 002 mit Startwert 101 wurde vollständig ausgeführt. Alle 20 unveränderten Ausgaben des ersten Entwurfs stimmen mit den früheren Einzelprüfsummen überein. 7.632 Stunden beider Mischungen einschließlich der Einlaufzeit unabhängig aus dem archivierten Format nachgerechnet.
- Release-Programm 6d372719a6d7a7a44c5c841a32f773002a78f74e6119ad6ec744d3010f1a7aa8 aus 3342fc7388107bf405da5ae18ee592c8a9166b61. Manifest 7b5dac4f1fafdc7587bc4cc36105ec28fcc2f53e593a37f4ae486d53d09b1cb5. Keine Pilotergebnisse in den Wirksamkeitsgruppen.

## 2026-12-27 11:39 · 358 · TA‑11 · Zweites vollständiges Profil mit zwei Ausgangslagen

- Die beiden ursprünglichen Startvarianten von Profil 402 abgeschlossen. Alle 40 vollständigen Verläufe der Profile 401 und 402 gesichtet und als vier iPhone-Pakete geprüft. Die ersten 20 Datenzeilen stimmen bytegenau mit dem vorigen Zwischenstand überein.
- Teilprüfsumme ac820b2a354975e35a694951d170508016832493d0a0df1bd23be099e675eaab. Die Anfangsbedingungen je Profil bleiben abhängig. Keine vergleichende Auswertung vor Vollständigkeit der vier Profile.

## 2026-12-27 11:41 · 359 · Gezielte Wiederholung vollständig fehlender Einzeldateien

- Im Hauptlauf der logarithmischen Option wurde 006/4101, eintägiger Rückgang mit Tagesprüfung, durch die 1.200-Sekunden-Grenze verworfen. Zusatzbefehl zum Wiederholen genau eines fehlenden Schlüssels mit der längeren Prozessfrist. Programm und Plan werden vorher und nachher geprüft. Kein Schreibzugriff auf bestehende Rohdaten, Übersichten oder Fehlerberichte.
- Zehn Tests bestanden. Nach Beendigung des gesamten ersten Durchgangs die unveränderte Kampagne erneut aufrufen. Erst deren eigener leerer Fehlerbericht und die vollständige Nachrechnung geben die Veröffentlichung frei.

## 2026-12-27 11:43 · 360 · TA‑01 · Modellannahmen des ersten vollständigen Originalprofils

- Zwölf vollständige Einzelverläufe mit Profil 003 und den Startwerten 7101/7102 in den beiden Zusatzvarianten Quest und ohne simulierte Rettung nachgerechnet. Reizfolgen und Messfelder stimmen mit der geplanten Vergleichsgruppe überein.
- Teilprüfsumme e4bae8ebe11fc4a82527eca2caeae3b75f6d252b82afbc18689735e2be17d7aa. Die 96er-Reihe bleibt bis zur vollständigen Auswertung von den anderen Originalversuchen getrennt.

## 2026-12-27 11:44 · 361 · iPhone · Getrennte Modellläufe und Zeitansicht für die fünf Gewichte

- Im nativen Einzelvergleich des ersten Entwurfs stehen auf Anforderung zwei eigene Rückkopplungen für 480 Einstellungen bereit. Lernende Mischung gegenüber gleicher Gewichtung, erstem Entwurf oder Trio-Referenz. Tageskurven und Stundenregler unterscheiden Vorhersagezeit und spätere Auswertung. Abbruch, Auswahlwechsel und Wechsel in den Hintergrund löschen die Zusatzansicht.
- Gemeinsame Rechenschicht typgeprüft, insgesamt 176 Dateien und 64 tragbare Testdateien ohne den paketexklusiven Schalter. Native SwiftUI-Dateien formatiert und geparst. Quellprüfung der Isolation für 978 Swift-Dateien sowie Prüfung der Build-Identität bestanden. Technische TA‑21-Kontrolle aus Rohcache wiederholt und mit den archivierten 7.632 Stunden verglichen.
- Native Renderingtests und ein strenger Release-Gegenvergleich mit 960 lokalen Verläufen vorbereitet. Ausführung der Fallprüfung nach Veröffentlichung der beiden vollständigen Reihen. Die Darwin-Prüfung mit Xcode ist hier weiter offen.

## 2026-12-27 11:55 · 362 · TA‑22 · Messplan für lernende Prognosegrenzen

- Vorab festgeschrieben, nach Kenntnis der TA‑01-Hauptauswertung. Das neue Verfahren behält die frühere Grundplanung und lernt je zwei zeitlich verzögerte untere und obere Grenzen sowie die Mitten auf dem eigenen Verlauf. Die virtuelle Zusatzsuche läuft jeweils auch mit festen Grenzen.
- Das Zählgesetz gilt je ununterbrochenem Abschnitt und Kontext. Festgelegt sind getrennte neue Reizfolgen für zwei Modellfamilien sowie technische Kontrollen und drei frühere Vergleichsgruppen. Erforderlich sind eine zweite unabhängige Rechnung, identische historische Rohdateien und die Ausweisung auch aller unerwünschten Ergebnisse. Kein Anschluss an reale Daten oder Treiber.

## 2026-12-27 11:56 · 363 · TA‑21 · Neue Reizfolgen für zwei simglucose-Profile

- 480 geschlossene Verläufe und 61.111 abgerechnete Stunden vollständig nachgerechnet. 9/14 Punkte gegenüber gleicher Gewichtung, 4/14 gegenüber TA‑01. Nur zwei Profile und neue Mahlzeitenverschiebungen. Der kleinere Gesamtverlust bei der Prognose geht mit weniger Zielzeit in allen vier dauerhaften Vergleichen einher.
- Bei sinkendem Bedarf trotz etwas kürzerer Zeit unter 70 mehr virtuelle Rettungen in beiden Prüfregeln. Der Tag nach dem kurzen Rückgang fällt bei beiden Glukosemaßen ungünstiger aus.

## 2026-12-27 12:00 · 364 · TA‑22 · Zeitversetzte Quantile und Buchführung in Swift

- Je Horizont ein Ringspeicher, je Kontext getrennte Zähler und drei ganzzahlige Verschiebungen. Jeder abgeschlossene Eintrag prüft Rekursion und Schranke. Überkreuzte Prognosen gehen in die Verluste ein. Bei Unterbrechungen bleiben die Summen und die Anzahl offener, verworfener und gewerteter Prognosen erhalten.
- Fünf neue Swift-Prüfungen typgeprüft. Ein optimierter separater Lauf der Rechenschicht prüfte 479.580 verzögerte Bewertungen mit wechselnden Extremwerten. Höchste beobachtete Beträge 1.912 und 2.074 bei Grenzen 1.922 und 2.084. Weitere 256 synthetische Signalfolgen mit Lücken und Neustarts umfassten insgesamt 964.360 ausgegebene Prognosen. Vollständiger Paketlauf folgt mit der virtuellen Regel.

## 2026-12-27 12:04 · 365 · TA‑22 · Begrenzte virtuelle Suche hinter der gesperrten Grundplanung

- Die beiden Varianten verwenden je eine eigene unveränderte Grundplanung, denselben Verzögerungsspeicher für bereits eingegangene Quittungen und dieselben Suchgrenzen. Schutz, Wartezustand, fehlende oder ausgesetzte Aktion, zu kurze Vorgeschichte und ungeordnete Grenzen bleiben unangetastet. Unstetige Studienuhr oder fehlende Quittung brechen den Versuch ab.
- Vier Swift-Prüfungen typgeprüft. Ein optimierter separater Test mit vorgeschriebenen Sinusfolgen, Unterbrechungen und Profilwechseln verglich 46.080 Entscheidungen mit einem separat laufenden Grundregler bei denselben Eingängen. Alle Zustände, Faktoren und Unsicherheiten blieben unverändert, alle 21.656 veränderten virtuellen Vorschläge innerhalb der vorab festgelegten Grenzen. Keine Prüfung von Wirksamkeit oder realer Hardware.

## 2026-12-27 12:05 · 366 · TA‑22 · Versuchsversion für sechs vorab definierte Fallreihen

- Die Swift-Studie erzeugt aus derselben virtuellen Welt drei voneinander getrennte Verläufe. Das neue Kommando trio-bands lässt nur den technischen Pilot, die neuen Folgegruppen 14101 bis 14108 sowie die früheren Haupt-, Übertragungs- und Störversuche zu. Das historische Exportformat bleibt unverändert.
- Die iPhone-Rechenschicht akzeptiert genau 736 frühere Fälle für den paarigen Vergleich. Die Studienversion enthält zusätzlich die ursprüngliche virtuelle Rasterposition für die unabhängige Gegenrechnung. In der App gibt es diesen Prüfvektor nicht. Programm, Versuche und zwei neue Testfunktionen gegen das bestehende Modul typgeprüft. Nächster Schritt ist der isolierte Release-Build aus diesem Git-Stand.

## 2026-12-27 12:07 · 367 · TA‑22 · Unabhängige Rekonstruktion aus beobachteten Fehlerzahlen

- Der zweite Rechenweg gewinnt die ganzzahligen Verschiebungen aus den gezählten Fehlern je Kontext und verwendet eine Warteschlange statt eines Ringspeichers. Er rekonstruiert Eingangsfilter, Kontext und offene Prognosen aus Sensorwerten, Meldungen und Profilwechseln.
- Sechs Python-Tests bestanden. Die Fälle umfassen Gleichheit mit den Grenzen, vorübergehende Sprünge, wiederholte Werte, unterbrochene Folgen, fehlende Zeitpunkte, manipulierte Felder und die Gegenrechnung der Rekursion an Extremfolgen. Der separate Prüfer für die virtuelle Entscheidung folgt.

## 2026-12-27 12:09 · 368 · TA‑01 · Hälfte der Referenz mit veränderten Prüfkriterien

- Die Profile 003 bis 006 mit beiden Startwerten enthalten jetzt 32 von 64 vollständigen Originalverläufen für die strengere und die großzügigere Nachstellregel. Vier direkte Kontrollen über 1.363.162 Bytes stimmen weiterhin überein. Sämtliche vorherigen Zeilen blieben unverändert.
- Prüfsumme des Zwischenstands 75ebe6aa30e8aeace6a55f8d8646c0a702d2b29672d9db78a6237a6f08c99f71. Der aggregierte Vergleich wartet auf alle acht Profile und die zurückgestellten Nachkontrollen.

## 2026-12-27 12:10 · 369 · TA‑22 · Zweite Rechenmethode für die diskrete Suche

- Die Gegenprüfung leitet die Impulsantwort aus der geschlossenen Formel für drei identische Verzögerungsstufen ab. Aufgrund der streng konvexen Kosten und der zusammenhängenden zulässigen Rasterpositionen genügt der Vergleich mit Grundvorschlag und beiden Nachbarn. Zusätzlich werden alle Sperren sowie Quittungen und Profile aus der jeweiligen virtuellen Welt berücksichtigt.
- Vier weitere Tests bestanden. Bei 350 zufällig erzeugten Aufgaben ließ der unabhängige Prüfer unter allen Rasterpositionen jeweils genau das vollständige Suchminimum zu. Weitere Prüfungen betreffen Gleichstände, abgeänderte Zähler, zusätzliche Änderungen, Wiederaufbau des Eingangsbands und unerwartete Profile. Die spätere Prüfung aus dem Repository kann die Vorhersagen neu bilden. Für den vollständigen Suchnachweis benötigt sie den separaten Rohcache.

## 2026-12-27 12:12 · 370 · TA‑22 · Reproduzierbare Laufsteuerung und kompaktes Signalarchiv

- Die Falllisten enthalten genau 1.236 Tripel, darunter 20 rein technische Kontrollen. Der Läufer trennt die sechs Gruppen, bindet Quellen, Binärhash und historische Vergleichsdateien und prüft feste und täglich überprüfte Profile bei unveränderten Eingriffen gegeneinander. Zwischenergebnisse im Rohcache werden vor ihrer Wiederverwendung erneut geprüft.
- 14 Python-Tests bestanden. Die Anleitung unterscheidet den vollständigen Nachweis einzelner Suchentscheidungen aus dem Rohcache von der Wiederholung der Prognoserechnung anhand des veröffentlichten komprimierten Eingangsbands. Nächster Schritt ist der technische Pilot mit dem isolierten Release-Build.

## 2026-12-27 12:13 · 371 · iPhone · Gleiche Vorlaufregel in vollständigen Gruppen

- Der Prüfstand berechnet aus beiden täglichen Verläufen lokal, welche Prüftermine bei neun möglichen Fristen übrig bleiben. Trennung von Terminregel und Unterschied der Regler, Schnittmenge aus weniger Angeboten, weniger Änderungen und unveränderten oder günstigeren Glukosezeiten. Die Auswahl ist auf Gruppen-, Profil- und Ereignisebene möglich.
- 27 Swift-Tests in sechs Gruppen bestanden, darunter der Richtungswechsel zwischen zehn und fünfzehn Minuten und die Vollständigkeit sämtlicher Gruppen. Die geteilten Typen sind ohne Paketschalter geprüft. Für die spätere Release-Gegenprobe wurden alle 54 Zeilen je Verfahren mit den TA‑18-Vergleichsfeldern verbunden. Die native Oberfläche benötigt weiterhin die Apple-Prüfung.

## 2026-12-27 12:16 · 372 · TA‑22 · Getrennte Auswertung von Vorhersage, Suche und Glukoseverlauf

- Die vorab festgelegten Vergleiche bleiben nach Modellfamilie und ursprünglichen Reizen getrennt. Die Studie verwendet die historische Paarung, exakte Ganzzahlanteile und das gemeinsame Ziehen ganzer Profile. Für alle 16 Störungen gilt nur die feste Regel. Die Tageszeiten berücksichtigen die tatsächliche Messabdeckung. Die Überschneidung zwischen geringerer Verlustsumme und schlechteren Glukosezeiten ist rein beschreibend.
- Fünf weitere Tests mit bereits veröffentlichten Ersatzreihen bestanden, darunter der identische Hauptgruppenbericht beider Auswerter, alle Störfälle, die Beschränkung auf zwei Profile trotz acht Startwerten und eine absichtlich gegenläufige Prognoseverbesserung. Noch keine Messreihe des neuen Verfahrens geöffnet.

## 2026-12-27 12:20 · 373 · TA‑21 · Neue Reizfolgen für vier Hovorka-Profile

- 960 geschlossene Verläufe und 121.994 Auswertungsstunden geprüft. Gegenüber festen Gewichten 12/14 Punkte und 7/14 Intervallbedingungen, gegenüber dem ersten Entwurf 9/14 Punkte. Eine bzw. 34 Zielmessungen weniger über alle 32 Fälle je Richtung bei täglicher Prüfung. Keine Ausweitung der Toleranz im Nachhinein.
- Die Mischung vermeidet fünf Änderungen bei dauerhaftem Wechsel und reagiert häufiger bis Stunde 24. Bei konstantem Bedarf meldet sie 15 statt null falsche Wechsel. Von 270 Verläufen mit geringerem Vorhersageverlust haben 150 schlechtere Glukosezeiten in mindestens einem Maß. Keine zusätzliche Trio-Gruppe.

## 2026-12-27 12:22 · 374 · Apple-Prüfung · Genau die im Testhost vorhandenen Suites auswählen

- Bei der Vorbereitung der nativen Tests eine falsche Anforderung entdeckt. Der Apple-Prüfer zählte auch die beiden ausschließlich mit SwiftPM im optimierten Build vorhandenen Archivtests. Xcode konnte diese im Debug-Testhost nie ausführen. Die Auswahlliste und die Prüfung des Ergebnisbündels stammen jetzt aus derselben Funktion. Nur geschlossene, ausdrücklich paketgebundene Archivdateien werden ausgelassen. Gemischte oder unerwartete Quellen führen zum Abbruch.
- Bash-Syntax, drei Python-Tests und die identische Auswahl von 68 nativen Suites mit 263 Testdeklarationen geprüft. Die zuvor zeitüberschrittene logarithmische Originalkurve 006/4101 Kurzabfall mit Tagesprüfung ist im Cache neu berechnet. Die vollständige Kampagne nach ihrem ersten Ende weiter zwingend wiederholen. Keine Behauptung über einen Apple-Build.

## 2026-12-27 12:26 · 375 · Forschungsstand · Reichweite der beiden Prognoseverfahren

- TA‑21 und TA‑22 in Übersicht und Studienwegweiser eingeordnet. Drei Quellen zur Mischung von Modellen über die Verlagsmetadaten bei Crossref und zwei Methoden zur zeitlichen Anpassung von Prognosebereichen anhand ihrer arXiv-Zusammenfassungen geprüft. Die eigene Zählaussage steht getrennt von den zitierten Arbeiten.
- Für den längeren Horizont braucht die Worst-Case-Schranke mindestens 4.468 abgeschlossene Prognosen in einem Kontext und Abschnitt, um fünf Prozentpunkte Fehler zu garantieren. Ein ganzer Versuch umfasst höchstens 2.304 Zeitpunkte. Deshalb die mathematische Prüfung von Aussagen über die Güte der tatsächlichen Regelung getrennt. 1.007 lokale Verweise in 99 Markdown-Dateien kontrolliert.

## 2026-12-27 12:29 · 376 · Prüfstand · Erweiterte Modellversuche von Gerätepfaden trennen

- Die statische Prüfung erkennt zusätzlich Verbindungen zwischen den rein synthetischen Modellen für Bedarfswechsel, Modellmischung oder Prognosegrenzen und den Geräteadaptern. Sie schlägt auch bei gemischten Quelldateien oder Verwendungen außerhalb des isolierten Modell- und Anzeigebereichs an. Der ausdrücklich vorgesehene TA‑01-Beobachter im isolierten Prüfstand bleibt getrennt davon.
- Acht Python-Tests einschließlich eingeschleuster Aufrufe in beiden Richtungen bestanden. 985 Swift-Dateien einschließlich der in Arbeit befindlichen Anzeigen auf Befehlsgrenzen geprüft. Die Quellprüfung ist eine zusätzliche Kontrolle und ersetzt weder ein Treiberaudit noch einen Hardwareversuch.

## 2026-12-27 12:38 · 377 · Gruppenbericht · Dieselben Fälle in beiden Richtungen

- Die iPhone-Ansicht verknüpft vier Paare je Profil und Reizfolge. Dauerhafte und eintägige Änderungen sind getrennt wählbar. Sichtbar sind gemeinsame, einseitige und ausbleibende Erfolge sowie die Grenze durch bereits null Änderungen. Unvollständige und doppelte Schlüssel werden verworfen.
- 22 Swift-Tests in vier Suiten bestanden, darunter getrennte Erfolge in verschiedenen Reizfolgen und ungültige Gruppen. Die erweiterte optimierte Archivprüfung wird mit den vollständigen TA‑15-Tabellen ausgeführt. Die Apple-Darstellungsprobe verwendet bewusst identische Referenzseiten. Ihre Ausführung auf iOS steht aus.

## 2026-12-27 12:39 · 378 · TA‑22 · Technische Kontrolle der verzögerten Prognosen

- Archivstand bc108aeaf, Programm-SHA-256 f7fbdcbebd7ebe4d69d4bd5ee609dda8994bf75f1a283c5be3533fc7af9310a1. 20 Tripel, 20 von 20 historischen Rohdateien identisch und 92.160 Schritte beider Erweiterungen geprüft.
- 184.160 Prognosen, davon 182.480 aufgelöst. Die Differenz von 1.680 entspricht genau 40 Enden mit jeweils 12 und 30 offenen Vorhersagen. Dreimal identischer Stand aa8f51ea5ad97fe07e3934aa82c6287398ebc44a8743481cfaacddca28459ef2 bei Erstlauf, Cacheprüfung und unabhängiger Auswertung ohne den Rohcache.
- Nach bestandener technischer Kontrolle läuft die erste neue Reizgruppe. Parameter bleiben unverändert.

## 2026-12-27 12:43 · 379 · Archivprüfung · Alle 54 Zeitfenster eindeutig zuordnen

- Die optimierte Gruppenprobe prüft jetzt die Menge der sechs bekannten Szenariokennungen einschließlich der Gesamtzeile über alle neun Vorlaufzeiten. Unbekannte Kennungen können nicht mehr als Gesamtzeile erscheinen. Leere und doppelte Spalten werden vor dem Aufbau der Zuordnung abgewiesen.
- Swift-Typprüfung aller drei Archivtests ohne Hinweis oder Fehler. Die vollständige numerische Prüfung folgt mit den restlichen Gruppen. Die statischen Prüfungen der Anwendung, alle 16 Hilfstests und 1.013 Verweise in 99 Markdown-Dateien bestanden.

## 2026-12-27 12:50 · 380 · Prüfstand · Besetzte Zeitfenster und zusätzliche Messungen

- Im isolierten Automaten mit Verzögerung von 30 Sekunden führte der folgende Minutenwert in allen drei Wartephasen zum vorzeitigen Stopp. Der Vergleich mit dem nächsten freien Rasterplatz beginnt jetzt bei Annahme der ersten Messung. Der Zusatzwert löst keinen Takt aus und verändert weder Frist noch Beleg.
- Separat kompilierte Swift-Gegenprobe der alten und der neuen Fassung in allen drei Phasen. Zuvor jeweils Abbruch mit null Takten. Danach ein Takt und ein übersprungener Wert. In der zusätzlichen Direktprobe bestanden 1.080 Kombinationen aus Phase, Zeitversatz und Alter sowie die Negativfälle. Die gemeinsame SwiftPM-Suite läuft noch.
- Die iPhone-Diagnose enthält eine 17. lokale Folge mit einem Eingang vor der Antwort. Bei der Durchsicht des gesamten Eingangswegs fiel daneben der unabhängige 210-Sekunden-Filter der Historie auf. Die volatile Auswahl für Minutensensoren wird als eigener Folgeschritt geprüft und integriert. Keine Geräteprüfung.

## 2026-12-27 12:51 · 381 · TA‑21 · Gegenprobe auf der ersten Hauptgruppe

- 320 Tripel, 320 vollständige TA‑01-Rohdateien identisch und 122.192 Stunden validiert. Zweite unabhängige Berechnung aller Tabellen aus veröffentlichten Eingaben bestanden. Manifest 228daf4fdfc61fb1f3dbfaeba8b604fa95455deeb55cf67958c3db61ccb53fe9.
- Die Mischung schlägt die Gleichgewichtung in 199 Fällen im Hilfsmaß, davon 81 mit einer ungünstigeren Glukosezeit. Ein Fall verbindet geringeren Verlust, weniger Profiländerungen und keine Verschlechterung dieser drei Zeiten. 9/14 gegenüber Gleichgewichtung, nur 3/14 gegenüber TA‑01. Mehr Rettungen beim Abfall.
- Die getrennte Auswertung beider Erweiterungen gegenüber der ursprünglichen v1.1.0 läuft. Die Übertragungsfälle bleiben separat.

## 2026-12-27 12:54 · 382 · Prüfstand · Zustandswechsel vor der Makroprüfung auswerten

- Die Swift-Testing-Makros der neuen Wartephasen-Suite versuchten bei direkten mutierenden Methodenaufrufen auf eine unveränderliche Kopie zuzugreifen. Dies war ein Kompilierfehler der Testquelle nach erfolgreicher Ausführung der isolierten Rechenprobe. Ergebnisse der optionalen Aufrufe werden nun vorher gebunden und Boolesche Aufrufe explizit geprüft.
- Erneute Typprüfung von BenchInflightTests und BenchDiagnosticTests gegen das SwiftPM-Modul ohne Warnung bestanden. Der vollständige Paketlauf ist zu wiederholen. Keine Änderung der Zustandslogik oder der geprüften Fristen.

## 2026-12-27 12:56 · 383 · TA‑03 · Beide Reizfolgen für Profil 103

- Die Serie mit gemeinsamem Anfang rekonstruiert für 103/8101 und 103/8102 jeweils 11.496 tatsächliche Originalaufrufe und 11.544 entfallene Wiederholungen in zehn getrennten Verläufen. Alle 40 technischen Kontrollen erneut bytegleich.
- 60/160 bestätigte Fälle mit lückenloser Profilreihenfolge. SHA-256 f08c9832c8693ad276cbd91ddd43579a7106381cd549ce14a6fae453bb6d17d4. Die beiden neuen iPhone-Dateien wurden aus den Rohverläufen gelesen und zusammen mit allen sechs vorhandenen Paketen gegen die Tabelle geprüft. Keine Auswertung des Zwischenstands.
- Die unabhängige Archivprüfung auf b28a65dcf umfasste 868 Dateien, 450 Ausgaben in 116 Manifesten und 20.402 Kennzahlen aus 36 Vergleichen. Die unvollständigen Reihen blieben ausgeschlossen.

## 2026-12-27 12:57 · 384 · Prüfstand · Messhistorie und volatile Minuteneingänge trennen

- Die unveränderte Trio-Speichermethode akzeptiert nur Abstände größer als 210 Sekunden. Bei Minutensignalen verpasst eine Auswahl aus den gespeicherten Werten deshalb bereits Minute fünf. Der Prüfstand prüft nun den jüngsten lokalen SGV-Eingang nach dem vorherigen Synchronisationszeitpunkt, sobald die üblichen Schreibvorgänge abgeschlossen sind. Keine Zusatzspeicherung und keine Interpolation.
- Der vorherige Sitzungsbeleg, die erneute Quellenprüfung und die üblichen Ablaufgrenzen bleiben zwingend. Fehlgeschlagene Nachtragungen und Widersprüche am jüngsten Zeitpunkt können keine Abfrage auslösen. Hintergrundaufgabe auch im Fehlerfall beenden. Neun neue Mutationen prüfen Speicherfilter, Zeitstempel, SGV-Quelle und Fehlerschranken.
- Isolierte Swift-Probe mit der aus 3491b2b12 unverändert gelesenen Filtermethode, einem reduzierten Eingabetyp und dem lokalen Automaten. Bei 61 Minutenwerten in einer Stunde jeweils 16 gespeicherte Werte. Im alten Anschluss nur ein Takt und danach Stopp, im neuen 13 Takte und 48 übersprungene Eingänge. Alle 14 Kombinationen aus Einzel- oder Mehrfacheingang, altem oder neuem Anschluss, Verzögerung und Intervall bestanden nach Korrektur der erwarteten Speicherfolge für das 75-Sekunden-Beispiel und der anfänglichen Historie in der Testumgebung.
- Isolierte Typprüfung beider neuen Swift-Suiten und Parser für die App-Änderungen bestanden. 17 Hilfstests, 988 Swift-Quellen, 22 Namen und 1.021 Verweise geprüft. Paketlauf und Wiederholung mit dem echten App-Datentyp auf Apple-Hardware noch offen. Keine Prüfung eines Treibers.

## 2026-12-27 13:01 · 385 · TA‑21 · Beide Mischungen gegenüber Trio 1.1.0 in der Hauptgruppe

- Beide Mischungen erreichen 12/14 Punktschranken und verfehlen zweimal die Zielzeit bei sinkendem Bedarf. Sieben unterstützte Intervallbedingungen mit gelernten Gewichten, vier mit gleichen. Bei mindestens zwei eingesparten Änderungen bleiben die Unsicherheitsintervalle mit Gleichstand vereinbar.
- Lernend gegen Trio bei dauerhaften Sprüngen 5/8 und 7/9 Eingriffe, beim vorübergehenden Anstieg 7/4. Die beiden eingesparten Eingriffe beim Abfall stammen aus einem einzelnen Verlauf. Nach dem kurzen Abfall verliert der Folgetag 1,194 bzw. 1,172 Punkte Zielzeit.
- Beide Rechnungen aus dem vollständigen TA‑21-Archiv und der ursprünglichen veröffentlichten TA‑01-Gruppe wiederholt und geprüft. Die Hovorka-Übertragung bleibt separat.

## 2026-12-27 13:04 · 386 · Prüfstand · Asynchrone Eingangsverarbeitung reproduzierbar nachspielen

- Die Prüfdatei übernimmt Trios asynchrone Eingangsverarbeitung bis auf den Empfänger der einzigen flüchtigen Stichprobe und extrahiert die tatsächliche Abstandsregel aus der mit SHA-256 geprüften Speicherdatei. Dienste, Glättung, Datenbank, Datentyp und Gerät sind örtliche Testkomponenten. Der Verarbeitungsweg bis zur virtuellen Bestätigung verwendet die ursprüngliche Zustandsmaschine.
- Im isolierten Vorlauf mit eigener Kopie der aktuellen Zustandsmaschine bestanden 60 Stundenfolgen mit 780 Takten sowie Schreib-, Quellen- und Wiederanlauffehler. Die drei Quellprüfungen, insgesamt 20 Hilfstests und 1.027 Dokumentationsverweise bestanden. Der neue Aufruf hat den älteren Debug-Bau erwartungsgemäß verworfen. Gegenprobe direkt mit dem neu gebauten Paket nach dessen Fertigstellung.
- Dies ist keine Prüfung des Apple-Betriebssystems, der Datenbank oder eines physischen Treibers. Die Kontrolle auf einem geeigneten Apple-Host bleibt offen.

## 2026-12-27 13:05 · 387 · TA‑22 · Neue Reizfolgen im ersten Stoffwechselmodell

- 160 Tripel, 737.280 nachgerechnete Entscheidungen, 1.459.380 bewertete Prognosen über beide Erweiterungen. Wiederholung der Auswertung ohne Rohcache bestanden. Manifest ebc3b5a647f4c915861d5e6cd7edb159bb2c806bd307570b954a2d2c832d7dff.
- Im lernenden Arm 729.690 abgeschlossene Vorhersagen, annähernd die angestrebten Randhäufigkeiten, aber höherer Quantilverlust in allen 160 Fällen. 8/14 gegen die festen Grenzen, 12/14 gegen TA‑01. Keine eingesparte Profiländerung. Mehr Rettungen nach dem vorübergehenden Anstieg. Nur zwei bekannte Profile.
- Die zweite neue Reizgruppe läuft mit denselben Parametern. Keine neue Originalgruppe für diese Reizfolgen.

## 2026-12-27 13:13 · 388 · TA‑21 · Übertragung der Mischung auf frühere Hovorka-Profile

- 480 Läufe, 60.992 ausgewertete Expertenstunden. Alle 160 Kontrollverläufe gegen TA‑03 identisch. Manifest `c57ec6eeaca9ab3619b077460e3217be019ff3f68e3c784c328232aa834ea058`. Auswertung nach dem Schreiben erneut geprüft.
- 10/14 gegen gleiche Gewichte, 12/14 gegen TA‑01. Von 117 besseren Vorhersageverlusten nur zwei mit weniger Änderungen ohne schlechtere Glukosezeit. Abgleich mit Trio folgt getrennt.

## 2026-12-27 13:15 · 389 · TA‑04 · Direkter Vergleich der Kombination und 80 Referenzkurven

- Die letzten zehn Fälle 208 vervollständigen die Gruppe. 80/80 Originaltrajektorien im vorab gesicherten Release-Build `98ed19001`. Messdatei `b971d029fdb3d4de141d10e6d2ccf20d388cc016867babd89c8a56a1414e28ed`. Alle acht iPhone-Dateien gegen Rohdaten erneut geprüft.
- Hauptvergleich Kombination gegen Trio 10/14, sieben Intervalle erfüllt. Zwei zusätzliche niedrige CGM-Werte bei 202 ohne niedrigen Plasmawert. Unveränderte Änderungszahl im Anstieg. Beim Rückgang zwei Änderungen weniger, aber weniger Zielzeit und mehr Rettungen unter täglicher Prüfung. Separat erster Entwurf 7/14 und spätere Verlaufserweiterung 11/14.
- Vergleich der längeren Prüfintervalle läuft in eigener Referenzgruppe. Die neuen Aufschlüsselungen dieser 80 Fälle werden getrennt gesichert.

## 2026-12-27 13:16 · 390 · TA‑22 · Interaktive Vorhersagen im bestehenden iPhone-Prüfstand

- Im Einzelfall zwei eigene synthetische Regelkreise nach explizitem Start. 320 Ausgangsfälle, 160 Übertragungsfälle und 256 Störungen. Wahl zwischen festen Prognoseabständen, erstem Entwurf und vorhandener Trio-Referenz. Keine zusätzliche Geräteanbindung.
- Die Zeitwahl für 60 und 150 Minuten rekonstruiert die zum Ausgabezeitpunkt tatsächlich vorliegenden Schätzungen und ihre späteren Messwerte. Auflösung, Meldungskontext, Verluste und verworfene Prognosen werden getrennt dargestellt. Bei ungeordneten Grenzen entfällt der Bereich. Gemeinsame abbrechbare Berechnung für TA‑21 und TA‑22.
- 18 portable Tests in fünf Suiten in einem getrennten Swift-Runner bestanden, einschließlich Abbruch, Auswahlwechsel und asynchronem Sensorpfad. Apple-Quellen geparst, SwiftPM-Archivtest typgeprüft. Vollständiger Archivabgleich folgt nach Auswertung der drei Gruppen. Rendering und Gerätebetrieb auf Apple-Hardware bleiben offen.

## 2026-12-27 13:17 · 391 · TA‑06c · Referenzverteilung in den Hovorka-Profilen 201 bis 208

- 40 fest eingestellte Referenzverläufe mit 69.120 Takten. 82,28 % der Sensortakte unter 70 zwischen 185 und 300 Minuten nach der letzten Meldung. Anteil an allen Messungen des Fensters 4,52 %. Getrennte Nenner für Modellplasma und Rettungen.
- Ergänzend zu den iPhone-Änderungen in 390 sind Isolation, Projektstruktur, 1.049 lokale Links und die 20 Supporttests bestanden.

## 2026-12-27 13:17 · 392 · TA‑09 und TA‑09b · Referenzvergleich für die 200 Termine auf 201 bis 208

- 440 bzw. 600 Historien, je 270 gepaarte Kennzahlen. Kombination 184 und Gedächtnis 188 von 200 Terminen. Mit hybrider Regel 88 und 87. 18 bzw. 14 Änderungen gegenüber 19 bei täglich geprüftem Trio.
- Beim Anstieg behalten alle zwei Änderungen bei. Beim Abfall weniger, aber auch weniger Zielzeit. Die symmetrische Gegenprobe mit gleichem Vorlauf für Trio wird getrennt ausgewertet.

## 2026-12-27 13:18 · 393 · TA‑10c · Belastung nach kurzer Bedarfsänderung bei 201 bis 208

- Unveränderte 80 Referenzläufe gepaart mit beiden Filtern. 9/14 bzw. 10/14 Punktbedingungen. Nach 48 Stunden jeweils acht statt fünf Faktorreaktionen bei dauerhaften Änderungen und keine Fehlreaktion bei konstantem Bedarf.
- Eintägiger Rückgang mit festem Profil kostet am Folgetag 5,64 bzw. 6,21 Prozentpunkte Zielzeit. Mittlere begrenzte Rückkehrdauer auf 29,83 bzw. 33,08 statt 10,81 Stunden verlängert. Sieben Dateien sowie der frühere Bestand anhand beider Manifeste bestätigt.

## 2026-12-27 13:21 · 394 · TA‑12 · Grenzen der Einsparung durch die Kombination bei 201 bis 208

- Die eigene Sechstagesvorgabe erfordert beim Anstieg die beiden täglichen Änderungen und beim Rückgang mindestens sechs der sieben. Nach kurzfristigem Abfall drei von fünf für die Gesamtzeit, aber alle fünf bei tagesweiser Bedingung.
- Gemeinsames tägliches Trio-Ziel unter allen 32 angebotenen Terminplänen in drei von acht Anstiegen und fünf von acht Rückgängen über sechs Tage unerreichbar. Kein Fall mit gesichert geringerem Minimum in diesen beiden Gruppen. Alle drei Ausgaben unabhängig wiederholt.

## 2026-12-27 13:22 · 395 · TA‑01 · Fünftes Profil mit wechselnder Nachstellregel

- Beide Startwerte für Profil 007 abgeschlossen. Das fortlaufende Originalarchiv mit strenger und großzügiger Prüfung umfasst jetzt 40/64 Fälle. Prüfsumme `207a3123141a54830b5655f3841f94f539cf2fcd3bfaa4ef18498d67b9b43ee2`.
- Vier direkte Kontrollen über 1.363.162 Bytes vor und nach der Sicherung identisch. Keine vorzeitige Auswertung einzelner Profile.

## 2026-12-27 13:23 · 396 · TA‑13 · Abstand und dauerhafte Rückkehr zur eigenen stabilen Kurve auf 201 bis 208

- Die Kombination liegt bei beiden dauerhaften Bedarfsänderungen in allen acht Paaren näher an ihrer stabilen Kurve. Trotzdem liegt in den ersten 24 Stunden keine dauerhafte Annäherung vor. Zwei bzw. vier Fälle haben mindestens einen ungünstigeren absoluten Sensoranteil.
- Nach kurzem Rückgang acht statt fünf Rückkehrer binnen 24 Stunden, aber schlechtere absolute Zielzeit am ersten Folgetag. 80 Rohverläufe und acht Analysetabellen mit Eingangsprüfung und erneutem Rechenlauf bestätigt.

## 2026-12-27 13:25 · 397 · Ergänzende Aufschlüsselung der niedrigen Zeiten

- Die bei TA‑04 beobachtete Differenz zwischen niedrigen Sensorzeiten und Rettungszahl motiviert eine ausdrücklich nachträgliche Auswertung bereits erfasster Größen. Elf vordefinierte Vergleiche mit 1.816 Paaren, getrennt nach Versuchsbedingungen. Auch Gleichstände und Überschneidungen werden erfasst.
- Keine neue Reglerauswahl, keine Umdeutung der bisherigen Ziele. Die Auswertung nutzt die unveränderten Definitionen in `metrics.py`. Der zugehörige iPhone-Entwurf wird noch außerhalb der laufenden Paketkompilierung geprüft.

## 2026-12-27 13:28 · 398 · Getrennte Zähler und Paarprüfungen für niedrige Werte

- `exposure.py` liest je Gruppe alle vorab festgelegten Zellen, rekonstruiert ganzzahlige Minuten und verlangt identische Reize, Beobachtungszeit und die vollständige Tabelle. Drei Dateien je Gruppe mit Summen, allen Einzelfällen, Überlappungen und Prüfsummen. Getrennte Gruppen pro TA‑11-Startwert.
- Sechs Tests bestanden. Alle 1.816 linken Eingangszeilen überprüft. Grenzfälle für kurze Abschnitte, mehrere tiefe Folgen innerhalb einer längeren, gemeinsame Gründe, ungleiche Beobachtungszeit, fehlende Eindeutigkeit und Manipulation einer Ausgabedatei. Ergebnisse folgen jeweils erst nach Abschluss beider Seiten.

## 2026-12-27 13:28 · 399 · TA‑14 · Aufschub und tägliches Trio auf den Profilen 201 bis 208

- Die Kombination mit einmaliger Auslassung ergibt 15 statt 19 Änderungen über 40 Fälle, das Gedächtnis elf. In beiden Fällen günstige Mittelwerte über alle Szenarien, dagegen nur ein bzw. zwei Einzelfälle mit allen Bedingungen, 24 bzw. 20 mit mindestens einer schlechteren Verlaufsgröße.
- Der dauerhafte Abfall bleibt bei der Zielzeit ungünstig. Der erste Entwurf mit Aufschub benötigt 24 statt 19 Änderungen. 120 Paare, Gruppierung und Profilanalyse nach dem Schreiben bestätigt.

## 2026-12-27 13:29 · 400 · Niedrige Werte in den 320 Hauptpaaren

- Die erneute Berechnung ohne Schreibzugriff bestätigt alle 320 Vergleiche. Bei täglicher Prüfung und dauerhaftem Rückgang 1.365 statt 2.160 Minuten unter 70, 26 statt 41 Abschnitte ab 15 Minuten, 25 statt 41 Rettungen.
- 009/4103 spart eine Änderung bei günstigeren Sensoranteilen und dennoch mehr einzelnen niedrigen Abschnitten. 009/4101 bei konstantem Bedarf hat weniger niedrige Minuten und mehr simulierte Rettungen.
- Typprüfung der inzwischen gesicherten 183 gemeinsamen Swift-Dateien mit 72 portablen Testdateien ohne Paketflag bestanden. Keine Gleichsetzung mit einem Xcode-Build.

## 2026-12-27 13:32 · 401 · TA‑15 · Einzelfall mit günstigeren Sensoranteilen und längerer niedriger Modellplasmazeit

- Die Kombination auf 201–208 erfüllt beim dauerhaften Abfall für ein Profil die Einsparung und alle sechs Sensorbedingungen. Kein Erfolg für beide Richtungen. Unter zusätzlichen Bedingungen an Modellplasma und Rettungen bleibt kein Erfolg im Abfall.
- Profil 202/9101 bei täglicher Prüfung hat 25 Minuten weniger unter 70 am Sensor und 130 Minuten mehr im Modellplasma. Vier auf sieben Sensorabschnitte ab 15 Minuten, fünf auf sieben Rettungen. Beide Rohdateien getrennt nachgerechnet. 165 bzw. 115 Minuten gleichzeitig unter 70 an beiden Messorten.
- 240 Einzelfälle in sechs TA‑15-Vergleichen und 80 deskriptive Paare samt Quellen und Summen erneut geprüft. Alle negativen Verläufe bleiben erhalten.

## 2026-12-27 13:32 · 402 · TA‑01 · 24 vollständige Originalfälle der Modellvarianten

- Die zwölf Fälle von 004 ergänzen die feste Vergleichsbasis der Varianten von Ausgangsprofil und Rettungsannahme. 24/96 geprüft. Zwischenstand `79239b123c6857dc6ce71dae6d7a09401684a4fc36577b74c76a2817767f077f`.
- Die Zeitüberschreitung der ursprünglichen Ausführung bei 004/7101 stabil, `quest`, wurde mit demselben Programm und identischen Argumenten neu gerechnet. Nach der ersten Serie wird der komplette Satz nochmals durch das ursprüngliche Kampagnenprogramm geprüft. Kein Ausschluss.

## 2026-12-27 13:33 · 403 · TA‑22 · Neue Reizfolgen für vier Hovorka-Profile

- 320 vollständige Tripel, 1.474.560 nachgerechnete Entscheidungen und 2.905.922 abgeschlossene Vorhersagen. Wiederholte Auswertung bestätigt. Manifest `23ce20ad7c764585bd209dd56d95debe5d3c4630d32d9870f841bb74781aac36`.
- Auf dem lernenden Verlauf sinkt der Verlust in 256 von 320 Fällen. Davon 165 mit mindestens einer schlechteren Glukosezeit gegenüber der festen Variante. Vier mit weniger Änderungen ohne schlechtere Glukosezeit. 10/14 gegenüber festem Abstand, nur 2/14 gegenüber dem ersten Entwurf. Keine Parameteränderung.

## 2026-12-27 13:33 · 404 · TA‑16 · Erreichbare Reaktionsgrenzen auf den Profilen 201 bis 208

- Die drei zusätzlichen 24-Stunden-Treffer der Kombination beim Anstieg stammen vollständig aus durch Trios Faktorgrenze ausgeschlossenen Fällen 201, 205 und 206. Innerhalb der fünf offenen Paare vier zu vier.
- Beim Abfall ist die Untergrenze für 208 relevant. Unter den sieben offenen Paaren bleiben sieben zu fünf nach 24 Stunden und sieben zu sechs nach sechs Tagen. Die ursprüngliche Auswertung bleibt unverändert. Drei Tabellen und Nachweis unabhängig neu geprüft.

## 2026-12-27 13:34 · 405 · TA‑17 · Beobachtbare Reaktion der simulierten Tagesmenge auf 201 bis 208

- 40 Referenzkurven, 192 gepaarte Tage und fünf Auswertungstabellen geprüft. Innerhalb des ersten Tages bei Anstieg acht von acht Reaktionen der Tagesmenge auf beiden Seiten, aber vier von acht Faktorreaktionen bei Trio relativ zur stabilen Gegenprobe.
- Beim Abfall sechs bzw. sieben Mengenreaktionen, darunter fünf ohne gleichzeitigen Faktortreffer bei Trio. Die Glukosebedingung gelingt im ersten Tag keiner Variante. Getrennte Auswertung beider Folgetage nach kurzen Störungen.
- Wiederholung aus einem isolierten Git-Archiv von Stand 400 bestätigt 509 Ausgaben mit 129 Manifesten in 952 Dateien, 39 Vergleiche mit 22.049 Kennzahlen und 58 Projektpakete. Seither hinzugekommene Daten werden erneut geprüft.

## 2026-12-27 13:35 · 406 · TA‑18 · Symmetrische Vorprüfung von Kombination und Trio bei 201 bis 208

- 57.800 Teilverläufe über 200 mögliche Tagesprüfungen, 54 Fristgruppen, 324 Vergleiche und 240 Paare. Nachrechnung vollständig, keine Verletzung der erreichbaren Änderungen.
- 15 Minuten Vorlauf 184 gegen 184 Termine, zehn Minuten 22 gegen 29. Dabei 18 gegen 19 Änderungen. Bei zehn Minuten ein gemeinsamer Einzelfall mit günstigeren Arbeits- und Sensorgrößen, keiner mit zusätzlicher Forderung an Plasma und Rettungen.

## 2026-12-27 13:35 · 407 · TA‑19 · Keine Gewichtung auf 201 bis 208 spart Änderungen beim Anstieg

- Die fünf betrachteten Verfahren sparen bei dauerhaftem Anstieg in keinem der acht Profile eine Änderung gegenüber Trio. Damit kann keine nichtnegative Gewichtung alle 14 Bedingungen erfüllen.
- Alle 16.777.216 geordneten Ziehungen je Verfahren bestätigen dies, bei 70 einzelnen Intervallentscheidungen keine Abweichung gegenüber der Monte-Carlo-Rechnung. Einzelprofilentfernung und Verteilungen wiederholt geprüft.

## 2026-12-27 13:36 · 408 · TA‑20 · Gemeinsame Erstentscheidung bei unbekannter Dauer in 201 bis 208

- Die Auswertung aller 96 künstlichen Paare auf der Basis von Trio und sechs Varianten wurde unabhängig wiederholt. Bei 202 mit sinkendem Bedarf benötigt die Kombination mindestens eine Änderung in der dauerhaften Welt, keine in der kurzen. Die für beide möglichen Verläufe gemeinsame erste Wahl hebt das Minimum der Summe von eins auf zwei.
- 128 von 256 zulässigen Paaren mit derselben Erstentscheidung sparen gegenüber den beiden täglichen Trio-Verläufen jeweils mindestens eine Änderung bei Erhalt der drei Sensoranteile. Die Modellplasma-Gegenprobe bleibt separat sichtbar.

## 2026-12-27 13:36 · 409 · Niedrige Werte des Mahlzeitengedächtnisses auf 301 bis 308

- Die niedrige Sensorzeit sinkt beim täglichen Rückgang in sechs der acht Paare, bei 306 aber mit einem zusätzlichen Abschnitt und weniger Zielzeit. In den beiden Paaren mit weniger Änderungen und günstigen oder gleichen Sensoranteilen keine zusätzliche Zunahme von Abschnitten oder Rettungen.
- Bei 308 sind im Anstieg 30 Minuten niedrig, davon 20 am Stück. Alle 80 Paare und zehn Gruppen gegen die Quellen geprüft.

## 2026-12-27 13:39 · 410 · Sensor und Modellplasma nach dem Abschluss eines virtuellen Versuchs

- `app_plasma.py` erzeugt zu einem vollständig geprüften Sensorpaket nach dem Lauf eine getrennte Liste der Bereichswechsel des Modellplasmas. Jede Projektion verlangt die Identität des vollständigen Rohverlaufs und aller 1.728 Sensorwerte. Keine Abgaben oder Modellparameter in der Ergänzung.
- Eigene Zählung für zeitgleiche Unterschreitung, einseitige Unterschreitung, beidseitige Nichtunterschreitung und zwei Fälle mit Sensorlücke. Die ungerundeten Punktwerte werden getrennt vom späteren Tiefstwert behandelt. Die sechs Kategorien müssen je Schwelle exakt 8.640 Minuten ergeben.
- Fünf Tests bestanden, darunter 5.460 mögliche kurze Bereichsfolgen, exakte Grenzen, Lücken, eine verwechselt zugeordnete Quelle und unzulässige Übergänge. Archivierung der bereits geprüften Gruppen läuft.

## 2026-12-27 13:42 · 411 · Zeitgleiche Sensor- und Plasmakategorien der Referenz auf 201–208 und 301–308

- Die Modellbereiche von 160 vollständigen Trio-Verläufen direkt aus den archivalisch gebundenen Rohdaten bestimmt. 16 separate Projektdateien und 320 Zeilen mit sechs Kategorien. Abgleich ohne Rohdaten erfolgreich.
- Bei 301–308 und täglicher Kontrolle im Rückgang unterscheiden sich die beiden Summen unter 70 um lediglich zehn Minuten, die Seite der Grenze aber in insgesamt 1.200 Minuten. Die spätere Darstellung wird nie als Eingang des Reglers verwendet.

## 2026-12-27 13:45 · 412 · Zeitgleiche Sensor- und Plasmakategorien der Hauptreferenz

- 320 vollständige virtuelle Originalreferenzen für 003–010 mit den 32 unveränderten Sensorpaketen abgeglichen. Zusätzliche Bereichswechsel ohne Modellparameter. Die 640 Schwellenzeilen und 32 Projektdateien aus den Rohwerten sowie ohne Cache bestätigt.
- Bei täglicher Prüfung und Rückgang 1.190 Minuten gleichzeitig unter 70, 970 nur im Sensor, 495 nur im Modellplasma. Drei isolierte Swift-Tests der Klassifizierung und Fallbindung bestanden.

## 2026-12-27 13:50 · 413 · Isolierte Prüfung der vollständigen Sensor- und Statuskette

- Die portable Release-Fassung mit dem App-Eingang und dem ursprünglichen Speicherfilter erneut ausgeführt. Alle 60 einstündigen Folgen und 780 virtuellen Takte einschließlich der Fehlerfälle bestanden.
- Neue eigenständige Prüfung mit unveränderten App-Methoden für Speicherung, beide Bereitschaftsprüfungen, Statusabruf, Schleifenmeldung und APS-Einstieg. 48 vollständige Wege mit bis zu fünf Antworten und genau einem Modellschritt bestanden. Abbrüche, Quellenwechsel, ungültige Antworten und negative Treiberzustände ebenfalls geprüft.
- 24 Supporttests bestanden. Zwei gleichnamige Signaturen in Protokoll und Implementierung erforderten eine exaktere Abgrenzung im Test. Nur lokale Warteschlangen, Modelle und Statusobjekte. Kein Gerät, Apple-Build oder Funkversuch.

## 2026-12-27 13:59 · 414 · Reserve für die letzten direkten Einzelverläufe

- Die verbleibenden festgelegten Reihen können freie Prozesse vom Listenende her nutzen. Das betrifft nur den logarithmischen Referenzarm, Modellvarianten und die Prüfung mit längeren Abständen. Keine Auswahl nach Messwerten, kein Eingriff in Hauptlauf oder Ergebnisdateien.
- 15 Tests des historischen Einzelaufrufs und der Verteilung bestanden, darunter drei gleichzeitig gestartete Prozesse, Wiederanlauf nach Fehler und unveränderte vorhandene Dateien. Zeitüberschreitungen im Hauptlauf erfordern weiterhin eine vollständige Wiederaufnahme vor dem Export.

## 2026-12-27 14:07 · 415 · TA‑22 · Hauptgruppe 003–010 mit fester und gelernter Prognosespanne

- 960 Verläufe, 1.474.560 Takte der Zusatzsuche und 2.917.886 ausgewertete Prognosen. Alle Vergleiche aus dem Archiv erneut berechnet. In 86 von 320 Verläufen bessere Prognose auf derselben Messfolge, davon 42 mit mindestens einer schlechteren Sensorzeit gegenüber festen Grenzen im separaten Regelkreis.
- Je sechs von 14 Punktbedingungen gegenüber festen Grenzen und erstem Entwurf. Beide Varianten gegen Trio 12/14. Täglich bei Rückgang mit Lernen sechs statt neun Änderungen, aber 0,307 Prozentpunkte weniger Zielzeit. Nach einem eintägigen Rückgang am Folgetag 2,799 Punkte weniger. Bekannte Hauptgruppe, keine neue Auswahl.

## 2026-12-27 14:09 · 416 · TA‑22 · Übertragung auf 101–108

- 480 Verläufe, alle 160 historischen Kontrollen bestätigt, 737.280 Takte und 1.452.664 aufgelöste Prognosen. Auf 106 von 160 Messfolgen kleinerer Prognosefehler, in 76 davon dennoch eine schlechtere Sensorzeit gegenüber festen Grenzen im geschlossenen Kreis.
- 8/14 Punktbedingungen gegenüber festen Grenzen. Gegen den ersten Entwurf 2/14, beim Rückgang mit täglicher Prüfung 142 statt 125 simulierte Rettungen. Die beiden internen Vergleiche nachgerechnet. Der direkte Trio-Vergleich erfordert alle Originalverläufe dieser Gruppe.

## 2026-12-27 14:10 · 417 · Apple · Ressourcen der Modellansicht im erzeugten Paket abgleichen

- Die Prüfung des gebauten Produkts umfasst jetzt auch die separaten Bereichsdateien. Vollständige Dateimenge und Bytevergleich. Nach Veröffentlichung des Referenzindex sind alle 96 Paare erforderlich.
- 25 Supporttests mit lokaler Paketattrappe bestanden. Sie decken vertauschte Identität, falsche Zuordnung sowie fehlende, zusätzliche und geänderte Dateien ab. Quellprüfung mit derzeit 106 Dateien. Kein Xcode-Lauf.

## 2026-12-27 14:13 · 418 · Nachrechnung aus einem unveränderlichen Git-Archiv

- Neuer gemeinsamer Prüfeinstieg für den späteren Abschluss. Neben beiden Bestandsverzeichnissen, Hauptberichten, Profilen, Tiefphasen und Modellbereichen sind zusätzliche Vergleiche zu Terminen, Zeitverläufen und Prognosen wählbar. Schreibende ältere Analyseprogramme erhalten eigene temporäre Ziele mit anschließendem Bytevergleich.
- 16 Tests bestanden. In einem gesonderten Git-Auszug sechs Varianten von TA‑05 und TA‑09 identisch rekonstruiert, den internen TA‑11-Bericht und Stichproben der Auswertungen TA‑12 bis TA‑22 geprüft. Für TA‑16 fehlten anfangs zwei Originalquellen in der Kopie. Nach Ergänzung alle 320 Einzelnachweise und 80 Vergleiche der Gruppe 201–208 bestätigt. Der dokumentierte Befehl archiviert nun die gesamten App-Quellen.
- Die strenge Schlussprüfung setzt das spätere vollständig versiegelte Archiv voraus. Keine Neuberechnung der Organmodelle durch dieses Werkzeug.

## 2026-12-27 14:21 · 419 · Veraltete Treiberrückrufe nach einem Quellenwechsel abweisen

- Die frühere Fassung mit lokalen, absichtlich verzögerten Rückrufen geprüft. Zwölf Prüfbedingungen schlugen fehl. Alte Zustände konnten eine neue Sensorauswahl überschreiben oder beim nächsten Start eine ältere Pumpe wiederherstellen. Eine verspätete Löschmeldung konnte den Nachfolger entfernen. Mehrere der Befunde sind Folgen derselben Meldungen.
- Die App prüft die Identität des aktuellen Treibers für Zustand, Austausch, Zeitkorrektur, Fehler und Entfernung. Beim CGM zählt auch die aktuelle Quelle. Doppelte Entfernungen werden ignoriert. Prüfung und Entfernen der Sensorquelle nach Wechsel zum Hauptaktor ohne weitere Unterbrechung.
- Die neun direkt übernommenen Methoden bestanden im isolierten Wiederholungstest. Ein zunächst mehrdeutiger Rückgabetyp der Pumpenfortsetzung wurde explizit festgelegt. Alle 28 Supporttests, Quell- und Syntaxprüfungen erfolgreich. Keine Prüfung physischer Geräte. Bereits begonnene Schreibvorgänge sind von diesem Nachweis ausgenommen.

## 2026-12-27 14:22 · 420 · TA‑01 · Sechstes vollständiges Profil mit abweichenden Prüfregeln

- Die beiden Versuchsfolgen 6101 und 6102 von Profil 008 abgeschlossen. 48/64 Verläufe in zusammenhängenden Profilblöcken gesichert. Prüfsumme `b1bb385d3657b01b83744f07623a0b1992af64a5821137ca41c3557a1201a4a7`.
- Die vier direkten Überprüfungen stimmen vor und nach der Messwertprüfung über alle 1.363.162 Bytes überein. Auswertung erst nach Profil 010.

## 2026-12-27 14:28 · 421 · iPhone · Niedrige Abschnitte und Zeitversatz im bestehenden Verlauf

- Im Einzelfall neue Navigation zu vorigen und folgenden Abschnitten unter 70 oder 54, längster Folge und erstem Minimum. Zeitzeiger und Tag ändern sich gemeinsam. Separater Vergleich von Sensor und Modellbereichen mit sechs Kategorien, einschließlich Sensorlücken. Das Beispiel 202/9101 öffnet die Kombination mit derselben Trio-Referenz.
- Die archivierten Ergänzungen sind an jede Fallkennung und den Verlaufshash im Sensorpaket gebunden. Ohne passende Ergänzung kein Modellwert. Lokal nur die Einordnung des abgeschlossenen Versuchs, kein Zugriff durch den Regler oder eine Geräteverbindung.
- Die erste Typprüfung fand vier fehlende innere Fehlerbehandlungen in Prüfmakros. Zwei entsprechende Fundstellen der Apple-Tests ebenfalls behoben. Danach 185 gemeinsame Swift-Quelldateien und 76 portable Testdateien mit App-Bedingungen typgeprüft. 20 gezielte Tests in sechs Gruppen bestanden, inklusive 215/240 Sensor- und 275/145 Modellminuten im Beispiel. Der Release-Abgleich läuft separat. Die beiden neuen SwiftUI-Tests bleiben bis zum Apple-Lauf offen.

## 2026-12-27 14:28 · 422 · TA‑23 · Vorabfestlegung der Empfindlichkeit gegenüber den Tagesgrenzen

- Die Hauptgruppe unterscheidet sich um drei modellierte Änderungen je Richtung. Zusätzliche Frage nach der Robustheit dieser Einsparung gegenüber einer um einen Messpunkt verschobenen Anzahlgrenze. Alle 81 Kombinationen, davon acht mit genau einer Abweichung. Für jeden Vergleich dieselbe Regel auf beiden Seiten.
- Die zwei eigenen Verläufe je Regler dürfen nur so lange als Beleg dienen, wie die ausgeführten Änderungen übereinstimmen. Danach nur Grenzen anhand der noch möglichen Eingriffe. Geplante Gegenproben mit allen 32 Kalendern von TA‑12 und den getrennt berechneten strengen und großzügigen Regeln.
- Festlegung vor Implementierung und Berechnung der Varianten. Frühere Ergebnisse sind bekannt. Keine erneute Reglerauswahl, keine Änderung der Zielkriterien. Hinzu kommen Hinweise für die Treiberprüfung und den späteren Archivabschluss.

## 2026-12-27 14:34 · 423 · TA‑05 · Erste fünf Referenzen mit größeren Prüfabständen

- Die unveränderte Trio-Auswertung mit dem ausgedünnten Kalender liegt für 201/9101 vor. Fünf von 40 Verläufen als Teilstand gesichert. SHA-256 der Tabelle `225801886e7cfa41f0bf14d4de535d867a93f43bfb0488cfedacd80b806df37b`.
- Die zugehörigen fünf mobilen Datensätze anhand der Rohverläufe erzeugt und gegen die Ergebnistabelle nachgeprüft. Keine Teilgruppenwertung.

## 2026-12-27 14:35 · 424 · TA‑22 · Störungen und langsame Wechsel mit festen Profilen

- 768 Versuche und 1.179.648 Entscheidungen beider Intervallverfahren, 2.308.480 auswertbare Vorhersagen. Die unabhängige Rechnung und der zweite Berichtsdurchlauf stimmen überein.
- Auf eigener Messfolge 49/256 geringere Verluste, darunter 28 Verschlechterungen bei mindestens einer Glukosegröße im geregelten Vergleich. In 15/16 Szenarien weniger Zielzeit als bei festen Grenzen. Bei starkem Rückgang als einziger Ausnahme mehr niedrige Zeit unter beiden Grenzen.
- Keine täglichen Eingriffe vorgesehen. Der getrennte Vergleich mit Trio folgt nach Abschluss der Originalreferenz.

## 2026-12-27 14:36 · 425 · TA‑11 · Drei vollständige Profile mit versetztem Start

- Die beiden weiteren Gruppen 403/9301 und 403/9302 ergänzen die feste Vergleichsbasis auf 60/80 vollständige Verläufe. Erneut beide Direktauswertungen mit insgesamt 17.248 Referenzaufrufen abgeglichen.
- SHA-256 der Teiltabelle `881ea02dc96467a9161106b64b853c54ea2caead88f4bab63aca6de0a8b13027`. Die zwei zusätzlichen iPhone-Pakete aus den Rohverläufen erstellt. Alle sechs Pakete gegen die Tabelle geprüft. Die gemeinsame Auswertung folgt mit 404.

## 2026-12-27 14:38 · 426 · TA‑23 · Entscheidungsfolgen und exakte Restgrenzen

- Die Tagesgrenzen für drei historische Prüfregeln als Stückzahlen abgebildet. Der neue Auswerter filtert die zulässigen Vergleichsverläufe bei jeder tatsächlichen Änderung. Gleiche Änderungsfolgen erfordern identische Tageswerte bis zur nächsten Entscheidung einschließlich der sechsten Tagesbilanz am Ende.
- Nach dem Verlassen aller belegten Verläufe wird nur noch das Maximum möglicher weiterer Änderungen berechnet. Unabhängige vollständige Aufzählung aller 243 Richtungsfolgen je Kalender, aller 32 Kalender und aller zulässigen Präfixe bestätigt Unter- und Obergrenzen.
- Neun Tests bestanden, darunter unbekannte Glukose bei bereits feststehender Änderungszahl, Abzweigen in den festen Verlauf und eine durch Sperre wirkungslose Änderung der Auslösebedingung. Die Gegenproben an den Simulationen folgen getrennt.

## 2026-12-27 14:43 · 427 · TA‑23 · Vergleichsprogramm und unabhängige Gegenproben

- Die Kalenderprüfung kennt im ersten Schritt lediglich zwei Ausgangsverläufe je virtuellem Fall. Der anschließende Abgleich mit den vollständig ausgeführten Alternativen bestätigt alle 66.560 Fälle, davon 59.701 mit vollständiger Folge und 63.768 mit exakter Zahl der Änderungen. Insgesamt 322.530 Entscheidungen und 382.231 Tagesbilanzen bis zum jeweiligen Ende der Belege verglichen.
- Bei den 128 Wechseln zwischen strenger und großzügiger Tagesregel der internen Verfahren stimmt jede Schranke, 88 Folgen sind vollständig und 93 Änderungszahlen exakt. Beide Kontrollen anhand der archivierten Messungen erneut verifiziert. Die gesonderte Kontrolle für die Trio-Referenz der Einstellungsreihe folgt nach deren Abschluss.
- Paarweises Auswertungsprogramm mit gemeinsamer Tagesregel für beide Seiten. Drei Zielzustände, getrennte Startabweichungen, nur vollständige Eingabereihen und keine Fortsetzung nach einem unbelegten Eingriff. 17 Tests bestanden. Noch keine neuen Grenzvarianten an den Hauptdaten berechnet.

## 2026-12-27 14:44 · 428 · TA‑23 · Erster Entwurf gegen Trio bei 003 bis 010

- 12.960 Varianten aus 160 gepaarten Szenarien und 81 vorab festgelegten Tagesregeln erneut exakt berechnet. In beiden dauerhaften Richtungen garantieren alle 81 einschließlich der acht einzelnen Verschiebungen weniger Eingriffe. Die äußeren Differenzgrenzen über die Regeln betragen −4 bis −1 und −5 bis −1.
- Beim eintägigen Anstieg +1 bis +3, beim eintägigen Rückgang −6 bis −2. Bei konstantem Bedarf immer −3. Kein Schluss auf geänderte Glukoseverläufe oder reale Prüfhäufigkeit.

## 2026-12-27 14:44 · 429 · TA‑23 · Kombination gegen Trio bei 201 bis 208

- 3.240 Varianten der Kombination im Vergleich zur festen Trio-Referenz. Gemeinsame Einsparung bei 27 von 81 Tagesregeln und bei einer der acht Einzelverschiebungen. Bei der Ausgangsregel unverändert 2/2 im Anstieg und 7/9 im Rückgang.
- Der Wechsel von 73 auf 72 hohe Fünf-Minuten-Werte betrifft beim Anstieg die Trio-Verläufe 206 und 208. Über ihre weitere Glukose wird keine Annahme getroffen. Zweiter Durchlauf exakt bestätigt.

## 2026-12-27 14:45 · 430 · TA‑23 · Mahlzeitengedächtnis gegen Trio bei 301 bis 308

- 3.240 Varianten geprüft und im Folgelauf bestätigt. Weniger Änderungen in beiden Richtungen bei 72/81 Regeln, darunter alle acht Einzelverschiebungen. Bei neun Kombinationen erlaubt die obere Grenze einen Gleichstand im Rückgang.
- Bei eintägigem Rückgang nur 18/81 garantierte Einsparungen. Unbekannte Glukose nach einer anderen Handlung bleibt von den bekannten Einsparungen getrennt.

## 2026-12-27 14:45 · 431 · TA‑23 · Abschlussprüfung und Einordnung der Unsicherheit

- Die Tagesregel-Kontrollen und alle sieben Vergleiche gehören bei vollständigem Archiv zu den Prüfungen `pairs` und `all`. Ergänzter Test für die aufgerufenen Programme. Keine nachträgliche Veröffentlichung im Prüflauf.
- 28 gezielte Tests bestanden. Im Einstieg die Empfindlichkeit gegenüber der Tagesregel von der Unsicherheit über die untersuchten Profile getrennt. Auch ein robuster Unterschied innerhalb der festen Hauptgruppe ist keine verallgemeinerbare Einsparung.

## 2026-12-27 14:49 · 432 · iPhone · Vorbereitung der nativen Ansichtstests unter Linux

- Die Vorbereitungen der vier nativen Darstellungsgruppen direkt aus den Testdateien übernommen. Asynchrone Eingaben, parametrisierte Breiten, die reine Beschriftung der laufenden Frist und die tatsächliche Bündelsuche bleiben erhalten. Die Kopie endet vor dem Zeichnen durch SwiftUI.
- Erster Lauf mit dem Debug-Modul und nach Ergänzung der Fristbeschriftung erneuter Lauf mit dem Release-Modul. Alle 22 Tests in vier Gruppen bestanden. 31 Hilfstests einschließlich drei neuer Eingabeprüfungen, 992 App-Quellen, 109 mobile Dateien und 1.196 interne Verweise geprüft.
- Keine Aussage über die Darstellung selbst, den Apple-Compiler oder die physische Geräteverbindung. Apple-Prüfung bleibt offen.

## 2026-12-27 14:58 · 433 · iPhone · Lokaler Build ohne Neuformatierung und Symbolversand

- Die reguläre lokale Xcode-Konfiguration konnte den Quellbaum umformatieren, GitHub-Releaseinformationen laden und den Crashlytics-Symbolupload starten. Alle drei Phasen aus dem experimentellen App-Ziel entfernt. Lokale Build-Informationen bleiben erhalten. Auflösung von Abhängigkeiten und Integrationen der Hersteller sind getrennt zu prüfen.
- Der vollständige semantische Projektvergleich mit 3491b2b1 bestätigt ausschließlich diese drei entfernten Phasen und die zwei früheren Icon-Flags. Alle 18 Mitglieder des Workspace vorhanden. Erste Kontrolle fand doppelte Dateinamen bei sechs Frameworks. Auswertung nach wirksamer Zielplattform ergänzt. Für jedes der 30 lokalen iPhone-Frameworks genau ein Herstellerziel mit iOS-Build.
- 35 Hilfstests bestanden und Apple-Skript auf Shellsyntax geprüft. Der Strukturtest läuft auf Apple künftig vor der Paketauflösung. Auch damit liegt kein kompilierter oder signierter iPhone-Build vor.

## 2026-12-27 14:59 · 434 · TA‑02 · Hälfte der logarithmischen Hauptreferenz

- Die vierte vollständige Profilgruppe ergänzt 40 weitere Verläufe auf 160/320. Der bestätigte Teilstand für 003–006 hat SHA-256 `82343c75d3e53b71223d0b2ccefd7558b050d6d463a7e7049197cfb62f4d5fe1`.
- Die drei früheren Einzelabbrüche durch das Zeitlimit wurden mit demselben historischen Programm wiederholt. Der Abschluss erfordert weiterhin die vollständige erneute Kampagnenprüfung nach dem laufenden Durchgang. Keine Ergebniswertung aus dem Teilstand.

## 2026-12-27 15:05 · 435 · TA‑01 · Drei Profile der Modellprüfung und unabhängiger Archivtest

- Die beiden Varianten zur Modellannahme sind für 003 bis 005 in je drei Szenarien und zwei Startwerten vollständig. 36 von 96 Originalverläufen ergeben den Teilstand mit SHA-256 `5bfe19359640858b9e6e848019f9625dcb9d4ff651a861b384c18c3afe47f7de`. Der früher wiederholte Einzellauf 004/7101 ist enthalten. Für die spätere Freigabe den vollständigen Kampagnenbefehl wiederholen.
- Ein separater, unveränderlicher Export von Stand 432 bestätigte 1.070 Dateien, 598 Ausgaben in 155 Manifesten und alle 22.049 Kennzahlen der 39 damals vollständigen Vergleichsberichte. Die Prüfung umfasst diesen neueren Teilstand noch nicht und ersetzt die abschließende Gesamtprüfung nicht.

## 2026-12-27 15:07 · 436 · iPhone · Push-Registrierung und spätere Diagnosesendungen abschalten

- Die zweite Prüfung fand trotz abgeschalteter Starttelemetrie eine verbleibende APNs-Registrierung und spätere Aktivierungsmöglichkeiten in der Diagnoseseite. Registrierung, Push-Berechtigung und Empfangsmodus entfernt. Der bisherige App-Delegate weist eingehende Fernbehandlungen unverändert ab.
- Die Diagnoseseite zeigt den lokalen Signaltest. Keine Firebase-Initialisierung oder Diagnosefreigabe. Der Client hat weder eine Zieladresse noch einen benutzerdefinierten Ausweg über die Debug-Einstellungen. Sieben Einstiegspunkte brechen vor Timer, Registrierung oder Senden ab. Die bisherigen reinen Tests für Anfrageformate bleiben möglich.
- 36 Hilfstests bestanden, darunter Veränderungen aller sieben Schutzprüfungen, dazu beide Plists, acht betroffene Swift-Dateien syntaktisch und die Bluetooth-Hintergrundfunktion in den Metadaten kontrolliert. Die Apple-Prüfung der installierten App ist ergänzt und offen. Die Aussagen betreffen ausschließlich die genannten App-Dienste.

## 2026-12-27 15:10 · 437 · iPhone · Originaltests zu Gerätekatalog und verknüpften Bildern

- Die Apple-Auswahl um alle 25 bereits vorhandenen Tests aus den drei ursprünglichen Kataloggruppen ergänzt. Sie prüfen unter anderem die gespeicherten Plugin-Kennungen, die von den Frameworks gelieferten Gerätebilder und die statischen Geräteeigenschaften. Quelltext der Tests unverändert.
- Aktuell 80 ausgewählte Testgruppen mit 313 Testdeklarationen für einen künftigen Apple-Lauf. Die Hilfsprüfung verweigert eine fehlende oder doppelte Gruppe. 37 lokale Hilfstests bestanden. Die neue Auswahl erzeugt keine Bestätigung eines Apple-Laufs oder einer Funkverbindung.

## 2026-12-27 15:23 · 438 · Bedingte Tests im Apple-Testhost korrekt zählen

- Die zuletzt dokumentierte Mindestzahl von 313 enthielt eine nur unter SwiftPM verfügbare Methode aus SelectionTests. Für den Stand 437 sind auf dem iPhone 312 Deklarationen zu erwarten. Die Testauswahl selbst bleibt gleich.
- Der Zähler wertet beide Paketbedingungen und verschachtelte Zweige aus. Offene, unbekannte oder widersprüchliche Bedingungen brechen die Auswertung ab. Fünf Prüfungen in test_apple_results bestanden einschließlich der Regression am echten Quelltext. Diese Prüfung bewertet die Auswahllogik und liefert keinen Apple-Buildnachweis.

## 2026-12-27 15:28 · 439 · Zugriff der Prüf-App auf das Gesundheitskonto ausschließen

- Die übernommene Registrierung konnte Apple Health nach Freigabe auch bei künstlichen Signalen erreichen. Berechtigungen, HKHealthStore-Registrierung und Zugänge über Dienste, Suche und Router entfernt. Der Ersatzdienst verweigert alle vier Berechtigungsabfragen, die sechs Upload- und Löschaufrufe tun nichts. Datentypen für Treiber bleiben verfügbar. Zusätzlicher Apple-Test der echten Swinject-Registrierung.
- Unter Linux die unveränderte Protokolldeklaration und Dienstklasse separat mit zwei leeren Typen statt HealthKit kompiliert und alle zehn Zugänge aufgerufen. Alle Verweigerungen bestätigt. Native Dateien geparst. 39 Hilfsprüfungen erfolgreich, einschließlich Mutationen am Dienst und der zusätzlichen Trennung von ReviewSensitivity vom Geräteeingang.
- Die Quellprüfung ersetzt weder Signaturprüfung noch iOS-Test oder physische Trennung. Nächster Schritt ist der Abgleich der tatsächlich signierten Berechtigungen eines lokalen Entwicklungsprodukts.

## 2026-12-27 15:31 · 440 · Signierte Entwicklungsprodukte des Prüfstands lokal kontrollieren

- Research/Support/check_signed.py prüft ein schon signiertes Geräteprodukt auf dem Mac mit den Apple-Werkzeugen lesend. Die vier vorhandenen ausführbaren Pakete müssen zum selben Forschungszweig, Team und Präfix gehören, mit genau den vorgesehenen App-Gruppen. Zusätzliche Berechtigungen einschließlich HealthKit und Fernbenachrichtigungen scheitern. Die iPhone-Prüfung übernimmt den bisherigen Bytevergleich der Forschungsdaten.
- Keine Änderung von Profilen, kein Auslesen der Gerätefreigaben, keine Signierung, Installation oder Übertragung. Die Konsolenausgabe enthält keine Team- oder Gerätekennungen. Dokumentation in Research/DEVICE_MATRIX.md. Die Eingabedatei für lipo steht jetzt in beiden Kontrollen vor der variablen Architekturliste.
- 45 lokale Tests erfolgreich einschließlich sechs neuer Signatur- und Strukturtests mit künstlichen Verzeichnissen und lesenden Werkzeugattrappen. Nach der lipo-Änderung alle sechs nochmals erfolgreich, Shell-Syntax geprüft. Unter Linux verweigert der echte Befehl die Ausführung wie vorgesehen. Die tatsächliche Apple-Prüfung steht aus.

## 2026-12-27 15:34 · 441 · TA‑01 · Drei vollständige Profile mit je 32 Störversuchen in Trio

- Die Originalreferenz hat in den Reizfolgen 5101 und 5102 alle 16 Szenarien für 003 bis 005 abgeschlossen. 96/256 in stress-trio.partial.csv gesichert, SHA-256 7be1f64715e204d6e5a3f9c739ec5cb2e65bee22660836927d87430225617c37. Alle 16 direkten Referenzkontrollen wiederholt und 5.534.572 Bytes abgeglichen.
- Beide iPhone-Dateien pro Profil aus den Rohkurven erzeugt. Alle sechs Pakete auch unabhängig von den Rohdaten auf Übereinstimmung mit den gespeicherten Kennzahlen und dem jeweiligen Zeitraster geprüft. Fehlende Messwerte bleiben leer. Gemeinsame Auswertung erst nach den übrigen fünf Profilen und den Spätkontrollen.

## 2026-12-27 15:35 · 442 · TA‑24 · Ausgleich gegenläufiger Ziel- und Tiefzeiten vorab festlegen

- Zusätzliche beschreibende Frage nach den bereits sichtbaren Mittelwerten und Tiefphasen. Der Plan legt vor Berechnung der neuen Matrizen die vollständigen sieben App-Gruppen, die 1.016 Paare, das Fünf-Minuten-Raster, beide Messgrößen, die Abgrenzung der Lücken und die Reihenfolge der Achsen fest. Keine Anpassung der Kriterien oder der Regler.
- AGENTS.md benennt außerdem die Grenzen der lokalen Tagesregelansicht von TA‑23. Als Nächstes zeitliche Paarung, Übereinstimmung mit den alten Tabellen und Gegenrechnungen umsetzen.

## 2026-12-27 15:37 · 443 · TA‑24 · Minuten je Messbereich auf zwei Wegen zählen

- Die Matrix aus den vier zeitgleichen Bereichen wird gegen unabhängige Mengen der Fünf-Minuten-Positionen geprüft. Jedes Ergebnis trägt gemeinsame, nur bei Trio, nur beim Lernverfahren erfasste und gegenüber Trio veränderte Minuten. Auftreten beider Richtungen wird pro Zeitabschnitt am einzelnen Paar bestimmt. Eine Summe über Tageskennzeichen wäre für den Sechstagesvergleich falsch.
- Sechs Tests erfolgreich. Alle 16 Zellen, die Grenzwerte, gegenläufige Tage mit Nettodifferenz null, Lücken, Modellwerte, widersprüchliche Ausgangssummen und doppelte Paare geprüft. Nächster Schritt ist der Abgleich der gesicherten Original- und Lernkurven.

## 2026-12-27 15:40 · 444 · TA‑24 · Lernkurven mit den beiden Originalarchiven abgleichen

- Die Lernseite der sieben App-Vergleiche wird aus ihren Rohdateien abgeleitet und gegen die veröffentlichten Prüfsummen, Tageswerte und Gesamtwerte geprüft. Sensor- und Plasmaklassen des Originals kommen aus den vorhandenen iPhone-Ressourcen. Das neue Archiv enthält nur Darstellungsdaten. Kein Import in die App und kein Weg zu einer Regelentscheidung.
- Ausführungsanleitung und Dateiformate in Research/Study/CLOCK_OVERLAP_RUN.md. Die Schlussprüfung enthält jetzt den erneuten Offline-Abgleich aller sieben Gruppen. 16 Tests bestanden. Erster Lauf über 80 Paare der Kombination, 1.120 Zeilen und 140 Summen erfolgreich aus den Rohdaten und nochmals ohne Rohdaten. Auswertungen je Datensatz gesondert sichern.

## 2026-12-27 15:41 · 445 · TA‑24 · Kombination bei 201–208

- 80 Paare der Kombination im Vergleich zum Original. Beide Messgrößen je Tag und gesamt in 1.120 Abschnitten und 140 Gruppensummen verifiziert. Die erzeugten Kurven sind mit den Rohdaten und nochmals offline abgeglichen.
- Tägliche Prüfung, Minderbedarf. Sensorzeit unter 70 nur mit Trio 72,5 und nur mit der Kombination 63,125 Minuten im Mittel. In fünf von acht Paaren kommen beide Richtungen vor. Bei 202/9101 dreht sich auch die Zielzeit von +105 Minuten im Sensor zu −75 im Modellplasma.

## 2026-12-27 15:41 · 446 · TA‑23 · Die 81 gemeinsamen Prüfregeln in Trio selbst berechnen

- Die lokale Gruppenauswertung sammelt die nach Tag getrennten Sensorminuten der jeweils vier tatsächlich vorliegenden Verläufe pro Paar. Bei abweichendem Entscheidungsverlauf trennt sie beobachtete Tage von der noch möglichen Zahl der Änderungen. Die Swift-Fassung verwendet dafür eine geschlossene Zählformel. Getrennte Gruppen nach Startabweichung und erster abweichender Einzelfall je Szenario und Regel.
- 17 Tests aus ReviewSensitivityTests und CohortTests bestanden. Der gemeinsame Kern mit 186 Dateien und 78 portablen Testdateien wurde auch ohne Paket-Schalter typgeprüft. Der Abgleich der Swift-Zahlen mit den archivierten Python-Ergebnissen läuft jetzt im optimierten Paket. Der archivierte Stand vor diesem Zusatz hatte bereits 13 Tests in sieben Gruppen bestanden.
- Die technische Grenze zum Geräteeingang ist seit Zwischenstand 439 abgesichert. Die Darstellung wird getrennt gesichert. Dies ist ein rückblickender Vergleich. Aus den geänderten Schwellen entsteht kein neuer Glukoseverlauf.

## 2026-12-27 15:42 · 447 · 81 Tagesregeln in der iPhone-Gruppenansicht erkunden

- Die Ansicht des bestehenden Trio-Targets zeigt nur bei vollständiger Gruppenauswahl, bei wie vielen Regeln die Einsparung in beiden Richtungen belegt, offen oder ausgeschlossen ist. Alle vier Grenzen sind einzeln wählbar. Jede öffnet die zugehörigen Zahlen und bei Abweichung ein belegtes Paar. Die Modellverläufe und App-Einstellungen bleiben unverändert.
- Ergänzt die geräteunabhängigen Eingaben und die eigentlichen SwiftUI-Darstellungstests für 320 und 393 Punkte. Syntax der drei nativen Dateien geprüft. Die Auswahl für den iOS-Testhost umfasst mit dem Health-Diensttest 319 Deklarationen in 81 Gruppen. Vollständiges Apple-Rendering und Gerätebau bleiben offen. Die Eingaben nach der laufenden optimierten Übersetzung erneut prüfen.

## 2026-12-27 15:43 · 448 · TA‑24 · Mahlzeitengedächtnis bei 301–308

- 80 Paare und 1.120 Abschnitte aus dem Roharchiv der Mahlzeitenkoordination neu geprüft. Der zweite Durchgang kommt ohne das Simulationsverzeichnis aus.
- Bei täglicher Prüfung und Rückgang treten in allen acht Paaren beide Richtungen der Zielzeit auf. 273,75 gegenüber 270 exklusiven Minuten ergeben +3,75 netto. Im Profil 308 ist die modellierte Tiefzeit unter 70 über 220 Minuten länger, obwohl der Gruppenmittelwert sinkt.

## 2026-12-27 15:44 · 449 · TA‑05 · Zehn Referenzen bei größerem Prüfabstand

- Die Originaldurchläufe 201 und 202 sind für alle fünf Szenarien mit Prüfangebot nach Tag 2 und 4 verfügbar. Zehn von 40 in cadence-trio.partial.csv, SHA-256 f6caafe84def1c0c60d4204b9e1c68d3c4e1785cd849707fc9f3031c0dc82cec.
- Fünf neue iPhone-Verläufe aus den Rohdaten erzeugt und alle zehn gegenüber den Tabellen geprüft. Noch kein Gruppenvergleich. Die sechs weiteren Profile werden mit derselben unveränderten Referenz fortgesetzt.

## 2026-12-27 15:50 · 450 · TA‑24 · Erster Entwurf in der Hauptgruppe

- 320 Paare des ersten Entwurfs neu aus den gesicherten Rohdaten erzeugt und ohne Rohverzeichnisse erneut geprüft. 4.480 Zeilen decken sechs Einzeltage und die Gesamtzeit je Messgröße ab. Im Mittel liegen bei Rückgang und täglicher Prüfung 66,09375 Minuten nur mit Trio und 53,28125 Minuten nur mit dem ersten Entwurf im Ziel.
- Die höhere Sensorzeit über 180 (+37,65625 min) übersteigt den Rückgang der niedrigen Zeit (−24,84375 min). Der erste Tag nach vorübergehendem Minderbedarf zeigt +55,9375 min über 180. Beide Berechnungen beschreiben bereits vorliegende Messgrößen. Keine nachträgliche Regleränderung.

## 2026-12-27 15:51 · 451 · Einstieg und Wegweiser um die zeitliche Gegenrechnung ergänzen

- Die Projektübersicht erklärt den Zielzeitverlust der Hauptgruppe mit den hohen und niedrigen Minuten. Der Wegweiser unterscheidet die zwei zeitlichen Vergleiche mit dem eigenen ungestörten Verlauf und mit dem anderen Regler bei gleichem Bedarf.
- Offline-Inventur des Stands 450 bestätigt vier abgeschlossene Referenzgruppen und 1.110 von 1.856 in vollständigen Profilblöcken abgelegten Kurven einschließlich Pilot und Optionen. 706 von 1.016 App-Vergleichen in 68 Originaldateien geprüft. 45 Hilfsprüfungen erfolgreich, nach Erweiterung der Einstiege alle 1.237 lokalen Verweise in 107 Markdown-Dateien geprüft. Weitere Versuchsgruppen laufen.

## 2026-12-27 15:56 · 452 · Ursprung der vier abweichenden Originaldateien untersuchen

- Die Erwartungsdateien stammen aus 547abe44b. Beim späteren Übergang 8d04b3341 zu b1361cea7 ändert sich genau eine der 73 Quelldateien des Rechenziels. Danach stimmen alle 73 Dateien mit der Basis v1.1.0 überein. Das in den Originaltests verwendete Raster erklärt für alle vier Dateien den Wert und den zugehörigen Text exakt, geprüft gegen die gespeicherten Diagnosebytes des Originalarchivs.
- Drei Tests für vollständige Fallzahl, Fehlerstatus und exakte Abweichungen erfolgreich. Der neue Prüfer arbeitet ausschließlich mit separaten Git-Archiven der beiden historischen Stände. Das erste Archiv wird gerade unter derselben Linux-Werkzeugkette gebaut. Ein abschließender Vorher-Nachher-Befund folgt nach beiden Läufen.
- Die Versuche selbst verwenden die andere, gemeinsame virtuelle Pumpe und führen weiter den vollständigen v1.1.0-Code aus. Kein Eingriff in Basis oder gespeicherte Erwartungen.

## 2026-12-27 15:57 · 453 · TA‑03 · Die ersten vier Originalprofile der zweiten Modellfamilie

- Beide Reizfolgen für Profil 104 vollständig. Transferprüfer erneut gegen alle 40 direkten Kontrollverläufe identisch. 80/160 zusammenhängende Referenzfälle mit SHA-256 93e5fe0082e6b9863acc59ad1b0ae16f5d49144662bd7c37f3c7ec0a8f92685d. Zwei iPhone-Dateien aus den Rohdaten erzeugt und alle acht mit den erwarteten Zeitpunkten und Kennzahlen geprüft.
- Unabhängig davon den festen Stand 450 in ein frisches Verzeichnis ausgepackt. verify_results.py --profiles --reports bestätigt die bisher veröffentlichten 39 Vergleiche mit 22.049 Kennzahlen und den vorhandenen Datenbestand. Die Prüfung umfasst keine noch offenen vollständigen Vergleichsgruppen.

## 2026-12-27 15:59 · 454 · TA‑25 · Kontrast zwischen Lernen bei Wechsel und konstantem Bedarf

- Vor Berechnung der neuen Aufschlüsselung die drei Vergleichsarme, 56 Profil- und Reizkombinationen, Zeitabschnitte und Kontrollrechnungen festgelegt. Anlass ist die bestehende Unterscheidung zwischen dem ersten Entwurf mit und ohne Nachlernen einerseits und dem Gesamtsystem gegenüber Trio andererseits. Wiederverwendete konstante Verläufe begründen keine weiteren unabhängigen Beobachtungen.
- Jede Differenz soll sich je Fall aus den Vergleichsarmen und aus dem konstanten Anteil plus dem zusätzlichen Wechselanteil zusammensetzen. Keine weitere Verfahrensauswahl und keine Änderung der bisherigen Ziele.

## 2026-12-27 16:01 · 455 · TA‑01 · Beide zusätzlichen Tagesregeln bis Profil 009 gesichert

- Die strengere und weniger strenge Modellregel haben bei 003 bis 009 je zwei Reizfolgen und beide dauerhaften Richtungen vollständig durchlaufen. 56/64 Originalverläufe in settings-trio.partial.csv mit SHA-256 8dbf96798499f810e0e8e2a0d9c4a93d799dba04b95454765b227cb8ed7c25dd.
- Alle vier direkten Referenzkontrollen vor und nach dem Schreiben über 1.363.162 Bytes bestätigt. Profil 010 läuft. Auswertung und die exakte Gegenprobe von TA‑23 mit den veränderten Kalendern bleiben bis zum Abschluss offen.

## 2026-12-27 16:01 · 456 · TA‑25 · Konstante Kontrollen und Veränderungen exakt verrechnen

- Je sechs passende Ergebnisse ergeben drei direkte Vergleiche, drei Kontrollunterschiede und drei zusätzliche Unterschiede beim Wechsel. Alle Identitäten werden vor dem Addieren geprüft. Auswertung in ganzen Minuten oder Anzahlen, mit wechselseitigem Abgleich der Tageswerte und Summen. Sensitivität durch Auslassen jeweils eines vollständigen Profils.
- Fünf Tests bestanden einschließlich aller 729 kleinen Kombinationen der sechs Eingaben, uneinheitlicher Vorgeschichte, ausgelassener Reizfolgen sowie eines positiven Wechselanteils trotz schlechterem direktem Ergebnis. Noch kein Gruppenwert berechnet.

## 2026-12-27 16:04 · 457 · TA‑25 · Je Vergleich sechs passende Messreihen nachweisen

- Die Auswertung bindet alle drei Regler an die ursprünglichen TA‑13-Prüfungen. Zusätzliche Kontrollen je Fall betreffen das Reizmuster über alle sechs Welten, die vollständigen Reize je Bedarfsverlauf sowie die jeweilige Vorgeschichte innerhalb desselben Verfahrens. Beobachtungen, Profile und Summen bleiben getrennt. Der Offline-Abgleich ist jetzt Teil der Schlussprüfung.
- 14 Tests bestanden, einschließlich der beiden neuen Vergleichsskripte und der Schlussprüfung. Hauptgruppe und 201 bis 208 über alle vorhandenen Messreihen zweimal gerechnet. Die Ergebnisse werden je Gruppe gesichert. Die zweite Modellfamilie 101 bis 108 folgt nach Abschluss ihrer Originalreferenz und TA‑13.

## 2026-12-27 16:05 · 458 · TA‑25 · Erster Entwurf in der Hauptgruppe

- 960 Verläufe in 8.704 sechsteiligen Gegenrechnungen, zweimal aus den ursprünglichen Tabellen abgeglichen. In der Hauptgruppe ergeben sich mit / ohne Lernen / Trio bei konstantem Bedarf 0/1/3, bei Anstieg 5/11/8 und bei Rückgang 6/13/9 Änderungen. Der Abstand zum Original bleibt bei −3, obwohl der interne Lernvergleich von −1 auf −6 bzw. −7 wechselt.
- Zusätzliche Zielzeit mit gegenüber ohne Nachlernen bei täglichem Prüfen und Anstieg +476,25 Minuten, in allen acht Profilen positiv. Erster Tag nach kurzem Rückgang −42,03125 Minuten und in allen acht Profilen negativ. Interpretation im Projekteinstieg ergänzt. Die ursprüngliche Erfolgsentscheidung bleibt bestehen.

## 2026-12-27 16:06 · 459 · TA‑25 · Erster Entwurf bei 201–208

- 240 Verläufe über 2.176 sechsteilige Gegenrechnungen bei 201 bis 208 doppelt verifiziert. Konstanter Bedarf ergibt 7/7/1 Änderungen mit und ohne Nachlernen und bei Trio. Bei Anstieg 3/4/2 und Rückgang 9/14/9. Ein kleinerer Abstand ist hier keine direkte Einsparung.
- Beim Rückgang fällt der zusätzliche Unterschied der Sensorzeit unter 70 mit gegenüber ohne Nachlernen in allen acht Profilen negativ aus. Direkt gegenüber Trio liegt der erste Entwurf dennoch um 89,375 Minuten höher. Der separate Primärvergleich von TA‑04 bleibt unverändert.

## 2026-12-27 16:21 · 460 · TA‑25b · Gemeinsame Kontrolle bei verschobenen Tagesgrenzen

- Die Hauptgruppe weist unter der archivierten Regel bei konstantem und dauerhaft verändertem Bedarf jeweils drei Änderungen Abstand auf. Vor der ersten Berechnung für alternative Regeln ist die Rückfrage für alle acht Gruppenvergleiche aus TA‑23 festgelegt, einschließlich beider vorübergehender Richtungen und der Profile einzeln.
- Die ungünstigere Richtung muss sowohl direkt als auch gegenüber derselben konstanten Kontrolle weniger Änderungen erreichen. Bei unbestimmten Fortsetzungen bleiben wir bei den konservativen Grenzen. Dies ist eine nachträgliche Auswertung bekannter Versuche ohne neue Reglerabstimmung oder Behauptung über Glukosewerte.

## 2026-12-27 16:23 · 461 · TA‑25b · Grenzen aus einer einzigen gemeinsamen Kontrolle

- Die Auswertung bildet für jede der 81 Regeln und beide Dauern zuerst Gruppensummen über dieselben Profil- und Startwertpaare. Erst dann entscheidet die ungünstigere Richtung. Einzelprofilwerte werden separat gebildet. Die ursprüngliche Regel verlangt zwei vollständig bekannte Zählungen je Fall.
- 17 Tests aus TA‑23 und TA‑25b bestanden. In 3.375 Kombinationen von Intervallen mit insgesamt 42.875 ganzzahligen Belegungen stimmen alle Grenzen exakt mit dem vollständigen Aufzählen überein. Das deckt auch die Gegenbeispiele einer reinen Annäherung an Trio und des vertauschten Maximums vor der Gruppenbildung ab. Die Prüfung der tatsächlichen Studienquellen folgt separat.

## 2026-12-27 16:26 · 462 · TA‑25b · Reizfolgen und Regelgrenzen mit den Quellen verbinden

- Die Rechnung wiederholt die Fall- und Gruppentabellen aus TA‑23 und prüft je Profil und Startwert die zehn Ursprungsverläufe je Regler anhand der TA‑13-Nachweise. Gemeinsame äußere Eingaben und innerhalb jedes Arms die Einlaufgeschichte müssen stimmen. Automatische Schlussprüfung und Atlas ergänzt.
- 17 Tests aus TA‑25b und Schlussprüfung bestanden, darunter vertauschte Reizfolgen und fehlende Messreihen. Hauptgruppe zweimal mit vollständigem Quellabgleich ausgeführt. Die Ergebnisse folgen separat. Die beiden Startlagen und die dynamischen Referenzen bleiben eigene Gruppen.

## 2026-12-27 16:26 · 463 · TA‑25b · Erster Entwurf und Trio in der Hauptgruppe

- 32 Startwertpaare, 162 Gegenüberstellungen für beide Dauern und 1.296 je Profil, mit zweiter Ausführung verifiziert. Bei dauerhaftem Wechsel direkt 81 von 81 Regeln gesichert. Zusätzlich bei keiner gesichert, bei 63 ausgeschlossen und bei 18 offen. Bei vorübergehenden Wechseln sind alle drei Bedingungen für jede Regel ausgeschlossen.
- Die nicht entschiedenen Zählungen stammen aus wenigen verschiedenen abweichenden Entscheidungen. Eine erneute Simulation dieser Alternativen ist daher technisch aussichtsreich und muss als eigene Zusatzrechnung von diesen Grenzen getrennt werden.

## 2026-12-27 16:27 · 464 · TA‑25b · Kombination bei 201–208

- Die Kombination aus TA‑04 ergibt bei dauerhaftem Wechsel unter 81 Regeln 27 gesicherte direkte und 63 zusätzliche Vorteile, davon 27 gemeinsam. Bei den vorübergehenden Wechseln sind trotz 54 zusätzlicher Vorteile null gemeinsame gesichert. Jeweils doppelte Ausführung und Quellenprüfung.

## 2026-12-27 16:27 · 465 · TA‑25b · Regler mit Gedächtnis bei 301–308

- In der Gruppe 301 bis 308 sind für dauerhafte Wechsel 72 direkte Vorteile gesichert. Gegenüber dem jeweiligen konstanten Verlauf fällt der ungünstigere Unterschied jedoch unter jeder der 81 Regeln positiv aus. Auch die 18 direkten Vorteile bei vorübergehenden Wechseln erfüllen die gemeinsame Bedingung nicht. Zweiter Lauf und Prüfung mit TA‑13 und TA‑23 bestanden.

## 2026-12-27 16:27 · 466 · Originalstände vor und nach der historischen Rasteränderung

- Die beiden archivierten Originalstände 8d04b3341 und b1361cea7 mit Swift 6.2.3 unter Linux separat gebaut. Beim Vorgänger alle 14 Fälle bestanden, beim Nachfolger vier Unterschiede in 70 unveränderten Erwartungsdateien. Von den 73 Rechenquellen unterscheidet sich genau eine.
- Zweite Prüfung mit dem Archiv der unveränderten v1.1.0-Basis bestanden. Alle vier Diagnosedateien stimmen bytegenau mit dem späteren Stand überein. Der Fehlerstatus des historischen Tests bleibt unverändert. Kein Eingriff in die Vergleichssimulationen, keine Geräteprüfung.

## 2026-12-27 16:28 · 467 · TA‑25c · Die offenen Verläufe in einem eigenen Versuch schließen

- Die 18 offenen Regeln der Hauptgruppe betreffen fünf verschiedene Verläufe. Vor der ersten Neuberechnung ist die vollständige Ergänzung des Gitters festgelegt. Sie umfasst auch Fälle mit bekannter Anzahl bei unbekanntem Verlauf sowie beide vorübergehenden Änderungen.
- Zwei ursprüngliche Läufe müssen bytegenau passen, zwei weitere Kontrollen prüfen die Wiederverwendung. Die zusätzliche Rechnung verlangt die ursprünglichen Glukosekriterien und einen Nachweis je abweichendem Entscheidungsweg. Die bekannten konservativen Grenzen und die ursprüngliche Hauptprüfung bleiben unverändert.

## 2026-12-27 16:30 · 468 · TA‑25c · Technische Trennung der alternativen Tagesregel

- Der Bauablauf extrahiert die festgeschriebene TA‑01-Fassung und den festen Trio-Stand in zwei neue Verzeichnisse. Eine einzelne, durch Prüfsumme und exakten Text gebundene Ersetzung betrifft die vier Vergleichsgrenzen des synthetischen Beobachters. Die Regler und die Projektdateien der App bleiben unberührt.
- SwiftPM meldet 73 unveränderte Originalquellen neben 14 zusätzlichen TA‑01-Dateien. Drei Tests bestanden, darunter sämtliche ganzzahligen Tagesanzahlen für die ursprünglichen Prozentschwellen und die Priorität der Entscheidungen in allen 81 Varianten. Der Bau der optimierten Fassung läuft. Vor Einsatz müssen die historischen Kontrollläufe stimmen.

## 2026-12-27 16:31 · 469 · TA‑24 · Gleiche Modellminuten im gemeinsamen Swift-Kern

- Die Auswertung vergleicht Sensor oder Modellplasma zweier fertiger Verläufe in drei Bereichen je Tag und über sechs Tage. Die Einteilung unterscheidet beide, nur einen, keinen und gemeinsame Ausfälle. Einseitige Lücken und ungültige Auswahl werden abgewiesen. Sprünge bleiben im gewählten Zeitraum.
- Vier Swift-Tests im separaten Linux-Aufbau bestanden, einschließlich chronologischer Grenzen und des sechstägigen Beispiels mit Messlücke. Archivprüfer gegen das portable Modul typgeprüft. Er berechnet die experimentelle Seite neu und vergleicht bis zu 42 Einteilungen je Versuch mit den TA‑24-Tabellen. Vollständiger optimierter Lauf folgt nach den noch offenen Referenzgruppen.
- Die Quellprüfung untersagt den Zugriff der Gerätestrecke auf diese Auswertung und die neue Gegenrechnung bei konstantem Bedarf.

## 2026-12-27 16:32 · 470 · iPhone · Gleichzeitige Bereiche im Zeitdiagramm

- Die bestehende Detailansicht unter dem Zeitdiagramm kann per Bereich, Sensor oder Modellplasma und aktuellem Tag umgeschaltet werden. Pfeile setzen den gemeinsamen Zeitzeiger auf den nächsten Abschnitt. Die Anleitung beschreibt den nachrechenbaren Wechsel von −25 auf +130 Minuten unter 70 mg/dl bei 202/9101.
- Apple-Darstellungstest um den Vergleich und Sprung erweitert. Swift-Syntaxprüfung der neuen Ansicht und 48 Unterstützungstests unter Linux bestanden. Kein Xcode- oder Gerätelauf. Die Darstellung auf kleinen Bildschirmen bleibt am Apple-Ziel zu prüfen.

## 2026-12-27 16:32 · 471 · iPhone · Was kommt beim Bedarfswechsel hinzu

- Die Gruppenansicht ordnet bei TA‑01 und TA‑03 die passenden Fälle mit konstantem Bedarf anhand von Profil, Startwert und Tagesregel zu. Für die drei Sensorzeitanteile und Modelländerungen zeigt sie den zusätzlichen Abstand sowie die Vorzeichen je Paar. Die isolierte Wirkung des Nachlernens ist separat dokumentiert.
- 13 Swift-Tests im gemeinsamen Prüfaufbau bestanden, einschließlich entgegengesetzt sortierter Fälle bei gleicher Summe und eines Vorzeichenwechsels. Die neue Archivprüfung ist typgeprüft und kontrolliert 28 Messgrößen je Gesamtgruppe und je Profil gegen TA‑25. SwiftUI-Quellen syntaktisch geprüft, der gemeinsame Release-Lauf ist vorgemerkt. Xcode bleibt offen.

## 2026-12-27 16:33 · 472 · TA‑25c · Kontrollläufe vor der ersten Alternativregel

- Die beiden ursprünglichen Startverläufe gegen alle archivierten Ergebnisfelder geprüft. 417.468 und 338.503 unkomprimierte Bytes. Der neue Kontrollablauf vergleicht jeden frischen Export aus dem Zusatzaufbau mit diesen Daten und bindet sein Ergebnis an die Prüfsummen von Programm und Eingangstabellen.
- Sechs Tests zur kontrollierten Ersetzung und zum Prüfbeleg bestanden. Fehlende Originaldaten, andere Programmfassung oder abweichende Exportbytes führen zum Abbruch. Die separate Übersetzung läuft. Die Größenangaben betreffen zunächst ausschließlich die historischen Eingänge.

## 2026-12-27 16:36 · 473 · TA‑25c · Gleiche Regelwege nur mit belegter Rückkopplung

- Die Zuordnung vergleicht vor jeder Wiederverwendung alle ausgeführten Änderungen, die Tageswerte und sieben Prüfsummen der Verlaufsspalten. Nicht ausgeführte Prüfungen werden separat kontrolliert. Eine erneute Herleitung mit umgekehrter Reihenfolge muss dieselben Ergebnisse liefern.
- Zehn Tests der bisherigen Zusatzrechnung bestanden. Ein unabhängiges kleines Modell mit Rückkopplung bestätigt die hergeleiteten Werte durch 81 vollständige Neustarts. Abweichende Ereignisbezeichnung, Profilstand, unpassende Vorgeschichte oder unvollständiges Ende werden erkannt. Der erneute Abgleich aller 640 Originaldateien läuft.

## 2026-12-27 16:38 · 474 · TA‑01 · Vier Profile der Modellprüfung

- Die Originalverläufe der Modellvarianten sind für 003 bis 006 mit beiden Startwerten und je drei Szenarien vollständig. 48 von 96 Läufen, SHA‑256 `8da89e153d68402555cf8bd894537baaaba1fcb03d4b11a4ed5ab1c0bb896fdb`. Der Teilstand ist von den vollständigen Auswertungen ausgeschlossen.
- Weiter mit den unveränderten Versuchen für 007 bis 010. Nach dem laufenden Auftrag den vollständigen Wiedereinstieg für den zuvor separat nachgerechneten Fall des Profils 004 ausführen.

## 2026-12-27 16:38 · 475 · TA‑25c · Wiederaufnehmbare Auswahl der fehlenden Verläufe

- Die Ausführung verknüpft unveränderte Prüfnachweise, Quellen und Tagesabschnitte. Sie startet nur dann eine neue vollständige Simulation, wenn kein vorhandener Verlauf die fünf Entscheidungen reproduziert. Die beiden Kontrollkurven mit abweichenden Grenzen liegen separat und fließen niemals in die Auswahl ein.
- 13 Tests zu Aufbau, Beleg und Auswahl bestanden. Änderungen von Quelle, Binärstand, Reihenfolge oder einem Kontrollverlauf werden erkannt. Noch keine neuen Studienergebnisse. Der Abgleich der ursprünglichen Verläufe und die getrennte Übersetzung laufen.

## 2026-12-27 16:40 · 476 · TA‑25c · Minuten und Änderungen ohne Rundung bewerten

- Die Auswertung prüft die tatsächliche Entscheidung je Tag gegen den bekannten Anfang aus TA‑23. Sie bildet die 32 vollständigen Paare jeder Regel, überprüft die Grenzen aus TA‑25b und trennt die sechs unveränderlichen von den acht täglich geprüften Kriterien. Keine Glukosebewertung auf Basis eines zuvor abgebrochenen Verlaufs.
- 18 Tests zu Versuch, Rückkopplung und Auswertung bestanden, einschließlich einer ungünstigen Differenz von nur einer fünfminütigen Messung. Die vollständige Ergänzung setzt noch den Abschluss von Bau und Kontrollläufen voraus.
- Unabhängig davon ist der vor dem iPhone-Ausbau von TA‑24 und TA‑25 angestoßene optimierte Swift-Paketlauf abgeschlossen. Zehn Tests in fünf Gruppen bestanden. Die damals vollständigen Gruppen umfassen 480 Paare. Ein weiterer Test reproduziert die 960 lokalen Prognoseverläufe. Kein iOS-Build.

## 2026-12-27 16:43 · 477 · TA‑25c · Alle 640 ursprünglichen Zeitreihen abgeglichen

- Die insgesamt 1.474.560 Schritte der Hauptgruppe beider Regler und Kalender stimmen mit den gespeicherten Zusammenfassungen überein. 4.480 Abschnittsprüfsummen sowie die Zuordnung zu den ursprünglichen Eingängen wurden erzeugt und erneut gelesen. SHA‑256 des komprimierten Belegs `0d511e219e7a3b6d1f6edb958c528346dbc85301ecd50f9276d0c4223286022b`.
- Bericht und Offline-Abgleich sind Bestandteil der Schlussprüfung. 27 Tests zur Zusatzrechnung und Schlussprüfung bestanden. Der isolierte Bau mit 73 unveränderten Rechenquellen ist abgeschlossen. Die frische Originalkontrolle des experimentellen Arms stimmt, der Kontrolllauf von Trio ist noch aktiv. Keine zusätzliche alternative Simulation ausgewertet.

## 2026-12-27 16:45 · 478 · iPhone · Vom isolierten Entwicklungsprodukt zu drei Gegenproben

- Die kurze Einstiegshilfe verbindet das vorhandene Workspace-Schema, Simulatorprüfung, generischen Gerätebau und die separate Prüfung eines signierten Entwicklungsprodukts. Drei lokale Kontrollen enthalten überprüfbare Vergleichswerte und den Weg in die Gerätematrix. Keine Signierung oder Installation aus dieser Umgebung vorgenommen.
- Beschriftungen mit den Swift-Quellen und die lokale Ausnahme für ConfigOverride.xcconfig mit Git abgeglichen. Die Dokumentationsprüfung erfasst 1.311 Links in 116 Markdown-Dateien. Der tatsächliche Apple-Build, die Installation und der Funkversuch bleiben offen.

## 2026-12-27 16:47 · 479 · TA‑02 · Hälfte der vollständigen Sigmoidgruppen

- Die vier Startwerte für Profil 006 ergänzen den gesicherten Teilstand auf 160 von 320 Originalverläufen mit der sigmoidalen Option. SHA‑256 `7c154ebed943c623d48ff915beddf30063798b1056f21005ba69136d87334865`. Erneute Kontrollen der gemeinsamen Präfixe vor Aufnahme bestanden.
- Die übrigen Profile und die logarithmische Vergleichsoption laufen weiter. Kein Vergleich mit unvollständiger Profilzusammensetzung.

## 2026-12-27 16:51 · 480 · Zwei saubere Python-Umgebungen für Prüfung und Entwicklung

- Die frühere Angabe nur mit NumPy war für die vollständige Offline-Prüfung unzureichend. Am archivierten Commit 10146cc08 wurde beim Import über die gepaarten Zeitvergleiche und TA‑10 auch pandas benötigt. In einer zweiten isolierten Umgebung mit NumPy 2.3.5 und pandas 2.2.3 lassen sich alle 25 Prüfskripte laden. Die beiden veröffentlichten Versionslisten trennen Prüfung und vollständige Test- und Modellumgebung.
- Paketprüfung mit fünf beziehungsweise neun installierten Paketen bestanden, 1.316 interne Dokumentationslinks überprüft. Erneute Auswertungen auf dem Archiv und der volle Testlauf in der frischen Umgebung laufen. Die App-Typprüfung ohne Swift-Paketflag meldet 188 gemeinsame Swift- und 82 portable Testdateien erfolgreich, kein Apple-SDK.

## 2026-12-27 16:54 · 481 · Vom Messpunkt zur Entscheidung im ersten Regler

- Die Architekturbeschreibung verknüpft die zwei unabhängigen Rückkopplungen mit dem Originaladapter, den verzögerten Wirkungen, dem zeitgleichen Vortagsvergleich und der wiederholten Suche. Sie benennt ausdrücklich die mit der Lernkontrolle eingefrorene Unsicherheit und die unterschiedlichen Rollen der späteren Varianten.
- Aussagen gegen Trial, BenchSignals, Reference, DelayModel, NeedEstimator, DailyEstimate und PredictiveController geprüft. Die nachträgliche Auswertung und die Grenze der Gerätesignale sind getrennt. 1.336 interne Verweise in 117 Markdown-Dateien bestanden die Dokumentationsprüfung. Der TA‑25b-Hauptvergleich ist in der kleineren Python-Umgebung reproduziert.

## 2026-12-27 17:03 · 482 · Dritte vollständige Vergleichsgruppe mit seltenerer Prüfung

- Die unveränderte Berechnung von Trio v1.1.0 liegt für TA‑05 bei 15 von 40. Profil 203 ergänzt die fünf vorgegebenen Ereignisse und das überprüfte App-Paket. SHA-256 der Teiltabelle `0f03917dd01868649ce1bccf5cebf5d09a1eb3924cc86972ec40ab3350b224cc`. Die erste App-Prüfung begann vor dem Schreiben der Teiltabelle, lehnte den noch fehlenden Eintrag ab und bestand nach dem vollständigen Schreiben für alle drei Profile.
- In den sauberen Python-Umgebungen bestanden im Forschungspaket 517 Studientests und der bytegenaue Generatorabgleich mit simglucose 0.2.11. Die kleinere Prüfumgebung reproduzierte am Git-Archiv 10146cc08 sämtliche 22.049 Kennzahlen der 39 bis dahin vollständigen Paarberichte. Am Archiv 14e271909 blieben 73 Originalquellen identisch, 175 native und 90 Testdateien bestanden die Syntaxprüfung mit swiftc. Kein Apple-Build.

## 2026-12-27 17:04 · 483 · TA‑25c reproduziert beide historischen Vollverläufe vor dem Regelwechsel

- Die beiden vorgeschriebenen Kontrollen mit 12/3/73/2 stimmen bei allen 755.971 Byte mit dem historischen Lauf überein. Das Programm und die 73 identischen Originalquellen sind im Beleg gebunden. Erst nach dieser Kontrolle begannen die Gegenproben mit verschobenen Grenzen.
- Zwei neue adaptive Verläufe und eine unabhängig von der Rekonstruktion berechnete adaptive Stichprobe sind als vollständige Rohkurven gesichert. Diese drei Gzip-Dateien wurden zusätzlich auf Integrität geprüft. Die übrigen Rückkopplungen und der abschließende Abgleich folgen.

## 2026-12-27 17:14 · 484 · Sensornachrichten vor der ersten Warteschlange an die Sitzung binden

- Die erweiterte Prüfung mit den Originalmethoden aus c5976e553 fand bei 5 von 10 zusätzlich gesteuerten Reihenfolgen eine Änderung des neuen Testzustands. Zwei alte Werte erhöhten den Zähler, ein um eine Sekunde vorauseilender Zeitstempel erreichte die Abfragewarteschlange. Ein alter Fehler und ein reiner Anzeigewert beendeten die neue Sitzung. Keine Funkstrecke oder echte Pumpe war beteiligt.
- Die Sitzung wird jetzt bereits beim Eintritt in den Messwertrückruf erfasst. Der Speicherpfad übernimmt nur diese Kennung. Paketfehler prüfen und entwerten dieselbe Sitzung unter einer Sperre. Wechsel der physischen Quelle und der aktuell gemeldete Gerätezustand bleiben davon unabhängig. Die Zusatzprüfung führt erstmals den konkreten Plugin-Rückruf, die Übergabe an den Speicher und die bisherige lokale Signalkette zusammen aus.
- 50 Unterstützungstests, Isolation für 997 App-Dateien, die Syntaxprüfung der veränderten Swift-Dateien, App-Kennung, 83 Apple-Suite-Selektoren und Dokumentationsprüfung bestanden. Für die Ausführung der korrigierten Reihenfolgen laufen ein unabhängiger Neubau ohne die Paketschalter sowie die SwiftPM-Prüfungen. Deren Ergebnis wird separat festgehalten. Ein nativer Apple-Test bleibt offen.

## 2026-12-27 17:18 · 485 · Sieben gezielte Neuberechnungen über den App-Ereignisstrom festlegen

- Die sieben Einzelfälle und ihre Prüfziele stehen vor Implementierung und Ausführung der Gegenprobe fest. Alle gewählten Sensorpakete und Fallschlüssel wurden im Repository gefunden. Ein Abgleich umfasst auch die fest zugehörigen Modellbereiche, sobald deren Gruppen freigegeben sind.
- Der lokale Prozess erhält nur die Fallauswahl. Er muss die 192 Stundenfortschritte und einen neu berechneten Ausgang liefern. Separater Vergleich der Darstellung mit und ohne Swift. Keine Hochrechnung auf neue Profile oder die iPhone-Plattform.

## 2026-12-27 17:23 · 486 · Lokale App-Ausgaben aus getrenntem Neubau nachrechnen und doppelt prüfen

- Die Abfolge aus 484 besteht im unabhängigen Neubau ohne Paketschalter. Alle zehn Zustellfolgen einschließlich der fünf früher fehlgeschlagenen Fälle sowie die 48 durchgängigen lokalen Wege und ergänzenden Fehlerfälle bestanden. Weiterhin ausschließlich Ersatzobjekte.
- Der optimierte Vergleich entpackt den gemeinsamen Quellstand 350f580a2 und die Basis getrennt. 73 Originalquellen stimmen überein. Das Swift-Programm ruft den existierenden AsyncThrowingStream auf. Ein frischer Einzelprozess erhält die festgelegte Auswahl. Die Ausgabe wird gesichert, bevor das Sensorarchiv geöffnet wird. Der spätere Abgleich prüft zusätzlich die Modellbereiche in Swift und Python.
- Swift-Typprüfung des separaten Programmeinstiegs und 56 Unterstützungstests einschließlich sechs neuer Fälle, 1.347 Dokumentenverweise, Isolation und Projektkennung bestanden. Das optimierte Modul baut. Noch keine neuen Studienergebnisse oder iOS-Ausführung.

## 2026-12-27 17:29 · 487 · TA‑11 schließt den Originalvergleich mit vier Profilen und zwei Startfehlern ab

- 80 von 80 Originalverläufen mit 184.320 Takten gespeichert. 97.186 Originalaufrufe und 87.134 über identische Vorgeschichten bestätigte Einsparungen. Die zwei nachgerechneten eigenen Direktkontrollen passen bytegenau über 682.352 Byte. SHA-256 der Gesamttabelle `ad1ecc406fcb089ae7a4d351ce90b7896679f598a2d110fce2ce7243de5ec93a`. Die acht App-Pakete enthalten sämtliche 80 Vergleiche. Die Auswertung der Prüfziele folgt separat.
- Die HTTPS-Anmeldung in der Arbeitsumgebung war beim vorherigen Push vorübergehend abgewiesen. Der verbundene GitHub-Zugang bestätigte den identischen Dateiinhalt. Der originale lokale Commit 4bf3a8388 wurde danach direkt per Git übertragen und am Server bestätigt. Beide Referenzzeiger blieben auf 3491b2b12.

## 2026-12-27 17:31 · 488 · TA‑11 · Drei niedrigere Einzelwerte und eine höhere Summe

- 80 Paare und 20 Gruppen mit getrennten Startfehlern aus den Tabellen nachgerechnet und erneut bestätigt. Beim höheren Startprofil und täglicher Prüfung überwiegen bei Rückgang 320 zusätzliche niedrige Minuten für 401 die zusammen 205 eingesparten Minuten der übrigen drei Profile. Die beiden Startlagen sind gepaart.

## 2026-12-27 17:32 · 489 · TA‑11 · Beim Rückgang erreicht der Faktor acht statt drei Fälle bis Stunde 48

- Die reguläre TA‑11-Auswertung und der zweite Lauf stimmen in allen acht Dateien überein. Das vorab bestimmte Verfahren erreicht zusammen 8/14 Punktschätzer und 5/14 Intervallbedingungen, je Startlage getrennt 10/14 und 8/14 Punkte.
- Beim dauerhaften Rückgang bleibt es trotz schnellerer Faktorreaktion bei 10 gegen 10 Änderungen. Mit täglicher Prüfung −0,615 Punkte Zielzeit und +0,253 unter 70. Bei Anstieg dagegen 5 gegen 8 Änderungen und +3,479 Punkte Zielzeit, aber +0,065 unter 70. Nach einem eintägigen Rückgang folgen 9 statt 6 Änderungen über sechs Tage. Die vier weiteren Paarungen sind Zusatzvergleiche.

## 2026-12-27 17:32 · 490 · TA‑11 · Modellbereiche in beiden Ausgangslagen

- Die 80 Originalkurven zweimal geprüft, zuerst gegen die Rohverläufe und dann anhand der archivierten Sensor- und Plasmapakete. Bei Rückgang und täglicher Prüfung für Trio 375 / 545 Minuten unter 70 ausschließlich im Sensor / Modellplasma. Unter 54 sind es 115 / 35 Minuten.

## 2026-12-27 17:33 · 491 · TA‑11 · Eine günstige Sechstagebilanz kann einzelne Tage verdecken

- Für den vorab bestimmten Wechselfilter alle 32 Kalender je Fall im Vergleich mit den täglichen Originalzielen geprüft. Bei Rückgang sind sechs von acht über die Gesamtzeit und acht von acht bei separaten Tagesbedingungen unerreichbar. Für das eigene Sensorziel steigt das rückblickende Minimum von fünf auf zehn Änderungen, sobald die Tage einzeln gelten. Erzeugung und zweite Prüfung abgeschlossen.

## 2026-12-27 17:33 · 492 · TA‑11 · Schnellerer Faktor und eine lange Glukosespur

- 80 Originalverläufe nach acht Reizgruppen ausgelesen und zusammen mit den gesicherten Verfahren erneut geprüft. Bei dauerhaften Änderungen sind jeweils 0/8 mit anhaltender Sensornähe bis Stunde 24 zu beobachten. Beim kurzen Rückgang im Mittel 26,60 gegenüber 58,85 Stunden ab Pulsende, zugleich 4,93 gegenüber 4,08 mg/dl mittlerer absoluter Abstand.

## 2026-12-27 17:34 · 493 · TA‑23 · Der Gleichstand bei Minderbedarf bleibt in beiden Startlagen

- 40 Fallpaare und 3.240 Regelanwendungen erneut geprüft. Bei dauerhaften Änderungen sind alle Fälle durch die beobachteten Verläufe bestimmt. Beide Startlagen behalten den Gleichstand bei Rückgang über das gesamte Gitter. Für die kurze Erhöhung kehrt sich das Vorzeichen zwischen den Startlagen um.

## 2026-12-27 17:34 · 494 · TA‑25b · Weder direkt noch nach Abzug der konstanten Vergleichsfälle

- Beide getrennten Lagen mit jeweils 81 Regeln und zwei Zeitverläufen ergeben 324 Vergleiche der Richtungen und 1.296 Profilpaare. Für keine der beiden Lagen bleibt eine strikte gemeinsame Ersparnis möglich. Bei der Ausgangsregel beträgt der ungünstigere zusätzliche Abstand für die dauerhaften Änderungen +1 bzw. 0. Beide Rechnungen geprüft.

## 2026-12-27 17:35 · 495 · TA‑25c · Beide unabhängigen Stichproben unter geänderten Schwellen

- Die zweite Zusatzrechnung für Trio 009/4102 und beide zuvor festgelegten Direktkontrollen mit der Regel 13/4/72/3 sind vorhanden. In diesen zwei konkreten Fällen stimmen die unabhängigen Kontrollen mit der unter 11/2/72/1 gestarteten Rechnung desselben Reglers über 412.003 bzw. 338.037 Byte überein. Das sagt nichts über Gleichheit der übrigen Regeln oder Fälle aus.
- Alle fünf bislang übernommenen vollständigen Gzip-Dateien sind geprüft. Weitere Entscheidungen werden noch rückgekoppelt. Die Prüfung aller 25.920 Zuordnungen steht aus.

## 2026-12-27 17:35 · 496 · TA‑24 · Einzelfall 401 mit hohem Startprofil und sinkendem Bedarf

- 80 Paare mit 1.120 Zeitfenstern und 280 gruppierten Zeilen aus den Rohdaten und unabhängig mit den archivierten Sensor- und Plasmakurven bestätigt. Bei 401/9302 fallen in der täglichen Rückgangsprüfung 355 Sensorminuten und 610 Modellminuten ausschließlich mit dem Wechselfilter unter 70.

## 2026-12-27 17:36 · 497 · TA‑11 · Das gemeinsame Mittel erfüllt Bedingungen, die in jeder Startlage scheitern

- 120 Paarungen, 54 Gruppen und 216 Profilzeilen bestätigt. Mit Gedächtnis erfüllt der Mittelwert über 40 Fälle die Vorgaben, aber keine der beiden Startlagen oder der fünf Szenariogruppen. 21 Einzelfälle mit mindestens einer schlechteren Verlaufsgröße.

## 2026-12-27 17:36 · 498 · Strengere und großzügigere Tagesregel mit der Originalreferenz

- Alle 16 Gruppen der zwei alternativen Tagesregeln abgeschlossen und neu bewertet. 64 Fälle, 147.456 Takte, 77.110 Aufrufe, vier direkte Vorkontrollen und eine unabhängige Gegenprobe für 010. SHA-256 `60bd702aeb97133a1cd9afd46d6bf735d906f25a179b102bd420490848b02fd5`. Gepaarte Vergleiche und die zusätzliche Grenzprüfung folgen.

## 2026-12-27 17:37 · 499 · Bei Startfehlern erreicht kein Paar beide Richtungen

- 240 Einzelfälle aus sechs Vergleichen zweimal geprüft. Beim Wechselfilter senken drei von acht Einheiten beim Anstieg die Änderungszahl, zwei erfüllen auch die sechs Sensorbedingungen. Beim Rückgang heben sich eine eingesparte und eine zusätzliche Änderung auf, die Einsparung verfehlt das Zielzeitkriterium.

## 2026-12-27 17:37 · 500 · Bei 401–404 verschwindet der Unterschied am Ende im gemeinsam erreichbaren Bereich

- 64 Originalsignale in den vorgesehenen 480 Verläufen der verschiedenen Regler geprüft. Zwei Anstiegsfälle und ein Abfall sind relativ zur Vortagslage für Trio ausgeschlossen. Auf der gemeinsamen Teilmenge sind es nach sechs Tagen 5/5 und 7/7 Treffer.

## 2026-12-27 17:38 · 501 · Zwei andere Regeln zum täglichen Nachstellen

- 212 gepaarte Kennzahlen je Verfahren. Bei strenger Regel zählt der erste Entwurf 4/7 und 6/9, bei großzügiger 0/0 und 0/4. Die letztere Ersparnis betrifft nur ein Profil. In beiden Richtungen der Tagesregel sinkt bei dauerhaftem Minderbedarf die Zielzeit für beide untersuchten Entwürfe. Keine Änderung der Hauptkriterien.

## 2026-12-27 17:38 · 502 · Bei strengerer Regel kann die längste niedrige Folge wachsen

- 64 Paare und vier Regelgruppen bestätigt. Bei strengerer Regel und Rückgang sind in sieben von 16 Fällen weniger niedrige Minuten zu sehen. Bei 009/6102 steigt zugleich die längste Folge um zehn Minuten.

## 2026-12-27 17:38 · 503 · Gegenseitige Kontrolle der beiden vollständigen Originalreihen

- Je 32 unabhängig beobachtete Alternativen mit den Identifikationsgrenzen aus der jeweils anderen Tagesregel verglichen. Alle 64 tatsächlichen Anzahlen innerhalb der Grenzen. Zweimal 22 vollständig bekannte Rückkopplungen, mit der echten Summe 16 in 11–27 bzw. 4 in 1–19.

## 2026-12-27 17:39 · 504 · TA‑10c · Alternative Tagesregeln mit beiden Wechselfiltern gegen Trio

- Sechs Vergleichsausgaben und beide Eingangsbelege bestätigt. Bei strengerer Regel und Anstieg 8/7 Änderungen für beide Varianten. Beim Rückgang 6/9 bzw. 5/9 und bei großzügigerer Regel jeweils 1/4. Die niedrigen Zeiten sinken bei Rückgang zugleich mit der Zielzeit.

## 2026-12-27 17:39 · 505 · TA‑11 · Frühzeitige Reaktion trotz unauffälligem Faktor

- 40 Originalkurven, 192 gepaarte Tage und fünf Tabellen geprüft. Beim Anstieg des Modellbedarfs haben sechs von acht Originalfällen früh die entsprechende Mengenreaktion ohne vergleichbare Faktorreaktion. Beim Rückgang unterscheidet sich die mittlere Abweichung der virtuellen Tagesmenge am ersten Tag um nur 0,04 Prozentpunkte.

## 2026-12-27 17:40 · 506 · TA‑11 · Eine Änderung weniger und vier mögliche Prüfungen mehr

- TA‑11 mit gleicher rechnerischer Vorprüfung für beide Arme. 57.800 Originalpräfixe und 346.800 der eigenen Verfahren geprüft. Bei 15 Minuten 177/173 Termine und 33/34 Änderungen. Bei zehn Minuten 35/39 und dieselben Änderungen. Drei von 40 erfüllen bei zehn Minuten die verschärften gemeinsamen Anforderungen.

## 2026-12-27 17:41 · 507 · 404/9302 · Identischer erster Tag und gegensätzliche Entscheidungen

- 96 Paarungen aus Dauer- und Pulswelten zweimal geprüft. Beim ersten Entwurf für 404/9302 sind je acht Kalender für die drei Sensorbedingungen erreichbar, aber die erste Entscheidung muss entgegengesetzt ausfallen. Beim Wechselfilter bleibt die gemeinsame erste Wahl möglich, kostet aber eine zusätzliche Änderung.

## 2026-12-27 17:51 · 508 · Originalverläufe unabhängig vom Simulationscache prüfen

- Verlustfreies Archiv je Profil nur aus vollständigen Tabellen. Neu berechnete Fallwerte, sämtliche CSV-Bytes, genaue Reihenfolge und Prüfsummen vor und nach dem Packen prüfen. Keine Apple-Abhängigkeit, Wiederherstellung nur in unbenutztem Ordner.
- Ergebnisindex auf eng begrenzte Tar-XZ-Pfade erweitert. Standardprüfung liest jeden Export, vollständige Prüfung bewertet alle 4.276.224 geplanten Schritte neu.
- 24 gezielte Python-Tests erfolgreich, einschließlich abgeschnittener Dateien, überzähliger Mitglieder und Schutz der historischen Messordner. Die Archivierung verändert keinen Simulationslauf.

## 2026-12-27 17:52 · 509 · Vollständige Originalexporte für pilot-trio

- 2 Profilarchive mit 40 separat neu ausgewerteten CSV-Verläufen und 92160 Fünfminutenschritten. Nach dem Packen alle Bytes mit den festgeschriebenen SHA-256 der Ergebnistabellen abgeglichen.
- Beide Dateien in einem neuen Ordner entpackt und mit original_replay.py nochmals geprüft. Alle 40 Ergebnisse und 92.160 Schritte stimmen. Das erste Mitglied zusätzlich unabhängig mit GNU tar und sha256sum gelesen.

## 2026-12-27 17:53 · 510 · TA‑25c · Vierte zusätzliche Rückkopplung sichern

- Auch für 009/4102 bei Minderbedarf entstand durch die geänderte Tagesregel 11/2/72/1 eine neue Rückmeldung des Originalarms. Vollständigen Export mit zwei Änderungen gesichert, gzip geprüft und alle fünf bisherigen Dateien mit dem Messordner abgeglichen.
- Die Fallauswahl folgt weiterhin ausschließlich der ersten abweichenden Entscheidung. Keine vorzeitige Auswertung einzelner Regeln.

## 2026-12-27 17:53 · 511 · Vollständige Originalexporte für validation-trio

- 8 Profilarchive mit 80 separat neu ausgewerteten CSV-Verläufen und 184320 Fünfminutenschritten. Nach dem Packen alle Bytes mit den festgeschriebenen SHA-256 der Ergebnistabellen abgeglichen.

## 2026-12-27 17:59 · 512 · Vollständige Originalexporte für coordination-trio

- 8 Profilarchive mit 80 separat neu ausgewerteten CSV-Verläufen und 184320 Fünfminutenschritten. Nach dem Packen alle Bytes mit den festgeschriebenen SHA-256 der Ergebnistabellen abgeglichen.

## 2026-12-27 18:03 · 513 · Vollständige Originalexporte für settings-trio

- 8 Profilarchive mit 64 separat neu ausgewerteten CSV-Verläufen und 147456 Fünfminutenschritten. Nach dem Packen alle Bytes mit den festgeschriebenen SHA-256 der Ergebnistabellen abgeglichen.

## 2026-12-27 18:04 · 514 · TA‑25c · Rückkehr nach eintägigem Minderbedarf sichern

- Die alternative Regel 11/2/72/1 brauchte bei 009/4102 zusätzlich zum dauerhaften Rückgang den vollständigen kürzeren Puls mit anschließender Erholung. Zwei Modelländerungen im Originalarm. Fünfte neue Rückkopplung nach vollständigem Lauf und zwei getrennte Direktkontrollen gesichert.
- Bereits gespeicherte Dateien stimmen bytegenau mit dem Messordner überein. Das Verfahren prüft weitere Fälle nach derselben Auswahlregel.

## 2026-12-27 18:05 · 515 · Modellzugriffe in allen 27 nativen Ansichtsdateien prüfen

- Den Ansichten im Prüfstand ausschließlich für den Typcheck vereinfachte Signaturen der externen Abhängigkeiten vorangestellt. Der übersetzte Rechenkern und alle Modellzugriffe bleiben echt. Keine Änderung der App oder des Xcode-Projekts.
- 27 Dateien gegen das unabhängige Swift-Modul 350f580a2 geprüft. In einer zweiten Kopie wurden ein erfundenes Feld und ein ganzer Versuch statt des Vergleichsarms vom Compiler getrennt beanstandet. Vier Python-Tests und 1.431 lokale Links in 119 Dokumenten geprüft. Lauf mit frisch erzeugtem Modul zusätzlich begonnen.
- Ein früher Versuch hat einen Formatierungsfehler in der Hilfssignatur für die periodische Uhr aufgedeckt. Diese Hilfsdefinition ist berichtigt. Apple-SDK-Typen, Layout, Geräte und Installation bleiben ausschließlich mit dem nativen Ablauf prüfbar.

## 2026-12-27 18:08 · 516 · Vollständige Originalexporte für offset-trio

- 4 Profilarchive mit 80 separat neu ausgewerteten CSV-Verläufen und 184320 Fünfminutenschritten. Nach dem Packen alle Bytes mit den festgeschriebenen SHA-256 der Ergebnistabellen abgeglichen.
- Zweite Auswertung aus dem unabhängigen Git-Archiv 6a96854f7 ohne historischen Cache abgeschlossen. 41 Vergleichstabellen mit 22.473 Feldern reproduziert. Nur vollständige Teilstudien auswerten, bis sämtliche zwölf Referenzreihen vorliegen.

## 2026-12-27 18:10 · 517 · App-Neuberechnungen in die vollständige Offlineprüfung aufnehmen

- Die Schlussprüfung kontrolliert jetzt auch die sieben geplanten Gegenproben aus dem lokalen Ereignisstrom gegen die zugehörigen Sensor- und Modellpakete. Änderungen an den abgelegten Gegenproben während des Prüflaufs werden erkannt.
- 15 gezielte Tests zur Ablaufreihenfolge und zu den Archiven bestanden. Der vollständige Lauf bleibt an beide fertigen Indizes und alle sieben tatsächlichen Neuberechnungen gebunden. Die Offlineprüfung startet selbst keinen Regler.

## 2026-12-27 18:12 · 518 · Website · Datenherkunft und lokale Schriften

- Letzten großen Arbeitsschritt begonnen. Die Projektseite soll ausschließlich abgeschlossene simulierte Vergleiche zeigen, mit getrennten Sensor- und Modellwerten und einer klaren Abgrenzung zur integrierten iPhone-App.
- Unveränderte variable WOFF2-Dateien von DM Sans und Source Serif 4 lokal mit beiden OFL-Lizenzen aufgenommen. Gewichtsachsen und sämtliche deutschen Sonderzeichen im Font geprüft. Keine Laufzeitabhängigkeit von einem Schriftdienst.
- App-Kontrolle aus der frischen Quellkopie bestätigt alle 27 Ansichtsdateien und beide erwarteten Negativdiagnosen. 60 Hilfstests bestanden.

## 2026-12-27 18:14 · 519 · TA‑01 · Fünftes Profil der Modellvarianten vollständig

- Die Originalkurven zu 007 sind nun in beiden Modellvarianten bis zum Ende geprüft. 60/96 Fälle, 138.240 Schritte, SHA-256 der Teiltabelle be8b8229fb34bfb419619502af296d149e16ba97842a2f734e5db1d59dc96d87.
- Einzelne bereits gerechnete Fälle des folgenden Profils bleiben außerhalb der Teiltabelle. Regulärer Abschluss weiterhin erst nach allen acht Profilen.

## 2026-12-27 18:14 · 520 · App-Gegenprobe · Erste lokale Berechnung bestätigt

- Die ausführbare Gegenprobe 618e8dda266df5168b34f81003ee513cb5a50306295df65e687322f071ddda62 hat 009/4104 bei eintägigem Minderbedarf mit festem Profil im leeren Arbeitsordner ohne archivierte Eingangsdaten neu berechnet. 192 Stundenfortschritte und 1.728 Messzeitpunkte ohne Lücken.
- Originalprojektion einschließlich Sensordaten, Faktoren, null Eingriffen, acht simulierten Rettungen und sämtlichen Modellbereichen in Python und mit der Swift-Ansicht geprüft. Sechs weitere Fälle laufen getrennt. Kein Apple-SDK- oder Gerätetest.

## 2026-12-27 18:18 · 521 · TA‑05 · Hälfte der Referenz mit zwei Prüfgelegenheiten

- Die fünf Szenarien von 204/9101 vervollständigen den vierten Block. 20/40 Verläufe in der Teiltabelle, SHA-256 15f0980bda5e1b72a926275892a9be0ddba6c8cb8389152409f2f2f1aafb6ce9. Viertes Sensorpaket aus den Rohdaten hergestellt und gegen den Tabellenstand geprüft.
- Keine Hochrechnung aus den ersten vier Profilen. 526 Auswertungstests der unabhängigen Python-Umgebung bestanden.

## 2026-12-27 18:20 · 522 · Website · 560 vollständige Kurvenpaare mit Zeitvergleich

- Die Hauptgruppe, 201–208, 301–308 und die beiden Startabweichungen je Modell bei 401–404 für den Browser aufbereitet. Je Paar 1.728 Zeitschritte je Arm. Unterbrechungen bleiben erhalten. Alle Zellen beider Bereichsmatrizen je Tag und insgesamt gegen TA‑24 geprüft.
- Sensor- und Modellpakete stammen direkt aus Trio, Lernkurven aus TA‑24. Erzeugte Dateien nochmals ohne Schreiben bytegleich bestätigt. Neun Tests einschließlich der gegenläufigen Beobachtung 202/9101 und des Verlusts von 235 Minuten bei 009/4104 bestanden.
- Offener Befund im überlasteten parallelen Debuglauf der App-Tests. Der separate Lauf aller 13 Prüfungen der Anfragen, auch mit je 100 gleichzeitigen Aufgaben, ist im identischen Testprogramm ohne Änderungen erfolgreich. Weitere isolierte Prüfungen laufen.

## 2026-12-27 18:25 · 523 · TA‑25c · Sechste ergänzende Simulation sichern

- Die Tagesgrenzen 13/2/72/1 erfordern eine weitere Rückmeldung, diesmal beim dauerhaften Anstieg mit 009/4104 und Trio. Acht Tage des eigenen simulierten Verlaufs mit einer ausgeführten Profiländerung gesichert.
- Diese Datei und alle sieben früheren Exporte einschließlich der Kontrollfälle stimmen mit dem Arbeitsarchiv überein. Direkten Vergleich und Gegenrechnung mit konstantem Bedarf erst nach vollständiger Abdeckung abschließen.

## 2026-12-27 18:27 · 524 · Vollständige Originalexporte für primary-trio

- 8 Profilarchive mit 320 separat neu ausgewerteten CSV-Verläufen und 737280 Fünfminutenschritten. Nach dem Packen alle Bytes mit den festgeschriebenen SHA-256 der Ergebnistabellen abgeglichen.
- Zusammen mit Pilot, 201–208, 301–308, 401–404 und den alternativen Tagesregeln stehen damit die ersten sechs vollständigen Reihen als überprüfbare CSV-Originale bereit. Alle weiteren Reihen bleiben bis zum regulären Abschluss ausgeschlossen.

## 2026-12-27 18:37 · 525 · Zweite Originalwiedergabe mit beiden Messkanälen

- Die vorab ausgewählte Vergleichsfahrt TA04 202/9101 down-standard läuft im separat gebauten gemeinsamen Swift-Modul erneut durch. Alle 1.728 Messpunkte der sechs Auswertungstage liegen vor. Beide Prüfer stimmen für CGM und Modellklassen mit den ausgelieferten Daten überein. Das Original weist zwei Änderungen und fünf modellierte Rettungen aus.
- Die serielle Wiederholung der betroffenen und benachbarten Gruppen im selben Debug-Programm besteht mit 35 Tests in sieben Gruppen. Der größere serielle Lauf ist noch offen. Keine Apple-Laufzeitprüfung.

## 2026-12-27 18:39 · 526 · TA03 · Referenz bis einschließlich 105

- Die durchgehende Teiltabelle umfasst 100 von 160 Fällen. Die Kontrollen für die gemeinsame Vorgeschichte bestehen erneut mit 40 vollständig identischen Einzelexporten. SHA-256 der Teiltabelle `e53d2ad721276c5e39c8ddbbf96d24bc646ed924d953831547f41d72ceb5637f`.
- Beide App-Pakete für 105 aus dem Rohbestand erzeugt, danach alle zehn Pakete gegen die Tabelle geprüft. Keine Auswertung der unvollständigen Serie.

## 2026-12-27 18:39 · 527 · Website · Reaktionszeit und Hauptbefund

- Deutsche, statische Projektseite mit lokalem Liniendiagramm aus den Einzelzeiten. Richtungswechsel, gemeinsame Erreichbarkeit, Regler bis 72 Stunden und erklärter Faktorbegriff. Fünf Bedarfsverläufe mal zwei Prüfweisen mit Änderungen, Zeitanteilen, Minuten und Einzelintervallen für die 14 Hauptbedingungen.
- Grundgerüst für die Einzelfälle, Lernkontrolle und App-Nachweise angelegt. Syntax beider Dateien geprüft. Mit lokalem Chromium bei 375, 390, 1.366 und 1.400 Pixeln gerendert, keine horizontale Seitenüberbreite. Keine externe Veröffentlichung.

## 2026-12-27 18:41 · 528 · Website · Messzeitpunkte unabhängig im Browser auswerten

- Die lokale Berechnung entpackt nur ein Paar, trennt Sensorlücken von den vier beobachteten Modellklassen und vergleicht dieselben Fünf-Minuten-Schritte beider Regler. Export als CSV mit Modellklasse, internem Faktor und Quellhash.
- `node Website/tools/test_pair.cjs primary validation coordination offset` prüft 560 Paare und alle 7.840 Tabellen der beiden Signale, je sechs Tage und Gesamtlauf. Alle Einträge, gemeinsame, getrennte und fehlende Minuten stimmen mit TA24 überein. Grenzwerte, ungültige Daten und Export separat geprüft.

## 2026-12-27 18:43 · 529 · TA02 · Weitere vierzig logarithmische Vergleiche

- Alle 200 Originalfälle für Profile 003–007 erneut aus den Rohdaten bewertet und mit den jeweiligen Störgrößen der Lernversuche abgeglichen. Der Teilstand hat SHA-256 `10e7a695753df0a8a93e59ee1e958d5e6884b4c11ced15ebba74dda3169effe9`.
- Die erste Kampagnenprüfung ist wegen der früher wiederholten drei Zeitüberschreitungen noch nicht der abschließende Nachweis. Die letzten drei Profile sind weiter in Arbeit.

## 2026-12-27 18:44 · 530 · TA25c · Weitere Rückkopplung für 009 bei sinkendem Bedarf

- Die Schwellenkombination `11_2_72_1` führt beim Original für 009/4104 und sinkenden Bedarf zu einer zusätzlichen vollständigen Rückkopplungsfolge mit drei Änderungen. Den geprüften komprimierten Einzelexport für den Wiederanlauf gesichert.
- Das Ergebnis des gesamten Regelgitters bleibt offen. Der Lauf füllt weitere fehlende Verläufe.

## 2026-12-27 18:47 · 531 · Website · Zeitgleiche Sensorverläufe und Modellbereiche

- Die vier vollständigen Reihen sind je Profil, Startwert, Szenario, Prüfweise und Tag wählbar. Original und Lernverfahren erscheinen in derselben Versuchsuhr. Anzeige von Glukose, Modellklasse oder internem Faktor relativ zum Median vor dem Wechsel, dazu Einzelfall-CSV und lokale Verweise. Bei gegenläufiger Zeit unter 70 mg/dl werden beide Messgrößen ausdrücklich gegenübergestellt.
- Lokale Browseraufnahmen bei 320, 390, 1.100, 1.366 und 1.400 Pixeln geprüft. Die 320-Pixel-Ansicht kürzte die Bezeichnung der täglichen Prüfung ab, deshalb die Profilpflege im Auswahlfeld vereinfacht. Haupttabelle und Einzelfall besitzen getrennte URL-Parameter. Skriptsyntax geprüft.

## 2026-12-27 18:51 · 532 · Website · Automatische Bedienprüfung

- Die lokale Browserprüfung hält Zugriffe auf andere Hosts an. Nach Korrektur des um sechs Pixel versetzten Informationsknopfs passen alle geprüften Inhalte in zwölf Breiten von 320 bis 1.920 Pixeln. Geöffnete Tabellen, Schriften, Sprungmarken und zehn Dokumentverweise geprüft.
- Tastatur, simulierte Berührung, Direktlink, CSV und schneller Fallwechsel bestehen. Die Zusatzprüfung mit lokalem axe-core 4.14.1 findet in den beiden geprüften Ansichten keine automatisiert erkannten Verstöße. Die Werkzeuge belegen keine vollständige Barrierefreiheit.

## 2026-12-27 18:54 · 533 · Website · Lernkontrolle und Prüftermine

- Drei Schemata erklären Wirkungsgeschichte, Tagesvergleich und Vorhersage. Der Umschalter berechnet die Abstände der Änderungen mit und ohne Nachlernen sowie den Abstand zum unveränderten Trio abzüglich des konstanten Bedarfs. Die Terminprüfung macht den Wechsel von zehn auf 15 Minuten Vorlauf und die unveränderten Änderungen erlebbar.
- Alle fünf Varianten, zehn Paarungen der Hauptstudie und die Terminwerte bei 0, 10 und 15 Minuten im Browser geprüft. Breitenprüfung auf 16 Größen erweitert. Beide automatischen Barrierefreiheitsdurchgänge ohne Treffer. Anschließend die Achsenbeschriftung des Vorlaufs an den Regler angepasst. Keine Übertragung der simulierten Termine auf Menschen.

## 2026-12-27 18:56 · 534 · TA07 · Frische Originalfahrt für Profil 308

- Fall 308/9201 mit dauerhaftem Rückgang und täglicher Profilprüfung im separaten, optimierten Swift-Modul berechnet. Die gemeinsame App-Anzeige und der unabhängige Python-Vergleich bestätigen 1.728 vollständige Sensorwerte samt Modellklassen. Zwei Änderungen und drei virtuelle Rettungen im Original.
- Damit sind die ersten drei der sieben vorab benannten Vergleichsfahrten belegt. Weiterhin kein Nachweis eines Builds auf Apple-Hardware.

## 2026-12-27 18:56 · 535 · Website · 21 vollständige Vergleiche der Varianten

- Die Datenerzeugung erfasst ausschließlich vollständige Paare mit identischem Studiennamen, Referenzarm, Regler, Profilzahl und Versuchsgröße. Vier Gruppen mit 21 Vergleichen, je fünf Szenarien mal zwei Profilweisen. Je Vergleich alle 14 Bedingungen samt strikten und nichtstrikten Intervallgrenzen unabhängig geprüft.
- 13 Tests bestehen, darunter umgekehrte Grenzen, falsche Fallzahl und fehlende oder doppelte Zeilen. Die ursprüngliche Haupttabelle bleibt bytegleich. Die Zweiterzeugung von alternatives.js bestätigt SHA-256 `485cc6c757936d474eb8fd97665835d6f96135f3bff767c500fe06f7e7f89cc2`.

## 2026-12-27 19:01 · 536 · Website · Gemeinsames Muster der sieben Verfahren

- Die auswählbare Tabelle zeigt 21 Vergleiche, je zehn Situationen und zwei Glukosequellen. Die Zeilenauswahl erklärt die Verfahren und nennt Kriterien, simulierte Rettungen, Intervalle und Quelldatei. Alle sieben gezeigten Verfahren sparen in der Hauptgruppe bei beiden dauerhaften Wechseln Änderungen ein. Beim Rückgang fehlen bei allen sieben Zielminuten, zugleich sinken beide Tiefanteile, bei fester und täglicher Profilpflege.
- Das Muster ist beschreibend und war für die späteren Verfahren teilweise bekannt. 14 Website-Datentests bestehen. Einschließlich der erweiterten Tabelle besteht die Browserprüfung mit 16 Breiten, Tastatur, Berührung und automatischer Barrierefreiheitsprüfung. Einen Überstand des Vorlaufreglers bei 768 Pixeln korrigiert.

## 2026-12-27 19:02 · 537 · TA26 · Frage nach den Unterschieden zwischen Profilen

- Die sieben Lernverfahren verlieren bei sinkendem Bedarf in der Hauptgruppe im Mittel Zielzeit. Eine Mischung mit gleichen Gewichten je Profil kann deshalb den erwarteten Verlust nicht auflösen. Offen ist, ob der Unterschied je nach Profil anders ausfällt.
- Vor der Zuordnungsrechnung die 8⁸ vollständigen Profilwahlen je Gruppe, die getrennten Verschärfungen sowie vier feste Kontrollen mit zurückgehaltenen Startwerten festgehalten. Rückblickende Zusatzanalyse, keine Änderung am Regler und keine Umdeutung der Hauptstudie.

## 2026-12-27 19:04 · 538 · TA25c · Kurzzeitiger Anstieg bei 009

- Zusätzliche Rückkopplungsfolge des Originals für 009/4104, eintägiger Mehrbedarf und Schwellen `11_2_72_1`. Der neu gestartete vollständige Weltlauf enthält zwei Profiländerungen.
- Export komprimiert geprüft und gegen Überschreiben bereits gesicherter Fahrten geschützt. Weitere fehlende Regelverläufe bleiben in Arbeit.

## 2026-12-27 19:05 · 539 · TA26 · Vollständige Rückkopplungen und Vergleichsdaten

- Die Hauptgruppe stellt für acht Profile, vier Startwerte und acht Regler einschließlich Trio jeweils 45 ganze Differenzen bereit. Die 315 Kennzahlen der sieben einheitlichen Zuordnungen bestätigen sämtliche vorliegenden Tabellen. Alle 98 Hauptbedingungen zusätzlich gegen die gleichnamigen Prüfungen validiert.
- Vier Tests bestehen, darunter veränderte Einzelwerte in Sensor, Modell, Folgetag und Änderungen sowie unvollständige und doppelte Fälle. Keine Teilserie des zweiten Modells in die Analyse aufgenommen.

## 2026-12-27 19:07 · 540 · TA26 · Vollständige Aufzählung und Wahl ohne Prüfdaten

- Die Aufzählung kombiniert zwei Hälften mit je höchstens vier Profilen und zählt ohne Näherung. Die Verschärfungen unterscheiden einen Ausgleich zwischen Profilen von einer nicht verschlechterten Einzelauswertung. Die vier Auswahlregeln entfernen jeweils den gesamten Prüfstart vor dem ersten Vergleich.
- 13 Tests bestehen. Kleine vollständige Räume mit unabhängigen Python-Ganzzahlen, vertauschte Prüfdaten, unveränderte Profile, verschärfte Modell- und Rückkehrkriterien, strikte Gleichstandsgrenzen und Werte jenseits von 16 Bit abgedeckt. Kein Hauptgruppen-Ergebnis vor dieser Methodenprüfung.

## 2026-12-27 19:08 · 541 · TA26 · Prüfverläufe und Nachweis getrennt ausgeben

- Die Ausgabeschicht stellt die gewohnte Richtung der Rohdifferenzen wieder her. Eigene Tabellen pro Profilauswahl, Teilung, Auswertungsgruppe und rückblickend möglicher Anzahl eingesetzter Lernverfahren. Verknüpfung mit der Prüfung eines vollständigen Archivs.
- 24 Tests der TA26-Programme und des Gesamtprüfers bestehen. Eine bewusste Umkehr zwischen Auswahl- und Testdaten bestätigt, dass die Bewertung ausschließlich die zurückgehaltenen Daten verwendet.

## 2026-12-27 19:10 · 542 · TA26 · Kein durchgehender Ersatz für alle acht Profile

- Alle 16.777.216 Zuordnungen der Hauptgruppe zweimal berechnet und bytegleich geprüft. Die 5.764.801 reinen Zuweisungen der sieben Lernvarianten verfehlen alle mindestens eine Zeitbedingung. Bei zugelassenem Original erfüllen 224.167 die 14 Punktbedingungen, 160 davon schützen die zwölf Zeitvergleiche in jedem Profil. Keine besteht zusätzlich den vereinbarten Rückkehrtest.
- Vier Regeln mit jeweils einem ausgeblendeten Startwert erreichen über alle 32 Prüfpaare höchstens 13/14. Die Profilwahl mit möglichem Original scheitert am Gleichstand der Änderungszahl beim Anstieg. Keine behauptete Nutzervorhersage.

## 2026-12-27 19:12 · 543 · TA26 · Additive Obergrenze unabhängig von der Aufzählung

- Nach Sichtung der Zählung alle 14 Einzelgrenzen separat mit Dezimalarithmetik aus den Ausgangstabellen bestimmt. Selbst die jeweils günstigste Wahl für jedes Profil erreicht bei Rückgang über die 32 Fälle höchstens −73 Schritte mit festem und −9 mit täglich geprüftem Profil. Somit fehlen selbst im günstigsten Fall 365 bzw. 45 Minuten in der Summe.
- Die zweite Berechnung reproduziert das Archiv. Die Schranken betreffen ausschließlich die sieben Verfahren mit einer festen Wahl pro Profil. 28 Tests einschließlich getrennter Auswertung aller Startwerte, Gleichstand und unabhängiger Ganzzahlprobe bestehen. Verzeichnis und Gesamtprüfung erweitert.

## 2026-12-27 19:14 · 544 · App · 342 Tests im vollständigen seriellen Durchlauf

- Die unveränderte Debug-Testdatei unter Linux besteht mit `--testing-library swift-testing --filter TrioAdapt --no-parallel` alle 342 Tests in 95 Gruppen in 3.137,388 Sekunden. Darunter konkurrierende und verspätete Rückmeldungen. Alle drei Fristprobleme der Abfragetests und die vier bei der Anzeige unter paralleler Last dokumentiert. Keine Änderung der Schutzfristen.
- Kurzeinstieg und Entwicklerhinweis zur seriellen Testausführung ergänzt. Der zusätzliche Aufruf über den Swift-Paketmanager wartet hinter den Release-Prüfungen. Nicht mit einem iOS-Build verwechseln.

## 2026-12-27 19:16 · 545 · TA11 · Ursprüngliche App-Berechnung bei versetztem Start

- Die vierte vorab benannte Originalfahrt läuft im gemeinsam genutzten Swift-Modul ohne Paketbedingungen. Fall 401/9302, dauerhaft höherer Bedarf bei festem Profil. Alle 1.728 Messungen, Modellklassen und Originalfelder stimmen mit Swift- und Python-Prüfung überein, keine Änderung und keine simulierte Rettung.
- Der erneute optimierte Linux-Bau ist abgeschlossen. Die 35 Tests aus sechs Gruppen für die Gerätezeitmessung, einschließlich der Rückmeldungen während eines laufenden Abrufs, bestehen.

## 2026-12-27 19:18 · 546 · Website · Einzelfall, Gruppe und Geräte im Prüfstand

- Die drei Bereiche des nativen Tabs sind als ausdrücklich schematischer Rundgang zugänglich. Der Einzelfall zeigt die gemessenen Sensor- und Modellzeiten von 202/9101, die Gruppe die Änderungszahlen der Hauptstudie. Im Gerätebereich werden die Schritte bis zum virtuellen Takt erklärt. Keine Treiberverbindung oder persönliche Eingabe im Browser.
- Chromium prüft alle drei Ansichten, beide Messkanäle, 16 Breiten und lokale Dokumentverweise. Die beiden automatischen Barrierefreiheitsprüfungen bestehen. Die 22 Eingaben der nativen Darstellungstests bestehen auch mit dem neu gebauten optimierten Swift-Modul. Das ist weiterhin kein Apple-Build.

## 2026-12-27 19:39 · 547 · TA01 · Zwei weitere vollständige Belastungsprofile

- Die Originalkurven für 006 und 007 mit beiden Startwerten erweitern die durchgehende Belastungsreihe von 96 auf 160 der 256 geplanten Fälle. Der Zwischenstand hat SHA-256 `e00b3148066eafd3e2afa0a96b5bbc811716828f70bfa7f9a813bf287e92ccf9`.
- Die 16 direkten Kontrollläufe stimmen über 5.534.572 Bytes überein. Alle zehn zugehörigen Sensorpakete aus dem App-Bestand wurden gegen die vollständigen Fälle geprüft. Noch kein Gruppenvergleich.
- Nach einem Ausfall des Cloud-Rechners sind die Arbeitsdateien erhalten. Die unterbrochenen Versuche starten aus ihren getrennten Zwischenspeichern mit unveränderten Programmen und Prüfregeln neu. Ein abgebrochener Versuch zählt nicht als Ergebnis.

## 2026-12-27 19:40 · 548 · Website · Vollständige lokale HTML-Ausgabe

- Der Generator bindet alle lokalen Daten, Skripte und Schriften samt Lizenzen in eine ohne Webserver benutzbare Datei ein. Die erneute Erzeugung wird byteweise geprüft. Die Nutzungs- und Testanleitung steht in Website/README.md.
- Die Fassung mit vier vollständigen Versuchsgruppen enthält 5.141.310 Bytes, SHA-256 `8c68c24c720a3f92b9f384fdefb62f88edfac0ea9d280f7cb049478710dc6a16`. Alle 18 Tests und die Chromium-Prüfung mit gesperrtem Netzwerk, 16 Breiten, Tastatur, Berührung, CSV und zwei automatischen Barrierefreiheitstests bestehen.
- Separat bestehen die 21 optimierten Swift-Tests in fünf Gruppen, auch für den minutengenauen Zeitvergleich und die Kontrolle mit konstantem Bedarf. Der vollständige strenge Vergleich ist erst mit allen Referenzdaten möglich.

## 2026-12-27 19:41 · 549 · TA25c · Zweite Reaktion auf denselben kurzen Anstieg bei 009

- Der vor der Unterbrechung abgeschlossene vollständige Originallauf für 009/4104 und einen Tag Mehrbedarf enthält für `13_2_72_1` eine Profiländerung. Bei den Grenzwerten `11_2_72_1` waren es zwei.
- Der Entpacktest und der Vergleich aller elf vorhandenen Zusatz- und Kontrollkurven mit dem Rechenordner bestehen. Zur Bewertung der getrennten Einflüsse bleiben die vollständigen 81 Kombinationen abzuwarten.

## 2026-12-27 19:43 · 550 · Website · Vollständigkeit der Profilvergleiche

- Separate Datenprüfung für TA‑26. Für jede Zahl ersetzter Profile muss die Summe genau dem Binomialkoeffizienten mal sieben hoch Anzahl der Ersatzprofile entsprechen. Schnittmengen dürfen keine Obermenge übersteigen.
- Geprüft sind auch die vier Prüfsummen, 14 Einzelgrenzen in ihren jeweiligen Einheiten und alle vier Regeln über die zunächst ausgeblendeten Startwerte. Fünf Tests mit absichtlich verfälschten Zählungen, Einheiten und Profilgrößen bestehen. Wiederholte Ausgabe identisch.
- Der Prüfindex erkennt nach Wiederaufnahme 1.364 vollständige und veröffentlichte Originalverläufe sowie 840 App-Projektionen in 80 Sensorpaketen.

## 2026-12-27 19:46 · 551 · Website · Profilwahl und rechnerische Grenzen

- Im Abschnitt Varianten lassen sich null bis acht Profile mit Lernverfahren einstellen. Dieselben 16.777.216 Zuordnungen sind nach Umfang, beiden Einsparungen, zwölf Sensorbedingungen, gemeinsamer Erfüllung und der zusätzlichen Prüfung nach kurzen Wechseln aufgeschlüsselt. Auszählungen sind keine Wahrscheinlichkeiten.
- Der Minutenvergleich zeigt die jeweils bestmöglichen Einzelgrenzen bei sinkendem Bedarf, getrennt für festes und täglich geprüftes Profil. Unterhalb folgen Ergebnisse der vier Auswahlregeln auf ausgeblendeten Startwerten.
- 23 Daten- und Einbettungstests bestanden. In Chromium sind die Sonderfälle mit 0, 7 und 8 ersetzten Profilen, beide Grenzen und der 13-von-14-Fall geprüft. Alle 16 Layoutbreiten und beide automatischen Barrierefreiheitstests bestehen.

## 2026-12-27 19:51 · 552 · TA‑05 · Fünftes Profil mit zwei Prüfgelegenheiten

- Alle fünf Originalverläufe für 205/9101 wurden vollständig neu bewertet. Die Teiltabelle enthält damit 25/40 Fälle und hat SHA-256 `1421fb432420d65681c38f920cf2900860e8ebb630ee2ee692f70390b27d4870`.
- Die App-Projektion aus den vollständigen Rohdaten sowie alle fünf Pakete gegen die Tabelle geprüft. Die drei weiteren Profile folgen vor jeder Aussage zur Gruppe.

## 2026-12-27 19:52 · 553 · iPhone · Fünfte vorab ausgewählte Neuberechnung

- Die erneute Berechnung für Profil 101 mit Startwert 8101, dauerhaftem Mehrbedarf und täglichen Prüfungen stimmt mit der veröffentlichten Projektion überein. Alle 1.728 Sensorzeitpunkte liegen vor.
- Das gesonderte Programm verwendet den gemeinsamen Swift-Quellstand ohne Paketbedingungen. Gesichert ist der neue Export für die spätere Gegenprobe der Modellbereiche nach vollständiger Übertragungsreferenz. Kein Nachweis eines Laufs auf einem Apple-Gerät.

## 2026-12-27 20:05 · 553a · Website · Öffnungsfähige Ausgabe zum Quellenstand 895603bd9

- Zweiter Ausfall des Rechenrechners. Die Einzeldatei wurde aus dem zuletzt gesicherten Quellstand über die GitHub-Verbindung zusammengesetzt. Die Einbettung folgt `Website/tools/standalone.py`. Der Kontrollaufbau von Stand 546 ergibt dieselbe Länge von 5.141.310 Bytes wie die vorausgegangene Offline-Prüfung.
- Die neue Ausgabe umfasst 5.155.709 Bytes einschließlich aller 16 lokalen Skripte und der beiden lizenzierten Schriften. Skripte syntaktisch und Git-Objekt nach dem Hochladen vollständig gegen den erzeugten Text geprüft. Die neue Profilwahl wurde in Chromium bereits in der regulären Website geprüft. Nach Wiederverbindung folgt der zusätzliche Bytevergleich per Python.
- Das ist die Ausgabe mit vier vollständigen Versuchsgruppen. Keine Teildaten aus unterbrochenen Versuchen. Ausgabe bei späteren Änderungen der Website samt Daten erneut erzeugen und prüfen.

## 2026-12-27 20:11 · 553b · TA‑25c · Unabhängige Klärung der 18 offenen Dauervergleiche

- Ein gesonderter JavaScript-Abgleich liest TA‑23, TA‑25b und die fünf für den Dauervergleich benötigten ergänzenden Rohverläufe aus dem zuletzt gesicherten Stand. Alle 135 zuvor unbestimmten Einzelzählungen lassen sich über die vollständigen Entscheidungsfolgen klären.
- Bei 81/81 Regeln weniger Änderungen in beiden Richtungen. Bei 0/81 reicht diese Differenz in beiden Richtungen über den Vorteil bei konstantem Bedarf hinaus. Dreimal 27 Regeln mit den Gesamtunterschieden (konstant, Anstieg, Rückgang) von (−3, −3, −4), (−3, −3, −3) und (−3, −2, −5).
- Wegen der zweiten Unterbrechung zuerst in V8 mit den über GitHub gelesenen Originaldateien geprüft. Gzip-Inhalte mit CRC und Länge geprüft. Eine absichtlich verfälschte Änderung wurde erkannt. Nativen Node-Aufruf und vollständigen Python-Bericht einschließlich der kurzen Wechsel nach Wiederverbindung nachholen.

## 2026-12-27 20:18 · 553c · Zweite Rechnung aller 14 Bedingungen für 81 Tagesregeln

- Der unabhängige Abgleich verwendet zusätzlich die Originaltabellen der Hauptgruppe. Jeder vollständige Tagesanteil muss genau auf ganze Zeitpunkte zurückführbar sein. Für jede Regel und jeden der 192 Reglerfälle aus dauerhaftem Anstieg, Rückgang und konstantem Bedarf müssen alle fünf Entscheidungen ohne fremde Fortsetzung passen.
- Jede Regel erfüllt 12/14 Kriterien. Die beiden verfehlten Zeitbedingungen betreffen immer den Rückgang, fest und täglich geprüft. Bei täglicher Prüfung summiert sich der Verlust je nach Regel über 32 Sechstageverläufe auf 57 bis 89 Fünf-Minuten-Schritte. Die Zeit unter 70 und 54 steigt im Mittel bei keiner der 81 Regeln.
- Erneut in V8 mit den aus GitHub geprüften Tabellen und den ergänzenden Verläufen gerechnet. Der Negativtest mit einer falschen Profiländerung schlägt an. Keine Ausweitung auf nicht vorliegende Kurven. Die gemeinsame Python-Neuberechnung aller fünf Szenarien und die Ausführung unter Node bleiben eigene Gegenproben.

## 2026-12-27 20:21 · 554 · TA25c · Vollständige Rückkopplungen bei alternativen Schwellen

- Die letzte fehlende Originalkurve für 009/4104 mit einem Tag Minderbedarf und Regel `11_2_72_1` enthält zwei ausgeführte Profiländerungen. Insgesamt waren zehn zusätzliche Rückkopplungsverläufe erforderlich.
- Alle 25.920 täglichen Regelverläufe lassen sich nun aus den ursprünglichen und ergänzten vollständigen Welten auflösen. Zwei weitere direkt berechnete Gegenproben stimmen einschließlich der Tagesentscheidungen, Ereignisse und Abschnittsprüfsummen überein. Kein Fall muss anhand einer nach der Änderung eingefrorenen Kurve fortgeschrieben werden.
- Die rechnerische Zusammenfassung und ihr unabhängiger Nachbau aus dem versionierten Material folgen getrennt.
- Nach Wiederverbindung enthält die Arbeitskopie alle drei über GitHub gesicherten Zwischenstände. Ein isolierter Export von eb2254e6e reproduziert die HTML-Einzeldatei über das Python-Programm bytegenau, SHA-256 `d073cd31a8df40b287563d0238453282eaf95ac62caab7e15a2017ea4a05fa23`. Die neue Gegenprobe unter Node.js bestätigt die 81 Zählungen und alle 14 Bedingungen.

## 2026-12-27 20:23 · 555 · TA25c · Alle 81 Tagesregeln mit vollständiger Rückkopplung

- Die frühere Gesamtprüfung klärt sich in beiden Richtungen. Keine der 81 Regeln übertrifft bei beiden dauerhaften Wechseln den Abstand bei konstantem Bedarf. Nach einem Tag Mehrbedarf entstehen bei jeder Regel zwei bis drei zusätzliche Änderungen in 32 Verläufen.
- Über sechs Tage jeweils weniger Sensorzeit im Ziel, sowohl bei kurzem Mehrbedarf (−11,88 bis −1,41 Minuten) als auch bei kurzem Minderbedarf (−59,53 bis −36,56 Minuten). Beim kurzen Anstieg hängt die Richtung der Änderung im Glukosemodell von der Tagesregel ab.
- Die Python-Prüfung mit und ohne Rechenordner besteht. Die ergänzende Node-Prüfung gegen den vollständigen Bericht bestätigt alle 1.134 Einzelbedingungen und 1.944 Differenzen für Anstieg, Rückgang und die unveränderte Kontrolle. Nächster Schritt ist die Darstellung der Regelspannen auf der Website.

## 2026-12-27 20:26 · 556 · Wiederaufnahme · Orientierung nach einem unterbrochenen Lauf

- In AGENTS.md und dem Studienhandbuch auf die neue Wiederaufnahmeanleitung verwiesen. Historischer 24-Stunden-Stand mit 1.369/1.856 veröffentlichten Verläufen, 81 Sensorpaketen und 845 App-Projektionen anhand des gesicherten Commitstands überprüft. Die aktuellen Zähler werden weiterhin aus den Dateien gelesen.
- Die Anleitung unterscheidet laufende Sitzungen, fortsetzbare Messordner und Neuaufbau aus einer reinen Arbeitskopie. Direkte Originalrechnungen, gemeinsame Anfangsverläufe und fertige Einzelarchive haben unterschiedliche Prüfwege.
- Alle 60 Unterstützungstests bestehen. Geprüft wurden außerdem die Befehlsgrenzen der App, die Produkttrennung und 1.481 interne Verweise.

## 2026-12-27 20:27 · 557 · Website · Abschnittswechsel und eingebettete Einzeldatei

- Für sieben Abschnitte gibt es auf langen Berichtsseiten eine kompakte Navigation mit Lesefortschritt. Auf schmalen Geräten ersetzt eine Auswahlliste die sieben nebeneinander liegenden Links. Direkte Ziele bleiben sichtbar und werden nicht von der Leiste verdeckt.
- Die Prüfung des eingebetteten HTML-Dokuments zeigte einen Verlust der ganzen Seite, wenn sich zuvor der Suchteil seiner internen Adresse geändert hatte. Reproduziert und behoben. Eingebettete Ansichten ohne eigene Adresse ändern die URL nicht mehr und melden die Einschränkung beim Kopieren.
- 28 Daten- und Einbettungstests bestanden. In Chromium sind mobile Navigation bis 320 Pixel, alle sieben Abschnittswechsel, Kontrollen, URL-Wiederherstellung über HTTP und die isolierte Einzeldatei einschließlich beider automatischer Barrierefreiheitstests geprüft. HTML im Stamm bytegenau neu erzeugt.

## 2026-12-27 20:35 · 558 · iPhone · Seltenere Prüfungen aus dem App-Code nachgerechnet

- Die sechste der sieben festgelegten Neuberechnungen reproduziert für 201/9101 den Sensorverlauf bei vorübergehendem Mehrbedarf und größeren Abständen zwischen den Prüfungen. Die Prüfung umfasst 1.728 Messzeitpunkte ohne Lücke.
- Archiviert ist der unabhängige Swift-Export für den späteren Vergleich beider Kanäle. Der Swift-Code läuft hier ohne Paketbedingungen unter Linux. Eine Messung auf iOS steht weiterhin aus.

## 2026-12-27 20:35 · 559 · TA‑01 · Sechstes vollständiges Profil der Modellvarianten

- Die unveränderte Referenz ist für 003 bis 008 mit 72 von 96 Modellfällen und 165.888 Fünfminutenschritten im versionierten Zwischenstand gesichert. SHA-256 der Teiltabelle 8fea8c95cee7465a0e37e94033150d0112a175dd3b2e275233d2af5d97a6113b.
- Die beiden übrigen Profile sind weiter in Arbeit. Kein vorgezogener Gesamtvergleich.

## 2026-12-27 20:36 · 560 · Website · Zusatzversuche und Richtung der Unterschiede

- Die vier veröffentlichten Kombinationen aus engeren und weiteren Prüfschwellen und beiden dauerhaften Bedarfsänderungen sind jetzt einzeln auswählbar. Jede Ansicht zeigt beide Regler, die Differenz, Intervall, 16 Paarrichtungen und die modellierten Ereignisse. Zwischen Sensor und Modell lässt sich umschalten.
- Der Datenexport prüft Zuordnung, Vollständigkeit, Abdeckung, Mittelwerte, Vorzeichen und Ereignisse. 28 Python-Tests bestanden. Browserprüfungen für den lokalen Server einschließlich zweier axe-Läufe ohne Befund und die Interaktionen in der gesperrten Einzeldatei bestanden.
- Für 320 Pixel sind die Optionsnamen gekürzt und die gewählte Bedingung darunter ausgeschrieben. Die HTML-Datei wurde nach dem Ausgleich des Zeilenumbruchs neu erzeugt und nochmals byteweise geprüft.

## 2026-12-27 20:40 · 561 · Website · 81 vollständig simulierte Tagesregeln vergleichen

- Vier Zählgrenzen, Zurücksetzen, Sensor und Modell. Jede der 81 Regeln zeigt beide Ereigniszahlen, fünf Szenarien und die mittleren Zeitdifferenzen über je 32 Paare. Die Differenz gegenüber konstantem Bedarf und der Wert aus den 14 ursprünglichen Kriterien bleiben getrennt.
- Der Generator kontrolliert Prüfsummen, 410 Gruppeneinträge, 162 Gegenüberstellungen und alle Einzelbedingungen neu. 33 Python-Tests und vollständiger Offline-Browserlauf mit Tastatur, 16 Breiten und zwei unauffälligen axe-Prüfungen bestanden. Sichtproben bei 320, 390, 717 und 1.280 Pixeln einschließlich eines direkten Regel-Links.
- Zuletzt Regelabstand ausgeschrieben, Minuteneinheit und Ausrichtung auf kleinen Geräten präzisiert. Einzeldatei neu erzeugt und bytegleich überprüft. Die lokale Browserwiederholung ist gestartet.

## 2026-12-27 20:57 · 562 · TA‑13 · Einfluss des gewählten Sensorabstands

- Die Simulationen bleiben unverändert. Die Ergebnistabelle stellt für die beiden 24-Stunden-Wechsel beim festen Profil alle drei vorher festgelegten Abstände gegenüber. Bei 5 mg/dl kehrt sich der mittlere Zeitunterschied gegenüber 10 mg/dl in beiden Richtungen um.
- Die Cloud-Verbindung ist unterbrochen. Aus den veröffentlichten Hauptkurven auf GitHub unabhängig alle 1.161.984 vollständigen Sechsstundenfenster in V8 einzeln gezählt. Beginn und Dauer der Annäherung sowie erneute Abweichungen stimmen in 768 Kombinationen mit TA‑13 überein. Alle sechs Tabellenzeilen gegen die gepaarten Zeiten und veröffentlichten Intervalle geprüft.
- Der lokale Wiederholungstest für das vorherige Regelraster bestand vor der Unterbrechung einschließlich der zwei axe-Prüfungen. Interaktive Darstellung der Annäherungszeiten und Wiederaufnahme der weiteren Referenzreihen folgen nach Wiederherstellung des Arbeitsrechners.

## 2026-12-27 21:02 · 563 · Website · Vorübergehende und anhaltende Annäherung unterscheiden

- Die Website zeigt nach Mehr- und Minderbedarf bei dauerhaftem und eintägigem Wechsel, wie viele Sensorverläufe dem jeweiligen Kontrolllauf erstmals oder bis zum Ende nahe genug kamen. Abstandsgrenze und Stunde lassen sich verändern. Das begrenzte Zeitmittel mit Intervall, Zahl offener Verläufe und Paarrichtungen gilt für die gesamte Beobachtungszeit.
- Bei weiterhin unterbrochener Verbindung zum Rechenhost aus den versionierten Quellen aufgebaut. Vorab alle 320 Ausgangskurven und die Zugehörigkeit zu den veröffentlichten TA‑13-Einzelversuchen kontrolliert. In V8 die Anzeige für sämtliche 1.524 Kombinationen aus Stunde, Abstand und Verlauf mit 97.536 Einzelmarken gegen die Originalzeiten geprüft. Reihenfolge der 23 Skripte und eindeutige Elementnamen in der neu eingebetteten HTML-Datei kontrolliert.
- Der Python-Generator prüft die Fenster mit einer laufenden Summe. Tests und Browserfälle sind beigefügt. Ausführung unter Linux, visuelle Kontrolle und byteweise Bestätigung der neu erzeugten Website stehen nach Wiederverbindung noch aus.

## 2026-12-27 21:47 · 564 · Website · Die Rückkehr für jedes einzelne Profil verfolgen

- Die beiden während der Unterbrechung gesicherten Commits sind per Fast-Forward synchronisiert. Die Annäherungsdaten und die HTML-Datei des Standes 718f2df36 wurden auf dem wieder verfügbaren Host bytegenau bestätigt. Alle 39 Python-Tests und der Browserlauf einschließlich Offline-Modus und axe bestanden. Der Referenzindex bestätigt 1.381/1.856 Verläufe und 845/1.016 App-Projektionen. Neu begonnen wurden nur fehlende Berechnungen mit den bisherigen Eingaben.
- Die Website zeichnet für jedes der 32 Paare die 72 Messungen umfassenden Fenster getrennt nach Regler. Profil, Ereignis, Abstandsgrenze und Stunde lassen sich wählen. Schon ein einziges späteres Abweichen trennt ein frühes passendes Fenster von der anhaltenden Annäherung. Beispiel 009/4104 nach eintägigem Minderbedarf bei 10 mg/dl, zuerst nach 14 h 15 min, anhaltend ab 37 h 40 min. Bei Trio fallen beide Zeiten auf 20 h 40 min.
- Node bestätigt alle 768 Zeitmessungen, alle 1.161.984 Fenster, den Abbruch bei fehlenden Werten und absichtlich verfälschte Vergleichszeiten. Aktualisierte Einzeldatei erneut byteweise geprüft. 39 Tests und Offline-Browserlauf auf 16 Breiten bestanden, schnell wechselnde Auswahl und beide Tastaturregler eingeschlossen. Beide axe-Läufe ohne gemeldeten Befund.

## 2026-12-27 21:49 · 565 · iPhone · Alle sieben Neuberechnungen reproduzieren das Sensorarchiv

- Die siebte vorab festgelegte Neuberechnung betrifft 003/5101 mit einer täglichen vierstündigen Messlücke. Sie stimmt an 1.728 Zeitschritten einschließlich der 288 fehlenden Messungen mit dem Sensorarchiv überein. Alle sieben neu berechneten Ausgaben sind damit gesichert. Die Testversion liest beim Rechnen kein Archiv.
- Durch den gemeinsamen Swift-Code unter Linux sind die vereinbarten Sensorproben abgedeckt. Für den abschließenden Bericht über beide Kanäle fehlen noch die vollständigen Modellpakete der Übertragungs-, Kalender- und Belastungsreihe. Ein Apple-Build und ein Gerätetest bleiben offen.

## 2026-12-27 21:49 · 566 · Website · Ein Befehl für die vollständige Nachprüfung

- Die neue Gesamtprüfung kontrolliert die eingebundenen Datensätze, alle Generatoren, die Anwendung der Browserfunktionen auf sämtliche veröffentlichten Paare und die aktuelle HTML-Datei. Sie vergleicht den Dateibestand vor und nach dem Durchlauf. Die optionalen Browserprüfungen laufen für Quellseite und Einzeldatei getrennt.
- Vier Negativ- und Vollständigkeitstests ergänzt. Erster Durchlauf mit 43 bestandenen Python-Tests, 560 Paaren aus 56 App-Paketen, 7.840 Zeittabellen, 1.161.984 Fenstern und unveränderter HTML-Datei. Der separate Browserlauf mit dem lokalen Server war wie die Offline-Probe erfolgreich.
- Die strenge Prüfung lehnt wie beabsichtigt den Zwischenstand ab. Sie nennt alle ausstehenden Kurven, Verfahrensvergleiche, Zusatzversuche und Gruppen der Profilwahl. Abnahme nach Abschluss mit `python3 -B Website/tools/verify_site.py --complete --render`.

## 2026-12-27 21:56 · 567 · Ergebnisübersicht · Alle 14 Bedingungen direkt in GitHub lesen

- Die Lesefassung im Ergebnisordner zeigt für jede der 21 vollständig eingebundenen Gegenüberstellungen beide Richtungen mit Profiländerungen und den drei Zeitmaßen bei festem und täglich geprüftem Profil. Fettdruck folgt den ungerundeten Grenzen. Kein Vergleich erfüllt derzeit alle 14 Bedingungen. Die Anzahl ist wegen der geteilten Verläufe keine Erfolgswahrscheinlichkeit.
- Erzeugung und Gesamtprüfung greifen auf dieselben veröffentlichten Auswertungen zurück. Fünf neue Tests sichern Reihenfolge, Differenzen auch nahe null, Vollständigkeit, Intervallzählung und strikte Prüfung der Ereignisse. Alle 48 Webtests und die vollständige Kontrolle der vier vorhandenen Kurvengruppen bestanden. Die Übersicht wird bei der Ergänzung der beiden noch fehlenden Gruppen erneut erzeugt.
- Nach Wiederanlauf zusätzlich 546 Studientests in der isolierten Umgebung, 60 technische Tests, die Prüfung der 18 Workspace-Mitglieder und der 30 lokalen Frameworks sowie 22 Tests der Modelldaten für die nativen Ansichten bestanden. Kein erfolgreicher Apple-Build belegt.

## 2026-12-27 22:13 · 568 · TA‑05 · Sechstes vollständiges Profil im ausgedünnten Kalender

- Die fünf Fälle 206/9101 wurden aus den unabhängigen Originalverläufen neu bewertet. Mit 30 von 40 vollständigen Verläufen beträgt die SHA-256 der Teiltabelle `be8d403c874db5c857eb036eac145c0dccf3900e3233ea8199d31360b0a8608c`.
- Die neue App-Projektion aus den Rohdaten und anschließend alle 30 Anzeigeverläufe gegen die Tabelle geprüft. Zwei Profile stehen aus.

## 2026-12-27 22:14 · 569 · TA‑02 · Drei Viertel der sigmoidalen Option

- Die vier Startwerte je Profil sind durchgehend bis 008 vorhanden. Alle Präfixkontrollen erneut ausgeführt und die Teiltabelle für 240 von 320 vollständigen Verläufen neu erzeugt. SHA-256 `ae89d5900274b99937e7a6458a955378ac0ec01f10b2cf1ec2ae62266fddfd23`.
- Die abschließenden Profile 009 und 010 laufen in getrennten Gruppen. Keine Schätzung aus Teilgruppen.

## 2026-12-27 22:16 · 570 · TA‑03 · Alle 160 Originalverläufe im zweiten Modell

- Die 16 Gruppen liefern 368.640 Zeitschritte. 192.590 Funktionsaufrufe und 176.050 Wiederverwendungen vollständig identischer Vorgeschichten. Erneut 40/40 frühe und 2/2 spätere direkte Kontrollverläufe bytegenau bestätigt. SHA-256 der endgültigen Tabelle `837ab2740fe11efd5de4982e0ea3bb1fcb9a9133a8b5f60076a0c6b6d4ecd66f`.
- Die sechs fehlenden Sensorpakete für 106 bis 108 ergänzt. Alle 16 App-Pakete neu aus den Rohdaten erzeugt, gegen die Tabelle und erneut gegen die vollständigen Rohdaten geprüft. Die Teiltabelle entfällt. Es folgen die gepaarten Ergebnisse und das unveränderte Roharchiv.

## 2026-12-27 22:16 · 571 · Zweites Modell · Schnellere Erkennung trifft auf mehr niedrige Werte

- Die drei vollständigen Vergleiche mit v1.1.0 ergeben 4, 10 und 11 von 14 erfüllten Punktkriterien, davon 0, 5 und 6 mit stützendem Profilintervall. Für jeden Vergleich wurden 160 Paare und 10.000 Wiederholungen mit gemeinsam gezogenen Profilen ausgewertet.
- Bei Rückgang unter täglicher Prüfung braucht der erste Entwurf 23 statt 20 Änderungen. Gleichzeitig verliert er 1,841 Punkte Zielzeit und gewinnt 1,132 Punkte unter 70. Bei beiden eintägigen Impulsen sind mehr Änderungen nötig. Auch das Gedächtnis verfehlt die gemeinsame Anforderung. Die fehlenden fünf Minuten Zielzeit sind über 16 Fälle aufsummiert.

## 2026-12-27 22:16 · 572 · Vollständige Originalexporte für transfer-trio

- 8 Profilarchive mit 160 separat neu ausgewerteten CSV-Verläufen und 368640 Fünfminutenschritten. Nach dem Packen alle Bytes mit den festgeschriebenen SHA-256 der Ergebnistabellen abgeglichen.

## 2026-12-27 22:17 · 573 · TA‑05 und TA‑06c · Kalender und Abstand zur Mahlzeit im zweiten Modell

- Beide Vergleiche der ausgedünnten Termine mit täglichem Trio vollständig berechnet. Die Kombination benötigt bei anhaltenden Änderungen 5 statt 12 und 11 statt 20 Änderungen. In beiden Richtungen steigt die Zeit unter 70.
- 80 feste Referenzverläufe mit 138.240 Messungen nach Abstand zur Mahlzeit ausgewertet. Das Fenster 185 bis 300 Minuten enthält rund ein Viertel aller Messzeiten und knapp drei Viertel der niedrigen Werte. Der Befund betrifft auch die unveränderte Referenz.

## 2026-12-27 22:17 · 574 · Prüfaufwand in der zweiten Modellfamilie

- Die Vorprüfung mit langem Vorlauf ergibt 352 bzw. 362 Meldungen für 400 mögliche Termine. Beim Hybrid sind es 190 bzw. 189, davon zwei bzw. keine kurzfristig ergänzt. Beide Berichte für 880 bzw. 1.200 Verläufe und je 270 gepaarte Kennzahlen erzeugt.
- Die unveränderte Referenz erhält hier jeden Prüftermin. Die Verfahren ändern die Zahl der nötigen Meldungen, erhalten aber die gleichen verbliebenen Zielkonflikte. TA‑18 vergleicht daher die Einladung mit gleicher Frist auf beiden Seiten.

## 2026-12-27 22:17 · 575 · TA‑10c · Wechselfilter gegen die Referenz auf 101–108

- Die beiden Vergleiche mit der gemeinsamen Referenz erneut erzeugt, alle sieben Prüfsummen der Vergleiche und die drei der zugehörigen Eingaben verifiziert. Sieben bzw. elf von 14 Punktkriterien sind erfüllt.
- Beide Filter treffen den Faktor bei Rückgang bis Stunde 24 in allen 16 Fällen. Der Filter mit Gedächtnis spart unter täglicher Prüfung sechs Änderungen, verliert aber 0,242 Punkte Zielzeit. Bei Anstieg nehmen die niedrigen Werte zu.

## 2026-12-27 22:18 · 576 · Zweites Modell · Dauer und Häufigkeit niedriger Werte

- 160 Paarverläufe in zehn Gruppen neu aus der Referenz und dem ersten Entwurf bewertet und erneut verifiziert. Bei sinkendem Bedarf unter täglicher Prüfung liegen acht Paare kürzer unter 70. Im Mittel verschlechtert sich die Zeit dennoch.
- 108 statt 71 mindestens 15 Minuten lange Abschnitte unter 70, 16 statt zehn unter 54 und 125 statt 85 simulierte Rettungen in diesem Feld.

## 2026-12-27 22:18 · 577 · Zweites Modell · Die beiden Kanäle der Referenz auf dem iPhone

- Die Referenzpakete für die Profile 101–108 um 160 Modellverläufe ergänzt. Alle 16 Dateien sowohl mit den Rohdaten als auch im eigenständigen Abgleich geprüft.
- Bei Rückgang unter täglicher Prüfung treten 750 der 3.160 simulierten Minuten unter 70 nur im Modell auf. Für die Gleichzeitigkeit zwischen beiden Reglern folgt die gesonderte Auswertung in TA‑24.

## 2026-12-27 22:18 · 578 · Zweites Modell · Warum ein anderer Kalender allein nicht genügt

- Vollständige Terminpläne der Profile 101–108 gegen die tägliche Referenz ausgewertet und unabhängig neu geprüft. Bei anhaltendem Anstieg und Rückgang ist das gemeinsame Sechstageziel des Originals in acht bzw. zehn von 16 Fällen unmöglich. Beim eintägigen Anstieg gilt das für alle 16.
- Für das eigene Ziel bei Rückgang genügen mit Rückschau je nach Endpunkt 15, 20 oder 22 der 23 Änderungen. Die Ergebnisse begrenzen den möglichen Kalendergewinn. Sie liefern keine vorausschauende Auswahlregel.

## 2026-12-27 22:19 · 579 · Zweites Modell · Nähe zur eigenen Kontrollkurve und niedrige Werte

- 160 Referenzverläufe einschließlich der konstanten Zwillinge rekonstruiert und acht Ergebnistabellen samt Eingaben geprüft. Bei anhaltendem Bedarf erreicht keines der 16 Paare je Richtung bis Stunde 24 die dauerhafte Nähe im 10-mg/dl-Fenster.
- Nach dem Ende beider Impulse gelangt der erste Entwurf 15-mal binnen 24 Stunden in dauerhafte Nähe, Trio neun- bzw. elfmal. Nach dem Anstieg verschlechtert sich bei 14 von 15 geringeren mittleren Abständen mindestens ein absoluter Endpunkt.

## 2026-12-27 22:19 · 580 · Zweites Modell · Bilanz der verschobenen Termine

- Die 240 festgelegten Vergleiche der Aufschubregel mit täglichem Trio geprüft. Über alle 80 Fälle pro Regler geht die mittlere Zielzeit bei jedem neuen Regler zurück.
- Die Variante mit Gedächtnis erreicht 33 statt 67 Änderungen, aber in nur 13 Fällen alle Anforderungen. Die für die Vorprüfung asymmetrischen Prüftermine sind getrennt ausgewiesen.

## 2026-12-27 22:20 · 581 · TA‑15 · Ersparnis und stabile Glukosezeiten im selben Fall

- Den gemeinsamen Erfolg für dieselben künstlichen Profile und Startwerte gemessen. Alle zugehörigen Tabellen und Eingaben der Referenz geprüft.
- Bei Anstieg erreichen beide Fälle mit weniger Änderungen mindestens ein Zeitkriterium nicht. Bei Rückgang vereinen drei von 16 Fällen Ersparnis und alle sechs Zeitbedingungen. Keiner schafft es in beiden Richtungen.

## 2026-12-27 22:20 · 582 · Zweites Modell · Je drei Fälle an der Grenze

- Die 80 festen Kontrollverläufe gegen die erreichbaren Faktorgrenzen geprüft. Je Richtung bleiben 13 der 16 Vorgeschichten für den eingeschränkten Vergleich.
- Bis Stunde 24 zeigt sich mit der Einschränkung ein Unterschied von drei bzw. sechs Treffern zugunsten des ersten Entwurfs. Am Ende sind es null bzw. zwei.

## 2026-12-27 22:20 · 583 · Zweites Modell · Gleiche Reaktion der Tagesmenge trotz unterschiedlicher Faktoren

- Aus 80 Referenzkurven 384 gepaarte Tage mit der jeweils ungestörten Vergleichssimulation geprüft. Bei Anstieg reagiert die virtuelle Tagesmenge beider Regler in allen 16 Fällen innerhalb der ersten 24 Stunden.
- Beim Original reagiert in sechs Fällen bei Anstieg und sieben bei Rückgang die Tagesmenge ohne gleichzeitigen Faktortreffer. Der Zwillingsvergleich hat einen anderen Bezug als die Faktorgrenze aus TA‑16.

## 2026-12-27 22:21 · 584 · Zweites Modell · Gemeinsame Fristen für 400 mögliche Prüfungen

- Für 80 Verläufe und 400 mögliche Termine 115.600 Zwischenstände der Referenz geprüft. Die 67 tatsächlich geänderten Profileinstellungen bleiben bei allen Fristen enthalten.
- Bei 15 Minuten ergeben sich vier Meldungen weniger mit dem ersten Entwurf. Kein Einzelfall spart sowohl Meldungen als auch Änderungen. Bei zehn Minuten Vorlauf überwiegen mit dem ersten Entwurf sechs zusätzliche Meldungen.

## 2026-12-27 22:21 · 585 · Zweites Modell · Einfluss von Profil 107

- Fünf Verfahren, je acht Auslassungen und vollständige Auszählung der geordneten Profilziehungen. Alle 70 Intervallentscheidungen bestätigt.
- Einzig das Entfernen von Profil 107 beim Wechselfilter mit Gedächtnis führt für eine Auslassung zu 14/14. Die vollständige Gruppe mit 107 bleibt maßgeblich. Für drei Verfahren erreicht keine erneute Gewichtung durch die betrachteten Ziehungen alle 14 Bedingungen.

## 2026-12-27 22:21 · 586 · Zweites Modell · Gegensätzliche erste Entscheidung bei Profil 105

- 192 Vergleiche mit gemeinsamer Vorgeschichte und unterschiedlichen zukünftigen Störungsdauern gegen die Tagesziele des Originals geprüft.
- Für 105/8102 bei Rückgang mit dem ersten Entwurf legen die erfolgreichen Pläne gegensätzliche erste Schritte fest. Keine der 256 mit Vorwissen erfolgreichen Kombinationen ist mit gemeinsamer erster Entscheidung erreichbar.

## 2026-12-27 22:22 · 587 · TA‑21 · Expertenmischung gegen das Original im zweiten Modell

- Zu den 480 bestätigten Simulationen und 60.992 erneut berechneten Stunden beide Vergleiche mit der Referenz erzeugt und geprüft. Die gelernte Mischung erfüllt sechs statt vier der 14 Punkte.
- Unter täglicher Prüfung sinkt die Zielzeit bei beiden Störungsrichtungen. Beim Rückgang bleibt die Zahl der Änderungen gleich.

## 2026-12-27 22:22 · 588 · TA‑22 · Lernende Vorhersagegrenzen gegenüber Trio auf 101–108

- 480 Simulationen und 1.452.664 Prognosen überprüft. Die Vergleiche beider Varianten mit der unveränderten Referenz liegen vollständig vor.
- Das lernende Verfahren unterschreitet die Zielzeit bei beiden dauerhaften Änderungen mit und ohne Nachstellen. Die Zeit unter 70 steigt in allen vier Feldern. Bei Rückgang unter täglicher Prüfung entstehen 57 zusätzliche simulierte Rettungen.

## 2026-12-27 22:22 · 589 · TA‑23 · Zweites Modell · Die Richtung entscheidet

- 6.480 Kombinationen aus 80 Verläufen und 81 Prüfregeln je Vergleich zweimal ausgewertet. Das Vorzeichen der Ersparnis wechselt bei allen Regeln zwischen anhaltendem Anstieg und Rückgang.
- Es besteht keine Unbestimmtheit für den gemeinsamen Test beider Richtungen. Auch beim kurzen Rückgang sind zusätzliche Änderungen unvermeidlich. Die Grenzen betreffen ausschließlich die Zahl der Änderungen.

## 2026-12-27 22:22 · 590 · TA‑24 · Zweites Modell · Was hinter 159 verlorenen Zielminuten liegt

- 160 Fallpaare und 2.240 Zeitabschnitte aus den Rohverläufen rekonstruiert. Die 140 Gruppen, komprimierten Lernkurven und Einzelpaare anschließend nur mit den gesicherten Artefakten erneut verifiziert.
- Bei sinkendem Bedarf unter täglicher Prüfung verliert der erste Entwurf im Mittel 159,06 Zielminuten am Sensor und 158,75 im Modell. Die Zeit unter 70 steigt in beiden Kanälen.

## 2026-12-27 22:23 · 591 · TA‑25 · Zweites Modell · Besser als der eigene Kontrollregler, schlechter als Trio

- Alle 4.352 Vergleiche der sechs zusammengehörigen Modellwelten und 2.448 Zusammenfassungen aus 480 Verläufen überprüft. Die Variante mit Online-Lernen gewinnt bei Rückgang gegenüber dem Gegenversuch ohne Lernen über die konstante Differenz hinaus 110 Zielminuten pro Fall.
- Am Endpunkt liegt das lernende System trotzdem 159,06 Zielminuten hinter Trio. Die Verbesserungen gegenüber der eigenen Kontrolle lassen keine positive Gesamtbewertung gegenüber dem Original zu.

## 2026-12-27 22:23 · 592 · TA‑25b · Zweites Modell · Keine der 81 Regeln spart in beiden Richtungen

- Für 16 zusammengehörige Vorgeschichten, 162 Richtungspaare und 1.296 Profilpaare die direkten und bereinigten Grenzen zweimal geprüft. Beim ursprünglichen Kalender bleibt in der jeweils ungünstigeren Richtung ein Mehrbedarf von drei Änderungen.
- Alle 81 benachbarten Regeln schließen eine direkte und eine zusätzliche Ersparnis in beiden Richtungen aus. Das gilt für die anhaltenden wie für die kurzen Störungen.

## 2026-12-27 22:23 · 593 · Zweites Modell · Eine unvermeidbare Zunahme niedriger Werte ohne Original

- Alle 16.777.216 Zuordnungen in der zweiten Modellfamilie, 64 zurückgehaltene Profilentscheidungen, zwölf Zusammenfassungen und 14 unabhängig errechnete Einzelgrenzen zweimal verifiziert.
- 67.163 Zuordnungen einschließlich des Originals erreichen alle 14 Hauptbedingungen. Keine besteht zusätzlich den ergänzenden Test auf Modellglukose und Rettungen. Bei Wahl ausschließlich unter den sieben neuen Verfahren liegen die günstigsten Grenzen bei Anstieg 135 bzw. 115 Minuten über der Referenzzeit unter 70, summiert über 16 Fälle.
- Mit Zurückhalten je eines Startwerts erzielt keine der vier Auswahlregeln mehr als 12 von 14 Punkten. Die Ergebnisse ergänzen die Website und den Gesamtbericht.

## 2026-12-27 22:25 · 594 · Website · Zweites Modell mit vollständigem Originalvergleich

- Die Profile 101–108 stehen mit allen 160 Paaren, beiden Messkanälen, sieben Verfahren und der vollständigen Profilwahl zur Verfügung. Auch die Ergebnisübersicht im Repository umfasst jetzt 28 Vergleiche. Keine der 28 Auswertungen erfüllt alle 14 Bedingungen.
- Alle 48 Webtests und die Gesamtprüfung mit 720 Paaren aus 72 App-Paketen sowie den 768 Zeitmaßen bestanden. Die neue Einzeldatei ist bytegenau bestätigt. SHA-256 `d5824d5bfe7ac8b42871d63955a76e31668f8806a3e04ea15a4b502d11ff2cc1`. Es folgen die Einzelgrenzen für niedrige Werte im zweiten Modell.

## 2026-12-27 22:29 · 595 · TA‑26 · Korrektur der gedruckten Gesamtzahlen für die zweite Gruppe

- Die Aussage in Schritt 593 zur besten Gesamtzahl war falsch. Die Zeilen für die zweite Modellfamilie enthielten nur den Zähler der zwölf Zeitbedingungen. Zu diesem kommen die beiden getrennten Aufwandspunkte hinzu. Damit ergeben sich 11, 13, 11 und 12 von 14. Bei profilweiser Wahl mit zugelassenem Original fehlen nur die eingesparten Änderungen bei Anstieg. Bei Rückgang sind es fünf weniger.
- Die veröffentlichten CSV, die Auszählung der 16.777.216 Zuordnungen und die schon ausgelieferte Website enthalten die richtigen Werte. Ein neuer Vergleichstest der Browseransicht hat den Unterschied offengelegt. Nun werden auch die acht deutschen Tabellenzeilen automatisch gegen die Auswertungen für zurückgehaltene Fälle sowie die Wechsel der Auswahl geprüft. Alle acht stimmen überein.

## 2026-12-27 22:32 · 596 · Website · Alle Einzelgrenzen in beiden Modellfamilien

- Die Profilwahl erlaubt jetzt den Wechsel zwischen Anstieg und Rückgang, Zielzeit, Zeit unter 70 und 54 und der Zahl der Änderungen. Das günstigste Ergebnis je Profil wird nur für die gewählte Zielgröße ermittelt. Beide Modelle beginnen mit einer rechnerisch unerreichbaren Bedingung, wenn alle acht Profile ein Lernverfahren nutzen müssen.
- Beide Webfassungen gegen die 224 ursprünglichen Profilwerte geprüft, einschließlich Minuten, getrennten Änderungszahlen und Vorzeichen der Grenze. Die transferierte Wahl mit Original ergibt 13 von 14 Punkten. Alle 50 Webtests, die Prüfung der 720 Paare und 16 Bildschirmbreiten je Fassung sowie vier automatische Barrierefreiheitsprüfungen bestanden. Zwei Ansichten zusätzlich visuell kontrolliert.

## 2026-12-27 22:35 · 597 · TA‑01 · Drei Viertel der Belastungsfälle

- Die beiden vollständigen Gruppen mit den Startwerten 5101 und 5102 für Profil 008 ergänzen die Teiltabelle auf 192 von 256 Verläufen. Vor und nach der Auswertung haben alle 16 unabhängigen Kontrollen mit 5.534.572 verglichenen Bytes bestanden. SHA-256 `5209301e6a0875601819e1d62101cb19527bdff0a7e892d3af07bdffdd945d28`.
- Zwei neue App-Pakete aus den Rohdaten erzeugt und alle zwölf gegen die Teiltabelle geprüft. Keine Auswertung der Gruppenmittel vor Abschluss der beiden weiteren Profile.

## 2026-12-27 22:37 · 598 · Website · Direktvergleich der beiden Stoffwechselmodelle

- Die erste Ergebnisansicht enthält einen eigenen Modellvergleich mit fünf Ereignissen, zwei Prüfregeln und Sensor oder Modellplasma. Die mittlere Differenz und das Profilintervall stehen als Minuten je Fall auf derselben Skala für beide Modelle. Änderungen und simulierte Rettungen haben getrennte Gruppengrößen.
- Beide Webfassungen gegen die ursprünglichen Vergleichstabellen getestet. Alle 120 Punktschätzungen einschließlich beider Intervallgrenzen und 80 Ereignisfelder je Fassung stimmen überein. Alle 50 Webtests, die getrennten Prüfungen der Kurven und Zeitmaße, beide Serien mit 16 Breiten und vier automatische Barrierefreiheitskontrollen bestanden. Darstellung bei 330 und 1.290 Pixeln visuell geprüft.
- Der aktuelle Referenzbestand umfasst 1.558 gesicherte von 1.856 geplanten Verläufen, darunter 942 App-Anzeigen in 90 Paketen. Noch unvollständige Versuchsgruppen sind von der Website ausgeschlossen. 60 technische Tests und 1.645 lokale Links geprüft.

## 2026-12-27 22:43 · 599 · Alle fünf Gruppen der iPhone-Ansicht im strengen Rechentest

- Die optimierte gemeinsame Swift-Logik hat im Test `CohortArchiveTests` mit `TRIOADAPT_COMPLETE_GROUPS=1` alle Gruppen TA‑01, 03, 04, 07 und 11 verarbeitet. 72 App-Pakete, 720 Paare und 3.888 paarweise verglichene Zählwerte stimmen mit den gesicherten Tabellen überein. Keine Gruppe übersprungen. Laufzeit 64,763 Sekunden unter Linux, kein Test der Apple-Oberfläche oder Hardware.
- Die Einstiegsseite stellt jetzt die Reihenfolge der Faktorreaktionen, die Grenze des Originalsignals, die Verteilung der Ersparnis und die ungünstigen Ergebnisse bei Modellwechsel nebeneinander. Sie trennt die beste Auswahl mit Wissen um die Zukunft vom Ergebnis auf zurückgehaltenen Startwerten. 1.657 lokale Links geprüft.

## 2026-12-27 22:43 · 600 · Aus den Originalexporten zurück zu den iPhone-Paketen

- Die Schlussprüfung rekonstruiert im Umfang `all` die veröffentlichten Original-CSV in einem temporären Verzeichnis. Sie vergleicht daraus die Sensor- und Modellpakete der App, die Zeitfenster nach kurzen Störungen, den Abstand zur Mahlzeit und die täglichen bzw. ausgelassenen Termine. Der Umfang `learning` umfasst nun beide Auswertungsreihen der Wechselfilter. Keine Regler- oder Versuchsdatei geändert.
- 14 Tests des Prüfprogramms und der neuen Ableitungen bestanden. Sie prüfen unter anderem vertauschte Dateien, einen fehlenden Fall, eine andere Prüfsumme und die gemeinsame Bereitstellung der Kalender. In einer frischen Momentaufnahme wurden die 320 Originalexporte und 32 Paketpaare der Hauptgruppe sowie exemplarisch zwei Wechselfilter-Auswertungen samt Herkunft bestätigt.
- Die übrigen abgeschlossenen Gruppen laufen in derselben Momentaufnahme. Belastung und reduzierter Kalender folgen mit dem vollständigen Bestand. Der Vergleich benutzt die ursprünglichen Ableitungsfunktionen. Er belegt Übereinstimmung der Dateien und keine unabhängige Bestätigung der Modellannahmen.

## 2026-12-27 22:45 · 601 · Gesamtprüfung aus einer schreibgeschützten Momentaufnahme

- Die Offline-Prüfung lässt nach der einheitlichen Indexprüfung optional zwei bis vier voneinander unabhängige Programme nebeneinander laufen. Ohne Option bleibt es bei einem zur Zeit. Ein Fehler oder eine nachweisbare Veränderung der Eingaben verhindert die Erfolgsmeldung.
- Die 18 Tests für Archivableitung und Schlussprüfung bestehen. Vier davon prüfen ausdrücklich die identische Befehlsmenge bei jeder zulässigen Parallelität, den Abbruch vor dem Start bei ungültigen Indizes, die Weitergabe von Fehlern und die abschließende Änderungsprüfung. Alle 1.657 lokalen Verweise gültig.
- Die aus separaten Profilarchiven wiederhergestellten 480 Fälle der Haupt- und Übertragungsgruppe haben die zusätzliche App- und Zeitfensterprüfung bestanden. Die abschließende Prüfung aller Reihen bleibt an die beiden nach Abschluss zu erzeugenden Indizes gebunden.

## 2026-12-27 22:47 · 602 · TA‑27 · Festlegung für die Dauer nach dem ersten Treffer

- Die zusätzliche Frage gilt der Zuverlässigkeit des internen Signals in TA‑01 und TA‑03. Die bisherige Uhr misst den ersten Treffer. Der neue Vergleich fragt, ob spätere Fenster die Schwelle weiter erfüllen. Die ursprüngliche Uhr, die Verfahren, die klinisch nicht validierten Modellbedingungen und alle primären Kriterien bleiben unverändert.
- Vor der Berechnung die Zeitgrenzen, die konstante Kontrolle, die notwendige erste Reaktion vor einer Rückkehr und die Gegenprüfung mit TA‑15 und TA‑16 festgelegt. Ausschließlich bereits archivierte Daten. Die frühe Archivprüfung bestätigt inzwischen alle 720 Fälle der fünf fertigen App-Gruppen, 256 Nachfenster und 280 Mahlzeitenverläufe.

## 2026-12-27 22:55 · 603 · TA‑27 · Erster Ausschlag, erster Verlust und Halten

- Separate Fensterauswertung im Fünfminutentakt. Getrennte Uhren für Anstieg, Rückgang, konstanten Bedarf und die Zeit nach jedem kurzen Impuls. Identische Medianwerte und der identische erste Tag je Richtung sind Voraussetzung. Der erste Treffer wird gegen die unveränderte Auswertung geprüft.
- Acht Tests erfolgreich, darunter ein unabhängiger direkter Vergleich aller überlappenden Fenster mit der Summenmethode, die gemeinsamen Randzeiten 24 und 48 Stunden, fehlende Reaktion, fehlerhafte Vorgeschichte und numerische Grenzwerte. Noch keine neuen Studienzahlen.

## 2026-12-27 22:57 · 604 · TA‑27 · Durchhaltevermögen in beiden Modellen

- 768 Uhren für 48 Profil-Start-Kombinationen zweimal aus den vorhandenen Archiven berechnet. Alle ursprünglichen Zeiten und die Signale von TA‑15 und TA‑16 stimmen, ebenso die Faktorfolgen am gemeinsamen ersten Tag. 24 Tests einschließlich Abschlussprüfer erfolgreich. Die erneute Berechnung ist jetzt Teil der Gesamtprüfung.
- Bei festem Profil lernend innerhalb von 48 Stunden in beiden langen Richtungen 32/32 bzw. 16/16 erste Treffer, ab 48 Stunden durchgehend nur 17/32 bzw. 6/16, mit Trio jeweils null durchgehend. Das Halten ab 24 Stunden, die Reaktion und stabile Rückkehr in beiden kurzen Fällen und die unauffällige Kontrolle zusammen treffen auf 14/32 und 2/16 zu. Auch bei günstigem Signal kein gemeinsamer Erfolg für Glukose und weniger Änderungen in beiden Richtungen.

## 2026-12-27 22:58 · 605 · TA‑05 · Siebter Abstandstest mit der Originalreferenz

- Die weiteren fünf Verläufe für Profil 207 und Startwert 9101 ergeben 35/40 gegen die unveränderte Referenz. Zwischenstand `8d3c031aa891b87d806a7903681f933be4bce5039a1bb23bc1d8350e0f012c20`. Alle sieben bisherigen Pakete der iPhone-Ansicht unabhängig gegen die Tabelle geprüft.
- Der letzte Block ist noch offen. Keine gemeinsame Effektaussage aus der Teilgruppe.

## 2026-12-27 23:07 · 606 · Website · Erste und anhaltende Reaktion getrennt vergleichen

- Im Einstieg sind beide Modelle, anhaltender Anstieg oder Rückgang, alle oder beidseitig erreichbare Vergleiche und erster oder bis zum Ende gehaltener Treffer auswählbar. Jede Fünfminutengrenze der Grafik stammt aus TA‑16 und TA‑27. Die zweite Messung braucht den gesamten Verlauf. Lesehinweise und Konsequenzen für künftige Gegenproben im Studienverzeichnis ergänzt.
- Die erste Prüfung verwarf ihren Gesamtstatus nach einer gleichzeitigen Textkorrektur. Vollständige Wiederholung mit unveränderten Dateien erfolgreich. 51 Tests, 720 Paare, 72 Pakete, beide HTML-Formen in 16 Breiten, 120 Intervalle, 80 Ereigniswerte, je zwei automatisierte Prüfungen auf Barrieren ohne gemeldeten Verstoß. HTML `449c79cf34e8a36ccb1124dfb16eaef9f114f43c15058d79a7280887ae65c838`. Außerdem 60 Infrastrukturtests und 1.683 lokale Verweise geprüft.

## 2026-12-27 23:08 · 607 · TA‑28 · Plan für eine Gegenprobe am Ende eines kurzen Wechsels

- Die offene Frage nach dem Gedächtnis des Schätzers auf einen einzelnen Eingriff begrenzt. Messzeitpunkte, Negativkontrolle, beide Familien und Auswertungsfenster vor der Zusatzrechnung festgelegt. Die Nachwirkung früherer Aktionen bleibt aktiv.
- Diagnostische Kenntnis der Störungsdauer, keine Aufnahme in die Reglerauswahl, die App oder den primären Vergleich. Die weiter laufenden Originalrechnungen bleiben unverändert.

## 2026-12-27 23:10 · 608 · TA‑02 · Sieben vollständige Profile mit sigmoider Dynamik

- Die vier Startwerte für Profil 009 schließen den nächsten Block. 280/320 Fälle gegen das unveränderte Trio in der zweiten dynamischen Konfiguration nachgeprüft, Teilstand `9e4f17f6a489aa74d0847eefe3bf97a29bdb95f7b5d0d41e4365de13ac584eeb`.
- Die gemeinsamen Anfangsverläufe dienen nur der Rechenzeitersparnis. Für 009/4104 liefen 13.497 unterschiedliche Aufrufe der Originalentscheidung. Der Abschnitt für 010 und die gesonderte Kontrolle der späten Verläufe bleiben offen.

## 2026-12-27 23:11 · 609 · TA‑28 · Isolierter Zustandsvergleich mit dem archivierten Swift-Code

- Die Rechenprobe baut aus dem unveränderten Stand `350f580a2` eine lokale Kopie des Reglers mit genau einer Speicherung und einer bedingten Rücknahme des Schätzerzustands. Den Quelltext von Controller und CSV-Ausgabe per SHA‑256 gebunden. An der App, am Paket und an den ursprünglichen Entscheidungen ändert sich nichts.
- Für den ersten Fall aus jeder Familie reproduziert die Kontrollrechnung den vollständigen ursprünglichen Verlauf bytegenau. Alle Schritte bis vor der Gegenprobe, die Messung am Abzweig und die äußeren Einflüsse bleiben identisch. Faktor und Unsicherheit stammen am Abzweig aus dem gesicherten Zustand. Sieben Tests erfolgreich, einschließlich veränderter Vorgeschichte, verändertem Messwert und falscher Unsicherheit. Die restliche Prüfung läuft.

## 2026-12-27 23:14 · 610 · TA‑28 · Messung zum Störungsende und über die fünf verbleibenden Tage

- Die Gesamtprüfung umfasst nun den Vergleich zum unveränderten Lernen, zu Trio und zur gleichzeitigen Wiederherstellung bei konstantem Bedarf. Gemeinsame Zeitachse und vollständige Gruppe für jedes Fenster. Die Bewertung trennt nicht verschlechterte Sensorzeiten, Modellzeiten und Rettungen von der reinen Faktorannäherung.
- Die 144 Kontrollrechnungen sind vollständig bytegleich zu ihren ursprünglich archivierten Lernläufen. Alle Gegenproben haben die identische Vorgeschichte. 24 Tests zum Wiederaufbau, zur Auswertung und zur Einbindung in die Gesamtprüfung erfolgreich. Die gespeicherten Tabellen werden zusätzlich ohne lokale Rechendateien geprüft.

## 2026-12-27 23:15 · 611 · TA‑28 · Ein Teil der fehlenden Zielzeit kehrt zurück

- Die Gegenprobe einschließlich des konstanten Verlaufs zweimal geprüft. 144 Fälle mit je drei Verläufen, 768 gepaarte Unterschiede. Nach kurzem Rückgang bringt die einmalige Rücknahme des Schätzers am Folgetag in der Hauptgruppe 33,59 Zielminuten gegenüber dem normalen Lernen zurück. Gegenüber Trio fehlen weiter 20 Minuten. Im Beispiel 009/4104 fehlen weiter 210 von 235 Minuten.
- Der Preis gegenüber normalem Lernen ist im Mittel 1,56 Minuten mehr unter 70 mg/dl, im zweiten Modell 7,19 Minuten und drei zusätzliche simulierte Rettungen in der Gruppe. Nach einem Anstieg unterscheiden sich die Vorzeichen der Zielzeitänderung. Die Gegenprobe kennt den Rückkehrzeitpunkt und ist kein Vorschlag für den Betrieb. 1.705 lokale Verweise geprüft.

## 2026-12-27 23:22 · 612 · Website · Gegenprobe im Einzelfall und im Gruppenmittel

- Im Verlaufsvergleich für beide Familien bei festem Profil die drei Varianten von TA‑28 eingebunden. Für 144 Fälle lassen sich Sensor und Modell, der Folgetag oder alle fünf Tage ab Ende der Störung sowie Einzelfall und Gruppe betrachten. Der diagnostische Zweig ist deutlich als rückblickend gekennzeichnet.
- 864 Zeilen und 216 Gruppenvergleiche vor der Darstellung abgeglichen. In einer getrennten Auswertung der Roh-CSV stimmen alle 5.760 erneut gezählten Größen der Lern- und Eingriffszweige. 580 Studientests und 52 Webtests bestanden. Seitenfassung und Einzeldatei in 16 Breiten mit Tastatur, Touch- und vier automatisierten Barriereprüfungen erfolgreich. HTML `7cd9f06d9e5d19a346e9da23bbc1a9df7b947c20662aa865db05178a7056dd55`.

## 2026-12-27 23:25 · 613 · TA‑01 · Belastungen mit der Originalentscheidung für Profil 009

- Die beiden Startwerte 5101 und 5102 mit ihren jeweils 16 Belastungen sind vollständig. Die Rechenläufe verwenden 27.848 und 27.911 getrennte Originalentscheidungen. Die Prüfung der 16 direkten Kontrollverläufe umfasst 5.534.572 Bytes.
- 224 von 256 Belastungsfällen in der Referenztabelle, SHA‑256 `4cef28f6f2a8f9c9c093694e54b30248ee2f21d6368a993369baaf9f28ed908d`. Beide neuen iPhone-Dateien aus den Originalverläufen erstellt und alle 14 Belastungspakete geprüft. Das letzte Profil bleibt für die gemeinsame Auswertung abzuwarten.

## 2026-12-27 23:28 · 614 · Website und App · Fünf unabhängige Swift-Verläufe bis zum Download prüfen

- Die Browserprüfung wählt pro vorhandener Gruppe den vorab bestimmten App-Fall in den sichtbaren Feldern aus. 8.640 Originalzeilen in fünf CSV-Downloads stimmen mit den separat neu berechneten Swift-Projektionen überein, einschließlich Glukose, Modellbereich, Faktor, Median und Änderungstakt. Die angezeigten Rettungszahlen stimmen ebenfalls. Zwei Gruppen kommen mit ihren vollständigen Archiven hinzu.
- Xcode-Projektgraph gegen die Basis, 18 Arbeitsbereichseinträge, 30 lokale Framework-Ziele, 22 Namensvarianten, Trennung der App-Aufrufe und die ursprüngliche Reglerauswahl erneut geprüft. Bei GitHub Actions sind weiterhin null Läufe sichtbar. Kein iOS-Build. Der unabhängige Zwischenindex bestätigt 1.635 veröffentlichte Referenzfälle und 979 Sensorprojektionen in 93 Paketen.

## 2026-12-27 23:30 · 615 · TA‑01 · Alternativer Korrekturfaktor und fehlende Rettung bis Profil 009

- Die Originalrechnung mit dem virtuellen Quest-Ausgangswert bzw. ohne simulierte Rettung ist für weitere zwölf Verläufe vollständig. Beide Varianten betreffen getrennte Modellannahmen bei festem Profil. Die Vergleichsbasis und die primären Vorgaben bleiben unverändert.
- 84/96 nachgeprüfte Originalverläufe, Teilstand `c9ed7fafa5be6776c780eda7a36f066e4b9ac175bcce986009456ff83b12922c`. Das letzte Profil ist in Arbeit. Die Website übernimmt nur vollständige Gegenproben.

## 2026-12-27 23:46 · 616 · TA‑05 · Referenzserie mit zwei Prüfterminen vollständig

- Die letzten fünf unabhängigen Verläufe für 208/9101 schließen die Gruppe mit 40 von 40 ab. Alle acht Sensorpakete aus Rohdaten rekonstruiert und erneut geprüft. Die 35 Zeilen des vorherigen Zwischenstands bleiben identisch.
- Endtabelle `e0fed1c64ef7c8ee02a3c02be6c6f6d6325074a68802ce35387048ab2eff9921`. Vergleich mit der täglichen Prüfung und derselben Terminregel auf beiden Seiten, Originalarchiv und Modellzeiten folgen.

## 2026-12-27 23:47 · 617 · Vollständige Originalexporte für cadence-trio

- 8 Profilarchive mit 40 separat neu ausgewerteten CSV-Verläufen und 92160 Fünfminutenschritten. Nach dem Packen alle Bytes mit den festgeschriebenen SHA-256 der Ergebnistabellen abgeglichen.

## 2026-12-27 23:47 · 618 · Zwei Termine für beide Verfahren in der zweiten Modellfamilie

- Die vier Ergebnistabellen zweimal erzeugt und bytegenau abgeglichen. In 27 von 40 Paaren ändert sich außer den Prüfvermerken nichts. Unter 120 entfallenen Gelegenheiten wären 17 Änderungen rechnerisch möglich gewesen. Die ausgeführten Änderungen von Trio sinken von 19 auf 8.
- Die Kombination mit zweimaliger Prüfung gegen Trio mit gleichem Kalender ergibt 0/0 bei Mehrbedarf und 4/5 bei Minderbedarf. Beim Rückgang fehlen 0,984 Prozentpunkte Zielzeit. Gegen tägliches Trio 4/9 Änderungen und 47/40 Rettungen, gegen gleich häufig geprüftes Trio 47/54 Rettungen. Je sechs von acht Bedingungen, aus verschiedenen Gründen.

## 2026-12-27 23:48 · 619 · TA‑05 · Niedrige Bereiche bei identisch reduziertem Kalender

- 40 Paare zweimal aus den vollständigen Tabellen geprüft. Beim Rückgang 1.975 gegenüber 2.315 Sensorminuten unter 70. Unter den sechs Fällen mit weniger niedriger Zeit je einmal mehr Episoden, längster Abschnitt länger oder mehr Rettungen.
- Profil 204 ist der einzige Fall mit einer eingesparten Änderung beim Rückgang. Die längste zusammenhängende niedrige Zeit wächst dort von 70 auf 100 Minuten.

## 2026-12-27 23:48 · 620 · TA‑05 · Sensor und Modell im Original mit zwei Terminen

- Acht archivierte Bereichsfolgen für die 40 Fälle des unveränderten Trio im Zweiterminkalender erzeugt und ohne Rohcache geprüft. Im Rückgang unterscheiden sich die Summen um 55 Minuten, während 1.405 Minuten auf nur einer Seite unter 70 liegen.
- Stand nach Korrektur in 621. Von 94 Sensorpaketen haben 80 eine entsprechende Modellprojektion. Die 14 vorhandenen Belastungspakete erhalten ihre Projektionen gemeinsam mit den letzten zwei nach Abschluss der Reihe.

## 2026-12-27 23:49 · 621 · TA‑24 · Gleicher Kalender für die Profile 201 bis 208

- 40 Paare, 560 Abschnitte und 70 Gruppen zunächst roh und dann ohne lokale Simulation geprüft. Bei Rückgang fehlen der Kombination 85 Zielminuten am Sensor und 89,375 Minuten im Modell, während die niedrige Zeit sinkt.
- Die Zählung im vorigen Logeintrag hatte die noch unbelegten Modellprojektionen der laufenden Belastungsreihe vorweggenommen. Nachgezählt und berichtigt. 94 Sensorpakete, 80 Modellpakete, sechs vollständige Gruppen. Die Messdaten und die beiden direkten Vergleiche bleiben unverändert.

## 2026-12-27 23:52 · 622 · Website · 40 Paarverläufe mit zwei Prüfterminen

- Die vollständige Gruppe 201–208 ist in der Verlaufsauswahl mit dem Zweiterminkalender verfügbar. 760 Paare aus sechs Gruppen, 80 App-Pakete und 10.640 Tabellen über Sensor und Modell geprüft.
- Der Browsertest stimmt für alle 10.368 Fünfminutenzeilen aus sechs Downloads mit den separaten Neuberechnungen des App-Codes überein. Beide Ausgabeformen mit den automatisierten Tests bestanden. Einzeldatei `fbfac07835c53accea42d461d203eafb2d672344e6abd6b2a5dfedb20217ab5d`.

## 2026-12-28 00:01 · 623 · Website · Prüftermine beim Lernen und beim Original unabhängig wählen

- Der Kalendervergleich nutzt die acht gemeinsamen Profile von TA‑04 und TA‑05. Je Seite zwei oder fünf Termine, fünf Szenarien. Gleiche und unterschiedliche Kalender bleiben gekennzeichnet. Die Summen für Änderungen und Rettungen sind von mittleren Glukoseminuten getrennt.
- Beide Webausgaben geprüft. 20 Kombinationen und 300 angezeigte Werte gegen die Versuchsdaten, alle 10.368 Zeilen aus sechs Downloads gegen die Swift-Neuberechnungen. Browserprüfungen einschließlich automatischer Barrierefreiheitskontrollen bestanden. Darstellung der Bedienelemente und Ergebnisse bei 320 und 1.210 Pixeln angesehen.
- Einzeldatei SHA‑256 `6df58502184f9f2a2c19b06b03ea50b598d1e2c8cd96663549ac892712aed709`. Noch offene Zusatzreihen bleiben aus der Website ausgeschlossen.

## 2026-12-28 00:07 · 624 · TA‑01 · Vollständige Originalreihe zu zwei Modellannahmen

- Die historische Originalserie mit Einzelaufrufen hat 96/96 Fälle abgeschlossen. Die letzten zwölf gehören zu Profil 010. Alle acht Profile, Reize und früheren Teiltabellen mit `checkpoint.py model trio Research/.build/confirm --finish` geprüft.
- Die Zeilen messen Verläufe bei festem Profil. Keine Fallauswahl und keine Aussage über Profiländerungen aus diesem Teilversuch. Paarvergleiche und Rohdaten folgen.

## 2026-12-28 00:07 · 625 · Modellannahmen · Schutzwirkung und Zielzeit getrennt lesen

- 680 gepaarte Kennzahlen beider prädiktiven Varianten gegen dieselben 96 Originalfälle. Je sechs Zellen, alle mit festem Profil. Modellintervalle und Einzellaufabweichungen bleiben in den Tabellen erhalten.
- Beim ersten Entwurf ist die mittlere Zielzeit bei beiden dauerhaften Veränderungen in beiden Annahmen höher. Die niedrige Zeit steigt in einer Zelle um einen einzelnen Fünfminutenwert. Kein Test der Änderungszahl.

## 2026-12-28 00:08 · 626 · Vollständige Originalexporte für model-trio

- 8 Profilarchive mit 96 separat neu ausgewerteten CSV-Verläufen und 221184 Fünfminutenschritten. Nach dem Packen alle Bytes mit den festgeschriebenen SHA-256 der Ergebnistabellen abgeglichen.

## 2026-12-28 00:08 · 627 · Modellvarianten · Ähnliche Summen verdecken verschiedene Ereignisse

- 96 Paarverläufe in sechs Zellen mit ausschließlich festen Profilen ausgelesen und nochmals geprüft. Die 1.140 bzw. 1.150 eingesparten Gruppenminuten unter 70 bei Minderbedarf gehen mit 27 bzw. drei Episoden weniger einher. Getrennte Modellannahmen und abweichende Einzelverläufe im Bericht.

## 2026-12-28 00:09 · 628 · TA‑01 · Originalreihe mit 16 Störungen je Start

- Alle 16 Gruppen der unveränderten Originalrechnung und alle 256 Einzelfälle abgeschlossen. Einzeldaten, Vergleichsreize, frühere Teilpublikationen, 16 direkte und zwei späte Kontrollen sowie die festgelegte Gruppierung erneut geprüft.
- Damit sind alle vier ursprünglichen TA‑01-Pläne vollständig. Zwei gesonderte dynamische Trio-Optionen in TA‑02 sind noch in Arbeit.

## 2026-12-28 00:09 · 629 · TA‑10c · Modellannahmen mit vollständiger Originalreihe

- Die beiden Varianten des Zustandsmodells je 96-mal mit Trio verglichen, sechs Ausgaben einschließlich Gegenrechnung auf Einzelverläufen und Signaturen geprüft. Mehr Zielzeit in allen sechs Zellen, aber ohne Rettungen bei Anstieg zugleich mehr niedrige Zeit in beiden Bereichen. Kein Vergleich von Eingriffen bei festem Profil.

## 2026-12-28 00:09 · 630 · Website · Zusätzliche Modellannahmen vergleichen

- Die Belastungsansicht zeigt die beiden Modelländerungen aus TA‑01 mit je drei Szenarien und je 16 Paaren. Ausgangsempfindlichkeit und fehlende Rettung sind getrennt wählbar. Kein Schalter für eine Anwendung an Menschen.
- Beide Datenläufe, alle Generatoren, die Website-Tests und die Einzeldatei geprüft. SHA‑256 `649500325521a99509c8aaef1aa73770fcd0c23c8dbd26f53e64105b246f16e0`. Die 16 Belastungsszenarien folgen nach der Prüfung aller App-Pakete.

## 2026-12-28 00:10 · 631 · iPhone · Alle 96 Sensorpakete und 1.016 Verläufe

- Die letzten beiden Pakete 010/5101 und 010/5102 stellen 32 zusätzliche Belastungsfälle bereit. Anschließend die gesamte Gruppe `stress` mit und ohne Schreibschritt gegen die Originale geprüft. Alle 16 Pakete mit 256 Verläufen stimmen.
- Nun sind alle sieben für die App vorgesehenen Sensorgruppen vorhanden. Die Modellbereiche werden separat veröffentlicht. Es handelt sich um Ressourcen der Trio-App, die Prüfung auf Apple-Hardware ist offen.

## 2026-12-28 00:10 · 632 · iPhone · Was eine Sensorstörung im Modell verdeckt

- Die letzten 16 App-Ressourcen aus 256 Originalverläufen mit `app_plasma.py stress` erzeugt und separat nachgeprüft. Alle 96 Sensorpakete haben damit den zugehörigen Modellbereich. 1.016 Verläufe in sieben Gruppen.
- In den 16 Druckfällen liegen 1.040 Sensorminuten unter 54, keine Modellminute. Bei Ausfall enthält die Lücke 15 Modellminuten unter 70. Fehlende Messungen werden nicht ergänzt.

## 2026-12-28 00:10 · 633 · App-Neuberechnung · Sieben Originalverläufe gegen alle Anzeigequellen

- Die sieben vorab aus unterschiedlichen Gruppen festgelegten Verläufe aus dem separat kompilierten App-Code sind mit `phone_replay.py audit --publish` sowie erneut mit `audit` und dem Python-Lauf `check` geprüft. Alle 12.096 Anzeigezeitpunkte einschließlich 288 Lücken stimmen. Den Fallbeleg im Repository gesichert.
- Das separat kompilierte Modul ist ein Linux-Nachweis. Sichtprüfung auf einem realen iPhone und Hardwarekopplung bleiben außerhalb dieses Ergebnisses.

## 2026-12-28 00:11 · 634 · Vollständige Originalexporte für stress-trio

- 8 Profilarchive mit 256 separat neu ausgewerteten CSV-Verläufen und 589824 Fünfminutenschritten. Nach dem Packen alle Bytes mit den festgeschriebenen SHA-256 der Ergebnistabellen abgeglichen.

## 2026-12-28 00:11 · 635 · Sechzehn Belastungen · Größe und Dauer des Wechsels zählen

- 3 × 895 gepaarte Kennzahlen aus 256 Referenzen, inklusive der vorübergehenden Verläufe. Bei sechs Stunden Bedarfsänderung erreicht der erste Entwurf nie die festgelegte Faktorschwelle. Bei einem dauerhaften Sprung um 40 % sind die mittleren Zielzeiten höher, bei 12 % beidseits niedriger.
- In allen 16 Bedingungen weniger Zeit unter 70, in zwölf davon weniger Zeit im Ziel. Alle Bedingungen bleiben einzeln einsehbar.

## 2026-12-28 00:12 · 636 · Belastungen · Dauer und Länge einzelner niedriger Abschnitte

- 256 Paare aus den 16 Störungen je zweimal geprüft. Beim großen Bedarfsrückgang in 14 Fällen weniger niedrige Sensorzeit, darunter drei mit verlängerter längster Episode. Ausgewählte Gegenbeispiele zu Rettungen und Modellwerten dokumentiert.

## 2026-12-28 00:12 · 637 · TA‑24 · Störungen · Dieselben Uhren bei unterschiedlicher Beobachtbarkeit

- Alle 3.584 Zeittabellen aus 256 Paaren und 224 Zusammenfassungen aus den Rohkurven geprüft. Zweite Prüfung unabhängig vom Arbeitsordner bestanden. Der siebte Satz schließt 14.224 Tabellen zu 1.016 App-Paaren ab.
- Die Zonenverluste bei Ausfall haben je Signal unterschiedliche Nenner. Bei Druck wird der Unterschied der Sensorzeiten unter 54 im Modell nicht beobachtet.

## 2026-12-28 00:14 · 638 · Belastungen · Bei starkem Anstieg sind sieben Treffer ausgeschlossen

- Faktorgrenzen für die vorgesehenen Bedarfsänderungen aus der vollständigen Belastungsreihe geprüft. Bei +40 % liegen sieben von 16 Zielschwellen für Trio außerhalb der Reichweite. In den neun beidseitig möglichen Fällen sechs zu drei Treffer binnen 24 Stunden, am Ende neun zu sieben.
- Der kurze Rückgang bleibt bei beiden ausnahmslos ohne Treffer, obwohl die Schwelle für beide in allen Fällen erreichbar wäre.

## 2026-12-28 00:15 · 639 · TA‑10c · Beide Filter unter 16 Belastungen gegen Trio

- Die Originalkurven über den eigenen Sensitivitätsordner ausgewertet. Schreib- und Prüflauf liefern denselben Nachweis `90383ee81af309d7f72cc3f5cebcf74a5d88ce67902a5c702891bdb035a6f3e7`. Alle sieben Ausgaben zusätzlich mit ihren Prüfsummen abgeglichen.
- Die beiden Wechselfilter halten in neun Szenarien alle drei mittleren Sensorbedingungen. Die 24 Stunden nach einem sechsstündigen Wechsel zeigen nach Richtung unterschiedliche Zielzeit. Damit sind alle sieben TA‑10c-Originalvergleiche vollständig.

## 2026-12-28 00:15 · 640 · TA‑22 · Lernende Grenzen gegenüber Trio unter 16 Störungen

- 768 Simulationen und 2.308.480 Prognosen aus der Störungsreihe wiedergeprüft, beide Vergleiche gegen die 256 Originalverläufe im Schreib- und Prüflauf bestätigt. Die lernende Variante gewinnt bei vier der 16 Störungen Zielzeit, die feste Variante bei sechs. Damit sind die drei vorgesehenen Originalreihen für TA‑22 ausgewertet.

## 2026-12-28 00:17 · 641 · Prüfanleitung · Nachweise bis TA‑28 und alle App-Ressourcen

- Die Beschreibung des bestehenden Umfangs `pairs` nennt jetzt auch die Prüfung der fortdauernden Reaktion und den diagnostischen Eingriff am bekannten Ende. Die Ergebnisüberschrift zur Modellannahme benennt die tatsächlich gemessene niedrige Zeit. Rechnungen bleiben unverändert.
- Aktueller Softwarestand mit vollständigen Ressourcen durch `check_isolation.py`, `check_identity.py`, `check_docs.py` und die 60 Support-Tests geprüft. Alle 192 Dateien zur Sensor- und Modellansicht erkannt. Nach der Ergänzung 1.765 lokale Verweise in 128 Markdown-Dateien kontrolliert.

## 2026-12-28 00:18 · 642 · Website · Alle 1.016 Verläufe und direkter Einstieg aus 16 Störungen

- Die siebte Gruppe ergänzt 256 Paare aus den geprüften Störungen. Die Belastungsansicht umfasst damit 26 Versuche. Aus den 16 Störungen führt ein Knopf zum ersten festgelegten Profil samt gewähltem Szenario und unveränderter Anzeige von Sensor oder Modell. Geprüft für Messausfall und Druck mit Fokuswechsel zur Fallauswahl.
- Datenabgleich aller 14.224 Zeittabellen. Alle sieben CSV-Downloads mit 12.096 Anzeigezeitpunkten gegen separate Swift-Rechnungen geprüft. Beide Ausgabeformen mit den Browser-, Tastatur-, Touch- und automatischen Barrierefreiheitstests bestanden. Ansichten bei 320 und 1.190 Pixeln kontrolliert.
- Einzeldatei SHA‑256 `d711dca2edfef4209514a5ac0d71a8265ac98ec4e042a4fda8726e7503bb5026`. Bei den Verfahrensvergleichen fehlt noch TA‑02.

## 2026-12-28 00:19 · 643 · TA‑02 · Vollständige sigmoidale Originalrechnung

- Alle 32 Gruppen und 320 sigmoidalen Originalverläufe mit `prefix_series.py primary finish` abgeschlossen. 299.399 direkte Aufrufe, 437.881 gemeinsam nutzbare Entscheidungen bei gleichen Eingaben.
- Die beiden vorab festgelegten späten Einzelproben mit 744.089 Bytes stimmen einschließlich der Nachkommastellen. Schreib- und Prüflauf bestanden. Eigene Rohdaten und Gegenüberstellung folgen.

## 2026-12-28 00:19 · 644 · Zusatzvergleich · Trio mit sigmoidaler dynamischer Empfindlichkeit

- 320 gepaarte Kurven gegen die sigmoidale Option des Originals. 11/14 Mittelwerte, 8/14 Einzelintervalle, gemeinsame Anforderung verfehlt. Bei Anstieg fünf statt vier modellierte Änderungen. Bei Rückgang sechs statt neun, dabei unter täglicher Prüfung 22,50 Minuten weniger im Ziel.
- Der Unterschied der internen Faktoren ist wegen der unterschiedlichen Bedeutung der Signale nur ergänzend interpretierbar. Der Vergleich zur tatsächlich quittierten Menge folgt nach der zweiten dynamischen Option.

## 2026-12-28 00:20 · 645 · TA‑23 · Vergleich mit der sigmoidalen Option von Trio

- 160 Paarverläufe und 12.960 Regelkombinationen zweimal geprüft. Beim dauerhaften Anstieg schließt jede Regel eine Einsparung gegenüber der sigmoidalen Option aus, beim Rückgang sichert sie eine Einsparung innerhalb des Rechenmodells.

## 2026-12-28 00:20 · 646 · Sigmoidale Referenz · Die längste niedrige Episode einzeln prüfen

- 320 Paare in zehn Zellen unabhängig vom Hauptvergleich geprüft. 685 Sensorminuten unter 70 weniger beim täglichen Minderbedarfsvergleich. In einem Paar ist dabei die längste Episode länger. Am Beispiel 009/4102 Zahl und Länge nach kurzem Anstieg getrennt.

## 2026-12-28 00:20 · 647 · Vollständiger Swift-Prüflauf · 346 Tests in 99 Gruppen

- Mit allen vier Vollständigkeitsschaltern, dem unveränderten optimierten Testprogramm und serieller Ausführung alle 346 Tests in 99 Gruppen unter Linux bestanden. Alle 1.016 App-Verläufe der niedrigen Bereiche enthalten. Laufdauer 457,555 Sekunden. Die früheren Probleme bei stark ausgelasteter paralleler Debug-Ausführung bleiben dokumentiert.
- Die getrennte Forschungsumgebung hat 580 Python-Studientests bestanden. Die systemgebundenen Abnahmen auf iPhone und in Xcode bleiben offen. Die Forschungsanleitung enthält den vollständigen reproduzierbaren Release-Aufruf.

## 2026-12-28 00:21 · 648 · Vollständige Originalexporte für primary-sigmoid

- 8 Profilarchive mit 320 separat neu ausgewerteten CSV-Verläufen und 737280 Fünfminutenschritten. Nach dem Packen alle Bytes mit den festgeschriebenen SHA-256 der Ergebnistabellen abgeglichen.

## 2026-12-28 00:22 · 649 · TA‑02 · Logarithmische Option bis Profil 008

- Die ersten 240 von 320 vollständigen, zusammenhängenden Einzelverläufen mit dem festgeschriebenen historischen Programm, der Fallliste, allen Vergleichsreizen und dem vorherigen Zwischenstand geprüft. SHA‑256 `2ed9a1d9eeb4699025c5c26385b13a35b3e850dce580a860c1f15046637af9da`.
- Die noch nicht lückenlose Folge für 009 und die vorab abgeschlossenen Einzelrechnungen für 010 verbleiben bis zur Bestätigung im Arbeitsordner. Die Teiltabelle geht in keine Auswertung ein.

## 2026-12-28 00:28 · 650 · Abnahmegrenzen · iPhone und portable Prüfungen getrennt belegen

- Die technische Abfolge mit vollständigem App-Datenbestand wiederholt. Projektgraph, Identität, Befehlsgrenzen, Treiberwechsel, Sensorpfad und 48 Pfade zum virtuellen Endpunkt bestanden. Eingaben für die 22 Darstellungstests sowie die 27 Ansichten gegen Ersatzsignaturen einschließlich zweier negativer Kontrollen geprüft. Die 188 gemeinsamen Swift-Dateien und 82 Tests sind auch ohne die Paketdefinition typgeprüft.
- Der iPhone-Prüfplan grenzt diese Ergebnisse jeweils von der noch offenen Apple-Abnahme ab. 1.782 lokale Verweise geprüft. Unveränderte Auswahl mit `freeze.py`, 1.134 Bedingungen und 1.944 Vergleiche mit `sustained_audit.cjs --compare` sowie alle 1.016 Website-Paare und 1.161.984 Zeitfenster unabhängig nachgerechnet.

## 2026-12-28 00:31 · 651 · Aus dem Git-Archiv · Die sieben App-Gruppen vollständig wiederhergestellt

- Im temporär entpackten Git-Archiv von `1c4a3a93d` mit der schlanken Auswertungsumgebung und ohne lokale Simulationsdaten hat `original_projections.py all` 1.016 Fälle, 96 Sensor-/Modellpaketpaare, 288 Nachfenster, 280 Mahlzeitenhistorien und 200 Prüftermine vollständig bestätigt.
- Die dynamischen Konfigurationen gehören zur Rohdatenprüfung, nicht zu den sieben Anzeigegruppen. Für die logarithmische Konfiguration verbleiben zuletzt drei direkte Einzelverläufe im ursprünglichen Prozess.

## 2026-12-28 00:36 · 652 · TA‑02 · Vollständige logarithmische Originalrechnung

- Die letzte Referenzkampagne hat alle 320 Einzelläufe einschließlich der vorab separat berechneten Originalfälle geprüft und ihren Export vollständig geschrieben. `checkpoint.py primary logarithmic Research/.build/dynamic --finish` bestätigt frühere Prüfstände sowie Übereinstimmung der vollständigen Tabelle mit den Rohkurven.
- Alle 1.856 geplanten Originalfälle sind vorhanden. Jetzt beide dynamischen Optionen einzeln auswerten, alle Anzeigedaten und die Vollständigkeit des Archivs prüfen.

## 2026-12-28 00:37 · 653 · Vollständige Originalexporte für primary-logarithmic

- 8 Profilarchive mit 320 separat neu ausgewerteten CSV-Verläufen und 737280 Fünfminutenschritten. Nach dem Packen alle Bytes mit den festgeschriebenen SHA-256 der Ergebnistabellen abgeglichen.
- Damit liegen alle 1.856 Einzelexporte des Originals in zwölf Reihen vor. Diese letzte Serie verwendet die logarithmische Variante. Die Prüfung umfasst die Rohdaten der Einlauf- und Auswertungstage.

## 2026-12-28 00:38 · 654 · Referenzindex · 12 von 12 Vergleichsreihen vollständig

- `reference_index.py --strict` bestätigt 1.856 von 1.856 Originalverläufen mit jeweils 2.304 Takten einschließlich Einlauf. Alle 12 Matrizen, zugehörigen Reize und 1.016 Originaldarstellungen der iPhone-App in 96 Paketen sind vollständig. 86 Profilarchive in zwölf Serien, keine Teiltabellen mehr im Ergebnisbaum.
- Erstmals `--seal` ausgeführt. Erneute strenge Prüfung desselben Bestands bestanden. SHA‑256 von `ReferenceIndex.json` ist `6416ea3432c8445b7aed6ec72b2d2eb1d50e05f5ff63835f1b4a9bbba16ebcdc`. Den separaten Gesamtindex nach den zugehörigen Ergebnistabellen veröffentlichen.

## 2026-12-28 00:38 · 655 · Zusatzvergleich · Trio mit logarithmischer dynamischer Empfindlichkeit

- 320 Paare und 549 Kenngrößen gegen die logarithmische Variante. 12/14 Mittelwerte, 8/14 Einzelintervalle, beide Zielzeitbedingungen beim Rückgang verfehlt. Bei täglicher Prüfung fünf zu sechs und sechs zu zehn Änderungen.
- Gegen alle drei Konfigurationen zeigt der erste Entwurf dieselbe Richtung der Zielzeit, bei Anstieg mehr und bei Rückgang weniger. Nur im sigmoidalen Vergleich kehrt sich bei Anstieg das Vorzeichen der Änderungsdifferenz um.

## 2026-12-28 00:38 · 656 · Logarithmische Referenz · Einzelfall mit kürzerer Gesamtzeit

- 320 Paare in zehn Zellen geprüft. In 009/4103 bei weniger Änderungen und mehr Zielzeit dennoch eine längere Episode. Damit sind alle elf geplanten Referenzvergleiche dieser Untersuchung mit 1.816 Paaren ausgewertet.

## 2026-12-28 00:38 · 657 · TA‑23 · Vergleich mit der logarithmischen Option von Trio

- 12.960 Regelkombinationen aus 160 Paarverläufen zweimal geprüft. Beim dauerhaften Anstieg hängt eine Einsparung gegenüber der logarithmischen Konfiguration von der genauen Tagesregel ab. Beim Rückgang ergibt sich in allen 81 Regeln eine Einsparung.

## 2026-12-28 00:39 · 658 · TA‑25b · Logarithmische Option · Die Einsparung bleibt unter dem stabilen Vergleich

- 32 belegte identische Ausgangsgeschichten, 162 Vergleiche beider Richtungen und 1.296 Profilvergleiche geprüft. Zusätzliche Einsparung gegenüber dem stabilen Abstand unter allen 81 Tagesregeln ausgeschlossen.

## 2026-12-28 00:39 · 659 · TA‑25b · Sigmoidale Option · Keine gemeinsame Einsparung in beiden Richtungen

- Die zweite dynamische Option mit 32 vorab gepaarten Ausgangsgeschichten, 162 Richtungsvergleichen und 1.296 Profilvergleichen zweimal bestätigt. Für keine Tagesregel ergibt sich eine direkte oder zusätzliche Einsparung in beiden Richtungen.

## 2026-12-28 00:39 · 660 · Website und Ergebnistabelle · 30 vollständige Vergleiche

- Die dynamischen Konfigurationen von Trio sind neben dem Hauptvergleich als eigene Gruppe erreichbar. Die Tabelle wurde aus den gepaarten Daten neu erzeugt. Keiner der 30 Vergleiche erfüllt alle 14 Bedingungen. Gemeinsame Fälle, Richtung der Differenzen und angenommene Vorgeschichte werden erläutert.
- `verify_site.py --complete --render` mit axe-core für Quellseite und Einzeldatei bestanden. Vollständigkeit der sieben Kurvengruppen, sechs Verfahrensgruppen, drei Zusatzreihen und zwei Zuordnungsgruppen. 53 Webtests, beide dynamischen Optionen und Richtungen, alle Zeitvergleiche und sieben CSV-Downloads geprüft. Keine von axe-core gemeldeten Verstöße im Prüfumfang.
- Eigenständige HTML-Datei 9.225.318 Byte, SHA‑256 `f8d04bfe288be166da552ff890f871bee935a742d398f49afcd733ae418874e2`. Reproduzierbar mit den dokumentierten lokalen Werkzeugen.

## 2026-12-28 00:39 · 661 · Trio mit dynamischer Empfindlichkeit · Grenzen aus zwei Rechnungen

- Zwei dynamische Originaloptionen mit je 160 festen und 160 täglichen Vergleichsverläufen. 1.920 Zielvergleiche in 60 Gruppen anhand der belegten Endpunkte geprüft. Keine Vollerhebung der 32 Terminpläne für diese beiden Originaloptionen.
- Bei Anstieg ist die eigene Vorgabe häufiger ohne Eingriff erreichbar als das gemeinsame Sensorziel der täglich geprüften Autosens-Referenz.

## 2026-12-28 00:40 · 662 · Dynamische Trio-Optionen · Rückkehr nach einem eintägigen Wechsel

- Für zwei dynamische Referenzen die 640 Originalverläufe in 64 Zehnergruppen gepaart. Messungen und acht Auswertungstabellen nachgeprüft. Dauerhafte Wechsel hinterlassen beim ersten Entwurf im Mittel den kleineren absoluten Abstand. Nach kurzen Wechseln dauert die Rückkehr im Mittel länger als bei beiden dynamischen Trio-Optionen.

## 2026-12-28 00:40 · 663 · Dynamische Referenzen · Kein gemeinsamer Erfolg in beiden Richtungen

- Für beide dynamischen Varianten den gleichzeitigen Vorteil je Profil und Startwert geprüft. Gegen die logarithmische Referenz drei Fälle nur im Anstieg und drei nur im Rückgang erfolgreich. Gegen die sigmoidale drei bzw. zwei. Null gemeinsame Fälle. Jeweils die strukturelle Obergrenze ausgewiesen.

## 2026-12-28 00:41 · 664 · Dynamische Varianten · Auch bei ausbleibendem Faktortreffer verändert sich die Menge

- TA‑17 mit beiden dynamischen Referenzen einschließlich Rohdatenprüfung bestätigt. Die sigmoidale Variante hat relativ zum stabilen Zwilling keinen Faktortreffer am ersten Tag. Die virtuelle Menge ändert sich dennoch in 26/32 bzw. 29/32 Fällen um mindestens die halbe vorgegebene Sprunghöhe.

## 2026-12-28 00:41 · 665 · Dynamische Varianten · Prüftermine bei gleicher Vorlaufzeit

- Auswertungen zu beiden dynamischen Referenzen zweimal geprüft. Insgesamt weniger Änderungen und bei 15 Minuten Vorlauf mehr mögliche Termine als bei allen drei Trio-Konfigurationen. Bei zehn Minuten Vorlauf kehrt sich die gesamte Termindifferenz um.

## 2026-12-28 00:41 · 666 · Dynamische Empfindlichkeit · Abhängigkeit von den acht Profilen

- Für beide Optionen unabhängige Rekonstruktion aus den Falltabellen und vollständige Auszählung der 8⁸ geordneten Profilziehungen. Keine Entscheidung der 28 Einzelintervalle änderte sich. Die Rechnung mit sieben verschiedenen Profilen erzielt bei beiden Referenzen höchstens 13/14.

## 2026-12-28 00:41 · 667 · Gesamtindex · Alle veröffentlichten Ergebnistabellen

- Die Versiegelung mit `verify_results.py --seal` hat 1.592 Dateien, 975 Ausgaben in 247 Manifesten, neun Prüfgruppen für die Profilgewichte und sämtliche 51 gepaarten Berichte aus `Results/Analysis` mit 28.583 Kenngrößen geprüft. Die 51 Berichte umfassen interne Vergleiche. Die 30 direkten Vergleiche der Website mit je 14 Bedingungen verwenden eine andere Auswahl.
- SHA‑256 von `ResultsIndex.json` ist `c851ca5bd5f5c32b29714e8c74c3492578089a7e4028cd435f56446a8153b317`. Alle erfassten Daten und der Referenzindex sind bereits im Repository. 1.828 lokale Verweise geprüft. Nächster Schritt ist der vollständige Prüflauf aus einer frischen Kopie ohne Rechenordner.

## 2026-12-28 00:42 · 668 · Weiterarbeit · Erster Einstieg für Entwickler und KI-Agenten

- `AGENTS.md` und `Research/CONTINUITY.md` führen zuerst zu den vollständig gesicherten Beständen und den Leseprüfungen. Historische Zwischenstände, Wiederholung, neue Bestätigungsstudien und Apple-Abnahme klar getrennt. 1.841 lokale Verweise kontrolliert.
- Die Schlussprüfung läuft separat auf der unveränderten Momentaufnahme von `d11370b3e`. Die Anleitung erfordert keinen bestehenden Simulationscache.

## 2026-12-28 00:42 · 669 · Hauptergebnis · Drei Originalkonfigurationen nebeneinander

- Die Startseite des Repositorys zeigt die Rolle der Konfiguration von Trio, die Bedarfsänderungen um 12 und 40 Prozent und die Gesamtzahl der direkten Vergleiche. Auf der ersten Seite stehen auch die Grenzen der App-Prüfung und die beiden Verzeichnisse mit Prüfsummen. 1.852 lokale Verweise kontrolliert.
- Der erste Entwurf verliert bei dauerhaftem Minderbedarf mit täglicher Prüfung in allen drei Hauptkonfigurationen des Originals im Mittel Zielzeit. Eine allgemeine Einsparung an manuellen Änderungen ohne Nachteile ließ sich nicht belegen.

## 2026-12-28 00:47 · 670 · Abschluss · Unabhängige Arbeitskopien und endgültiger Prüfstand

- Im Git-Archiv `d11370b3e89706d60d364632556f8fbab5b81052` hat `Research/Study/final_check.py --scope all --jobs 3` ohne Rechenordner bestanden. Einschließlich der beiden Indizes alle 1.794 geprüften Dateien vor und nach dem Durchgang identisch. 51/51 gepaarte Berichte und 28.583 Kennzahlen, zwölf Originalreihen und alle ergänzenden Prüfungen bis TA‑28 bestätigt.
- Im vollständigen Git-Archiv von `1c6217b5a09224bb314393f204ae3ec50b7d5400` `Website/tools/verify_site.py --complete` mit Node 24.22.3 und Python 3.12.14 ohne zusätzliche Python-Pakete bestanden. Sieben Gruppen mit 1.016 Paaren, Einzeldatei und 53 Tests. Projektidentität und Isolation nochmals aus dem Archiv geprüft. Nach Einfügen dieser Prüfangaben sind 1.856 lokale Markdown-Verweise in 128 Dateien gültig.
- Das Hauptziel bleibt verfehlt. Drei weniger Änderungen pro dauerhafter Richtung in der Hauptgruppe sind bereits im stabilen Vergleich zu sehen. Bei sinkendem Bedarf sinkt die Zielzeit. Im zweiten Modell sind auch zusätzliche niedrige Werte und mehr Änderungen sichtbar. Die simulierten Prüfregeln messen keinen Aufwand realer Nutzer.
- Auf dem Linux-Rechner sind alle portablen Abnahmen abgeschlossen. Xcode, Installation, Background-Verhalten und Funk mit realen Geräten bleiben offen. Die GitHub-Abfrage ergab weiterhin null Actions-Läufe. Der nächste technische Schritt ist die dokumentierte Abnahme auf einem Apple-Rechner für einen physisch getrennten Prüfstand. Keine klinische Freigabe.
- Das angefragte Zeitfenster von 24 Stunden wurde ausgeschöpft. Nach den dokumentierten Unterbrechungen wurden laufende Vergleiche und Schlussprüfungen bis zum vollständigen Nachweis fortgeführt. Vor der Abschlusssicherung bestätigten beide Repositories weiterhin den unveränderten Stand `3491b2b12894cabc5701f9b036be00e25c685485` für Hauptzweig und Referenz.
