# Auswahl des Reglers für TA‑01

Das [Auswahlverfahren](../../Study/SEARCH.md) wurde vor der Suche dokumentiert.
Die [Implementierung](../../Study/screen.py) und sämtliche Wertebereiche sind
mit Stand `ead3a14f9` reproduzierbar. SHA256 des Swift-Programms auf dem
Linux-Rechner
`491bfa9e4287c17b3cf0490ff137ec67fd2cf94a36828c5e15ebf3a4d51c9f67`.

- `stage1.csv` enthält alle 513 Varianten, jeweils 20 Läufe. Der erste
  Rang (98) ist nur eine Vorauswahl. Ein niedriger Verlust ist günstiger.
- `stage2.csv` enthält die Vorauswahl und den Ausgangspunkt, jeweils 96
  weitere Läufe. Die Reihenfolge folgt der vorab festgelegten Auswertung
  einschließlich des schlechtesten Fünftels.
- `selected.json` enthält auch die Einzelwerte aller 96 Läufe des Gewinners.
  `low_ticks` und `very_low_ticks` zählen einzelne 5-Minuten-Intervalle
  über alle Verläufe. `false_shifts` zählt Fälle mit einer Fehlreaktion in
  der konstanten Kontrolle. Für die Verlustfunktion zählen die Werte je
  Verlauf. Die Zahl der Intervalle ist keine statistische Stichprobengröße.

```bash
python3 Research/Study/freeze.py
Research/swift.sh test --filter SelectionTests
```

Der erste Aufruf kontrolliert die Rangfolgen, die Eingrenzung der Kandidaten,
die Werte der Gewinnerzeile gegen ihre Einzelverläufe und die in Swift
hinterlegten Parameter. Der Test vergleicht diese mit dem Halton-Punkt und
prüft die Kontrollfassung ohne Aktualisierung von Faktor und Unsicherheit.
Kein Suchcode wird in die iOS-App kompiliert. Das Lernen während des
Versuchs aktualisiert den internen Zustand, ohne die hier festgelegten
Koeffizienten zu überschreiben.

## Festlegung

**Punkt 329** belegt Rang 2 in der Vorauswahl und Rang 1 in der zweiten
Stufe. Deren Verlust beträgt 10,6322 gegenüber 17,0499 beim Ausgangspunkt.
In diesen 96 Entwicklungsfällen ergeben sich über alle 165 888
Auswertungsintervalle 211 statt 628 Messungen unter 70 mg/dl und 0 statt
9 unter 54. Die stabilen Kontrollen zeigen aber zwei Fehlreaktionen in
zwölf Fällen (001/304, 002/305) gegenüber null beim Ausgangspunkt. Alle
Ergebnisse der nachfolgenden Schlussauswertung werden daher getrennt
von diesen 11 892 Optimierungsläufen berichtet.

Der Name `adapt` aktiviert Punkt 329 mit fortlaufender Aktualisierung,
`ablation` denselben Punkt mit festem Faktor 1 und konstanter Unsicherheit
0,15. Die Bezeichnung `frozen` in den früheren Pilotdaten steht für die
ältere, noch nicht ausgewählte Parametrisierung. `trio` bezeichnet den
unveränderten v1.1.0-Algorithmus mit den in TA‑01 dokumentierten Eingaben.
