# Technischer Prüfstand im iPhone-Target

**Ausschließlich isolierte Entwicklungsumgebung. Keine Menschen, keine
Infusionsverbindung und kein Insulin.** TrioAdapt ist ein experimenteller
Branch von Trio 1.1.0. Die geänderte App ist für eine Therapie unbrauchbar.
Der Vergleichsarm verwendet den unveränderten Swift-Algorithmus des Originals.

## Drei getrennte Rollen

1. Im bestehenden Target Trio startet der Prüfstand virtuelle Paare mit
   identischen äußeren Ereignissen. Dort wird auch die Rückkopplung
   berechnet. Nur `VirtualPump` kann eine `BenchDecision` übernehmen.
   Sie aktualisiert die mathematische Strecke im Arbeitsspeicher. Tests auf
   der Kommandozeile und Versuche auf dem iPhone teilen sich den Swift-Code.
2. Bestehende Geräteadapter können getrennt davon die zeitliche Kette vom
   lokalen CGM über die Pumpenabfrage bis zum APS-Takt prüfen. Verwendet
   werden ausschließlich für den Prüfstand bereitgestellte Geräte und
   Signale. Ein Funkgerät ist kein physiologisches Modell. Eine Reaktion
   auf seine Messfolge belegt keine Änderung der Glukose durch den Regler.
3. Geräteeinrichtung und interne Treiberabläufe bleiben eigener Prüfgegenstand.
   Treiber können bereits bei Einrichtung, Statusabfrage oder in ihren eigenen
   Menüs mit einem Gerät kommunizieren. Eine Softwaresperre in Trio ersetzt
   deshalb **niemals** die physische Trennung. Kein Einsatz an einem benutzten
   Gerät. Kein Versuchsaufbau mit einem Körper, einem Zugang oder Insulin.

## Eingangsvertrag der Zeitmessung

`BenchLink` arbeitet im Arbeitsspeicher. Ein bewusster Start eröffnet
eine neue Sitzung. `BenchRuntime` serialisiert die bereits existierenden
Rückrufpfade, ohne während eines Geräteaufrufs zu sperren.

- Ein Sensorwert stammt aus dem lokalen Simulator oder einer angebundenen
  Plugin-Quelle. Vor dem Start gemessene Werte, Duplikate und zusätzliche
  Abtastungen schneller Sensoren erzeugen keinen Takt. Das 5-Minuten-Raster
  erlaubt 45 Sekunden Abweichung vom ersten Messpunkt. Die Grenze driftet
  nicht mit jeder Einzelmessung weiter.
- Der Rückruf des Sensor-Plugins bindet die Nachricht an die Sitzung
  **vor** dem Einreihen zur Bearbeitung. Ein unveränderter Treiber
  kann bei einem Neustart weiterverbunden bleiben. Eine neue Sitzung
  darf dann weder einen alten Zeitstempel noch einen bereits
  eingegangenen Fehler übernehmen. Eine Nachricht ohne laufende
  Zeitmessung bleibt auch während der Speicherung ohne Testkennung.
  Aktuelle Betriebsbereitschaft und explizite Sensorwechsel prüft
  Trio weiterhin unabhängig von der einzelnen Nachricht.
- Die Annahme eines Wertes belegt seinen Platz im Raster sofort.
  Auch während der Wartezeit auf die Gerätewarteschlange, Antwort
  oder APS-Verarbeitung zählt der nächste freie Platz. Zwei gültige
  Rasterzeiten liegen selbst an den entgegengesetzten Grenzen
  mindestens 300 − 2 × 45 = 210 Sekunden auseinander. Die frühere
  Messung ist höchstens 120 Sekunden verwendbar. Solange sie noch
  gültig ist, kann ein frischer Zusatzwert daher nie schon zum
  nächsten Platz gehören. Er verlängert keine der beiden Fristen.
  Ein Quellwechsel, ungültiger neuer Wert, Signalverlust oder eine
  abgelaufene Frist stoppt den Test weiterhin.
- Nach Abschluss des regulären Speicherschritts wird die Quelle erneut geprüft.
  Die flüchtige Messung kommt aus dem aktuellen Eingang. Trifft
  der Speicherfilter eine andere Auswahl, bleibt diese davon unabhängig.
  Ein Plugin muss weiter zum aktiven CGM-Manager gehören. Erst ein
  von der laufenden Sitzung angenommener Messpunkt löst die Meldung
  an die Gerätewarteschlange aus. Eine alte Speicherantwort mit
  verlorenem Signal darf eine neu gestartete Sitzung nicht beenden.
- Die Sitzung hat eine flüchtige Zufallskennung. Die Annahme der
  Messung erzeugt einen Beleg für genau diese Kennung und den
  aktuellen Takt. Derselbe Beleg muss in der Gerätewarteschlange
  einmalig eine Abfrage beanspruchen und mit der zugehörigen
  Rückmeldung über `recommendsLoop` zum APS gelangen. Der
  Beleg enthält weder den Messwert noch eine Gerätekennung.
  Nach einem Neustart, einem Sitzungstausch oder einem
  abgeschlossenen Takt ist er wirkungslos.
- Herunterziehen auf der Startseite zeigt nur einen Hinweis.
  Das Ende eines manuellen temporären Profils aktualisiert
  die Statusanzeige. Weder ein Oberflächenereignis noch eine
  Änderung im Pumpenstatus ersetzt die Freigabe zur Abfrage
  oder den Beleg für den APS-Aufruf.
- Die App prüft die vom Treiber gemeldete Einrichtung, den
  Signalverlust und die Betriebsbereitschaft getrennt von der
  letzten Messung. Die Ansicht zeigt die Sperre am jeweiligen
  Gerät. Ein frischer Zeitstempel hebt sie nicht auf. Unterschiede
  der Adapter sind in der [Gerätematrix](DEVICE_MATRIX.md) erfasst.
- Die Messung darf höchstens 120 Sekunden alt sein. Der einzelne Takt
  erfordert eine Pumpenabfrage in derselben Sitzung. Der vom Treiber
  bestätigte letzte Synchronisationszeitpunkt darf nicht vor der
  CGM-Messung, in der Zukunft oder mehr als 120 Sekunden zurück liegen.
  Bis einschließlich der Verarbeitung durch den APS-Takt dürfen
  höchstens 60 Sekunden seit Eingang und 120 Sekunden seit der
  Sensormessung vergangen sein. Ein alter
  Rückruf kann die nächste Sitzung nicht bestätigen.
- Das App-Modul fordert keine dauerhaften BLE-Wecksignale von der
  Pumpe an. Für einen aktiven Statusabruf benötigt es einen noch
  ungenutzten Beleg zu einer vorher angenommenen Messung. Es prüft
  die Zuordnung zum Pumpenmanager und den stabilen Zustand vor
  und nach dem Aufruf. Nur die erste gültige Antwort darf an die
  APS-Warteschlange melden. Eine bereits gestartete Treiberoperation
  kann nach Sitzungsende noch abschließen. Ihr Ergebnis bleibt ohne
  Wirkung. Gerätemenüs, Treiber und der sensorinterne Funkverkehr
  sind nicht Teil dieser App-Sperre.
- Die seit dem Start verstrichene Zeit wird zusätzlich mit
  `ContinuousClock` gemessen. Weicht die Geräteuhr seit dem Start um
  mehr als zwei Sekunden ab, wird die Sitzung verworfen. Diese Grenze
  dient der technischen Zuordnung. Ohne zweite Uhr könnte ein Sprung
  vorwärts wie ein vollständiges Messintervall aussehen.
- Die APS-Verarbeitung kann eine bestätigte Kombination genau einmal
  verbrauchen. Die Folge verwendet ein festes synthetisches Profil
  (001) ohne Mahlzeiten. Rückmeldung stammt ausschließlich von der
  virtuellen Pumpe. Ausgegeben werden Verbindungszustand, Takte,
  Wartephasen, übersprungene Messungen und technische Latenz.
  Die Ansicht erhält weder Glukose, Bedarfsfaktor noch eine Abgabemenge.
- Bei Gerätewechsel, unklarer Rückmeldung, ungültiger Zeitfolge,
  Zeitüberschreitung oder Abbruch wird der interne Zustand verworfen.
  Erneuter Start ist eine bewusste Aktion. Ein fehlender Takt wird nie
  im Nachhinein mit angenommenen Abgaben ergänzt.

### Laufende Zeitprüfung

Die Geräteansicht liest Phase und Restzeit gemeinsam unter derselben
Sperre. Sie aktualisiert die Anzeige über die bestehende Sekundenansicht
von SwiftUI. Der Bildschirm kann langsamer reagieren als die
Treiberantwort. Jeder relevante Rückruf prüft die Zeit erneut, unabhängig
davon, wann die App die Anzeige zuletzt gezeichnet hat.

| Sichtbarer Abschnitt | Worauf der Prüfstand wartet |
|---|---|
| Erste Messung | erster zulässiger Wert nach Start |
| Nächste Messung | neuer Wert im verankerten Raster |
| Gerätewarteschlange | einmalige Beanspruchung des Belegs nach Annahme der Messung |
| Treiberantwort | Bestätigung nach Beanspruchung einschließlich der Statusprüfungen |
| APS-Takt | Eingang in die virtuelle Verarbeitung nach erfolgreicher Bestätigung |

Die Zahl zeigt die Zeit bis zur Abbruchgrenze zum Lesezeitpunkt.
Sie ist keine Vorhersage des nächsten Signals. Ganze Sekunden werden
abgerundet. Unter einer Sekunde unterscheidet die Anzeige ausdrücklich
zwischen einer positiven Restzeit und der noch gültigen Grenze.
Ein Wechsel von der Gerätewarteschlange zur Antwort oder zum APS gibt
keine neue Frist. Die kürzere der beiden laufenden Fristen gilt weiter.

Bei Überschreitung bleibt der zuletzt offene Abschnitt mit der
maßgeblichen Frist sichtbar. Daraus lässt sich kein Defekt eines
Geräts ableiten. Eine zu spät datierte Messung außerhalb des Rasters,
eine unzuverlässige Treiberantwort und ein Uhrensprung erscheinen
getrennt. In der lokalen Signalprüfung lassen sich diese Phasen ohne
Geräte verfolgen. Die [Tests](../TrioTests/TrioAdaptTests/BenchWindowTests.swift)
prüfen unter anderem alle 5.551 ganzzahligen Kombinationen aus
zulässigem Alter bei Eingang und zulässiger Verzögerung bis zum APS.

### Zeitanteile des letzten und des knappsten Takts

**Zeiten pro Abschnitt** zeigt die letzte erfolgreiche Verarbeitung
und, falls abweichend, die mit der kleinsten verbleibenden Zeit.
Für jede davon erscheinen die Taktnummer und folgende Dauern.

| Intervall | Bedeutung |
|---|---|
| Messalter bei Annahme | Zeitpunkt der Messung bis zur Annahme nach dem regulären Speicherschritt |
| Bis zur Geräteabfrage | Annahme bis zur einmaligen Beanspruchung des Belegs auf der Gerätewarteschlange |
| Abruf mit Statusprüfung | Beanspruchung bis zur geprüften Bestätigung, einschließlich der Freigaben, der Kommunikation des Treibers und der Rückkehr zur App-Warteschlange |
| Bestätigung bis APS | Bestätigung bis zur Verarbeitung am APS-Eingang |
| Annahme bis APS | Summe der drei vorigen Intervalle, ohne das anfängliche Messalter |
| Verbleibende Zeit | Minimum aus den verbleibenden 120 Sekunden seit Messung und 60 Sekunden seit Annahme |

Der APS-Eingang markiert den Endzeitpunkt der Messung. Die Zeit
für die anschließende virtuelle Rechnung ist darin nicht enthalten.
Der Abruf ist keine isolierte Messung der Funklatenz. Die App
verwendet die vom Gerät angegebene Messzeit und ihre lokale Uhr,
deren Verlauf zusätzlich mit `ContinuousClock` verglichen wird.

Bei exakt gleicher Reserve bleibt der erste knappste Takt erhalten.
Eine Reserve von null ist an der eingeschlossenen Grenze zulässig.
Ein verspäteter oder anderweitig verworfener Versuch wird **nie**
als erfolgreiche Messung mit Reserve null gezählt. Ein Abbruch
lässt die beiden letzten Zusammenfassungen zur Fehlersuche stehen.
Ein explizites Leeren oder ein neuer Start entfernt sie. Die
zusätzlichen Zusammenfassungen enthalten weder absolute
Zeitstempel noch Messwerte, Mengen, Seriennummern oder Kennungen.
Sie verlassen den Arbeitsspeicher der App nicht.

