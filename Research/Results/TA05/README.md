# TA‑05 · Was passiert, wenn man seltener nachsieht?

Der [vorab festgelegte Zusatzversuch](../../Study/CADENCE.md) reduziert
die Zahl der vorgesehenen **Prüfungen** je sechs Auswertungstage von
fünf auf zwei. **Änderungen** sind das Ergebnis einer programmierten
Regel. Sie beschreiben keine Entscheidungen von Menschen. Die Zahl der
Prüftermine sinkt in diesem Modell zwangsläufig um 60 %. Ob die
ausgelassenen Termine eine Rolle spielen, wird separat untersucht.

Programm `98ed190012c85233d633048f2e64aa2e45074fc4`, Swift 6.2.3 unter Linux.
SHA‑256 `9caf4850bfe25d3b3e7d3e62aaf8f5c59e846bbc6077d89de5c461d8019065fe`.
Die ersten Ergebnisse betreffen ausschließlich die acht synthetischen
Profile 201–208.

## Ausgelassene Gelegenheiten

Vergleich der Kombination von TA‑04 mit sich selbst. Beide Zeitpläne
laufen jeweils unabhängig. Je Zeile acht Verläufe und drei ausgelassene
Termine pro Verlauf. Eine Kopie des bisherigen Zustands prüft bei jedem
dieser Termine, welche Änderung in diesem Moment zulässig gewesen wäre.
Diese Änderungen werden nie simulativ ausgeführt oder verkettet.

| Bedarf | Änderungen bei zwei / fünf Terminen | unveränderte Verläufe | zulässig / ausgelassen | durch Sperre blockiert |
|---|---:|---:|---:|---:|
| Anstieg | 0 / 2 | 7 von 8 | 2 / 24 | 0 |
| Abfall | 4 / 7 | 3 von 8 | 7 / 24 | 3 |
| 24 h Anstieg | 1 / 2 | 6 von 8 | 2 / 24 | 0 |
| 24 h Abfall | 0 / 5 | 4 von 8 | 4 / 24 | 0 |
| Stabil | 2 / 2 | 7 von 8 | 1 / 24 | 0 |

Bei dauerhaftem Abfall folgen den sieben ausgelassenen, zulässigen
Änderungen im Mittel 4,91 % Zeit unter 70 mg/dl und 1,86 simulierte
Rettungen am jeweils nächsten Tag. Das ist eine Auswahl anhand der
Vorgeschichte, keine Schätzung des Nutzens einer bestimmten Änderung.
Bei vier Verläufen weicht schon die Entscheidung nach 24 Stunden
ab, bei einem erst nach 120 Stunden. Die Differenz von drei tatsächlich
ausgeführten Einstellungen und die sieben ausgelassenen zulässigen
Änderungen sind deshalb unterschiedliche Messgrößen.

[Erster Regler und Variante ohne Lernen](cadence-adapt-ablation.csv) ·
[Kombination](cadence-combined.csv) · [600 Einzeltermine](cadence-events.csv)
· [15 Gruppenzusammenfassungen](cadence-missed.csv)

In 77 der 120 Paare über diese drei Regler stimmen die gesamten Verläufe
bis auf die Prüfmarken überein. Alle anderen Paare stimmen bis zur
ersten abweichenden Änderung überein. Die [unabhängige Prüfung](../../Study/cadence.py)
vergleicht jeden Schritt und wiederholt die Entscheidungsregel für
beide Zeitpläne. Der eigentliche Hauptvergleich erfordert die passenden
Original-Trio-Läufe.

```bash
python3 Research/Study/forecast_export.py cadence
python3 Research/Study/cadence_events.py cadence
```
