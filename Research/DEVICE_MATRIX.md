# Gerätepfade und Abnahme am isolierten Prüfstand

**Status am 27. Dezember 2026** · Quellcode der im Repository festgelegten
Treiberstände untersucht. Kein Apple-Build, keine Geräte- oder Funkprüfung
durch diese Untersuchung. Kein Einsatz am Menschen, kein Insulin, keine
Infusionsverbindung oder benutzte Therapiehardware. Nur geeignete dedizierte
Laborhardware und synthetische Quellen. Falls eine Einrichtung ohne Körper,
Insulin oder eine Änderung des Gerätezustands nicht möglich ist, entfällt
die betreffende Prüfung. Keine Umgehung von Gerätefunktionen.

## Welche Rückmeldung kann eintreffen?

Grundlage sind [Trio-Gerätekatalog](../Trio/Sources/APS/Devices/DeviceCatalog.swift),
die in diesem Branch unveränderten Submodule und die jeweilige Funktion
`ensureCurrentPumpData(completion:)`. Alle Zeitangaben betreffen interne
Abrufentscheidungen der Treiber. Sie sind keine zugesicherten Intervalle.
Ein echter Gerätetest bleibt bei **jeder** Zeile offen.

| Adapter im Trio-Target | Beobachtung im Quellcode | Konsequenz für die Zeitprüfung |
|---|---|---|
| MockKit · MockPumpManager | Rückmeldung über die Hauptwarteschlange. Im Fehlerfall kann der letzte Zeitstempel stehen bleiben. | Auch einen erfolgreichen Rückruf mit altem Zeitstempel zurückweisen. |
| OmnipodKit · OmniPumpManager | `OmniPumpManagerState.isPumpDataStale` prüft auf mehr als sechs Minuten. Ohne aktiven Pod oder bei aktuellem Zwischenspeicher kann der alte Zeitstempel zurückkommen. | Ein weiterer Takt nach fünf Minuten kann scheitern, obwohl der Rückruf eintrifft. |
| MinimedKit · MinimedPumpManager | Vier Minuten Toleranz, mit passivem Empfang sechs Minuten. Auch empfangene Statusmeldungen fließen in die Entscheidung ein. | Zeitpunkt für jeden Takt prüfen. Keine frische Messung aus der Verbindungsanzeige ableiten. |
| MedtrumKit · MedtrumPumpManager | Bei frischem Status oder fehlender Aktivierung kann `nil` folgen. Reguläre Altersgrenze 4,5 Minuten, gesonderter Pfad kurz nach Aktivierung. | Fehlende Synchronisierung ist ein Abbruchgrund. |
| DanaKit · DanaKitPumpManager | Bei höchstens vier Minuten Alter oder in bestimmten Gerätephasen wird direkt das Datum des letzten Status zurückgegeben. | Auch eine synchrone Rückgabe kann für das aktuelle Signal zu alt sein. |
| TandemKit · TandemPumpManager | Unter 4,5 Minuten bei bestehender Verbindung kann die letzte Abstimmung übernommen werden. Laufende Abfragen können denselben Rückrufwert teilen. | Mehrere Antworten erzeugen keine zusätzlichen Takte. |

### Verbindungszustand und Zeitstempel getrennt prüfen

Die drei öffentlichen Merkmale `isOnboarded`, `inSignalLoss` und
`isInoperable` aus `LoopKit.DeviceManager` haben Vorrang. Ein
unvollständig eingerichteter, als ausgefallen gemeldeter oder
nicht betriebsbereiter Treiber bekommt im Prüfstand keinen
Statusabruf. Dasselbe gilt für eine Freigabe nach dem Rückruf.
Die Abfrage dient **nicht** der Wiederherstellung einer Verbindung.
Einige Treiber melden bei länger zurückliegendem Kontakt einen
Ausfall, auch wenn sie möglicherweise bei einer Abfrage wieder
erreichbar wären. In diesem Fall gibt es kein verwertbares
Testergebnis. Das ist eine gewollte Grenze dieses Prüfstands.

- In `MockPumpManager` kann `ensureCurrentPumpData` trotz
  `state.inSignalLoss` die Uhr auf jetzt setzen. Der Basalzustand
  kann dabei aktiv bleiben. `BenchDeviceStatusTests.lostSignal`
  prüft genau diese Kombination mit einer lokal gesetzten frischen
  Uhrzeit. Es wird kein Treiberaufruf zur Abgabe ausgelöst.
