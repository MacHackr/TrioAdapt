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
| [Unverändertes Trio v1.1.0](validation-trio.csv) | 80 | Referenz, dieselben acht Profile und äußeren Einflüsse |

Ein Fall umfasst 48 Stunden Einlauf und 144 Stunden Auswertung.
Variante und Prüfregel werden getrennt simuliert. Die Variante ohne
Lernen gehört zur neuen Reglerarchitektur. Maßstab im folgenden
Vergleich ist ausschließlich der Arm `trio`.

## Wie schneidet die Kombination gegen Trio 1.1.0 ab?

Je acht Paare, Differenz Kombination minus Trio in Prozentpunkten
über sechs Tage. Änderungen und simulierte Rettungen sind Summen
über alle acht Fälle pro Zeile. Beide Verfahren sehen dieselbe
Prüfregel. Bei festem Profil sind Änderungen ausgeschlossen.

| Dauerhafter Bedarf | Profil | Δ Zielzeit | Δ unter 70 | Δ unter 54 | Änderungen | Rettungen |
|---|---|---:|---:|---:|---:|---:|
| Anstieg | fest | +2,112 | 0 | 0 | – | 0 / 0 |
| Anstieg | täglich | +1,794 | +0,014 | 0 | 2 / 2 | 0 / 0 |
| Rückgang | fest | −0,159 | −1,121 | −0,340 | – | 56 / 72 |
| Rückgang | täglich | −0,803 | −0,109 | −0,145 | 7 / 9 | 44 / 40 |

Damit gelten [10 von 14 Punktbedingungen](../Analysis/validation-combined-vs-trio.json).
Sieben werden vom jeweiligen Profilintervall gestützt. Der
Anstieg bringt in keinem Paar weniger Änderungen. Die zusätzliche
Zeit unter 70 stammt aus zwei direkt aufeinanderfolgenden Werten
im Profil 202, zusammen zehn Minuten bei einem CGM-Minimum von 69.
Im Modellplasma desselben Verlaufs gibt es keine Minute unter 70.
Beim Rückgang liegt das Intervall für die tägliche Differenz der
Zielzeit bei −1,794 bis +0,174 Punkten, das für die Differenz der
Änderungen bei −0,625 bis 0 je Verlauf. Die Zahl der Rettungen kann
auch dann steigen, wenn die Zeit im niedrigen Bereich sinkt.

Bei festem Profil erreicht die Faktorschätzung die vorab definierte
Reaktion binnen 24 Stunden in 7/8 gegenüber 4/8 Anstiegen und in
8/8 gegenüber 5/8 Rückgängen. Der Vergleich hängt auch vom
[erreichbaren Faktorbereich](../TA16/README.md) ab. Bei stabilem
Bedarf gibt es eine statt zwei Fehlreaktionen, bei täglicher Prüfung
zwei statt einer Änderung. Nach einem kurzen Anstieg gewinnt die
Kombination am Folgetag 1,649 bzw. 1,693 Punkte Zielzeit (fest bzw.
täglich). Nach einem kurzen Abfall verliert sie 4,036 bzw. 1,997
Punkte, obwohl bei festem Profil alle acht reagierenden Schätzungen
binnen 24 Stunden nach Ende zurückkehren (Trio 4/5).

Die älteren bzw. später entwickelten Entwürfe auf denselben Fällen
liefern ergänzende Vergleiche. Der [erste Entwurf](../Analysis/validation-vs-trio.csv)
erfüllt 7/14 Bedingungen und benötigt beim Anstieg drei statt zwei
Änderungen. Mit [Verlaufsgedächtnis](../Analysis/validation-memory-vs-trio.csv)
gelten 11/14. Beim Rückgang mit täglicher Prüfung sinken die
Änderungen von neun auf fünf und die Zeit unter 70 um 0,709 Punkte.
Auch dort sinkt die Zielzeit um 0,282 Punkte. Dieser nachträgliche
Vergleich ersetzt nicht die [Prüfung auf 301–308](../TA07/README.md).

[Alle Messgrößen der Kombination](../Analysis/validation-combined-vs-trio.csv) ·
[Daten für das iPhone](../../../Trio/Resources/TrioAdapt)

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

## Explorative Wiederholung in den beiden früheren Modellgruppen

Die früheren Fälle waren teilweise bekannt, als die neuen Verfahren
entwickelt wurden. Die folgende Gegenprobe ist daher getrennt von
der Gruppe 201–208 zu lesen. Die Differenzen beziehen sich auf die
Kombination gegenüber dem ersten Entwurf bei **festem** Profil,
Zeitanteile in Prozentpunkten. Die letzte Spalte verwendet die
eingeschränkte mittlere Erkennungszeit einschließlich Nichttreffern
und die Einheit Stunden.

| Modellgruppe | Richtung | Paare | Δ Zielzeit | Δ unter 70 | Δ unter 54 | Δ Erkennung |
|---|---|---:|---:|---:|---:|---:|
| simglucose 003–010 | Anstieg | 32 | +0,333 | +0,016 | 0 | +15,156 |
| simglucose 003–010 | Abfall | 32 | −0,143 | +0,020 | −0,007 | −1,219 |
| Hovorka 101–108 | Anstieg | 16 | +0,279 | −0,539 | −0,011 | +5,375 |
| Hovorka 101–108 | Abfall | 16 | +1,085 | −1,320 | −0,141 | −1,188 |