Die lokale Signalfolge **Wechselnde Verzögerungen** enthält als
letzten Schritt eine Messung mit 115 Sekunden Anfangsalter
und fünf Sekunden bis zum APS-Takt. Die Übersicht zeigt dort
die 120-Sekunden-Grenze ohne verbleibende Zeit. Dazu ist keine
Geräteverbindung erforderlich.

### Zeitgrenzen nachvollziehen

Vor der ersten Messung wartet der Prüfstand höchstens 465 Sekunden
ab Sitzungsstart. Danach ist die nächste Sollzeit die erste Messung
plus 300 Sekunden je verbrauchtem Takt. Ohne eingegangene Messung
endet das Fenster 165 Sekunden nach dieser Sollzeit (45 Sekunden
zulässige Verschiebung und 120 Sekunden maximales Messalter).
Bei eingegangener Messung gelten sofort beide engeren Fristen oben.
Die Grenze selbst ist eingeschlossen.

Beispiel mit einem ersten Signal bei Sekunde null. Das zweite
Signal bei 255 und das dritte bei 645 liegen jeweils 45 Sekunden
von ihrer Sollzeit entfernt, einmal früher und einmal später.
Trotz 390 Sekunden Abstand ist beides zulässig. Selbst bei
Eingang des dritten Signals bei Sekunde 760 darf der APS-Takt
bis einschließlich Sekunde 765 folgen. Bei 765,125 wäre der
Wert zu alt. Eine ständig vom jüngsten Messwert aus neu
berechnete Frist würde in diesem Beispiel 45 Sekunden zu früh
abbrechen und nach einer späten Messung 45 Sekunden zu lange
warten. [Grenztests](../TrioTests/TrioAdaptTests/BenchDeadlineTests.swift)
prüfen alle 91 × 91 ganzzahligen Kombinationen der beiden
Verschiebungen und den Verfall während einer laufenden Anfrage.

## Sperre im App-Code

Die Branch-Vorgaben in `Config.xcconfig` setzen nach den lokalen Teamangaben
eine getrennte Bundle-ID, eine eigene App-Gruppe, das Schema
`TrioAdaptBench` und den Namen TrioAdapt. Der normale xDrip-Gruppenspeicher
wird absichtlich nicht benutzt. Auf einem ausschließlich zum Testen
verwendeten Gerät die tatsächlich signierten Entitlements kontrollieren.
Die originalen automatischen Distributionsabläufe sind dafür nicht geeignet.

Die beiden lokalisierten Namensschlüssel der iPhone-App lauten in allen
22 mitgelieferten Sprachen ebenfalls TrioAdapt. Der dunkle Hintergrund
mit drei Wellen in Mint, Weiß und Türkis kennzeichnet den Prüfstand. Die
Einstellungen des Branches bieten keinen Wechsel zum Trio-Symbol an.
Die Vektorquelle liegt in `Trio/Resources/Assets.xcassets/app_icon_images/trioAdapt.imageset`.
Das App-Symbol im Icon-Composer-Paket `trioAdapt.icon` ist der opake
RGB-Export bei 1024 × 1024 Pixeln, erzeugt mit Inkscape 1.4.

Der `BaseAPSManager` der App nimmt die bestehenden Takte entgegen. Die
früheren Aufrufe zur automatischen Abgabe, zum manuellen Bolus und zum
Abbruch einer Abgabe sind entfernt. Auch der Moduswechsel zum Basaltest
darf keinen Pumpenbefehl auslösen. Die Übergabe aus Watch und
Behandlungsansicht endet mit einer Ablehnung. Der Kurzbefehl meldet
dies ebenfalls. Der App-Delegate nimmt keine Push-Kommandos an. Der
Pumpendelegat meldet die automatische Abgabe als ausgeschaltet und lehnt
Anfragen zur Änderung des Basalprofils ab. Synchronisation von Limits und
Zeitplänen mit der Pumpe ist aus den Providern entfernt. Ein altes
Therapieprofil darf nicht als Datenquelle einer laufenden Berechnung dienen.

```bash
python3 Research/Support/check_isolation.py
python3 Research/Support/check_identity.py
python3 -m unittest discover -s Research/Support -p 'test_*.py'
Research/swift.sh test --filter BenchLinkTests
```

Der erste Check dient als Warnsystem für bekannte Befehlsformen,
Anwendungskennungen und neue Abhängigkeiten. Er kontrolliert zusätzlich
die Reihenfolge der Freigaben vor dem einzelnen aktiven Statusabruf
und dem nachfolgenden APS-Signal. Er kann indirekte oder neu
benannte Aufrufe übersehen. Die Treiber-Submodule sind **außerhalb** seines
Geltungsbereichs. `TrioTests/TrioAdaptAppTests` erfordert den iOS-Testhost.
Die unmodifizierte Basis einschließlich kompletter App-Logik steht im
Branch `baseline/v1.1.0`. Zum Vergleich werden keine Befehle in einem
laufenden Original-Trio ausgeführt.

## Anschlusspunkte

Die [Gerätematrix und Abnahmefolge](DEVICE_MATRIX.md) beschreibt die
Treiber des aktuellen Trio-Katalogs einschließlich ihrer unterschiedlichen
Zwischenspeicher und der Grenzen bei kontaktlosen Laborsignalen.

| Stelle im vorhandenen Trio | Ereignis für den Prüfstand | Abbruch oder Ausschluss |
|---|---|---|
| `PluginSource` | Rückruf des aktuellen lokalen CGM-Managers | Alter Manager, fehlerhafte Sitzung, Aufwärmphase, unzuverlässiger Wert |
| `BaseFetchGlucoseManager` | jüngste neue SGV-Messung nach Abschluss der anstehenden Schreibvorgänge | Backfill, Kalibrierung, Nightscout und xDrip liefern keinen Takt |
| `BaseDeviceDataManager` | `ensureCurrentPumpData` des zugeordneten Managers | Keine Bestätigung, unklarer Zustand, Bolus, Übergang oder laufendes temporäres Profil |
| `BaseAPSManager` | `recommendsLoop` überträgt den Beleg einer bestätigten Kombination | Falsche Sitzung, falscher Takt oder Wiederholung bleiben wirkungslos |
| `TrioApp` | Abbruch beim Gang in den Hintergrund | keine Fortsetzung in derselben Sitzung |

### Zwei verschiedene Zeitraster am Sensoreingang

Trio lässt in der normalen Historie eine Messung erst nach **mehr
als 210 Sekunden** Abstand zur vorigen durch. Bei lückenlosem
Minutentakt sind das beispielsweise die Minuten 0, 4, 8, 12 und
16. Der Zeitversuch benötigt die Minuten 0, 5, 10 und 15. Nur
gespeicherte Messungen weiterzureichen würde den Takt bereits
beim zweiten Versuch verfehlen.

Der normale Filter und die Datenbankauswahl bleiben unverändert.
Für die bewusst gestartete Sitzung prüft
[`BenchReading`](../Trio/Sources/APS/TrioAdapt/Bench/BenchReading.swift)
nach Abschluss der regulären Schreibvorgänge den jüngsten lokalen
SGV-Eingang nach dem **vorherigen** Synchronisationszeitpunkt.
Auch die in Minute 5 durch den Speicherabstand ausgelassene
Messung kann so die Prüfung durchlaufen. Sie wird dafür weder
zusätzlich gespeichert noch geglättet, verschoben oder interpoliert.
Die bestehende Kalibrierungsfunktion der App liegt vor beiden Pfaden.

Mehrere Meldungen in einem Rückruf ergeben höchstens einen Kandidaten.
Bei widersprüchlichen Werten am jüngsten Zeitpunkt stoppt die aktuelle
Sitzung. Ein alter Beleg aus einer früheren Sitzung bleibt wirkungslos.
Liefert eine Nachtragung einen Fehler, kann der aktuelle Eingang
keine Statusabfrage starten. Dasselbe gilt, wenn eine anstehende
Speicherung fehlschlägt. Der Abschluss der Hintergrundaufgabe liegt
auch auf dem Fehlerpfad. Verpasste Fenster werden nicht nachgeholt.

Die portablen `BenchReadingTests` prüfen vier Startphasen des
Speicherfilters, die Eingangsauswahl und die Abweisung ungültiger
Bündel. `BenchStorageTests` auf einem Apple-Host führt zusätzlich
die Filtermethode mit dem echten Datentyp der App aus. Beide
Prüfungen benutzen künstliche Zeitpunkte und lokale Antworten.

### Gerätezustand

Ein stabiler Pumpenstatus `active` oder `suspended` ist für die Zeitmessung
zulässig. Das ist keine Aufforderung, eine Pumpe zu aktivieren oder zu
entsperren. Der Statusnachweis ordnet Zeitpunkte zu und bestätigt keine
tatsächliche Abgabe. Geräte, die keine hinreichend frische Synchronisierung
melden, sind für diesen Versuch ungeeignet. Es gibt keinen Ersatzzeitpunkt.

Die ursprünglichen Dienste speichern reguläre Gerätemeldungen weiterhin
in den lokalen Trio-Speichern. Die Sitzung selbst ist flüchtig. Automatische
App-Telemetrie und der Start von Crashlytics sind im Prüfzweig
abgeschaltet. Das gilt auch für die anonyme Rückmeldung. In der
Diagnoseansicht gibt es ausschließlich den lokalen Selbsttest.
Der Telemetriedienst besitzt keine Serveradresse. Die Einträge für
APNs und den Hintergrundempfang von Push-Mitteilungen sowie die
Registrierung beim App-Start sind entfernt. Lokale Benachrichtigungen
und der vorhandene Bluetooth-Hintergrundmodus bleiben verfügbar.
Das garantiert keinen vollständig netzfreien Betrieb aller übernommenen
Dienste oder Treiber. Nur synthetische Signale auf einem getrennten
Prüfgerät verwenden, ohne Cloud-Konten, Fernsteuerung, Health-Daten oder
eine Verbindung zu Therapiehardware. Das Labor muss die Netz- und
Funkumgebung unabhängig absichern.

## Prüfung auf einem Apple-Rechner

Basis ist das bestehende `Trio.xcworkspace`. Für die Tests die festgelegten
Submodule und Swift-Pakete, Xcode 27 und einen iOS-27-Simulator verwenden.
Eine abweichende Simulatorauswahl kann über `DESTINATION` angegeben werden.

```bash
git submodule update --init --recursive
Research/Support/apple.sh simulator
Research/Support/apple.sh device
```

Der erste Lauf baut den Testhost und wählt die TrioAdapt-Gruppen
sowie die drei [Originalgruppen zum Gerätekatalog](../TrioTests/DeviceCatalogTests.swift)
aus. Zu den 25 ursprünglichen Tests gehören die Plugin-Kennungen,
die geladenen Framework-Bündel mit ihren Gerätesymbolen und die
statischen Eigenschaften der Pumpenmodelle. Sie stellen keine
Funkverbindung her. Die Auswertung verlangt für jede Testsammlung
eine erfolgreiche Zuordnung im XCResult und
mindestens so viele bestandene Tests wie im Testhost aktive
Deklarationen. Der Zähler wertet `#if SWIFT_PACKAGE`,
`#if !SWIFT_PACKAGE` und ihre Gegenzweige aus. Bei anderen
Bedingungen in diesen Testgruppen verlangt er eine Prüfung der Auswahl.
Fehlgeschlagene oder übersprungene Tests beenden die Prüfung. Das XCResult
bleibt lokal. Die Datei enthält die Daten des Testhosts und gehört nicht
ins Repository.
Der zweite erstellt einen unsignierten Build für ein generisches iPhone.
Beide prüfen die Identität des erzeugten Pakets und vergleichen alle
mitgelieferten Ergebnisdateien byteweise mit den gesicherten Versionen.
Beide legen einen eigenen Build-Ordner im temporären Verzeichnis an.
Kein Upload, keine Provisionierung und keine Installation auf ein Gerät.
Ein erfolgreicher Simulatorlauf ist kein physischer Prüfstandslauf.

## Bedienung in TrioAdapt

Nach der bestehenden Initialisierung öffnet Trio eine Forschungs-
Einführung. Sie fordert keine persönlichen Therapieparameter an. Die
App nutzt die bisherige Home-Navigation. Der mittlere Tab **Prüfstand**
ersetzt in diesem Branch den Behandlungsknopf. In den übrigen Tabs weist
ein Banner auf den experimentellen Modus hin und führt zum Prüfstand zurück.

