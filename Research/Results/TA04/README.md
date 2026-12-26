# TA‑04 · Schätzung der Rückkehr und Prognosefehler

Der [Versuchsplan](../../Study/FORECAST.md) beschreibt die zusätzlich
gebildete Gruppe 201–208 mit einem Startwert pro künstlichem Profil und
fünf Szenarien. Der Begriff `validation` bezeichnet ausschließlich diese
Simulation. Keine klinische Prüfung. Die [systematische Auswahl](../Forecast/Search/)
wurde vor der Öffnung der Gruppe abgeschlossen.

Messprogramm `98ed190012c85233d633048f2e64aa2e45074fc4`, Swift 6.2.3
unter Linux. SHA‑256 des Programms
`9caf4850bfe25d3b3e7d3e62aaf8f5c59e846bbc6077d89de5c461d8019065fe`.
Die [Sicherung](../../Study/README.md#sicherung-der-folgestudien) prüft
Rohdaten, Kennzahlen und Übereinstimmung der äußeren Einflüsse.

| Datensatz | Vollständige Läufe | Inhalt |
|---|---:|---|
| [Regler aus TA‑01 und ausgeschaltetes Lernen](validation-adapt-ablation.csv) | 160 | Historische Parameter in der neuen Gruppe |
| [Drei zusätzliche Varianten](validation-reversible-calibrated-combined.csv) | 240 | Rückkehrschätzung, Prognosekorrektur, Kombination |

Ein Fall umfasst 48 Stunden Einlauf und 144 Stunden Auswertung.
Variante und Prüfregel werden getrennt simuliert. Der Vergleich mit
dem unveränderten Trio erfordert weitere 80 vollständig abgeschlossene
Fälle des Arms `trio`. Die Variante ohne Lernen gehört zur neuen
Reglerarchitektur. Sie ist keine Trio-Referenz.

## Was ändern die beiden Erweiterungen?

Je acht Paare. Die Tabelle vergleicht **Kombination gegen den gesperrten
ersten TrioAdapt-Entwurf**. Zeitanteile in Prozentpunkten über sechs
Tage mit festem Profil. Ganz rechts die Gesamtzahl ausgeführter Änderungen
je acht Verläufe unter der täglichen Prüfregel. Die Zahlen entstehen
durch eine programmierte Regel, nicht durch Personen.

| Bedarf | Δ Zielzeit | Δ unter 70 | Δ unter 54 | Änderungen neu / bisher |
|---|---:|---:|---:|---:|
| Anstieg | +0,116 | −0,434 | 0 | 2 / 3 |
| Abfall | +0,962 | −0,781 | −0,036 | 7 / 9 |
| 24 h Anstieg | +1,172 | −0,998 | −0,007 | 2 / 5 |
| 24 h Abfall | +0,861 | −0,868 | −0,029 | 5 / 5 |
| Stabil | +1,078 | −0,890 | −0,007 | 2 / 7 |

Die Kombination erfüllt gegenüber dem ersten Entwurf alle 14
Punktbedingungen. Nur sechs gepaarte 95-%-Intervalle liegen vollständig
im geforderten Bereich. Bei den übrigen acht ist die Beurteilung offen.
Für die Zielzeit bei festem Profil und anhaltendem Anstieg reicht das
Intervall von −0,470 bis +0,760 Punkten, bei Abfall von −0,152 bis +2,271.
Die Intervalle beschreiben die Streuung dieser wenigen künstlichen Profile.
Eine Nichtunterlegenheit ist damit nicht belegt.

Bei anhaltendem Abfall und festem Profil nehmen simulierte Rettungen von
8,75 auf 7,00 pro Verlauf ab. Trotzdem liegt die Modellglukose 0,593 %
statt 0,579 % der Zeit unter 54 mg/dl. Die Sensorkennzahl zeigt in die
andere Richtung. Der Unterschied im Modell entspricht **zwei zusätzlichen
Fünf-Minuten-Werten** über die acht Verläufe. Das ist klein und unsicher,
bleibt aber ein Warnsignal. Bei täglicher Prüfung sind es hier 5,50 statt
7,625 Rettungen, weiterhin viele für sechs simulierte Tage.

### Geschwindigkeit und vorübergehende Änderungen

- Bei dauerhaftem Anstieg im festen Profil erreichen sieben von acht
  Fällen den vorab bestimmten Faktor innerhalb von 24 Stunden, alle acht
  innerhalb von 48. Die mittlere Zeit steigt von 15,875 auf 22,750 Stunden.
  Bei dauerhaftem Abfall erreichen alle acht die Schwelle in 24 Stunden.
  Die mittlere Zeit sinkt von 14,750 auf 13,875 Stunden.
- Beim eintägigen Anstieg fehlt ein Treffer. Die Rückkehrzeit aller
  Fälle einschließlich Nichterkennung sinkt von 16,50 auf 10,125 Stunden.
  Bei den sieben Treffern beträgt sie 10,43 Stunden. Der Mittelwert der
  Treffer allein vergleicht daher unterschiedliche Teilgruppen.
- Beim eintägigen Abfall sinkt die Rückkehrzeit von 14,50 auf 12,25
  Stunden. Trotzdem ist die Zielzeit am ersten Tag danach um 1,606
  Punkte schlechter. Bei stabilem Bedarf gibt es einen deutlichen
  Faktorausschlag statt zuvor keinen. Ein früheres Erreichen einer
  Schwelle ist kein Selbstzweck.

### Aufteilung der Effekte

Im [faktoriellen Vergleich](validation-factorial.csv) sind die beiden
gemittelten Anteile bei anhaltendem Anstieg nahezu entgegengesetzt.
Die zusätzliche Rückkehrschätzung kostet 1,317 Punkte Zielzeit und
verzögert die Erkennung um 7,313 Stunden. Die Prognosekorrektur gewinnt
1,432 Punkte Zielzeit und beschleunigt die Erkennung um 0,438 Stunden.
Bei anhaltendem Abfall senkt die Prognosekorrektur die Zeit unter 70
um 0,640 Punkte, die Rückkehrschätzung um 0,141 Punkte. Diese Zahlen sind
Mittel über je zwei Varianten. Das [Zusammenspiel](../../Study/FORECAST_EVALUATION.md)
ist ein eigener Kontrast und wird nicht ein zweites Mal addiert.

- [Kombination gegen ersten Entwurf](../Analysis/validation-combined-vs-adapt.csv)
  und [Zeitfenster, Entscheidung](../Analysis/validation-combined-vs-adapt.json)
- [Nur Rückkehrschätzung](../Analysis/validation-reversible-vs-adapt.csv)
  und [nur Prognosekorrektur](../Analysis/validation-calibrated-vs-adapt.csv)
  jeweils gegen den ersten Entwurf. Keine der beiden Einzelvarianten
  erreicht alle 14 Punktbedingungen.
- [Kombination gegen vollständig deaktiviertes Lernen](../Analysis/validation-combined-vs-ablation.csv)
  und [Zeitfenster, Entscheidung](../Analysis/validation-combined-vs-ablation.json)

```bash
for arm in reversible calibrated combined; do
    python3 Research/Study/analyze.py validation --arm "$arm" --against adapt --output Research/Results/Analysis
done
python3 Research/Study/analyze.py validation --arm combined --against ablation --output Research/Results/Analysis
python3 Research/Study/factorial.py validation
```

## Was lernt die Prognosekorrektur?

Bei beiden Varianten mit Prognosekorrektur sinkt der mittlere absolute
Restfehler in jeder der 35 Kombinationen aus Horizont und Szenario,
auch bei jedem einzelnen Profil. Die 80 Wiederholungen mit zusätzlichem
Beobachter stimmen in jedem Byte mit der ursprünglichen Zeitreihe überein.
Die [560 Zählerstände](validation-feedback.csv) enthalten pro Fall und
Horizont nur Summen und Anzahlen. Die [140 Vergleiche](validation-errors.csv)
gewichten alle acht Profile gleich. `left` bezeichnet den korrigierten
Wert, `right` den Grundwert auf derselben realisierten Folge.

Beispiel für die Kombination **120 Minuten vor der Rückmeldung** bei
festen Einstellungen. Der absolute Fehler ist in mg/dl angegeben.
Die letzte Spalte zeigt, wie viele der pro Profil 288 möglichen
Rückmeldungen auswertbar waren.

| Bedarf | Fehler vorher → nachher | Überschätzung > 20 mg/dl vorher → nachher | Auswertbar |
|---|---:|---:|---:|
| Anstieg | 20,30 → 15,58 | 11,97 % → 7,35 % | 75,95 % |
| Abfall | 20,56 → 16,67 | 19,31 % → 15,58 % | 70,27 % |

Die mittlere Rate großer Überschätzungen sinkt in allen 35 Gruppen je
Arm. Trotzdem nimmt sie in 53 von 280 einzelnen Profil-Horizont-Szenarien
der Kombination und 62 von 280 mit der Prognosekorrektur allein zu.
Mahlzeiten und Rettungen verkürzen zusammenhängende Abschnitte. Bei 210
Minuten sind in der Kombination über die fünf gleich großen Gruppen
nur noch 54,87 % der Rückmeldungen verfügbar. Beim Bewerten werden die
inzwischen tatsächlich erfolgten virtuellen Eingaben berücksichtigt.
Gemessen wird somit die Korrektur eines **Modellfehlers entlang der
beobachteten Folge**. Das ist keine freie Zwei-Stunden-Vorhersage.
Siehe [Messplan](../../Study/FORECAST_EVALUATION.md) und
[Rechenweg](../../Model/CALIBRATION.md).

```bash
# Aus allen Einzelläufen, erfordert das passende Release-Programm
python3 Research/Study/forecast_diagnostic.py
# Nur aus den archivierten Zählerständen
python3 Research/Study/forecast_diagnostic.py --tables-only
```
