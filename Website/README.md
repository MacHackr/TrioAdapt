# TrioAdapt · Projektwebsite

Die Website erklärt die [Hauptstudie](../Research/Results/Analysis/README.md)
und macht die bereits simulierten Vergleiche zugänglich. Sie ist eine
statische Veröffentlichung ohne Benutzerkonto, externe Schriftabrufe oder
Analysedienst. Es gibt keine Eingabe persönlicher Glukosewerte. Die
[experimentelle iPhone-Version](../Research/IPHONE.md) bleibt Teil des
vorhandenen Trio-Projekts.

## Verbindliche Zuordnung

Der Ausgangsvergleich ist immer der vorab festgelegte erste Entwurf
gegen Trio 1.1.0 mit Autosens. Spätere Varianten und weitere Gruppen
werden gesondert bezeichnet. Alle Kurven stammen aus den
[Zeitvergleichen TA‑24](../Research/Results/TA24/README.md) und den
iPhone-Paketen des Originals. Für jeden Tag stehen 288 Zeitpunkte zur
Verfügung. Fehlende Messungen bleiben Lücken. Die Modellbereiche
verwenden den ungerundeten Wert zum jeweiligen Zeitpunkt. Die
Sensorlinie und die Modellbereiche dürfen deshalb voneinander abweichen.

Jede Kombination aus Profil und Startwert zählt bei den
Einzelfallansichten einmal. Die Unsicherheitsintervalle der Hauptgruppe
verwenden acht vollständige Profile als Einheiten. 32 Paare mit vier
Startwerten je Profil sind keine 32 unabhängigen Personen. Die
Tagesregel misst Eingriffe in einer Simulation und keine menschliche
Arbeitsbelastung. Kein Ergebnis belegt Eignung für eine Therapie.

## Schriftlizenzen

Die unveränderten variablen WOFF2-Dateien liegen lokal unter
`assets/fonts`. Die Lizenztexte liegen jeweils daneben.

| Schnitt | Herkunft | Lizenz |
|---|---|---|
| DM Sans, Latin, aufrecht | [@fontsource-variable/dm-sans 6.0.0](https://www.npmjs.com/package/@fontsource-variable/dm-sans/v/6.0.0) | [SIL OFL 1.1](assets/fonts/dm-sans-OFL.txt) |
| Source Serif 4, Latin, kursiv | [@fontsource-variable/source-serif-4 6.0.1](https://www.npmjs.com/package/@fontsource-variable/source-serif-4/v/6.0.1) | [SIL OFL 1.1](assets/fonts/source-serif-4-OFL.txt) |

## Wie lassen sich die Kurven prüfen?

Alle Befehle beginnen im Repository-Stamm. Die Generatoren benötigen
Python 3.12 mit Standardbibliothek. Sie lesen nur Daten des
Arbeitsstands. Ohne `--write` wird jeder ausgegebene Wert einschließlich
der komprimierten Kurven mit den versionierten Dateien verglichen.

```bash
python3 -B Website/tools/study.py
python3 -B Website/tools/curves.py primary validation coordination offset
python3 -B -m unittest discover -s Website/tools -p 'test_*.py'
```

Der [Datenabgleich](tools/curves.py) prüft Eingangstabellen,
Sensorpakete, Modellbereiche und Ausgaben gegen das
zugehörige TA‑24-Verzeichnis der Prüfsummen. Für jeden Tag und für
sechs Tage zusammen werden alle 16 Kombinationen aus vier
Glukosebereichen und die fehlenden Minuten mit der Falltabelle
abgeglichen. Die Abschnitte einer unveränderten Schätzung werden
verlustfrei zusammengefasst. Die Zeit bezieht sich auf den
Störungsbeginn, die lokale Uhr folgt der Rotation der App.

Die [kleinen Tabellen](tools/study.py) verwenden den Hauptvergleich,
die Messung der Faktoren aus TA‑16, mögliche Prüftermine aus TA‑18,
die gemeinsame Zeitaufteilung aus TA‑24 und die drei direkten
Vergleiche aus TA‑25. Die Seite rechnet mit ungerundeten Daten.
`Website/data/*.js` sind erzeugte Dateien. Bei absichtlich
aktualisierten Ausgangsdaten den jeweiligen Generator mit
`--write` aufrufen und die Kontrolle ohne diesen Schalter wiederholen.