1. Im Bereich **Einzelfall** einen Versuch auswählen. Bei festem Profil bleibt
   die modellierte Eingriffsregel ausgeschaltet. Die Werte gehören zu
   genau einem virtuellen Profil und Startwert. Die Kohortenauswertung
   liegt in `Research/Results`.
2. Im Menü **Vergleich** zwischen **Trio 1.1.0**, **Ohne Lernen** und
   je nach Auswahl zusätzlichen Vergleichsarmen wechseln.
   Die Tagestasten wechseln den sichtbaren Zeitraum. Im Diagramm oder
   mit dem Schieberegler einen Messpunkt wählen. Ein fehlender Abschnitt
   einer Messreihe wird im Diagramm nicht überbrückt.
3. **Trio lokal berechnen** wiederholt den Referenzlauf. Die App kennzeichnet
   gespeicherte Daten und berichtet Abweichungen zur lokalen Berechnung.
   Der Rechenauftrag wird beim Verlassen der Ansicht oder Gang in den
   Hintergrund abgebrochen. Kein Auftrag gelangt an ein Gerät.
4. Unter **Gruppe** einen vollständigen Plan gegen Trio 1.1.0
   berechnen. Ergebnisse untersuchen und einzelne Paare öffnen.
5. Der getrennte Bereich **Geräte** zeigt nach Bestätigung der physischen
   Trennung die bereits vorhandenen Einstellungsansichten für CGM und
   Pumpe. Auf einem Testgerät zuerst die Simulatoren prüfen. Wenn eine
   Komponente fehlt oder Übergangszustände meldet, bleibt der Start
   gesperrt. Kein automatischer Wiederanlauf. Die Ansichten der Treiber
   können eigene Befehle enthalten und liegen außerhalb der App-Sperre.

### Eine Modellgruppe in der App berechnen

Im Bereich **Gruppe** sind die Verfahren fest zugeordnet.
Bei TA‑01 und TA‑03 rechnet der erste Entwurf, bei TA‑04 die
Kombination, bei TA‑07 das Mahlzeitengedächtnis und bei TA‑11
der Wechselregler ohne Mahlzeitengedächtnis. Jede Ausführung
umfasst fünf Szenarien mit festem und täglich geprüftem Profil.
Die beiden Startabweichungen in TA‑11 verwenden dieselben Reize.

1. **TA‑01 · simglucose** wählen und **320 Paare berechnen**
   drücken. Die App prüft zuerst alle 32 mitgelieferten Pakete
   einschließlich der zehn Fälle je Paket. Eine unvollständige
   Gruppe kann keine Auswertung liefern. Die lernende Seite
   rechnet danach mit einer eigenen virtuellen Welt pro Fall.
   Sie hat keinen Zugriff auf die archivierten Antworten.
2. Der Gruppenbericht zählt 14 Kriterien aus beiden dauerhaften
   Änderungen. Bei TIR und den zwei niedrigen Bereichen zählt
   Gleichstand. Die Änderungszahl muss dagegen strikt sinken.
   Die Anzeige verwendet die ganzzahligen Messpunktzahlen bei
   voller Abdeckung. Die Gruppen enthalten keine Messlücken.
   Die [Unsicherheitsintervalle](Results/Analysis/README.md)
   werden separat berechnet. Die Zahlen in der App geben die
   Punktschätzungen wieder.
3. Ein Kriterium antippen, um Verlauf, Regel und Messgröße
   gemeinsam zu wählen. Für die zwei eintägigen Störungen oder
   den konstanten Bedarf das Menü unter *Paare untersuchen*
   verwenden. Die Auswahl eines einzelnen Profils wiederholt
   die Anzeige nur mit seinen Startwerten. Der ursprüngliche
   Gruppenbericht bleibt unverändert.
4. **Faktorreaktion bis 24 h** für den dauerhaften Anstieg bei
   festem Profil auswählen. In der dokumentierten Hauptgruppe
   sind es 28 gegenüber 3 von 32. Die zusätzliche Zeile sollte
   17 beidseitig erreichbare Fälle mit 15 gegenüber 3 Treffern
   zeigen. Siehe [Faktorgrenzen](Results/TA16/README.md).
5. Eine Zeile öffnet denselben Fall im Bereich **Einzelfall**
   einschließlich Modellprofil, Startwert, Verfahren und Prüfregel.
   Die ursprüngliche Archivkurve wird auch dann neu geladen, wenn
   man diesen Einzelfall vorher lokal gegenprüfte.

Die Berechnung läuft außerhalb der Bedienoberfläche und kann
abgebrochen werden. Ein Wechsel der Modellgruppe, Verlassen
der Gruppenansicht oder Hintergrundbetrieb unterbricht einen
laufenden Auftrag. Bereits vollständig berechnete Gruppenzahlen
bleiben an die aktuelle Ansicht gebunden. Es werden keine
Zwischenstände exportiert oder an ein Gerät weitergegeben.

Der optimierte Pakettest prüft ohne iOS-SDK die verfügbare
vollständige Gruppe gegen die archivierten Studientabellen.
Er verlangt mindestens die Hauptgruppe. Mit
`TRIOADAPT_COMPLETE_GROUPS=1` sind alle fünf Gruppen erforderlich.

```bash
Research/swift.sh test -c release --filter CohortArchiveTests
```

### Lokaler Selbsttest der Signalkette

Unter **Geräte** vor der Bestätigung **Signalkette lokal prüfen** wählen.
Die Karte verwendet 17 getrennte Instanzen von `BenchLink` und virtuelle
Zeitstempel. Sie enthält weder einen Gerätemanager noch eine Referenz
auf die gemeinsame Sitzung. Die Ergebnisse verschwinden beim Wechsel
in die eigentliche Gerätesitzung oder beim Verlassen der Ansicht.

- Sechs Folgen prüfen reguläre Takte, zusätzliche Messwerte zwischen
  Takten oder vor der Bestätigung, abwechselnde Verzögerungen,
  doppelte Antworten und einen Neustart. Bei **Antwort nach
  Neustart** bleibt die Sitzung in Sekunde 22 trotz Antwort und APS-Aufruf
  im Wartezustand. Erst in Sekunde 24 zählt der erste Takt.
- Bei **Neuer Wert vor der Antwort** kommt eine 30 Sekunden alte
  Messung an. Nach der Anforderung bei Sekunde 31 trifft bei Sekunde
  61 der nächste Minutenwert ein. Der ursprüngliche Beleg bleibt gültig.
  Bei der Antwort in Sekunde 64 und beim APS-Takt in Sekunde 65
  bezieht sich die Zeitmessung auf den ersten Wert. Es gibt genau
  einen Takt und einen übersprungenen Eingang.
- Elf Folgen müssen die Verarbeitung stoppen. Bei **Später APS-Takt**
  kommt beispielsweise die Pumpenbestätigung rechtzeitig, aber der
  Messwert ist beim nachfolgenden APS-Aufruf schon 121 Sekunden alt.
- Im Menü kann jede Folge einzeln geprüft werden. Angezeigt werden die
  Sekunden seit Testbeginn, das Ereignis sowie der Zustand und die Zähler
  unmittelbar danach. Ein Abbruch an der erwarteten Stelle gilt als
  bestanden. Bei einer Abweichung wird die erste auffällige Folge gewählt.

Die vier portablen Tests der Suite `BenchDiagnosticTests` prüfen die
festen Erwartungen, Wiederholbarkeit, ungültige Antworten und Fristen.
Sie ersetzen keine Funk-, Treiber-, Geräte- oder iOS-Prüfung. Das
Prüfprogramm verändert weder die Freigabe der Geräteeinrichtung noch
die Trennung zwischen virtueller Regelung und Hardware.

### Lokale Referenz mit dem Archiv vergleichen

Bei vorhandener Projektion bleibt der archivierte Vergleich für die
aktuelle Auswahl im Arbeitsspeicher. **Trio lokal berechnen** ersetzt
die sichtbare Referenz durch das Ergebnis des iPhones. Jeder weitere
lokale Lauf bezieht sich weiterhin auf das ursprüngliche Archiv. Beim
Wechsel der Auswahl wird die Gegenprobe verworfen.

Unter **Abweichungen ansehen** sind verschobene Zeitpunkte von
Profiländerungen, ein anderer Bezugsfaktor aus dem Einlauf, abweichende
Rohfaktoren, Messwerte, fehlende Beobachtungen und die Rettungszahlen
einzeln erkennbar. Für Schwellenunterschiede müssen beide Messungen am
selben Zeitpunkt vorliegen. Eine neue Messlücke zählt deshalb niemals als
Wechsel in den Niedrigbereich. Die erste abweichende Uhrzeit bezieht sich
auf Werte mit Zeitstempel. Die Projektion enthält nur die Gesamtzahl der
Rettungen und keinen Zeitpunkt einer Rettung.

Eine Übereinstimmung erfasst nur die projizierten Zahlen. Sie belegt
weder die vollständige Gleichheit aller internen Zustände noch die
Gleichheit von Linux und Apple in anderen Fällen. Die Daten bleiben
in der Anzeige und sind keine Eingabe des Reglers.

### Beispiele im Modellvergleich

**Beispiel auswählen** öffnet die reguläre Auswahl samt Gegenarm.
Die Fälle sind bewusst wegen ihrer unterschiedlichen Ergebnisse
ausgesucht. Sie dienen zum Nachvollziehen der Messregeln. Für die
Häufigkeiten zählen immer alle vorab festgelegten Fälle. Der Hinweis
verschwindet, sobald sich ein Parameter oder der Vergleich ändert.
**Hinweis ausblenden** belässt alle Werte. Die Auswahl ist flüchtig.

| Frage | Profil / Startwert | Was sich im Modell überprüfen lässt |
| --- | --- | --- |
| Faktor und Glukose | 003 / 4101 | Erster Entwurf bei Anstieg mit festem Profil. Im Vergleich zur eigenen ungestörten Kurve reagiert der Faktor nach 15 h. Erst ab 98 h 55 min bestehen alle weiteren Sechsstundenfenster den Abstandstest bei 10 mg/dl. |
| Ein Tag mit weniger Bedarf | 303 / 9201 | Nach Ende des Pulses besteht der Wechselfilter ein erstes Fenster nach 12 h 15 min. Später überschreitet der Abstand die Grenze erneut. |
| Beide Richtungen im selben Modell | 006 / 4104 | Der erste Entwurf erfüllt die sechs Glukosebedingungen und spart Änderungen gegen den Entwurf ohne Lernen in beiden Richtungen. Bei Abfall verliert er am zweiten Tag 45 Minuten im Zielbereich. |
| Zwei Grenzen für Tiefs | 208 / 9101 | Bei Abfall ändert die Kombination das Profil zwei statt drei Mal gegenüber dem ersten Entwurf. Die Zeit unter 70 mg/dl sinkt von 665 auf 380 Minuten, die Zeit unter 54 mg/dl steigt von 15 auf 30 Minuten. |
| Sensor und Modellplasma | 202 / 9101 | Bei Abfall mit täglicher Prüfung hat die Kombination eine Profiländerung statt zwei bei Trio. Die Sensorzeit unter 70 mg/dl sinkt um 25 Minuten. Die Zeit des berechneten Modellplasmas unter derselben Grenze steigt um 130 Minuten. |
| Gedächtnis für Mahlzeiten | 305 / 9201 | Bei Abfall mit festem Profil sinkt die Zahl der Modellrettungen von 26 auf 10 gegenüber der Kombination. |
| Fehlende Mahlzeitenmeldung | 003 / 5101 | Konstanter Bedarf, fehlende Meldung. Der erste Entwurf erfüllt die Bedingung für eine fälschliche Faktorverschiebung. |
| Zwei verschiedene Startprofile | 403 / 9301 | Der geschätzte spätere Wechsel beträgt am Ende rund +34 % bei gleichbleibendem Bedarf. Der ausgegebene Faktor erfüllt hier trotzdem nicht die gesonderte Bedingung für eine Fehlverschiebung. |

Bei den ersten beiden Beispielen unter der Kurve **Gegenprobe
berechnen** wählen, beim dritten den zusätzlichen Vergleich beider
Richtungen. Die beiden Zeitmessungen unterscheiden sich auch vom
Vergleich mit dem historischen Faktor vor Beginn. Die UI berechnet
die Kennzahlen aus dem Replay. Sie liest keine vorformulierten
Ergebniswerte aus der Tabelle. Die Auswahl und die angegebenen
Beobachtungen werden in `GuidedReplayTests` und `PlasmaReplayTests` geprüft. Es sind
keine Einstellungen für eine Person oder für eine Pumpe.

