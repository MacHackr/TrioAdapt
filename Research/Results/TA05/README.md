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

## Was kostet die geringere Prüfhäufigkeit bei gleichem Regler?

Die Kombination erreicht gegen ihren eigenen täglichen Verlauf nur **fünf
der acht** Punktbedingungen. Alle Zeitanteile in Prozentpunkten, zwei
minus fünf Prüftermine bei sonst gleichem Versuch.

| Bedarf | Δ Zielzeit | Δ unter 70 | Δ unter 54 | Δ Rettungen je Verlauf |
|---|---:|---:|---:|---:|
| Anstieg | −0,109 | −0,014 | 0 | 0 |
| Abfall | −0,166 | +0,318 | −0,007 | +0,375 |
| 24 h Anstieg | −0,051 | +0,065 | 0 | +0,125 |
| 24 h Abfall | +0,275 | +0,217 | 0 | +0,250 |
| Stabil | −0,022 | +0,087 | 0 | +0,125 |

Bei dauerhaftem Abfall steigt die Sensorzeit unter 70 mg/dl von 2,539
auf 2,857 %. Das gepaarte 95-%-Intervall der Differenz reicht von +0,036
bis +0,644 Punkten. Alle drei separat erhobenen Warnsignale sind
vorhanden. Die Modellzeit unter 70 steigt um 0,058 Punkte, die Zeit
unter 54 um 0,094 Punkte und die Rettungen von 5,50 auf 5,875 pro
Verlauf. Das ist ein negativer Befund, obwohl die Zahl der ausgeführten
Änderungen abnimmt.

Mit gleichen zwei Terminen erfüllt die Kombination gegenüber dem
ersten Entwurf sowie gegenüber der Variante ohne Lernen alle acht
Punktbedingungen. Das beantwortet eine andere Frage. Bei beiden ändern
sich unter der selteneren Regel die Verläufe. Im Vergleich mit sich
selbst erreichen sie nur drei bzw. vier der acht Bedingungen.

- [Gepaarte Effekte und Intervalle](cadence-predictive.csv)
- [Acht Bedingungen und zusätzliche Warnsignale](cadence-predictive.json)
- [Auswertungsprogramm](../../Study/cadence_report.py) mit
  `python3 Research/Study/cadence_report.py cadence`. Der Schalter
  `--trio` erfordert vollständige Referenzserien und erzeugt eigene
  Dateien. Nur der im Plan ausgewiesene Vergleich der Kombination bei
  zwei gegen Trio bei fünf Terminen ist der Hauptvergleich.

## Explorative Gegenprobe auf den früheren Fällen

Jeweils die Kombination mit zwei Prüfterminen gegen ihren eigenen
Verlauf mit fünf Terminen. Sensorzeitanteile in Prozentpunkten,
Änderungszahlen über die jeweilige Gruppe. Keine neuen unabhängigen
Testprofile. Bei der Entwicklung waren diese Modellgruppen bereits bekannt.

| Gruppe | Bedarf | Paare | Δ Zielzeit | Δ unter 70 | Δ unter 54 | Änderungen zwei / fünf |
|---|---|---:|---:|---:|---:|---:|
| simglucose 003–010 | Anstieg | 32 | −0,069 | −0,004 | 0 | 1 / 4 |
| simglucose 003–010 | Abfall | 32 | −0,025 | +0,043 | +0,004 | 2 / 4 |
| Hovorka 101–108 | Anstieg | 16 | −0,033 | −0,043 | +0,004 | 5 / 10 |
| Hovorka 101–108 | Abfall | 16 | +0,029 | +0,054 | +0,036 | 11 / 19 |

Vier von acht Punktbedingungen in jeder dieser Modellgruppen. In
beiden nimmt bei dauerhaftem Abfall die Zeit unter 70 und 54 zu.
Die Prüfung aller drei prädiktiven Arme findet ohne Prüfmarken
449 von 480 identische Verlaufspaare in simglucose und 128 von
240 in Hovorka. In allen übrigen Fällen liegt die erste Abweichung
bei einem ausgelassenen zulässigen Eingriff.

- simglucose · [erster Entwurf und Variante ohne Lernen](cadence-primary-adapt-ablation.csv)
  · [Kombination](cadence-primary-combined.csv) · [Termine](cadence-primary-events.csv)
  · [Auslassungen](cadence-primary-missed.csv) · [Vergleiche](cadence-primary-predictive.csv)
  · [Bewertung](cadence-primary-predictive.json)
- Hovorka · [erster Entwurf und Variante ohne Lernen](cadence-transfer-adapt-ablation.csv)
  · [Kombination](cadence-transfer-combined.csv) · [Termine](cadence-transfer-events.csv)
  · [Auslassungen](cadence-transfer-missed.csv) · [Vergleiche](cadence-transfer-predictive.csv)
  · [Bewertung](cadence-transfer-predictive.json)

### Zwei Prüfungen der Kombination gegen fünf bei Trio · simglucose

Auf den 160 früheren Fällen gab es **fünf statt 28 Änderungen**
über alle fünf Szenarien. Die mittlere Zielzeit sinkt in drei
Szenarien. Die Gegenprobe erfüllt sieben von acht
Punktbedingungen für die beiden dauerhaften Richtungen. Die
Zielzeit bei Abfall verfehlt die Vorgabe. Bei der Änderungszahl
reichen beide Modellintervalle bis zum Gleichstand.

