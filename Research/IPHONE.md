# TrioAdapt auf einem iPhone prüfen

**Nur für einen physisch getrennten technischen Prüfstand, ohne
Menschen, Insulin oder Infusionsverbindung.** Keine Therapie,
keine persönlichen Einstellungen, keine Übernahme bestehender
Daten. Ein eigenes leeres Testgerät verwenden. Der virtuelle Versuch
braucht weder Pumpe noch Glukosesensor.

**Nachweisstand** · Die gemeinsame Swift-Logik wird unter Linux
geprüft. Ein erfolgreicher Xcode-Build, eine Installation auf einem
physischen iPhone und Messungen über echte Funkstrecken sind hier
noch nicht belegt. Die Schritte unten sind ein Abnahmeplan.

## 1 · Arbeitsstand und Apple-Build

Auf einem Mac mit Xcode 27, passender iOS-Simulatorlaufzeit,
Git und Python 3.12. Den bereits vorhandenen Entwicklungszweig
verwenden oder eine frische lokale Kopie anlegen.

```bash
git clone --branch experimental/development --recurse-submodules \
  https://github.com/MacHackr/TrioAdapt.git
cd TrioAdapt
git branch --show-current
git rev-parse HEAD
git submodule status --recursive
xcodebuild -version
Research/Support/apple.sh simulator
Research/Support/apple.sh device
```