### Zeitlich versetzte niedrige Werte im Einzelfall

1. Im **Prüfstand** unter **Einzelfall** über **Beispiel auswählen**
   den Eintrag **Sensor und Modellplasma** öffnen und das Paar
   berechnen. Unter dem Diagramm **Niedrige Werte · 6 Tage** öffnen.
2. **Unter 70** wählen. Im Beispiel liegen 215 Sensorminuten der
   Kombination unterhalb dieser Grenze. Davon sind 165 Minuten
   gleichzeitig im Modellplasma niedrig. Weitere 110 Minuten ist
   nur das Modellplasma niedrig. Bei Trio stehen 240 Sensorminuten
   145 Modellminuten gegenüber, davon 115 gemeinsam.
3. Die Pfeile führen zu vorigen und folgenden Abschnitten der
   jeweiligen Sensorkurve, auch über die Tagesgrenze hinweg. Die
   mittlere Taste wählt den längsten Abschnitt. **Tiefster Wert**
   setzt den gemeinsamen Zeitzeiger auf den ersten Tiefpunkt
   dieses Abschnitts. Ein Wert entspricht fünf Minuten. Die Dauer
   zählt auch einzelne Werte. Ein Abschnitt ab 15 Minuten erfordert
   mindestens drei aufeinanderfolgende Messungen. Ausfälle trennen
   Abschnitte, ein neuer Tag allein trennt sie nicht.
4. **Nächste einseitige Tiefphase** zeigt den Beginn des nächsten
   abweichenden Abschnitts und beginnt am Ende wieder von vorn.
   Modellwerte in Sensorlücken haben eine eigene Kategorie.
   **Unter 54** wiederholt die Auswertung für die strengere Grenze.
   Beide Grenzen gelten strikt. Die Balken zeigen die Aufteilung
   der Zeit mit mindestens einer Unterschreitung, keine Prozentzahl
   aller sechs Tage.

Die Simulation kennt den Zustand des Stoffwechselmodells am
Taktanfang. Er ist in einer echten Messung unbekannt. Die App
vergleicht nach Abschluss nur dessen Bereich mit dem Sensor.
Fehlt die zugehörige Ergänzung des Referenzarchivs, weist die App
darauf hin. Eine falsche Zuordnung verwirft den Archivvergleich.
Das Gerätelabor und der Regler erhalten keinen Zugriff auf diese
Auswertung. [Projektion und Gegenprüfung](Study/EXPOSURE.md).

### Zur selben Zeit im Bereich?

Im Beispiel **Sensor und Modellplasma** lässt sich auch der
[Zeitvergleich zwischen den beiden Reglern](Study/CLOCK_OVERLAP.md)
öffnen. **Niedrige Werte · 6 Tage** vergleicht Sensor und Modell
innerhalb eines Verfahrens. **Zur selben Zeit im Bereich?** vergleicht
die beiden Verfahren anhand einer gemeinsamen Messgröße.

1. **Nur Tag …** ausgeschaltet lassen. **Sensor** und **Unter 70**
   zeigen 145 gemeinsame Minuten. Weitere 70 Minuten liegen nur
   bei der Kombination und 95 nur bei Trio unter 70 mg/dl. Das
   ergibt 165 Minuten Unterschied im zeitlichen Verlauf und
   insgesamt 25 niedrige Minuten weniger bei der Kombination.
2. Auf **Modellplasma** umschalten. Jetzt sind es 125 gemeinsame
   Minuten, 150 nur bei der Kombination und 20 nur bei Trio. Die
   Differenz beträgt damit **+130 Minuten**. Die beiden parallelen
   Simulationen besitzen je einen eigenen Modellzustand.
3. Mit dem Pfeil neben der Zeile zum nächsten Beginn dieses
   Zustands springen. **Nur Tag …** begrenzt Zähler und Sprünge
   auf den gerade angezeigten Modelltag. Im Zielbereich zählen
   beide Randwerte mit. Für die zwei unteren Grenzen zählen nur
   Werte strikt darunter. Eine gemeinsame Lücke bleibt als
   fehlende Zeit ausgewiesen. Für Zeitreihen mit verschiedenen
   Ausfällen wird keine Differenz geschätzt.

Der Archivtest rechnet die experimentelle Seite mit der in der
Gruppe festgelegten Methode neu. Pro Versuch vergleicht er zwei
Signale in drei Bereichen über sieben Zeitfenster mit den
[unabhängig erzeugten Minutenwerten](Results/TA24/README.md).
Die App benötigt dafür auf dem Gerät keine Forschungstabellen.

## Zwei Modellfamilien und fünf Profilgruppen im selben Tab

Die Modellauswahl beschränkt die Aufrufe auf die zur Gruppe passenden
Profile, Startwerte und Szenarien. **simglucose** unterstützt die
Hauptserie 4101–4104 und die Belastungsfälle mit 5101 und 5102. Letztere
haben feste Einstellungen. **Hovorka** verwendet die fünf Situationen aus
TA‑03, die Profile 101–108 und die Startwerte 8101 und 8102. **Hovorka II**
bezeichnet die acht zusätzlichen Profile 201–208 mit Startwert 9101 in
derselben Modellfamilie. **Hovorka III** mit Profilen 301–308 und
Startwert 9201 enthält die Testgruppe zum Mahlzeitengedächtnis.
**Startabweichung** enthält vier neue Hovorka-Profile 401–404
mit je zwei Anfangseinstellungen unter derselben äußeren Reizfolge.
Die Tagesachse folgt der simulierten Uhr. Jeder
der sechs Tage beginnt zur gleichen modellierten Uhrzeit wie der Wechsel
am ersten Tag. Die neuen Fälle starten zu Minutenzeiten, etwa 22:40 Uhr
bei Profil 208. Die letzte Achsenbeschriftung bezeichnet den Beginn des
nächsten Tages. Der letzte wählbare Messwert liegt fünf Minuten davor.

Ein Archiv für **5101** oder **5102** muss alle 16 Belastungsfälle
des Profils mit fester Einstellung enthalten. Beim Fall
„4 Stunden Messlücke pro Tag“ fehlen täglich genau die Beobachtungen
von 05:00 Uhr bis einschließlich 08:55 Uhr. Zwischen diesen Zeitpunkten
keine Linie ziehen. Über die sechs Tage gehen nur 1.440 von 1.728
Beobachtungen in den Nenner der CGM-Anteile ein. Die App prüft beim
Laden jeden fehlenden Zeitpunkt. Diese Referenz ist unzulässig für die
anderen Lückenmuster aus TA‑08. Deren Vergleich erfordert weiterhin
die Berechnung mit genau dem gewählten Ausfallmuster.

### Erster Entwurf und Prognosekorrektur

Der **erste Entwurf** ist der vorab festgelegte Regler von TA‑01. Die
**Kombination** ist das Ergebnis der getrennten Auswahl für TA‑04. Ihr
können im selben Szenario der erste Entwurf und die weitergehende
Ablation **Ohne Lernen** gegenübergestellt werden. **Nur Rückkehrschätzung**
und **Nur Prognosekorrektur** trennen diese beiden Bestandteile der
zweiten Generation. Alle Berechnungen verwenden den simulierten
Organismus und einen eigenen virtuellen Aktor. Reale Geräte und
Einstellungen sind keine Eingaben. Die Datenpfade des Gerätetests bleiben
getrennt.

### Prüftermine im Modell

Neben **Festes Profil** stehen in den regulären Fällen **Fünf Termine**
und für ersten Entwurf und Kombination **Zwei Termine** zur Wahl. Die
letzte Einstellung aktiviert einen weiteren eigenständigen Vergleich mit
demselben Verfahren bei fünf Prüfterminen. Der Schalter **Trio mit fünf
Terminen vergleichen** ändert allein die Trio-Referenz und ermöglicht in
der zweiten Hovorka-Gruppe den Hauptvergleich von [TA‑05](Study/CADENCE.md).
Bei deaktiviertem Schalter erfolgt dieser Vergleich bei gleicher
Prüfhäufigkeit. Falls keine passende Archivdatei existiert, lässt sich
der passende Trio-Lauf lokal starten. Es wird kein Verlauf eines anderen
Prüfplans eingesetzt.

Die Terminkarte zeigt den Unterschied zwischen vorgesehenen Prüfungen
und tatsächlichen Eingriffen. Im aufklappbaren Teil steht für jeden
Zeitpunkt das Ergebnis der modellierten Regel. Ein ausgelassener Anlass
wird jeweils aus einer Kopie berechnet. Der Vergleich mit fünf Terminen
ist ein komplett eigener geschlossener Lauf. Die Prüfung kontrolliert bei
**jeder** eingebundenen Referenz, dass sich die archivierten Eingriffe
aus den Messungen und der Prüfregel exakt rekonstruieren lassen.

Ein prüfbares Beispiel ist Profil 208, Serie 9101, dauerhafter Abfall,
Kombination und zwei Termine. Im Vergleich **Fünf Termine** sind nach 24
und 120 Stunden Änderungen zu sehen. Bei zwei Terminen bleibt es bei der
Änderung nach 48 Stunden. Von 1.728 Messungen liegen dann 94 statt 76
unter 70 mg/dl. Es gab 10 statt 8 simulierte Rettungen. Die
[separat rekonstruierten Termine](Results/TA05/cadence-events.csv)
und der [Swift-Test](../TrioTests/TrioAdaptTests/ReviewDisplayTests.swift)
halten dieses negative Beispiel fest.

Die Tagesansicht zeigt die gültige Zeit im Ziel und die Minuten unter
den beiden Grenzen, zusätzlich die Minuten ohne Messung. Eine vierstündige
Lücke erzeugt zwei getrennte Glukoselinien. Der interne Reglerzustand kann
auch während einer Messlücke definiert sein. Die Erkennungszeit und der
Anteil der Fälle mit einer Reaktion sind unterschiedliche Kennzahlen.
In der App wird die Zeit nur bei festem Profil angezeigt. Bei Impulsen
bezieht sich die Rückkehranzeige nur auf vorher erfolgreich erkannte
Änderungen. Ergebnisse ohne diese Einschränkung stehen gesondert in den
Auswertungstabellen.

### TA‑14 · Eine mögliche Änderung einmal auslassen

Im Bereich **Einzelfall** ist **Einmaliger Prüfaufschub** nur sichtbar,
wenn das Programm den fest ausgewählten Regressionswert samt
Schwelle enthält. In der ersten Erhebungsfassung fehlen beide.
Ein Benutzer kann keine eigenen Koeffizienten eingeben. Die
Auswahl deckt die 1.040 explorativen Wiederholungen in fünf
Profilgruppen ab. Die Entwicklungs- und reservierten Testfolgen
von TA‑14 sind im iPhone-Menü nicht enthalten.

Für einen gültigen Fall bleiben Profil, Startwert, äußere Ereignisse
und gewählter TrioAdapt-Regler bei den ersten drei Vergleichen gleich.
Der Standard ist **Kombination**. Bei 301–308 entfällt der erste
Reglerentwurf wie in der Studie.

| Auswahl | Was läuft neben der erlernten Regel? |
|---|---|
| Jede mögliche Änderung prüfen | Zehn Minuten vor der Tagesgrenze wird ein Termin genau dann vorgesehen, wenn eine Ergänzung der beiden fehlenden Messungen noch eine Profiländerung ermöglichen kann. |
| Fünf Termine | Dieselbe Modellregel prüft an allen fünf Tagesgrenzen. |
| Erste Gelegenheit auslassen | Unabhängig vom Regressionswert wird die erste geeignete Gelegenheit ausgelassen. |
| Trio 1.1.0 | Der ursprüngliche Regler mit täglicher Prüfung. Regler und Terminwahl können sich gleichzeitig unterscheiden. |

Die lernende Variante darf höchstens einmal bewusst auf eine noch
mögliche Profiländerung verzichten. Sie benötigt dafür an einem
der ersten vier Tage 286 lückenlose Messungen ohne Werte unter
70 mg/dl. Eine Anhebung muss noch möglich und eine Absenkung
ausgeschlossen sein. Die erste geeignete Gelegenheit verbraucht
die Entscheidung auch dann, wenn der Termin bestehen bleibt.
Die letzten beiden Messungen des Tages sind zu diesem Zeitpunkt
unbekannt. In der Anzeige werden alle fünf Entscheidungen nochmals
aus den bis dahin sichtbaren Werten und früheren Änderungen berechnet.

