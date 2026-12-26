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
- Die Messung darf höchstens 120 Sekunden alt sein. Der einzelne Takt
  erfordert eine Pumpenabfrage in derselben Sitzung. Der vom Treiber
  bestätigte letzte Synchronisationszeitpunkt darf nicht vor der
  CGM-Messung, in der Zukunft oder mehr als 120 Sekunden zurück liegen.
  Nach 60 Sekunden läuft eine unbeantwortete Abfrage ab. Ein alter
  Rückruf kann die nächste Sitzung nicht bestätigen.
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

## Sperre im App-Code

Die Branch-Vorgaben in `Config.xcconfig` setzen nach den lokalen Teamangaben
eine getrennte Bundle-ID, eine eigene App-Gruppe, das Schema
`TrioAdaptBench` und den Namen TrioAdapt. Der normale xDrip-Gruppenspeicher
wird absichtlich nicht benutzt. Auf einem ausschließlich zum Testen
verwendeten Gerät die tatsächlich signierten Entitlements kontrollieren.
Die originalen automatischen Distributionsabläufe sind dafür nicht geeignet.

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
python3 -m unittest discover -s Research/Support -p 'test_*.py'
Research/swift.sh test --filter BenchLinkTests
```

Der erste Check dient als Warnsystem für bekannte Befehlsformen,
Anwendungskennungen und neue Abhängigkeiten. Er kann indirekte oder neu
benannte Aufrufe übersehen. Die Treiber-Submodule sind **außerhalb** seines
Geltungsbereichs. `TrioTests/TrioAdaptAppTests` erfordert den iOS-Testhost.
Die unmodifizierte Basis einschließlich kompletter App-Logik steht im
Branch `baseline/v1.1.0`. Zum Vergleich werden keine Befehle in einem
laufenden Original-Trio ausgeführt.
