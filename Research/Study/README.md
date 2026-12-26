# Reproduktion der Messungen

Python 3.12. Im Repository-Stamm ausführen. Für lokale Rohdaten
`Research/.build` nutzen. Die Messdaten stammen ausschließlich aus der
Simulation. Keine Eingabemöglichkeit für externe Messwerte.

```bash
Research/swift.sh build -c release --product trio-study
python3 -m unittest discover -s Research/Study -p 'test_*.py'
python3 Research/Study/campaign.py pilot --arms trio --jobs 3 --output Research/.build/pilot-oref
```

Jeder Prozess führt genau einen acht Tage langen Verlauf über 2 304
Zeitschritte aus. Der erste Lauf kopiert die ausführbare Datei ins
Ausgabeverzeichnis. Dort stehen ein Manifest, eine komprimierte CSV-Datei
pro Verlauf und nach vollständigem Erfolg die Zusammenfassung. Ein erneuter
Aufruf liest vorhandene Dateien ein und führt fehlende Versuche nach.
Ein abweichender Binärstand wird abgelehnt. Zum Fortsetzen eines älteren
Laufs dessen `trio-study` explizit mit `--binary` angeben. Pro Ausgabeordner
nur ein laufendes Kommando. Eine abgebrochene oder fehlerhafte Kampagne
darf nicht als vollständig ausgewertet werden.

`metrics.py` kontrolliert Reihenfolge, Messbereich, Endlichkeit und
Abgabebilanz. Die Hashwerte je Zeile betreffen die komplette unkomprimierte
CSV und die externen Reize einschließlich der Messlücken. Identische Reize
sind Voraussetzung für einen gepaarten Vergleich. Zeitanteile werden vor
dem Mitteln je Verlauf bestimmt. Eine über mindestens drei Messpunkte
anhaltende Unterschreitung ist eine Episode. Fehlende Messungen unterbrechen
Episoden. Ein leerer Zeitwert für die Erkennung oder Rückkehr bedeutet
zensiert oder für diesen Fall nicht definiert. `hit24` bis `hit144`
schließen alle Läufe der entsprechenden Richtung im Nenner ein.

Die Fälle und Eingriffsschwellen sind in [TA‑01](../PROTOCOL.md) beschrieben.
`pilot` nutzt nur 001–002, die Schlussauswertung `primary` nur 003–010.
`stress` prüft zusätzliche Störungen, `settings` die Abhängigkeit von
Prüfschwellen und `model` die Wahl der Ausgangs-ISF bzw. der simulierten
Rettung. Die ergänzenden Pläne verwenden eigene Startwerte.