Ein ausgelassener Termin kann rückblickend ohne Anlass geblieben
sein. Eine entfallene Änderung kann am nächsten Tag nachgeholt werden.
Deshalb sind Termine, ausgelassene Anlässe und tatsächlich vorgenommene
Änderungen getrennt zu lesen. Das ist ein virtueller Versuch ohne
Erinnerungen, Empfehlungen oder Änderungen an einem Therapieprofil.
Details im [Protokoll](Study/DEFERRAL.md).

Bei **Jede mögliche Änderung prüfen** erscheint zusätzlich die Karte
**Was ändert der Aufschub?**. Sie kennzeichnet vier Fälle. Es gab
keine geeignete Gelegenheit, die Regel behielt den Termin bei, die
Regel ließ einen Termin ohne späteren Änderungsanlass aus oder eine
konkrete Änderung entfiel zunächst. Die aufklappbare Rechenzahl ist
der feste ganzzahlige Modellwert geteilt durch eine Million.

Positive Differenzen bedeuten mehr Zeit oder mehr Ereignisse mit
der erlernten Regel. Die Glukosezeiten lassen sich von sechs Tagen
auf die 24 Stunden ab dem betrachteten Zeitpunkt umstellen. Die
Zahlen für Prüfungen, Änderungen und simulierte Rettungen bleiben
auf sechs Tage bezogen. Die Anzeige kontrolliert die Gleichheit
aller projizierten Messungen, Faktoren und vorherigen Eingriffe bis
zur ausgelassenen Änderung. Ohne ausgelassene Änderung müssen sie
über den gesamten Zeitraum übereinstimmen. Die App hat keinen Zugriff
auf die vollständigen Verlaufssignaturen der Serienauswertung.

Ein verwendeter Softwareprüffall aus der Pilotreihe, Profil 001 mit
Startwert 10992 und Kombination, bildet bewusst die Regel **erste
Gelegenheit immer auslassen** nach. Eine Änderung entfällt. Im
Vergleich zur Prüfung jeder noch möglichen Änderung fehlen 15 Minuten
im Zielbereich am Folgetag und insgesamt 265 Minuten über sechs Tage.
Das ist ein Test des Vorzeichens und beider Zeiträume, kein Resultat
für die aus den späteren Trainingsdaten erlernte Regel.

### TA‑15 · Beide Richtungen beim gleichen Fall prüfen

Im Bereich **Einzelfall** bei Anstieg, Abfall oder einem der
24-Stunden-Pulse **Beide Richtungen prüfen** wählen. Die Karte
erscheint nur bei den für diesen Vergleich untersuchten Reglerpaaren
mit der festen oder täglichen Prüfregel. Die Dauer der Störung,
das virtuelle Modell und der Startwert bleiben gleich.

- Die App berechnet acht eigene Verläufe oder verwendet vier lokale
  Verläufe mit den vier gespeicherten Originaldarstellungen. Wurde
  der aktuell sichtbare Trio-Vergleich lokal neu berechnet, kommen
  auch alle vier weiteren Trio-Kurven vom iPhone. Die beiden Quellen
  werden im selben Vergleich nicht gemischt. Der lokale Originalarm
  kann mehrere Minuten je Verlauf benötigen.
- Jede Richtung benötigt jeweils `fest` und `täglich geprüft` für
  beide Regler. Bis zur ersten Änderung müssen Messreihe und Faktoren
  beider Prüfregeln im selben Regler übereinstimmen. Fehlen Messwerte
  oder bricht der Versuch ab, wird kein Teilergebnis angezeigt.
- Das Ziel verlangt in jeder Richtung sechs nicht verschlechterte
  Glukosezeiten und mindestens eine tatsächliche Profiländerung
  weniger. Das Umschalten zwischen Anstieg und Abfall ändert die
  Darstellung, niemals den simulierten Versuch. Abweichende
  Einzeltage bleiben sichtbar. Die zusätzlichen Plasma- und
  Rettungsbedingungen aus TA‑15 gehören zur Serienauswertung.

Zur Kontrolle im ersten Entwurf Profil 006, Startwert 4104,
dauerhafter Abfall und **Ohne Lernen** wählen. In diesem technischen
Vergleich sind die Gesamtbedingungen in beiden Richtungen erfüllt.
Trotzdem verliert der Regler beim Abfall am zweiten Tag Zielzeit.
Ein anderes Beispiel ist **Kombination**, Hovorka II, Profil 208,
Startwert 9101 gegen **Erster Entwurf**. Beim Abfall gewinnt die
Kombination unter beiden Prüfregeln Zielzeit. Die zusätzliche Zeit
unter 54 mg/dl verletzt dennoch das Ziel. Das sind Vergleiche
zwischen den eigenen Reglern. Die Zahlen sind in
[TA‑15](Results/TA15/README.md) nachprüfbar.

## Was ohne Apple-SDK prüfbar ist

```bash
python3 Research/Support/check_shared_target.py
python3 Research/Support/check_shared_target.py --route
```

Der Zusatztest übernimmt die aktuelle SwiftPM-Quellliste und prüft die
gemeinsam genutzten Dateien **ohne** die Schalter `SWIFT_PACKAGE` und
`TRIO_ALGORITHM_PACKAGE`. Er kompiliert insbesondere auch die sonst
ausgeschlossenen Zweige der portablen Tests zur Ressourcensuche im
App-Paket. Als Ersatz für das plattformspezifische Logging dient die
ursprüngliche SwiftPM-Hilfe in einem temporären Verzeichnis. Linux erhält
dieselben kleinen Hilfsmodule für Lokalisierung und Geometrie wie der
reguläre SwiftPM-Versuch. Die SwiftUI-, UIKit- und Treibermodule der
iPhone-App bleiben von dieser Typprüfung ausgeschlossen.

Mit `--route` baut der Test zusätzlich in einem temporären Verzeichnis
den gemeinsamen Swift-Code ohne die Paketschalter und führt die
unten beschriebene lokale Signalkette damit aus. Die Liste der
Quellen kommt von SwiftPM. Bereits kompilierte SwiftPM-Objekte sind
hierfür nicht erforderlich.

Der GitHub-Versuch für einen unsignierten Apple-Build ergab zu beiden
auslösenden Revisionen `4d2c8f5e3` und `22ddc8c4b` keinen registrierten
Prüflauf. Das Repository lieferte zum Prüfzeitpunkt insgesamt null
Actions-Läufe. Der Grund ist aus dieser Beobachtung nicht ableitbar.
Die einmalig gebundene Datei liegt zur Nachvollziehbarkeit in
[Support/apple-check.example.yml](Support/apple-check.example.yml)
außerhalb aktiver Workflows. Ihre Auslösebedingung ist historisch.
Für einen neuen lokalen Test wird ausschließlich `apple.sh` benötigt.

### Mahlzeitengedächtnis und die drei direkten Kontrollen

Das Verfahren **Mahlzeitengedächtnis** öffnet Hovorka III. Auf Wunsch
sind die vorherigen Modellgruppen für Übertragungsversuche verfügbar.
Alle vier prädiktiven Verfahren beginnen mit einer eigenen leeren
Historie. Der Menüpunkt **Gewöhnliche Mahlzeitenregel** zeigt
die festgehaltene Kombination von TA‑04. **Konstante Stufe**
verwendet immer dieselbe Veränderung. **Ohne Mahlzeitengedächtnis**
nutzt den Wald mit drei aktuellen Merkmalen. Erst mit Erinnerung sind
frühere Meldungen und Reaktionen Teil der 41 Merkmale. Die Stufen
werden nur im mathematischen Modell verwendet. Die App zeigt weder
Mengen noch Empfehlungen.

Als Kontrolle Profil 308, dauerhafter Rückgang, fünf Termine wählen.
Der erste Modelltag beginnt um 21:55 Uhr. Von 1.728 Messungen liegen
1.204 im Ziel und 76 unter 70 mg/dl, darunter 5 unter 54. Bei der
gewöhnlichen Mahlzeitenregel sind es 1.188, 85 und 7. Beide erreichen
zwei Änderungen und zehn modellierte Rettungen. Die beiden anderen
Kontrollen haben jeweils eigene Verläufe. Das Verfahren ändert auch
die simulierte Mahlzeitenregel. Den Systemvergleich mit Trio daher
getrennt vom Vergleich mit identischer Mahlzeitenvorgabe lesen.

### Unterbrochene Messfolgen

**Lernen mit Messlücken** öffnet den gewählten Taktversuch mit
13 Mustern einschließlich fehlerfreier Messung. Die fünf Kernfälle
unterstützen in simglucose und Hovorka I nur feste Profile. Bei
Hovorka II sind zusätzlich fünf Prüftermine verfügbar. Alle
Modellarme erhalten dieselben Ausfälle. Der Menüpunkt **Trio 1.1.0**
muss dafür lokal berechnet werden. Auch wenn ein vollständiger Lauf
auf dem Telefon vorliegt, ist seine Verwendung bei diesem Verfahren
gesperrt. Die virtuelle Vergleichswelt berücksichtigt die Zeitpunkte
des jeweiligen Modells.

Zur Kontrolle simglucose 003, Startwert 4101, dauerhafter Anstieg
und **Zweimal 15 Minuten täglich** wählen. An sechs Tagen fehlen
36 von 1.728 Messungen. Die erste anhaltende Reaktion der gewichteten
Stunden tritt nach 24 Stunden ein. Mit **Nur vollständige Stunden**
sind es 27 Stunden und mit **Messungen aneinanderreihen**
23 Stunden 20 Minuten. **Neustart bei jeder Lücke** erreicht die
Schwelle nie. Dieser Einzelfall erklärt, warum eine vollständige
Stundenuhr und die Zahl aktualisierter Schätzungen getrennt zu
untersuchen sind. Die erste Reaktion allein entscheidet die
Vergleichsfrage nicht.

[Gemeinsame Swift-Tests der beiden Fälle](../TrioTests/TrioAdaptTests/ExperimentTests.swift) ·
[Versuchsplan TA‑07](Study/FORKS.md) · [Versuchsplan TA‑08](Study/GAPS.md)

### Gilt für beide die gleiche Einladungsfrist?

Die [zusätzliche Auswertung TA‑18](Results/TA18/README.md)
ist in die normale Karte **Prüftermine** integriert.
Dazu **Erster Entwurf** mit simglucose-Profil 006, Messreihe
4102, dauerhaftem Anstieg und **Fünf Termine** ausführen.
Als Vergleich **Ohne Lernen** wählen. Dann **Gleicher
Vorlauf für beide** öffnen.

1. In der Vorauswahl mit zehn Minuten bleiben beim lernenden
   Regler null Angebote, auf der Vergleichsseite zwei.
   Das zweite Angebot führt tatsächlich zu einer Änderung.
2. **15 Minuten vorher** wählen. Dann bleiben fünf Angebote
   beim lernenden Regler und vier ohne Lernen. Am dritten
   Prüftag greift die Sperre aus der vorherigen Änderung nur
   im Vergleich. Drei unbekannte Werte könnten an jedem
   ungesperrten Tag noch sehr niedrig ausfallen.
3. Auf **5 Minuten vorher** umschalten und Prüftag eins
   betrachten. Erst dann ist auch beim Regler ohne Lernen
   ein unverändertes Profil gewiss. Die Schaltflächen wechseln
   die Anzeige auf beiden Seiten, ohne die Messkurve neu zu
   simulieren.

Der Vergleich steht auch für vollständige tägliche Original-
verläufe zur Verfügung. Beide Seiten müssen die unveränderte
normale Prüfregel benutzen. Varianten mit eigenen Terminplänen,
Auslassung oder Messlücken sind ausgenommen. Die Beurteilung
nutzt die Messfolge und die Sperre des simulierten Prüftags.
Aus dem archivierten oder lokal erzeugten Verlauf werden alle
289 Zwischenstände eines Tages nacheinander berechnet.
Eine eventuell früher feststehende Änderung wird zu keinem
früheren Zeitpunkt angewendet. Die Berechnung kennt keine
Geräteinformationen oder Daten aus dem persönlichen Profil.

### Prüftermine mit Vorlauf