Die Kombination erreicht gegen den ersten Entwurf in simglucose acht
von 14 Punktbedingungen und in der ersten Hovorka-Gruppe 13 von 14.
Beim Anstieg in Hovorka ändert die gemeinsame Prüfregel die Einstellungen
genauso häufig wie bisher. Die Gesamtbilanz der früheren Gruppen ist
uneinheitlich. Nach vorübergehendem Minderbedarf steigt die Zielzeit
am Folgetag in simglucose um 1,215 Punkte und fällt in Hovorka um 0,781.
Die mittlere Rückkehrdauer über alle Fälle sinkt in simglucose um 3,50
Stunden, in Hovorka dauert es im Mittel 5,56 Stunden länger.

- simglucose · [960 weitere Läufe](primary-reversible-calibrated-combined.csv)
  · [Komponenten](primary-factorial.csv) · [Vergleich](../Analysis/primary-combined-vs-adapt.csv)
  · [Zeitfenster](../Analysis/primary-combined-vs-adapt.json)
- Hovorka · [480 weitere Läufe](transfer-reversible-calibrated-combined.csv)
  · [Komponenten](transfer-factorial.csv) · [Vergleich](../Analysis/transfer-combined-vs-adapt.csv)
  · [Zeitfenster](../Analysis/transfer-combined-vs-adapt.json)

### Wo versagt die Unterscheidung zwischen Störung und Bedarfswechsel?

Auch die folgenden Belastungsfälle aus TA‑01 sind explorativ. Je 16
Paare, wieder Kombination gegen ersten Entwurf. Die Simulation kennt
die Ursache einer Störung. Der Regler kennt ausschließlich die
Informationen seiner Schnittstelle.

- **Fehlende Mittagsmeldung.** Ohne globalen Wechsel tritt der definierte
  Faktorausschlag bei 4/16 statt 16/16 Fällen auf. Differenz der Anteile
  −75 Punkte, gepaartes Profilintervall −100 bis −50. Ein starkes Signal
  für genau diese systematisch ausgelassene Meldung.
- **Druckartefakt.** Die Sensorzeit unter 54 steigt von 0,387 auf 0,503 %
  (Differenz +0,116 Punkte, Intervall +0,018 bis +0,210). Die simulierten
  Rettungen steigen von 61 auf 72 über die 16 Fälle. Das tiefste
  Intervallminimum der Modellglukose beträgt 71,88 bzw. 69,54 mg/dl.
  Beide Modellreihen bleiben somit über 54, während der Sensor wiederholt
  tiefe Werte anzeigt. Die Rettungsregel greift selbst auf den Sensor zu.
  Die Differenz lässt sich nicht allein dem Schätzverfahren zuschreiben.
- **Zu hoher Sensorwert.** Die Sensorzeit unter 54 beträgt zweimal null,
  die Modellzeit darunter nimmt von 0,014 auf 0,065 % zu. Die Trennung
  zwischen Beobachtung und Modell ist auch in dieser Richtung wichtig.
- **Abweichende Annahmen.** Bei der alternativen anfänglichen
  Insulinempfindlichkeit aus `quest` und
  Anstieg sinkt die Zielzeit um 0,152 Punkte. Ohne simulierte Rettungen
  und bei Abfall sinkt die Zeit unter 70 um 0,224 Punkte. Bei strenger
  Prüfregel und Anstieg kommt im Gesamtkollektiv ein Eingriff hinzu.
  Eine einheitliche Überlegenheit lässt sich daraus nicht ableiten.

| Frühere Matrix | zusätzliche Läufe | Komponenten | Vergleich |
|---|---:|---|---|
| Belastungen | [768](stress-reversible-calibrated-combined.csv) | [Kontraste](stress-factorial.csv) | [Gepaarte Effekte](../Analysis/stress-combined-vs-adapt.csv) |
| Prüfregeln | [192](settings-reversible-calibrated-combined.csv) | [Kontraste](settings-factorial.csv) | [Gepaarte Effekte](../Analysis/settings-combined-vs-adapt.csv) |
| Modellannahmen | [288](model-reversible-calibrated-combined.csv) | [Kontraste](model-factorial.csv) | [Gepaarte Effekte](../Analysis/model-combined-vs-adapt.csv) |

## Zusätzliche Lernkontrolle auf 201–208

Für die [ergänzende Gewichtungsanalyse](../../Study/PROFILE_WEIGHTS.md)
wurde der [Vergleich](../Analysis/validation-vs-ablation.csv)
des **ersten** Entwurfs mit seiner Fassung ohne Lernen aus
[bereits vorhandenen Läufen](validation-adapt-ablation.csv)
nachgetragen. Die Zusammenfassung desselben Entwurfs gegen
die Kombination und die übrigen TA‑04-Vergleiche bleiben
unverändert. Kein zusätzlicher Bestätigungstest.

Die [14 Punktbedingungen](../Analysis/validation-vs-ablation.json)
sind bis auf die beiden Zeiten unter 70 bei steigendem Bedarf
erfüllt. Mit festem Profil nimmt die Zielzeit beim Anstieg
um 6,453 Prozentpunkte zu. Die Zeit unter 70 steigt zugleich
von 0,058 auf 0,434 % (Differenz +0,376 Punkte, Intervall
+0,079 bis +0,723). Die simulierten Rettungen nehmen von
null auf fünf zu. Bei täglicher Prüfung steigt die Zeit
unter 70 um 0,109 Punkte. Die Eingriffe sinken beim Anstieg
von vier auf drei, beim Rückgang von 14 auf neun über je
acht Verläufe. Im Rückgang bei fester Einstellung sinkt die
Zeit unter 70 von 9,136 auf 3,979 %.
