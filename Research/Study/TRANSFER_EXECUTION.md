# TA‑03 · Ergänzung zur Ausführung der Referenz

Stand 27. Dezember 2026 vor Beginn der Referenzmessungen auf
101–108. Der [Versuchsplan](TRANSFER.md) und die 320 vorhandenen
Läufe von TrioAdapt mit und ohne Lernen bleiben unverändert.

## Was ändert sich?

Der [zunächst festgelegte technische Ablauf](PREFIX.md) sah
auch auf 101–108 ausschließlich Einzelläufe vor. Für die spätere
sigmoidale Option hat der Abgleich der [ersten 30 Kontrollen](../Results/TA02/prefix-controls.json)
die vollständige Identität der Daten bei Nutzung gemeinsamer
Anfänge bestätigt. Dort waren 43.247 von 69.120 Berechnungen
Wiederholungen. Die Referenz benötigt auf dem geteilten Rechner
derzeit im Mittel ungefähr drei CPU-Minuten pro Einzellauf.

Um die verbleibende Zeit auch für unabhängige Gegenproben und
neue Versuche zu nutzen, wird für die **noch nicht begonnene**
Referenz von TA‑03 die gleiche technische Möglichkeit unter
zusätzlichen Kontrollen geprüft. Zu diesem Zeitpunkt existieren
im Messordner von TA‑03 keine Original-Trio-Läufe. Der Plan ist
eine nachträgliche Ergänzung zur Rechenorganisation. Keine
Änderung der ursprünglichen Schwellen, der Fälle oder der
Auswertungsregel. Es gibt keinen Abbruch nach einer ungünstigen
Glukosekennzahl. Früher begonnene Messreihen und ihre
Binärdateien bleiben von dieser Ergänzung unberührt.

## Bedingungen vor dem Einsatz

1. Die historische Binärdatei `767a5ffe…` zu
   `d83535dabcc7ca1ba9946d0220156a3fa3bdbb06` für zehn
   **Einzelkontrollen** von 101/8101 über 2.304 Takte verwenden.
   Alle fünf Szenarien und beide Prüfregeln in einem separaten
   Ordner. Diese Kontrollen zählen nicht als eigene Messreihe.
2. Im Studienprogramm den vorhandenen Erzeuger
   `TransferTrial.world()` auch an die gemeinsame Ausführung
   anschließen. Für Kompatibilität aller Einstellungen und
   ausschließlich unabhängige Reglerzustände gilt die bestehende
   [Argumentation](PREFIX.md). Im iPhone-Ziel gibt es weiterhin
   nur die Einzelberechnung.
3. Die neue Binärdatei vor dem ersten Einsatz mit allen 30
   ursprünglichen Kontrollverläufen und den zehn zusätzlichen
   Einzelläufen für 101/8101 vergleichen. Für **alle 40** sind alle
   CSV-Bytes einschließlich jeder Dezimalstelle, die beobachtbare
   Eingabegeschichte und die Zahl der ursprünglichen Berechnungen
   zu prüfen. Die 73 Trio-Quelldateien erneut mit dem unveränderten
   Upstream abgleichen. Auch die 320 bereits archivierten
   adaptiven Verläufe von TA‑03 mit dem neuen Programm wiederholen
   und auf exakte Hashgleichheit prüfen.
4. Bei erfüllten Bedingungen die 16 Profil- und Startwertkombinationen
   in einem eigenen, binär gebundenen Ordner vollständig messen.
   Je Gruppe alle zehn festen Fälle wieder von vorn erzeugen, auch
   die bereits für die Vorprüfung verwendete Kombination. Für jede
   Gruppe zusätzlich die Anzahl der unabhängigen Reglerzustände
   in jedem Schritt aus den Rohdaten rekonstruieren. Jede
   Messreihe des Originalarms stammt aus **ein und demselben**
   Programm. Keine Daten aus den Kontrollen hinein kopieren.
5. Als weitere Einzellaufprüfungen nach Messbeginn die Kombination
   104/8102, Anstieg bei festem Profil, und 108/8101, Abfall bei
   täglicher Prüfung mit der ursprünglichen Binärdatei rechnen.
   Beide müssen vor der Schlussauswertung bytegenau passen.
6. Bei abweichenden Entscheidungen oder nicht bestandener
   Identitätsprüfung keine Mischung, keine Toleranzerhöhung.
   Ursache klären und bei fehlender technischer Gleichheit die
   ursprüngliche Einzelausführung für die gesamte Reihe beibehalten.
   Bei bestandener Prüfung den abweichenden Programmstand in der
   Ergebnisübersicht und bei den Referenzdaten der App angeben.

Die Änderung betrifft die Organisation der Simulationen. Keiner
der Regler erhält das geläufige Szenario, Modellparameter, den
gewählten Startwert oder Informationen über den weiteren Verlauf.