Das Verfahren **Prüftermine mit Vorlauf** simuliert die
[frühe Terminplanung mit später Kontrolle](Study/REVIEW_BOUND.md).
Zur Wahl stehen **Mahlzeitengedächtnis** und **Kombination**.
Die voreingestellte Gruppe ist Hovorka III. Vier Modellgruppen und
die fünf Kernfälle sind verfügbar. Nur die tägliche Modellregel
ist hier definiert. Ein fester Termin, eine früh geplante Einladung
und eine kurzfristige Ergänzung werden verschieden gezählt.
Es gibt keinen externen Kalender, keine Mitteilungen und keine
Anwendung auf die Messungen echter Geräte.

Vergleiche bei unverändertem Regler nacheinander **Fünf Termine**,
**Nur zehn Minuten Vorlauf**, **Nur Sperrfrist beachten**,
**Erste Vorlaufregel**, **Erste Regel mit Zusatzprüfung** und
**Zwei feste Termine**. Bei Auswahl von **Trio 1.1.0** wird immer
die tägliche Originalreferenz des gewählten Falls verwendet.
Eine im Archiv mitgelieferte Vergleichsdatei kann keine Termine
in die Versuchswelt einfügen. Die fünf Prüfpunkte und die
Entscheidungen für den Vorlauf werden bei der Darstellung nochmals
aus den jeweils verfügbaren Messungen berechnet.

Prüfbeispiel mit Gedächtnis, Profil 308, Startwert 9201 und
dauerhaftem Abfall. Der Hybrid plant vor den Stunden 24, 48, 96
und 120. Die reine Zehnminutenprüfung lädt nur für 48 und 120
kurzfristig ein. Beide führen zu denselben zwei Änderungen und
1.204 Sensorwerten im Zielbereich. Nach 72 Stunden ist die Prüfung
noch gesperrt. Die festen zwei Termine hingegen liegen nach 48 und
96 Stunden. Sie lassen den zulässigen Anlass bei 120 Stunden aus.
Das Beispiel zeigt, wie die zeitliche Lage bei gleicher Terminzahl
den weiteren Modellverlauf verändern kann.

[Prüfergebnisse](Results/TA09/Timing/README.md) ·
[Tests des gemeinsamen App-Pfads](../TrioTests/TrioAdaptTests/ReviewScheduleTests.swift) ·
[Darstellungstest für Xcode](../TrioTests/TrioAdaptAppTests/BenchRenderingTests.swift)

### Bedarfswechsel im virtuellen Vergleich

Im bestehenden Tab **Prüfstand → Einzelfall** das Verfahren
**Bedarfswechsel** oder **Bedarfswechsel mit Gedächtnis** wählen.
Für den direkten Vergleich mit dem ursprünglichen Algorithmus unter
**Vergleich** auf **Trio 1.1.0** umstellen. Beide neuen Verfahren
verwenden die feste zeitliche Auswahl 31 und die
[geprüfte Reaktionsregel 1](Results/TA10/Feedback/choice.json).
Die Variante ohne Mahlzeitengedächtnis teilt die virtuelle
Mahlzeitenvorgabe mit Trio. Der Vergleich der Variante mit Gedächtnis
umfasst zusätzlich eine andere Reaktion auf Mahlzeiten.

Das Menü bietet je nach Versuch verschiedene Gegenproben.

| Wahl | Was gegenüber dem Hauptverlauf wechselt |
|---|---|
| Kombination oder Gedächtnis ohne Wechselfilter | frühere globale Schätzung bei derselben Mahlzeitenregel |
| Wechsel ohne Gedächtnis | nur die Wahl der Mahlzeitenregel bei gleichem Wechselfilter |
| Ohne Startabweichung im Modell | der Vergleichsschätzer lässt keine Abweichung zu Beginn zu |
| Ohne kurzzeitige Zustände | der Vergleichsschätzer modelliert nur anhaltende Wechsel |

Die beiden letzten Vergleiche sind zusätzliche lokale Simulationen.
Sie gehören **nicht** zur [Vergleichsmatrix von TA‑10c](Study/REGIME_REFERENCE.md).
Sie verändern weder die äußeren Ereignisse noch die Anfangseinstellung.
Jeder virtuelle Regelkreis erhält danach seine eigenen Beobachtungen
und Quittungen. Kein Regler liest die Daten eines anderen.

Im Diagramm einen Tag und eine Uhrzeit wählen. Unter der Kurve steht
die Schätzung am letzten vollständigen Stundenende. **Richtung** und
**Dauer** zeigen zwei verschiedene Aufteilungen derselben Verteilung.
Der Anteil ohne Wechsel kommt in beiden vor. Eine hohe Modellmasse
ist keine Garantie für einen Wechsel. Nach einem Profileingriff
bleibt das bis dahin gelernte Wissen erhalten, während der
virtuelle Faktor zurückgesetzt wird. Messlücken können eine
Aktualisierung verhindern oder nach sechs nicht ausreichend
beobachteten Stunden die Schätzung neu starten.

Die 144 Stundenpunkte werden zusammen mit dem vollständigen Lauf
im Speicher erzeugt. Die Ansicht zeigt die Daten des Hauptverfahrens.
Der Code prüft die Stundengrenzen gegen den berechneten Faktor und
die bearbeiteten Prüftermine. Es gibt keine Übernahme aus den
Gerätemenüs, aus dem Archiv der Trio-Referenz oder aus einem
vorangegangenen Durchlauf.

### Den Startfehler vom späteren Wechsel trennen

1. **Bedarfswechsel** wählen, dann unter **Modell** die Gruppe
   **Startabweichung**. Ein virtuelles Profil und ein Szenario wählen.
   Die beiden Startbedingungen sind nominal 15 Prozent zu niedrig
   oder zu hoch. Durch das Pumpenraster kann die tatsächliche
   Abweichung im Modell leicht anders ausfallen.
2. Unter **Vergleich** das gleiche Verfahren mit dem jeweils
   anderen Startprofil wählen. Die App startet dafür eine zweite
   unabhängige Welt. Die Modellparameter, der physiologische
   Ausgangszustand, Messfehler und Mahlzeiten sind paarweise
   gleich. Ein Umschalten des Starts tauscht die beiden Kurven.
   Bei einem Wechsel des virtuellen Profils bleibt ein weiterhin
   zulässiger Vergleich ausgewählt.
3. Im Diagramm den Zeitpunkt verschieben. Neben Richtung und
   Dauer erklärt der Reiter **Beginn** die Aufteilung in
   Startabweichung und späteren Wechsel. Für die Startabweichung
   wird der geschätzte anfängliche Bedarf auf das angegebene
   Startprofil bezogen. Der spätere Wechsel bezieht sich auf den
   geschätzten Bedarf zu Beginn. Die Anzeige verwendet für jeden
   Anteil `expm1` des jeweiligen mittleren Logarithmus.
   Die beiden Zahlen dürfen daher nicht addiert werden.

Ein rein rechnerisches Beispiel zur Bezugsgröße. Entspricht ein
virtuelles Startprofil 85 Teilen eines Bedarfs von 100 Teilen,
liegt der Bedarf 15/85 oder rund 17,65 Prozent über dem Profil.
Eine echte Schätzung kann davon abweichen. Der Regler kennt
weder den wahren Ausgangswert noch die ausgewählte Fehlerstufe.

Für [TA‑11](Study/OFFSET.md) ist die Gegenprobe ohne modellierte
Startabweichung auch in der unabhängigen Auswertung enthalten.
Die zusätzliche Variante ohne kurze Zustände bleibt eine lokale
Gegenprobe. Der neutrale Zusatzeingang 9300 ist der technischen
Studie vorbehalten. Die App liest für TA‑11 nur vollständige
Trio-Referenzpakete mit zehn Fällen aus den Gruppen 9301 und 9302.

### Wirkung einer Störung nachverfolgen

[TA‑13](Results/TA13/README.md) lässt sich im selben Prüfstand
an einem virtuellen Einzelfall nachvollziehen. Nur bei festem
Profil, vollständiger Messreihe und den vier geplanten Wechseln
über 24 Stunden oder dauerhaft. Die Verfahren sind Erster
Entwurf, Kombination, Mahlzeitengedächtnis und die beiden
Wechselfilter. Keine Gerätemessung und keine Bewertung einer
Therapie.

1. Unter **Einzelfall** die Auswahl **Erster Entwurf**, simglucose,
   Profil 003, Serie 4101, dauerhaft +25 %, festes Profil
   auswählen. Warten, bis die Simulation abgeschlossen ist.
2. Unter der Tageskurve **Gegenprobe berechnen** auswählen.
   Ein neuer virtueller Lauf verwendet dieselben äußeren
   Bedingungen und hält den Bedarf konstant. Das Ergebnis
   steht nur dem Auswertungsteil der App zur Verfügung.
3. Der Abstand beschreibt den Unterschied zwischen den zwei
   CGM-Kurven **desselben** Verfahrens. Die Auswahl der
   Vergleichsvariante wechselt auch deren ungestörte Kurve.
   Eine gespeicherte Trio-Berechnung wird nur mit ihrem
   archivierten Gegenstück gepaart. Nach einer lokalen
   Neuberechnung muss für die ungestörte Trio-Welt ein zweiter
   lokaler Lauf über die zugehörige Schaltfläche gestartet
   werden. Es werden keine Archivwerte mit lokalen Werten
   vermischt.
4. Über 24 Sechsstundenblöcke den Verlauf untersuchen.
   Die kleine Zahl kann auch durch zwei identisch ungünstige
   Glukoseverläufe entstehen. Die absoluten Zielzeiten und
   Minuten unter 70 bzw. 54 für beide Welten stehen daher
   dabei. Bei Pulsen beginnt die Auswertung nach Ende der
   Störung. Rettungszahlen gelten stets für alle sechs Tage.
5. Unter dem ersten Verfahren bleibt das letzte Fenster bei
   5 mg/dl offen. Bei 10 mg/dl erfüllt die Simulation nach
   98 h 55 min das Kriterium bis zum Ende. Bei 20 mg/dl erfüllt
   sie es in jedem Fenster. Der Faktor relativ zum zeitgleichen
   ungestörten Faktor reagiert bereits nach 15 Stunden.
   Die erste Zusammenfassung oben verwendet
   weiterhin den eigenen Vortagsmedian als Bezug.

Die Kennzahlen werden aus den vollständigen Projektionen
beider Kurven erzeugt. Eine unvollständige Paarung verwirft
den Messdurchlauf. Wechsel der Auswahl, Abbruch sowie Wechsel
in den Hintergrund beenden die Hintergrundarbeit. Die
bekannten Resultate stammen vom Linux-Referenzlauf.
`PairedGlucoseTests` prüft sechs Kombinationen aus allen fünf
Gruppen, `ComparisonTests` den Lebenszyklus und der separate
Apple-Hosttest das Rendern mit einem gespeicherten Trio-Paar.

### Fehlende Faktorreaktion einordnen

[TA‑16](Results/TA16/README.md) ergänzt die erste Zusammenfassung
bei festem Profil. **Beispiel auswählen** → **Gedächtnis für
Mahlzeiten** öffnet Profil 305, Serie 9201 mit dauerhaftem Abfall.
Der halbe Sprung entspräche einem Faktor von höchstens 87,5 %
des jeweiligen Vortagsmedians. Schon der kleinste zulässige
Faktor liegt in beiden Verfahren darüber.

- **Grenze** bedeutet, dass die äußerste Grenze der jeweiligen
  Skala keinen Treffer erlaubt. Das sagt nichts über die Güte
  der Glukoseverläufe oder der Regelung aus.
- **offen** bedeutet, dass kein Treffer im Messzeitraum vorliegt.
  Die Skala allein erklärt das hier nicht. Andere Einschränkungen
  des Verfahrens können weiterhin einen Treffer verhindern.
- **fix** steht beim ausgeschalteten Lernen. **ungültig** weist
  auf eine unvollständige Faktorreihe oder einen Faktor außerhalb
  der vorausgesetzten Skala hin.

Unter **Faktor und Glukose** liegt die Erkennung für den ersten
Entwurf nach 13 Stunden. In der zusätzlichen Gegenprobe mit
zeitgleichem ungestörtem Faktor sind es 15 Stunden. Bei beiden
Zeiten ist die Stabilisierung des Sensors noch offen. Die
Grenzen gehören zur virtuellen Laborversion. Es werden keine
Grenzwerte aus der Gerätekonfiguration ausgewertet.

### Fünf Modelle im Vergleich