| Je 32 Paare | Δ Zielzeit | Δ unter 70 | Δ unter 54 | Änderungen zwei / fünf |
|---|---:|---:|---:|---:|
| Anstieg | +1,054 | −0,034 | 0 | 1 / 8 |
| Abfall | −0,458 | −0,302 | −0,011 | 2 / 9 |
| Anstieg über einen Tag | +0,101 | −0,155 | 0 | 0 / 4 |
| Abfall über einen Tag | −0,440 | −0,155 | −0,029 | 2 / 4 |
| Stabil | −0,184 | −0,210 | 0 | 0 / 3 |

Die Zeitanteile stehen in Prozentpunkten über alle sechs Tage.
Im Unterschied zur vorigen Tabelle ändern sich hier **sowohl
Regler als auch Prüfhäufigkeit**. Der Hauptvergleich verwendet
die getrennten Profile 201–208.
[Schätzungen](cadence-primary-reference.csv) ·
[Bedingungen](cadence-primary-reference.json)

## Zweites Modell mit zwei statt fünf Prüfzeitpunkten

Bei den Profilen 101–108 führt die Kombination mit ausgedünntem
Kalender gegenüber täglichem Trio zu fünf statt zwölf Änderungen
bei Anstieg und elf statt zwanzig bei Rückgang. Gleichzeitig nimmt
die Zeit unter 70 um 0,083 und 0,199 Prozentpunkte zu. Die Zielzeit
ändert sich um +0,658 und −0,705 Punkte. Trotz weniger Änderungen
sind damit vier von acht Bedingungen verfehlt. Beim ersten Entwurf
sind es fünf. Regler und Kalender ändern sich gleichzeitig.
[Alle fünf Szenarien](cadence-transfer-reference.csv) ·
[Vergleich mit täglichem Trio](cadence-transfer-reference.json)

## Zwei Termine für beide Verfahren in der zweiten Modellfamilie

Hier werden ausschließlich die Profile 201–208 mit Startwert 9101
verglichen. In jeder Zeile steht der Versuch mit zwei Terminen links.
Ein Pluszeichen bedeutet einen größeren Zeitanteil in der jeweiligen
Sensorzone, angegeben in Prozentpunkten über sechs Tage. Änderungen
und synthetische Rettungen sind Summen über jeweils acht Fälle.

| Verfahren links / rechts | Bedarf | Änderungen | Δ Ziel | Δ unter 70 | Δ unter 54 | Rettungen |
|---|---|---:|---:|---:|---:|---:|
| Kombination / Trio täglich | +25 % | 0 / 2 | +1,685 | 0 | 0 | 0 / 0 |
| | −25 % | 4 / 9 | −0,969 | +0,210 | −0,152 | 47 / 40 |
| Kombination / Trio ebenfalls zweimal | +25 % | 0 / 0 | +2,112 | 0 | 0 | 0 / 0 |
| | −25 % | 4 / 5 | −0,984 | −0,492 | −0,260 | 47 / 54 |
| Trio / Trio täglich | +25 % | 0 / 2 | −0,427 | 0 | 0 | 0 / 0 |
| | −25 % | 5 / 9 | +0,014 | +0,702 | +0,109 | 54 / 40 |

**Wer verglichen wird, ändert die Antwort.** Gegenüber täglichem Trio
hat die Kombination bei Rückgang fünf Änderungen weniger und sieben
Rettungen mehr. Bei identischen Kalendern spart sie nur eine Änderung
und benötigt sieben Rettungen weniger. In beiden Vergleichen fehlt
Zielzeit. Bei Anstieg ändern beide mit dem ausgedünnten Kalender gar
nichts. Gleichstand bei null zählt nicht als Einsparung. Die Kombination
erfüllt in beiden Vergleichen sechs von acht Bedingungen, jeweils aus
anderen Gründen. Auch allein durch den Kalender änderte sich das
Verhalten des Originals deutlich.

### Wofür wären die ausgelassenen Termine beim Original relevant gewesen?

Von 200 ursprünglichen Gelegenheiten entfallen planmäßig 120. Auf den
tatsächlichen Verläufen mit zwei Terminen hätte die Regel an 17 dieser
Stellen eine Änderung erlaubt, an zwei war sie gesperrt und an 101 lag
kein entsprechender Anlass vor. Die 17 Möglichkeiten werden nicht
verkettet. Über alle 40 Paare sinkt die Zahl tatsächlich ausgeführter
Änderungen von 19 auf 8. In 27 Paaren stimmen alle Zeitreihen abgesehen
von den Prüfvermerken vollständig überein.

| Bedarf | Änderungen zwei / fünf | identischer Verlauf | zulässige Änderung an einem ausgelassenen Termin |
|---|---:|---:|---:|
| Anstieg | 0 / 2 | 7/8 | 2/24 |
| Rückgang | 5 / 9 | 3/8 | 7/24 |
| Ein Tag höher | 1 / 2 | 6/8 | 2/24 |
| Ein Tag niedriger | 1 / 5 | 4/8 | 5/24 |
| Konstant | 1 / 1 | 7/8 | 1/24 |

[Alle Unterschiede mit Modellintervallen](cadence-reference.csv) ·
[Prüfbeleg](cadence-reference.json) · [Jeder Termin](cadence-trio-events.csv) ·
[Entfallene Termine](cadence-trio-missed.csv)