- OmniPumpManager, MinimedPumpManager und MedtrumPumpManager
  verwenden in der eingebundenen Fassung eine Altersgrenze von zwölf
  Minuten für den gemeldeten Signalverlust. DanaKit unterscheidet
  zwischen dauerhafter und zeitweiliger Bluetooth-Verbindung.
  TandemKit verwendet `sustainedConnectionIssue` und unterscheidet
  nach Ursache. Diese Kriterien sind unabhängig von der Prüfung des
  Antwortalters für einen einzelnen Fünfminutentakt.

TrioAdapt plant keine dauerhaft wiederkehrenden Pumpenabfragen ein.
Ein gewöhnlicher App-Start, die Rückkehr in den Vordergrund oder der
Empfang eines zusätzlichen Sensorwertes reicht für `ensureCurrentPumpData`
nicht aus. Der zeitlich begrenzte Beleg einer akzeptierten lokalen
Messung kann nur einmal angefordert werden. Die App fordert keine
dauerhaften BLE-Wecksignale des Pumpenmanagers an. Ein Treiber kann
selbstständig kommunizieren. Angefangene Funkvorgänge können nach
Testende auslaufen.

Für Sensoren mit engerem Takt als fünf Minuten zusätzlich das
Überlappen mit einer noch ausstehenden Verarbeitung prüfen. Im
lokalen Selbsttest **Neuer Wert vor der Antwort** kontrollieren,
anschließend im isolierten Simulator die Zahl tatsächlich begonnener
Abfragen protokollieren. Der Zusatzwert bei Sekunde 61 muss dort als
übersprungen zählen. Es darf keine zweite Abfrage entstehen. Ohne
Antwort endet die ursprüngliche Frist bei Sekunde 90 einschließlich.
Eine Antwort in Sekunde 91 ist zu spät. Für den Übertrag auf einen
bestimmten Treiber ist ein eigener Testnachweis erforderlich.

Beim Test eines Minutensensors beide Uhren im seriellen Normalfall
getrennt protokollieren. Mit einer leeren Historie und Sekunden
0 bis 3.600 einschließlich bleiben aus 61 fehlerfreien Minutenwerten
16 Einträge im Abstand von 240 Sekunden in der Trio-Historie.
Für den Prüfstand sind 13 Anfragen im Abstand von 300 Sekunden
und 48 zusätzliche Eingänge zu erwarten, sofern der simulierte
Gegenpart jede Anfrage rechtzeitig und mit neuem Zeitstempel
beantwortet. Ein Start mit vorherigen Messungen kann die Phase
der Speicherung verändern. Den Unterschied nicht durch manuelles
Nachtragen oder Ändern der Zeitstempel ausgleichen.

Nach dem Rückruf erfolgt die Prüfung von Manageridentität und
stabilem Status asynchron auf
der vorhandenen Gerätewarteschlange. So führt die Rückgabe des Treibers
keine verschachtelte Statusabfrage im selben Aufrufstapel aus. Ein vor
dem Start oder für einen alten Messpunkt ausgegebener Prüfbeleg ist ungültig.
Der Zeitstempel der Abfrage wird niemals durch die Systemzeit ersetzt.

Vom Speichern der Sensormessung über die Gerätewarteschlange bis
zur APS-Warteschlange begleitet derselbe flüchtige Prüfbeleg das
Ereignis. Vor dem Versuch am Gerät beide Warteschlangen mit
den lokalen Testadaptern absichtlich verzögern. Nach dem Wechsel
zu einer neuen Sitzung darf ein zuvor eingereihtes Ereignis weder
die Abfrage der neuen Sitzung starten noch ihren bestätigten Takt
verbrauchen. Dies gilt auch bei derselben Taktnummer. Einen
verzögerten Aufruf des vorherigen Takts innerhalb derselben
Sitzung ebenso prüfen. Herunterziehen der Startansicht und
ein Wechsel des temporären Basalstatus lösen keinen APS-Takt aus.