Unter **Einzelfall** den **Ersten Entwurf** mit einem Profil
003–010 oder 101–108, einem der fünf Kernfälle und fester oder
täglicher Prüfregel wählen. Die zusätzlichen zwei Versuche beginnen
erst nach **Fünf Modelle im Vergleich** → **Beide Verläufe berechnen**.
Sie stehen bei 480 Kombinationen aus Profil, Startwert, Szenario
und Prüfregel zur Verfügung.

1. **Lernend** verknüpft fünf Vorhersagen. Die Gewichte ändern
   sich erst nach einer vollständig beobachteten Stunde.
   **Gleich gewichtet** berechnet eine eigene Rückkopplung mit
   jeweils 20 %. Auch hier können die einzelnen Schätzer ihren
   Zustand anpassen. Nur die Mischgewichte sind fest.
2. Unter **Gegenprobe** zusätzlich den ersten Entwurf oder
   die unveränderte Trio-Referenz auswählen. Letztere muss als
   geprüftes Archiv oder abgeschlossene Lokalrechnung vorliegen.
   Messgrößen und **Tageskurven** betreffen die sechs Tage nach
   den beiden Einlauftagen. Die obere Einzelansicht bleibt beim
   ursprünglich gewählten Regler.
3. Der Schieberegler springt zwischen den vollständig beobachteten
   Stunden der lernenden Mischung. Eine negative Zeit liegt im
   Einlauf. Die fünf Balken gelten zum **Beginn** der ausgewählten
   Stunde. Ihr Fehler wird erst eine Stunde später hinzugerechnet.
   Bei einer Unterbrechung wird der Lernzustand zurückgesetzt.
   Die Summen laufen über alle abgeschlossenen Abschnitte weiter.
4. Die Fehlersumme für gleiche Gewichte unten bezieht sich auf
   die **gleiche Beobachtungsfolge**. Im oberen Vergleich kann
   die eigene Glukosekurve des gleich gewichteten Reglers dagegen
   abweichen. Die rechnerische Obergrenze ist eine Aussage zum
   [Hilfsziel](Study/POOLING.md), keine Zusicherung für die
   Glukose oder die Zahl der nötigen Anpassungen.

Beim Abbrechen oder Verlassen des Vergleichs bleiben keine
Teilergebnisse zurück. Die Vergleichsrechnung läuft ausschließlich
mit synthetischen Modellen. Ihr Ergebnis geht weder in ein Trio-Profil
noch in einen Gerätepfad ein.

### Lernende Prognosegrenzen

Für dieselben 480 Fälle sowie für die 256 Belastungsfälle mit
festem Profil gibt es im **Einzelfall** unter **Erster Entwurf**
die Karte **Lernende Prognosegrenzen**. Mit **Beide Verläufe
berechnen** starten zwei getrennte virtuelle Regelkreise. Eine
Seite lernt aus den späteren Beobachtungen. Die andere hält
die Abstände zur Grundprognose fest. Der Vergleich wird beim
Schließen, Szenariowechsel oder Wechsel in den Hintergrund verworfen.

1. Unter **Gegenprobe** die festen Grenzen, den ersten Entwurf
   oder die Trio-Referenz wählen. Die Messgrößen und Tageskurven
   betreffen die sechs Tage nach dem Einlauf. Eine fehlende
   Referenz lässt sich unten lokal berechnen. Sie wird bis dahin
   nicht durch eine Schätzung ersetzt.
2. Unter **Eine Prognose überprüfen** 60 oder 150 Minuten wählen.
   Der Schieber und die Pfeile gehen die später aufgelösten
   Prognosen durch. Zuerst steht, wann die Prognose entstand,
   darunter, wann der spätere Wert vorlag. Zeiten vor Beginn gehören
   zum Einlauf. Die Gruppe mit Meldung enthält auch simulierte
   Rettungskohlenhydrate. Der Kontext bezieht sich auf den
   Ausgabezeitpunkt. Ungültig gewordene Vorhersagen über eine
   Messlücke oder einen Profilwechsel bleiben ausgeschlossen.
3. Die drei Marken beschreiben eine mögliche Verteilung künftiger
   Sensorwerte. Sie sind keine individuellen Glukoseziele.
   Sind die Grenzen vertauscht, entfällt die grafische Spanne.
   Fehler unter bzw. über den Grenzen werden getrennt gezählt.
   Der Vergleich des **Quantilverlusts** bezieht beide Verfahren
   auf dieselben tatsächlichen Beobachtungen der lernenden Seite.
   Die festen Grenzen im oberen Vergleich erzeugen dagegen einen
   eigenen Verlauf. Die Zahl der Suchschritte unten umfasst auch
   den Einlauf. Kein Vorschlag wird an ein Gerät weitergegeben.

[Versuchsplan](Study/BANDS.md) · [Prüfung der Anzeigen](Study/BANDS_RUN.md)

## Gleich viel Vorlauf für beide Regler

Nach dem Laden einer vollständigen **Gruppe** unter **Wie viele
Prüfungen bleiben?** eine der neun Fristen auswählen. Die Zahlen
betreffen ausschließlich die täglich geprüften Verläufe. Bei einer
bestimmten Frist dürfen beide Regler einen Termin streichen, wenn
die bis dahin bekannten Werte keine Änderung am Tagesende mehr
zulassen. Es gibt je Versuch fünf mögliche Termine.

- **Angeboten** bezeichnet die verbliebenen Termine unter der
  Annahme der [gleichen Vorlaufregel](Study/CERTAINTY.md).
  **Geändert** ist die Anzahl der vom virtuellen Prüfer tatsächlich
  ausgeführten Änderungen. Ein Angebot kann ohne Änderung enden.
- Die Balken haben denselben Nenner. Die Zusatzzeile zu Trio allein
  zeigt den Effekt der Terminregel gegenüber fünf festen Terminen.
  Der Vergleich beider Balken zeigt, was bei gleichem Vorlauf
  zwischen den Regelungen übrig bleibt.
- Anstieg und Abfall sowie die kurzen Änderungen einzeln ansehen.
  Zwischen 10 und 15 Minuten kann sogar die Richtung des
  Unterschieds wechseln. Das Feld **zugleich** verlangt für das
  jeweilige Verlaufspaar weniger Angebote und weniger Änderungen.
  Die zusätzliche Glukoseprüfung gilt nur für dieselben täglichen
  Fälle und beantwortet die Frage bei fest gehaltenem Profil nicht.

Der Filter für einzelne Profile gilt auch hier. Die neun Zählungen
entstehen lokal aus den Tagesverläufen. Die Auswahl der Frist
verschiebt keine frühere Entscheidung und plant weder Benachrichtigungen
noch Geräteabfragen. Ein verbliebener Termin erfasst keine tatsächlich
aufgewendete Arbeitszeit.

### Gemeinsamer Erfolg in beiden Richtungen

Im Gruppenbericht **Wie oft gelingt beides im selben Fall?** öffnen.
Die Einheit ist genau ein virtuelles Profil mit einer Reizfolge.
Für **Dauerhaft** oder **Ein Tag** werden zu diesem Schlüssel vier
Paare verglichen. Anstieg und Abfall werden jeweils mit festem Profil
und mit täglicher Nachprüfung durchgerechnet. Pro Richtung zählen
sechs Glukosebedingungen und die strikte Einsparung mindestens einer
Einstellungsänderung beim täglichen Termin. Die Berechnung verwendet
ganze Fünf-Minuten-Schritte über sechs Auswertungstage. Doppelte
Schlüssel oder fehlende Paare lassen keine Gesamtaussage zu.

Im ersten Hauptvergleich erreicht der Gruppenmittelwert 12 von 14
Punktkriterien. Die Einzelzählung ergibt vier Fälle nur beim Anstieg,
drei nur beim Abfall und 25 in keiner Richtung. Keiner der 32 Fälle
erfüllt alle 14 Bedingungen. Trio ändert bei nur drei von 32 Fällen
das Profil in beiden Richtungen. In den übrigen 29 Fällen ist das
strikte Einsparziel schon rechnerisch in mindestens einer Richtung
unerreichbar. Bei den eintägigen Störungen bleibt ein Fall nur beim
Anstieg. Die Aufschlüsselung nach Profil wirkt auch auf diese Karte.

Die Archivprüfung vergleicht die Zählungen getrennt für beide
Störungsdauern mit [TA‑15](Results/TA15/README.md). Dieser Test
ist unabhängig von der Prüfung des Mittelwerts.

### Sensoreingang mit einer künstlichen Uhr nachspielen

Nach einem aktuellen Paketbau mit Swift 6.2 sind zwei getrennte
Kontrollen möglich.

```bash
Research/swift.sh test --filter 'BenchReadingTests|BenchInflightTests|BenchDiagnosticTests'
python3 Research/Support/check_sensor_pipeline.py
```

Bei einer bereits optimiert gebauten Testsuite den zweiten Aufruf
um `-c release` ergänzen. Das Hilfsprogramm verlangt aktuelle
Objektdateien, verwendet das vorhandene Modul und baut eine temporäre
Swift-Datei. Der [Ablauf](Support/check_sensor_pipeline.py) prüft
zuvor den Fingerabdruck der vollständigen Speicherdatei aus v1.1.0.
Er übernimmt daraus die Abstandsmethode und ihre Konfiguration.
Aus der App übernimmt er die asynchrone Eingangsverarbeitung.
Nur der Empfänger von `sample` wird in dieser Methode ersetzt,
damit der Test eine eigene Sitzung und Uhr erhält. Die volatile
Auswahl und die Zustandsmaschine stammen aus dem Swift-Paket.

Die [Testumgebung](Support/SensorHarness/Intake.swift.in) liefert
einen reduzierten SGV-Datentyp sowie kontrollierte Quellen, Speicher,
Glättungs- und Rückrufdienste. 60 Stundenfolgen variieren die letzte
Speicherzeit, den Sensortakt, Einzel- und Sammeleingänge und einen
zusätzlichen Messwert vor der Antwort. Bei 0 bis 3.600 Sekunden
einschließlich sind 13 Takte pro Folge zu prüfen. Negativfälle
umfassen unter anderem drei Schreibfehler, einen Neustart mitten
während des Speicherns und einen Quellenwechsel. Bei ausbleibender
oder erfolgloser Speicherung sind die Aufrufe zur Beendigung der
Hintergrundaufgabe ebenfalls zu kontrollieren.

Das Verfahren prüft die hier beschriebene Verzweigung und Reihenfolge.
Die Implementierung der echten Datenbank, Kalibrierung, Glättung,
Funkverbindung und Geräteabfrage sowie die Apple-Laufzeit gehören
nicht zum Test. Der Prüfweg auf einem Apple-Host bleibt erforderlich.

### Die Rückrufkette bis zum APS-Einstieg prüfen

Mit demselben Paketbau lässt sich auch der Übergang vom
gespeicherten Messwert über die Gerätestatusabfrage und die
Schleifenmeldung bis zum virtuellen Endpunkt prüfen.

```bash
Research/swift.sh test -c release --filter 'BenchReadingTests|BenchInflightTests|BenchQueryTests'
python3 Research/Support/check_sensor_pipeline.py -c release
python3 Research/Support/check_bench_pipeline.py -c release
```

Der [zweite Prüfweg](Support/check_bench_pipeline.py) übernimmt
die Methoden zur Eingangsverarbeitung, Bereitschaftsprüfung
beider Geräte, Anforderung einer Statusaktualisierung und den
APS-Einstieg direkt aus den aktuellen App-Dateien. Auch die
Anmeldung für die Meldung `recommendsLoop` und der Empfänger
`BenchRuntime.shared.sample` bleiben im Quelltext unverändert.
Eine eigenständige ausführbare Datei mit lokalem Speicher und
einem eigenen flüchtigen Laufzeitobjekt verhindert jeden Bezug
zu einer bestehenden App- oder Gerätesitzung.

Die [Dienste im Test](Support/SensorHarness/RoundTrip.swift.in)
besitzen nur die verwendeten Status- und Rückrufschnittstellen.
Die lokalen Warteschlangen werden schrittweise freigegeben.
48 vollständige Wege kombinieren zwei Arten der Sensorquelle,
zwei Typen von Statusobjekt, sofortige oder nachgereichte
Rückmeldung, aktiven oder pausierten Basalstatus sowie eine,
zwei oder fünf Antworten. Jeder Weg muss genau eine Anfrage und
einen virtuellen Takt ergeben. Die Statusprüfung nach der Antwort
darf nicht direkt aus dem Aufrufstapel des Treibers erfolgen.

- Vor und nach der Abfrage werden acht ungültige Pumpenzustände
  durchgespielt. Ein unbrauchbarer erster Rückruf bleibt auch
  bei einer späteren positiven Antwort abgewiesen.