Der erste Lauf prüft den Testhost, die App-Ressourcen, die
Testauswahl und das XCResult. Voreinstellung ist ein iPhone 17
mit iOS 27.0. Mit `xcrun simctl list devices available` lässt sich
die lokale Auswahl prüfen. Eine andere installierte Kombination
über die Umgebungsvariable `DESTINATION` angeben. Der zweite Lauf
baut ein unsigniertes arm64-Produkt. Die Befehle installieren
nichts auf einem physischen Gerät. Bei einer Abweichung die
[Apple-Prüfung](BENCH.md#prüfung-auf-einem-apple-rechner)
und den dort ausgegebenen Arbeitsordner prüfen, bevor es weitergeht.

## 2 · Getrenntes Entwicklungsprodukt

1. Für die eigene Entwicklungskennung lokal die von Git ausgeschlossene
   Datei `ConfigOverride.xcconfig` im Projektstamm verwenden.
   Der Schlüssel heißt `DEVELOPER_TEAM`. Keine Schlüssel, Teamdaten
   oder Profile einchecken. Keine Produktkennung einer bestehenden
   Therapie-App verwenden.
2. In Xcode **Trio.xcworkspace** öffnen und das Schema **Trio**
   mit der Konfiguration **Debug** wählen. Das iPhone-Ziel hat die
   Mindestversion iOS 17.6. Team, App-Gruppe und Signierung aller
   eingebetteten Ziele prüfen. Die getrennte Forschungskennung
   endet auf `.trioadapt.bench`.
3. Zuerst über **Product → Build** ein signiertes
   Entwicklungsprodukt für das Testgerät erstellen. Den vollständigen
   Pfad zur App unter `Debug-iphoneos` für die lokale Prüfung angeben.

```bash
python3 Research/Support/check_signed.py "/lokaler/Pfad/Debug-iphoneos/Trio.app"
```

4. Nur ein geprüftes Entwicklungsprodukt auf dem dedizierten
   Test-iPhone verwenden. Für die lokale Installation in Xcode unter
   **Window → Devices and Simulators** das Testgerät auswählen und
   genau die geprüfte `Trio.app` hinzufügen. iOS und Xcode müssen
   das Gerät und die Signatur zulassen. Bei einem Neubau das Produkt
   erneut prüfen. Keine Verteilung über TestFlight oder App Store.

## 3 · Drei Kontrollen ohne Funkgerät

Nach dem ersten Start die Einführung lesen und nur am leeren
Prüfstand bestätigen. **Prüfstand öffnen** führt in die bestehende
Trio-App. Den mittleren Tab **Prüfstand** wählen.

| Weg in der App | Nachrechenbares Ergebnis |
|---|---|
| **Einzelfall → Beispiel auswählen → Sensor und Modellplasma** | Bei 202/9101 unter **Zur selben Zeit im Bereich?** die sechs Tage und **Unter 70** wählen. Die Kombination liegt beim Sensor 25 Minuten unter dem Wert von Trio, im Modellplasma 130 Minuten darüber. |
| **Gruppe → TA‑01 · simglucose → 320 Paare berechnen** | Bei allen Profilen bestehen 12 von 14 Kriterien. Unter **Paare untersuchen → Dauerhaft +25 % → Täglich → Profiländerungen** stehen 5 gegenüber 8, bei −25 % sind es 6 gegenüber 9. Die zusätzliche Differenz zum konstanten Vergleich ist in beiden Fällen null. |
| **Geräte → Signalkette lokal prüfen** | Die [Selbsttests](BENCH.md#lokaler-selbsttest-der-signalkette) erfordern keine Gerätekopplung. Eine doppelte Antwort darf keinen zweiten Takt erzeugen. |

Für den Vergleich mit einem komplett neu berechneten Original im
Einzelfall **Trio lokal berechnen** auswählen. Die App während
der Berechnung im Vordergrund lassen. Den Vergleich abbrechen,
wenn ein Ergebnis oder eine Archivprüfung abweicht. Die
[sieben Neuberechnungen aus dem App-Code](PHONE_REPLAY.md)
zeigen, wie sich dieser Vergleich separat prüfen lässt. Die
[Abnahmestufen für isolierte Geräte](DEVICE_MATRIX.md#abnahmefolge-ohne-abgabebefehle)
folgen erst nach den lokalen Kontrollen.

Der Lernregler kann keine Abgabebefehle an eine reale Pumpe senden.
Im technischen Timingversuch verarbeitet er ein freigegebenes lokales
Testsignal mit einem synthetischen Profil. Nur die virtuelle Pumpe
liefert Rückmeldung. Die mitgelieferten Herstellertreiber können
bei der Einrichtung und in ihren Menüs unabhängig davon echte
Gerätebefehle senden. Die physische Trennung bleibt unverzichtbar.

## Was vor dem Apple-Test bereits geprüft wurde

Am 28. Dezember 2026 wurde der folgende Durchgang mit dem
vollständigen Bestand an 96 Sensor- und 96 Modellpaketen unter
Linux wiederholt. Prüfstand und Tests verwenden die Swift-Quellen
aus `350f580a2`. Die im Verlauf ergänzten Dateien sind Daten für
die Auswertung.

| Geprüfter Bereich | Ergebnis | Was erst auf Apple-Geräten messbar ist |
|---|---|---|
| Projektverweise und Identität | 18 Workspace-Mitglieder, 30 lokale Framework-Ziele, 192 Ressourcen und 22 lokalisierte App-Namen geprüft | Auflösung der Apple-SDKs, Build, Signatur und Einbettung in das App-Produkt |
| Gemeinsame Rechenlogik | 188 gemeinsame Swift-Dateien und 82 Testdateien ohne Paketdefinition typgeprüft, [346 optimierte Tests](README.md#vollständiger-test-mit-den-veröffentlichten-ressourcen) im Paket bestanden | Kompilierung im iOS-Ziel, Leistung und Speicherverbrauch auf dem iPhone |
| Anzeige | 27 native Ansichtsdateien gegen vereinfachte Signaturen geprüft. Die Kontrollen mit falschem Feld und Typ wurden abgewiesen. 22 Eingaben der Darstellungstests bestanden | SwiftUI-Ausgabe, Bedienbarkeit und Barrierefreiheit der tatsächlichen Ansichten |
| Ereignisfolge mit Testdoppeln | 60 einstündige Sensorfolgen mit 780 virtuellen Takten, zehn Ablaufvarianten am Plugin und 48 Pfade bis zum virtuellen Endpunkt geprüft | Funkverbindung, echtes Gerät, Betriebssystemplanung, Datenbank und Hintergrundwechsel |

Die [technischen Prüfungen](BENCH.md) laufen ohne eine verbundene
Pumpe. Im Prüfprotokoll für einen Apple-Lauf die Git-Revision,
Xcode- und Betriebssystemversion, Prüfart und erste Abweichung
angeben. Keine Schlüssel, Gerätekennungen, echten Messwerte oder
personenbezogenen Daten in das Repository übernehmen.