Vor einem Hardwaretest ist zusätzlich mit Simulatoren zu kontrollieren,
dass ein alter Beleg keine neue Sitzung stoppen kann, eine doppelte
Treiberantwort keinen zweiten APS-Aufruf anfordert und ein gemeldeter
Statuswechsel die Freigabe zurückzieht. Dazu gehören die portablen
[Tests der Belegvergabe](../TrioTests/TrioAdaptTests/BenchQueryTests.swift).
Die Prüfung im iOS-Testhost und eine unabhängige Beobachtung der
Funkaktivität am isolierten Prüfstand stehen weiterhin aus.

Die Anzeige trennt fehlende, ungültige, zukünftige, wiederholte, überalterte,
vor dem Messpunkt liegende und nicht eindeutige Rückmeldungen. Die
Zeitdifferenz ist der Synchronisationszeitpunkt laut Treiber **minus**
Zeitstempel der Sensormessung. Ein negativer Wert belegt eine frühere
Synchronisation. Die Anzeige lässt Differenzen von über einer Stunde weg,
um Platzhalterdaten nicht als sinnvolle Laufzeiten auszugeben. Die interne
Latenz misst dagegen die Zeit zwischen Eingang in den Prüfstand und
Verbrauch durch den APS-Takt.

## Lokale Sensorpfade

Der Gerätekatalog umfasst LibreTransmitter, LibreLoop, G6SensorKit,
G7SensorKit, AccuChekKit, EversenseKit und SyaiKit. Für diese Adapter
nimmt `PluginSource` nur Daten des aktuell zugeordneten Managers entgegen.
Die lokale Trio-Simulation ist ein weiterer zulässiger Pfad. Aus der
Verfügbarkeit eines Eintrags im Katalog folgt **keine** Bestätigung, dass
der betreffende Treiber kontaktlose synthetische Laborsignale unterstützt.
Benötigt ein Gerät einen tatsächlichen Träger, ist es für den Versuch
ausgeschlossen. Der Simulator bleibt die reproduzierbare Alternative.

- Bei einem Plugin muss neben der gültigen Sensorsitzung auch
  der Treiber bereit sein. Gemeldeter Signalverlust sperrt den
  Takt. Das Fehlen einer Meldung bestätigt keinen Empfang. G6 prüft
  unter bestimmten Voraussetzungen ein Messalter von 20 Minuten,
  AccuChek und Eversense verwenden jeweils 15 Minuten. LibreLoop
  und Syai berücksichtigen Verbindungsobjekte. Bei G7 und
  LibreTransmitter ist das Merkmal im untersuchten Manager mit
  `false` vorbelegt. In allen Fällen bleiben die Anforderungen an
  Messzeitpunkt, Herkunft und den nachfolgenden Pumpenbeleg gleich.
- Sensor- und Senderwechsel können dieselbe Managerinstanz weiterverwenden.
  Start- oder Endereignisse beenden deshalb die Zeitmessung. Das gilt auch
  bei rückwirkenden, nicht sicher zuordenbaren Ereignissen.
- Bei Kalibrierung, gemischten Daten mit manuellen oder nur für die Anzeige
  vorgesehenen Werten, Aufwärmphase, Sensorfehler oder einem unbekannten
  Ereignis beendet der Prüfstand die Sitzung. Die reguläre Speicherung in
  Trio hat einen eigenen Zweck und kann dennoch erfolgen.
- Aus der normalen Verarbeitung in Trio gelangt der jüngste neue, erfolgreich
  gespeicherte SGV-Wert vor eventueller Glättung in die Zeitprüfung. Eine
  lokale Überkalibrierung kann diesen Wert schon verändert haben. Ausschließlich
  ein frisches, separates Laborprofil ohne Kalibrierungen verwenden.
- Nightscout und xDrip liefern keinen Prüftakt. Auf dem Testgerät dürfen
  keine Konten, externen Datenquellen oder persönlichen Gesundheitsdaten
  eingerichtet sein. Das Plugin-Etikett ist kein Netzwerknachweis.

## Trennung von Apple Health