- Bei Unterbrechung und Austausch während vier Phasen darf kein
  alter Auftrag die nächste Sitzung aktivieren oder beenden.
- Neun Sensor- und Quellenfehler während der Speicherung, ein
  fehlender Beleg und ein Neustart vor Speicherabschluss müssen
  ohne Statusabruf enden.

Zehn zusätzliche Fälle beginnen am tatsächlichen Rückruf
`cgmManager(_:hasNew:)` für Messwerte. Auf einer lokalen seriellen
Dispatch-Warteschlange wird die Verarbeitung bis nach dem Neustart
mit demselben Treiber zurückgehalten. Eilt die Sensoruhr um eine
Sekunde voraus, kann ein beim Eingang noch zukünftiger Wert
beim Dekodieren schon plausibel wirken. Im Stand `c5976e553`
entstand in diesem Fall eine Abfrage für die neue Sitzung. Alte
Fehlermeldungen und reine Anzeigewerte beendeten diese Sitzung.
Der Test verlangt nun unveränderten Sitzungszustand und null neue
Anfragen. Der positive Kontrollfall muss eine Abfrage und einen
virtuellen Takt erzeugen. Fehler einer laufenden Sitzung sperren sie.
Die normale Speicherung und ein Austausch der Quelle werden separat
geprüft.

Die Dekodierung der Gerätepakete, der Speicher, Combine, die Geräte-
und APS-Warteschlangen und die Treiber sind lokale Testobjekte. Der
Versuch prüft die App-Logik bei vorgegebenen Zustellreihenfolgen.
Die [Geräteabnahme](DEVICE_MATRIX.md) bleibt ein eigener Schritt.

## Eingaben der nativen Darstellungstests unter Linux prüfen

Die Apple-Tests bereiten Verläufe, Vergleiche und Texte vor, bevor
ein `ImageRenderer` die SwiftUI-Ansicht zeichnet. Diesen ersten
Abschnitt kann ein Linux-Rechner mit Swift 6.2 direkt aus dem
Testcode übernehmen. Voraussetzung ist ein aktuelles SwiftPM-Modul
mit denselben Dateien wie in der App. Ab der Projektwurzel
beispielsweise mit dem optimierten Modul arbeiten.

```bash
Research/swift.sh test -c release --filter CohortTests
python3 Research/Support/check_render_inputs.py -c release
```

Der [Prüfer](Support/check_render_inputs.py) liest die vier
`*RenderingTests.swift`-Dateien aus dem iOS-Testziel. Er erhält
auch asynchrone Berechnungen und die drei Breiten bei parametrisierten
Tests. Die Kopie endet vor dem ersten Darstellungsabschnitt.
Der reine Text für die laufende Frist wird aus der App-Quelle
übernommen. Die Referenzpakete liegen vorübergehend neben dem
Testprogramm, sodass es die tatsächliche Bündelsuche prüfen kann.
Es muss die vollständige Anzahl an Tests und Gruppen bestätigen.
Die Liste der Tests und die Grenzen der übernommenen Abschnitte
bei Änderungen der Dateien kontrollieren.

Ein grüner Lauf belegt die Vorbereitung der Prüfdaten unter Linux.
Er überprüft weder die Sichtbarkeit auf kleinen Bildschirmen noch
die SwiftUI-Typen, Simulatoren und physischen Geräte. Dafür bleiben
die vollständigen Tests im [Apple-Ablauf](Support/apple.sh)
erforderlich.

## Modellzugriffe in den Ansichten prüfen

Ein [zusätzlicher Typcheck](Support/check_view_bindings.py) für Linux
mit Swift 6.2 bearbeitet die 27 Swift-Dateien im Modul
[TrioAdapt](../Trio/Sources/Modules/TrioAdapt) in einem temporären
Verzeichnis. Das Rechenmodul wird aus dem aktuellen Quellstand für
den App-Pfad ohne die beiden Paketschalter übersetzt.

```bash
python3 -B Research/Support/check_view_bindings.py --controls
```

Der Prüfer ersetzt ausschließlich die Importe der Ansichten und fügt
[vereinfachte Signaturen](Support/ViewHarness/Signatures.swift.in) für
Oberfläche, Darstellung von Diagrammen, Navigation und Geräte zur
Typprüfung hinzu. Die Aufrufe, Schleifen, Datenbindungen und Texte
bleiben im Quellcode erhalten. Die verwendeten Modelltypen und
ihre Felder stammen aus dem tatsächlich übersetzten Modul. Mit
`--controls` setzt der Prüfer anschließend in einer temporären Kopie
des Dashboards ein fehlendes Feld und anstelle des Vergleichsarms
einen ganzen Versuchsfall ein. Der Compiler muss **beide** Fehler melden.

Es entsteht kein ausführbares Programm. Der Hilfscode vereinheitlicht
die Rückgabetypen von Layouts und bildet weder Apples vollständige
Überladungen noch die Verfügbarkeit auf einer bestimmten iOS-Version
ab. Die Signaturen für den Gerätezugriff stehen stellvertretend für
Abhängigkeiten außerhalb des Rechenmoduls. Für deren Prüfung gelten der
[Geräteplan](DEVICE_MATRIX.md) und die Tests mit Xcode. Ein erfolgreicher
Typcheck belegt weder ein gültiges SwiftUI-Layout noch einen App-Build.

## Xcode-Projekt und eingebundene Gerätebibliotheken

Im experimentellen App-Ziel entfallen drei Schritte aus dem
regulären lokalen Xcode-Build von 1.1.0. Damit formatiert ein Build
keine signierten Referenzquellen um, lädt keine Versionshinweise
von GitHub und sendet keine dSYM-Dateien an Crashlytics. Nur die
lokale Erfassung der Build-Informationen bleibt im App-Projekt als
Skriptphase eingerichtet. Die früheren Skripte und die originale
Vergleichsbasis bleiben im Repository verfügbar. Die Auflösung
von Projektabhängigkeiten kann weiterhin Netzwerkzugriff benötigen.
An den herstellereigenen Treiberprojekten wurde nichts geändert.

```bash
python3 Research/Support/check_xcode_project.py --workspace --baseline
```

Dazu werden der vollständige Baseline-Commit, die ausgecheckten
Submodule und `plutil` von Apple oder aus der Linux-Swift-Distribution
benötigt. [Das Programm](Support/check_xcode_project.py) liest die
Xcode-Projektobjekte direkt. Es überprüft 18 Workspace-Einträge
und ermittelt je lokaler Framework-Datei die vorhandenen iOS-Ziele.
Dabei zählen die wirksamen Plattformangaben von Debug und Release.
Sechs Dateinamen werden auch von jeweils einem eigenen watchOS-Ziel
erzeugt. Beide Zielarten müssen getrennt werden.

Mit `--baseline` wird jedes Projektobjekt mit der Baseline verglichen.
Erlaubt sind genau die drei entfallenen Skriptphasen und die zwei
bereits dokumentierten Änderungen beim Einpacken der App-Symbole.
Die Strukturprüfung kann weder die tatsächliche Auflösung durch Xcode
noch die Kompatibilität der APIs oder die Erreichbarkeit von Geräten
bestätigen. Der Apple-Lauf prüft den Workspace ohne die optionale
Git-Vorgeschichte, damit er auch bei einem flachen Checkout funktioniert.

## Wie viel hängt an der Tagesregel?

1. Im **Prüfstand** den Bereich **Gruppe** wählen. Eine vollständige
   Gruppe berechnen und den Profilfilter auf **Alle Profile** lassen.
   Die Ansicht zeigt die Zahl der Regeln mit weniger Änderungen
   in **beiden** dauerhaften Richtungen, ergänzt um die offenen
   und ausgeschlossenen Vergleiche. Bei TA‑11 bleiben die beiden
   Startabweichungen getrennt.
2. **Tagesgrenzen vergleichen** öffnen. Vier Auswahlfelder ändern nur
   die in dieser Rückschau verglichenen Anzahlen. Ein Messpunkt
   entspricht fünf Minuten. Die Grenzen der Glukosebereiche bleiben
   fest. Beide Regler werden mit der gleichen Auswahl verglichen.
   **Ausgangsregel** stellt die vier ursprünglichen Zahlen wieder her.
3. Im Beispiel TA‑04 mit den Profilen 201–208 bleibt unter der
   ursprünglichen Regel beim Anstieg die Differenz null. Beim
   Rückgang sind es zwei Änderungen weniger. Im dritten Feld den
   Vergleich ab **72** statt 73 hohen Werten aufrufen. Bei sonst
   gleicher Regel liegt der Unterschied im Anstieg nun zwischen
   −5 und −2 Änderungen. Diese Änderung befindet sich ausschließlich
   im Anzeigezustand der App und gelangt nicht in den Regler.
4. Bei einer Abweichung erscheint das erste betroffene Paar der
   vorgegebenen Profil- und Startwertreihenfolge. Für jede Seite
   sind der erste unterschiedliche Eingriff und die Reichweite der
   Beobachtung angegeben. Über **Tatsächliche Tagesprüfung öffnen**
   gelangt man zum Einzelfall mit dem ursprünglich berechneten
   Verlauf. Der Sprung erzeugt keine weiteren Messdaten für die
   abweichende Regel.

Die [Swift-Berechnung](../Trio/Sources/APS/TrioAdapt/Bench/ReviewSensitivity.swift)
arbeitet nach Abschluss der lokalen virtuellen Versuche. Jede Seite
verwendet nur ihre eigenen Tagesbilanzen, ausgeführten Richtungen
und den Verlauf mit festem Profil. Alle Tage mit gleicher Vorgeschichte
müssen übereinstimmen. Fehlen die Belege, entfällt die Auswertung.

Ist nach einer neuen Entscheidung keine der beiden bekannten Folgen
mehr möglich, bleibt die Zahl künftiger Änderungen zwischen null und
der aufgerundeten Hälfte der noch freien Tage. Eine bereits feststehende
Sperre am nächsten Tag wird vorher abgezogen. Höchstens drei Änderungen
passen auf fünf Termine. Vom Start bei zehn Zehnteln können deshalb
alle erlaubten Richtungsfolgen innerhalb von sieben bis dreizehn
Zehnteln bleiben. Die [unabhängige Auswertung](Study/REVIEW_SENSITIVITY_RUN.md)
prüft diese Grenzen durch Aufzählung aller zulässigen Fortsetzungen.

Die [Ergebnisse](Results/TA23/README.md) beschreiben nur die
künstliche Tagesregel und die Zahl der Eingriffe im Modell.
Auch eine exakt bekannte Anzahl nach einer Abweichung belegt keinen
späteren Glukoseverlauf. Es werden keine neuen Zielzeiten gezeigt.

## Welcher Teil des Abstands kommt beim Wechsel hinzu?

1. Unter **Gruppe** die Hauptgruppe **simglucose** berechnen.
   **Alle Profile** wählen, danach den dauerhaften Anstieg, die
   tägliche Prüfung und **Profiländerungen**. Die Differenz
   zum Original beträgt −3. Bei konstantem Bedarf sind es
   ebenfalls −3. Die zusätzliche Differenz ist null.
2. Die einzelnen Paare zeigen trotzdem Bewegung. Drei haben eine
   negative und drei eine positive zusätzliche Differenz, 26
   bleiben gleich. Beim dauerhaften Rückgang verteilen sich die
   32 Fälle auf 1, 1 und 30. Der Profilfilter berechnet beide
   Summen und die Zahl der Vorzeichen neu.
3. **24 Stunden +25 %** wählen. Hier liegen sieben Änderungen
   gegenüber vier bei Trio vor. Der Abstand von +3 bedeutet
   gegenüber den −3 bei konstantem Bedarf eine **zusätzliche
   Differenz von +6**. Der Wert sechs ist keine Zahl beobachteter
   Eingriffe.

Die Funktion umfasst die vollständigen Vergleiche des ersten
Entwurfs mit Trio in TA‑01 und TA‑03, auch für die drei
Sensorzeitanteile. Sie ordnet die Fälle anhand von Profil,
Startwert und Prüfregel zu, unabhängig von ihrer Sortierung.
Andere Gruppen der App verwenden andere Verfahren. Die
[gesonderte Auswertung von TA‑25](Results/TA25/README.md)
trennt zusätzlich die Wirkung des Nachlernens von der übrigen
Entscheidungslogik, einschließlich des ersten Entwurfs bei den
Profilen 201 bis 208.
