# TA‑25 · Lernvergleich aus den gespeicherten Tabellen wiederholen

[Fragestellung](LEARNING_CONTRAST.md) · [Berechnung](learning_contrast.py) ·
[Ausführung](learning_report.py) · [Ergebnisse](../Results/TA25/README.md)

Python 3.12 mit NumPy im Repository-Stamm. Die Prüfung benötigt
die gespeicherten Messreihen und die vollständigen Unterlagen von
TA‑13 für die jeweilige Gruppe. Keine neuen Modellläufe oder
externen Daten.

```bash
python3 Research/Study/learning_report.py primary
python3 Research/Study/learning_report.py validation
python3 Research/Study/learning_report.py transfer
python3 Research/Study/learning_report.py all
```

Beim erstmaligen Erzeugen genau eine vollständige Gruppe und
`--write` verwenden. Der zweite Aufruf ohne diesen Schalter
prüft die drei CSV-Dateien und den Prüfbeleg bytegenau. Keine
abweichende Datei wird ersetzt. Die Schlussprüfung enthält
`learning_report.py all` im Umfang `pairs` und `all`.

## Welcher Ausgangslauf passt zum Wechsel?

Die Kontrolltabellen werden in [paired_evidence.py](paired_evidence.py)
zuerst mit sämtlichen Belegen der [Zwillingsläufe](PAIRED_TIME.md)
verglichen. Für jede der drei Methoden muss jede der zehn
Ausgangskurven einschließlich ihres Einlaufs mit den archivierten
Prüfsummen übereinstimmen. Der unabhängige Abgleich in
`verify_triplet` verlangt außerdem dieselben äußeren Reize über
alle sechs beim Vergleich verwendeten Verläufe. Bei einem Wechsel
teilen alle drei Regler auch den exakten Störungsverlauf. Alle
Kurven stammen aus derselben Modellfamilie und Startbedingung.

## Die drei Tabellentypen

- `*-cases.csv` enthält je Kalender, Wechsel, Messgröße, Tag,
  Profil und Startwert die sechs ganzen Eingangswerte und alle neun
  Differenzen. Die Präfixe `event` und `control` stehen für
  Wechsel und konstanten Bedarf. Ein Kontrollwert wiederholt sich
  bei den vier Wechseln und wird nicht viermal als eigene Beobachtung
  interpretiert.
- `*-profiles.csv` enthält die Summen über die Startwerte
  desselben Profils. `cases` ist der Divisor für dessen Mittelwert.
- `*-groups.csv` berichtet die Summen in `total` und
  die Anzahl negativer, gleicher und positiver Ergebnisse in den
  Fällen und den acht Profilen. Für mittlere Minuten durch
  `cases` teilen. Die Extrema `omitted_min` und `omitted_max`
  betreffen **Summen** nach Auslassen eines ganzen Profils. Für
  einen Mittelwert jeweils durch `omitted_cases` teilen.

`day=0` bezeichnet alle sechs Tage, nicht den Einlauf. Tag 1 bis 6
sind jeweils bereits in dieser Gesamtsumme enthalten. Zielzeit sowie
niedrige und hohe Zeiten sind Minuten. Nur `edits` und `rescues`
sind Anzahlen. Die Zeit unter 54 ist in der Zeit unter 70 enthalten.
Die Bezeichnung `model_` steht für simuliertes Modellplasma.

| Spalte | Bedeutung |
|---|---|
| `learning` | L minus O, Nachlernen im selben Entwurf |
| `other` | O minus T, alle Unterschiede des Entwurfs ohne Nachlernen zu Trio |
| `whole` | L minus T, gesamter Unterschied des ersten Entwurfs zu Trio |
| `observed` | Unterschied im angegebenen Szenario |
| `stable` | Unterschied bei konstantem Bedarf |
| `extra` | Zusätzlicher Unterschied beim Wechsel nach Abzug der konstanten Differenz |

Im Detail und je Profil stehen beide Namen in der Spaltenüberschrift,
etwa `learning_extra`. Im Gruppenbericht stehen sie in den
Spalten `contrast` und `term`. Positiv bedeutet eine höhere
Zeit oder Anzahl beim zuerst genannten Regler. Die Bewertung
hängt vom betrachteten Endpunkt ab.