Ein synthetischer Sensorwert auf einem Testtelefon darf weder ein
Gesundheitskonto verändern noch eine Berechtigungsabfrage dafür auslösen.
Der [Dienst im iPhone-Target](../Trio/Sources/Assemblies/ServiceAssembly.swift)
beantwortet alle vier Berechtigungsfragen mit `false`. Die sechs
bestehenden Aufrufe für Upload und Löschung bleiben ohne Wirkung. Das
gilt auch bei alten Einstellungen oder einem Rückruf aus dem Verlauf.
Der ursprüngliche Dienst ist im Quellbaum erhalten, wird jedoch nicht
registriert. Weder der Dienst noch ein `HKHealthStore` wird am App-Start
dafür erzeugt. Suche und Dienste-Menü bieten keine Freigabe an.

Die drei HealthKit-Berechtigungen sind aus den Projektvorgaben entfernt.
Framework und Typen werden weiterhin für Geräte- und Einheitenmodelle
gebraucht. Die Prüfungen umfassen Quelltext und Dienstregistrierung.
Die signierten Berechtigungen müssen am fertigen Paket separat geprüft
werden. Weitere Dienste und die internen Funktionen fremder Treiber
sind davon unabhängig. Keine Konten konfigurieren, keine privaten
Geräte verwenden und die Netzverbindung gesondert absichern.

## Lokales iPhone-Entwicklungsprodukt vor der Abnahme

