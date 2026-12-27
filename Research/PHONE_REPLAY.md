# Sieben lokale Neuberechnungen aus dem App-Code

Der Prüfstand kann das Original für einen ausgewählten Fall lokal
berechnen und die Zahlen mit dem vorab berechneten Paket vergleichen.
Eine falsche Zuordnung von Familie, Zeitplan, Messlücken oder
Ausgangsprofil könnte trotz korrekter Einzeltabellen zu einem anderen
Ergebnis führen. Diese technische Prüfung untersucht genau diesen Weg.

## Auswahl vor der Neuberechnung

Die Ausgangswerte der Studien liegen zum Teil bereits vor. Die Fälle
sind gezielt ausgewählt. Sie sind weder eine Zufallsstichprobe noch
zusätzliche Versuche zur Wirksamkeit. Die sieben Prüfungen decken die
sieben Familien der App-Pakete ab. Die sieben einzelnen
[Sensorpakete](../Trio/Resources/TrioAdapt) lagen schon in
`350f580a2` vor.

| Reihe | Profil / Startwert | Fall | Grund für die Auswahl |
|---|---|---|---|
| primary | 009 / 4104 | pulseDown-fixed | Erholung nach vorübergehendem Minderbedarf |
| stress | 003 / 5101 | gap-fixed | Echte Lücken im modellierten Sensorstrom |
| transfer | 101 / 8101 | up-standard | Zweite Modellfamilie und tägliche Prüfgelegenheit |
| validation | 202 / 9101 | down-standard | Gegenläufige Bilanz im Sensor und im Modellplasma |
| cadence | 201 / 9101 | pulseUp-spaced | Zwei mögliche Änderungen nach dem anderen Kalender |
| coordination | 308 / 9201 | down-standard | Auffällige niedrige Zeiten im Mahlzeitenvergleich |
| offset | 401 / 9302 | up-fixed | Zu hohes Ausgangsprofil und anschließender Anstieg |

## Was exakt übereinstimmen muss

Ausgangspunkt ist der gemeinsame Swift-Quellstand `350f580a2`, gebaut
mit Optimierung und ohne die beiden Kompilationsschalter des
Algorithmuspakets. Der technische Programmrahmen ersetzt nur die
App-Oberfläche. Für das Logging und unter Linux die Lokalisierung und
Geometrie gelten die Hilfen der
[Typprüfung](BENCH.md#was-ohne-apple-sdk-prüfbar-ist). Es gibt kein
Apple-Framework, Konto, Gerät, individuelles Profil oder Insulin.

1. Pro Fall einen neuen Prozess ausführen. Die Ausgabe des tatsächlichen
   [Ereignisstroms](../Trio/Sources/APS/TrioAdapt/Bench/ReplayStream.swift)
   mit `recomputeReference: true` muss für das Original genau die
   Stundenfortschritte 12, 24, …, 2.304 und anschließend ein einziges
   lokal berechnetes Ergebnis liefern. Kein archivierter Rückgabewert.
   Es wird kein Archivpfad als Eingabe dieses Prozesses verwendet.
2. Die lokale Ausgabe vor dem Archivvergleich festhalten. Sie enthält
   nur die Darstellung nach zwei Einlauftagen. Die Werte der 1.728
   Schritte, fehlende Werte, Gebiet im Modellplasma, Faktoren, der
   Faktor vor der Störung, die genauen Zeitpunkte der Profiländerungen
   und die Anzahl simulierter Rettungen müssen übereinstimmen.
3. In einer getrennten Prüfung das reguläre Sensorpaket mit seinem
   zugehörigen Plasmapaket öffnen. Den
   [Vergleich der App](../Trio/Sources/APS/TrioAdapt/Bench/ReferenceAudit.swift)
   einschließlich der ergänzten Modellbereiche verwenden und die
   gespeicherten Werte zusätzlich außerhalb von Swift kontrollieren.
   Keine Rundung, Auswahl eines Ersatzfalls oder Toleranz bei einer
   Differenz. Auch ein fehlender Fortschritt ist zu untersuchen.

Die Prüfung bezieht sich nur auf die gespeicherten Ansichten. Der
[Nachbau vollständiger Rohverläufe](Study/README.md#originalrechnungen-einzeln-nachprüfen)
bleibt eine eigene Prüfung. Weder iOS-Integration und Laufzeit auf
einem iPhone noch gleiches Verhalten auf anderen Plattformen lassen
sich damit belegen.