Nach den [beiden Xcode-Prüfungen](BENCH.md#prüfung-auf-einem-apple-rechner)
kann ein Labor mit eigener Entwicklungs-Signierung im vorhandenen
`Trio.xcworkspace` das Schema `Trio` für iOS bauen. Für die
Entwicklungskennung den lokalen, von Git ausgeschlossenen
`ConfigOverride.xcconfig` verwenden. Die Vorlage in
[`Config.xcconfig`](../Config.xcconfig) erwartet `DEVELOPER_TEAM`.
Die Identität des Forschungszweiges, die App-Gruppe und das URL-Schema
bleiben unabhängig von der Therapie-App. Für diese Prüfung ein lokales
Debug-Produkt mit den eingebetteten Erweiterungen wählen.

Vor der Installation im Repository auf macOS mit Python 3.12 ausführen.

```bash
python3 Research/Support/check_signed.py "/lokaler/Pfad/Debug-iphoneos/Trio.app"
```

Die [Prüfung](Support/check_signed.py) verwendet Apples
`codesign` und `lipo` ausschließlich lesend. Sie verlangt eine
arm64-App mit der ursprünglichen Produktstruktur aus iPhone-App,
Live Activity, Watch-App und Komplikation. Sie prüft deren Signaturen,
Team- und App-Kennungen, den Verweis der Watch auf die iPhone-App,
die App-Gruppe und die signierten Berechtigungen. Die Live Activity
enthält laut Projekt keine gemeinsame Gruppe. Nur das iPhone-Target
erwartet NFC-Tags und zeitkritische lokale Benachrichtigungen.
Jede zusätzliche Berechtigung erfordert eine gesonderte Prüfung, auch
eine vom Build-System automatisch ergänzte. Für gemeinsam genutzte
Schlüsselbundgruppen, HealthKit und Fernbenachrichtigungen gilt dies
ebenso. Abschließend werden die Forschungsdateien mit dem lokalen
Quellstand verglichen.

Der Befehl erzeugt keine Signatur, ändert keine Berechtigungen und
installiert nichts. Er verlangt eingebettete Entwicklungsprofile, liest
keine Gerätekennungen aus und prüft weder Profilgültigkeit noch
Gerätefreigabe. Diese Prüfungen verbleiben bei Xcode und iOS. Er
bewertet weder die Vertrauenswürdigkeit einer fremden App noch die
Eignung für einen medizinischen Einsatz. Keine Pakete, Profile,
Teamkennungen oder Gerätemetadaten einchecken.

## Abnahmefolge ohne Abgabebefehle

Vor dem ersten Gerätetest den [Apple-Test](BENCH.md#prüfung-auf-einem-apple-rechner)
ausführen und die signierten Berechtigungen sowie die Trennung von
Produktivgeräten unabhängig prüfen. In jeder Stufe zuerst die
Simulatoren verwenden. Bei einem Fehler endet die Stufe. Die regulären
Trio- und Treibermenüs gehören ausdrücklich nicht zur Befehlssperre des
Prüfmodells. Ein eigenständiges Labor muss jeglichen Funkverkehr beobachten.

| Stufe | Erwartung | Negativkontrolle |
|---|---|---|
| A · interner Vergleich | Synthetischer Lauf ohne Gerätekopplung. Kein Treiberaufruf aus der virtuellen Planung. | Schließen der Ansicht beendet den laufenden Versuch. |
| B · beide Simulatoren | Neue Messung, aktueller Status und APS-Takt erzeugen eine Zählung. | Wiederholung, Sitzungswechsel oder verspätete Antwort zählen nicht erneut. |
| C · ein lokaler Testadapter | Ausschließlich Timingdaten sichtbar. Keine Modellentscheidung gelangt zum Adapter. | Entzug der Verfügbarkeit unterbricht die Sitzung. Keine Wiederaufnahme im Hintergrund. |
| D · zwei isolierte Testadapter | Pro anerkanntem Messpunkt höchstens ein Takt. Alle Antwortzeiten über die jeweilige Treiberstrecke nachvollziehbar. | Ein veralteter Status muss zum beschriebenen Abbruch führen. Ein abgebrochener Versuch ist kein Nachweis dauerhafter Kompatibilität. |

Für jeden Versuch getrennt dokumentieren, welche Softwareversion, generische
Treiberfamilien, Prüfart und Anzahl der angenommenen bzw. ausgelassenen
Takte vorlagen. Keine Seriennummern, Glukoseverläufe, Geräteschlüssel
oder personenbezogenen Daten ins Repository übernehmen. Abbruchgrund und
Grenzen gehören zum Ergebnis. Ein akzeptierter Takt belegt weder eine
Abgabe noch die physische Sicherheit der gesamten Gerätekette.

### Anzeigedateien des Testhosts

Die [Apple-Prüfung](Support/apple.sh) vergleicht die Namen und
Inhalte beider Gruppen von Modellarchiven mit dem gebauten Paket.
Jede Datei mit Modellbereichen benötigt die passende Sensordatei.
Bis zur vollständigen Auswertung können einzelne Ergänzungen noch
fehlen. Nach dem Referenzindex werden alle 96 Paare verlangt.
Die [Prüfung mit lokaler Paketattrappe](Support/test_identity.py)
testet die Ablehnung fehlender, zusätzlicher und veränderter
Dateien. Ein erfolgreicher Test der Attrappe liefert keinen
Nachweis für ein tatsächlich von Xcode gebautes Produkt.

### Rückrufe nach einem Gerätewechsel

Eine Messung oder ein Lebenszyklusereignis kann noch in der
Warteschlange liegen, wenn bereits ein anderer Treiber aktiv ist.
Für den CGM zählen die Identität des Treiberobjekts und die seiner
aktuellen Quelle. Ein weiterer Anschluss desselben Modells oder
ein neues Abonnement desselben Objekts kann eigene Meldungen haben.
Eine Löschanforderung wird auf dem Hauptaktor innerhalb desselben
Schritts geprüft und ausgeführt. Eine Pumpenzustandsmeldung darf
keinen Treiber auswählen oder nach einer Löschung wiederherstellen.
Der bestehende Einstellungsweg setzt die Pumpe vor der Anmeldung
der Rückrufe.

```bash
python3 Research/Support/check_driver_ownership.py
```

Dieser eigenständige Test übernimmt neun Methoden bzw. Hilfsmethoden
aus der App. Die Treiber, die Benachrichtigungen, der Speicher
und der Sitzungsstatus sind lokal nachgebildet. Der Test hält
die Sensorwarteschlange an, wechselt die Quelle und stellt die
alte Meldung erst danach zu. Zu den weiteren Fällen gehören ein
falscher Absender bei gleichem Modellnamen, ein zweites Abonnement,
eine veränderte Auswahl, eine doppelte Löschmeldung und die Rückkehr
einer noch älteren Pumpe. Der aktuelle Treiber muss weiterhin
Zustand, Austausch, Zeitkorrektur, Ausfall und Entfernung melden
können.

Vor der technischen Abnahme dieselben Wechsel im Apple-Simulator
und auf getrennten Prüfgeräten prüfen. Der lokale Nachweis umfasst
die bezeichneten Rückrufe bei bereits erfolgtem Wechsel. Er trifft
keine Aussage über atomare Wechsel im Inneren fremder Treiber oder
über bereits gestartete Speicher- und Funkvorgänge.
