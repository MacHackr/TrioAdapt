# TrioAdapt im direkten Vergleich mit Trio 1.1.0

**Simulationen für einen isolierten technischen Prüfstand.** Keine Aussagen zur Behandlung oder zur tatsächlich eingesparten Arbeit von Menschen.

**Keiner der 30 Vergleiche** erfüllt alle 14 Bedingungen anhand der Mittelwerte. Auch bei den 95-%-Intervallen erfüllt kein Vergleich alle Bedingungen. Mehrere Vergleiche verwenden dieselben Verläufe. Die Anzahl ist keine Schätzung einer Erfolgswahrscheinlichkeit.

[Hauptbefund und Unsicherheit](Analysis/README.md) · [Versuchsplan](../PROTOCOL.md) · [Verfahren und Datensätze](../ATLAS.md) · [Originalkurven](Originals/README.md)

## So liest sich eine Zeile

- **Fettdruck** kennzeichnet einen verfehlten Mittelwert. Entscheidend ist die ungerundete Differenz. Pfeile zeigen die Richtung sehr kleiner Unterschiede.
- **Änderungen** sind Summen bei täglicher Prüfung über alle Paare der Zeile, jeweils TrioAdapt / Trio. Nur eine kleinere Zahl erfüllt die Bedingung.
- **Sensorzeiten** sind mittlere Differenzen in Prozentpunkten über sechs Auswertungstage, TrioAdapt minus Trio. Der erste Wert steht für das feste Profil, der zweite für die tägliche Prüfung. Die Zeit von 70 bis 180 mg/dl darf nicht abnehmen. Die beiden niedrigen Zeitanteile dürfen nicht zunehmen. Unter 54 ist in unter 70 mg/dl enthalten.
- **Erfüllt** zeigt für beide Richtungen zusammen, wie viele von 14 Bedingungen anhand der Mittelwerte und wie viele anhand der Einzelintervalle erfüllt sind. Deshalb steht dieselbe Zahl in beiden Zeilen eines Vergleichs. Die Intervalle beziehen sich auf das wiederholte Ziehen ganzer virtueller Profile und sind keine gemeinsame Absicherung aller Bedingungen.

Ein Link in der Verfahrensspalte führt zur Tabelle mit beiden Ausgangswerten und Intervallen. Der reguläre Vergleich verwendet den ursprünglichen Algorithmus mit Autosens. Im Abschnitt zur dynamischen Insulinempfindlichkeit sind die abweichenden Einstellungen im Namen angegeben.

## [Hauptgruppe](TA01/README.md)

8 Profile, 32 Paare je Richtung und Prüfregel. Der erste Entwurf stand vor dem Hauptvergleich fest. Die weiteren Verfahren sind spätere Untersuchungen an denselben Profilen.

| Verfahren | Bedarf | Änderungen | Im Ziel | Unter 70 | Unter 54 | Erfüllt |
|---|---:|---:|---:|---:|---:|---:|
| [Erster Entwurf](Analysis/primary-vs-trio.csv) | +25 % | 5 / 8 | +1,226 · +1,204 | −0,052 · −0,040 | 0 · 0 | 12 · 7 |
| [Erster Entwurf](Analysis/primary-vs-trio.csv) | −25 % | 6 / 9 | **−0,275** · **−0,148** | −0,411 · −0,288 | −0,072 · −0,013 | 12 · 7 |
| [Kombination](Analysis/primary-combined-vs-trio.csv) | +25 % | 4 / 8 | +1,559 · +1,123 | −0,036 · −0,031 | 0 · 0 | 12 · 9 |
| [Kombination](Analysis/primary-combined-vs-trio.csv) | −25 % | 4 / 9 | **−0,418** · **−0,432** | −0,391 · −0,345 | −0,080 · −0,014 | 12 · 9 |
| [Mahlzeitengedächtnis](Analysis/primary-memory-vs-trio.csv) | +25 % | 4 / 8 | +1,559 · +1,123 | −0,036 · −0,031 | 0 · 0 | 12 · 9 |
| [Mahlzeitengedächtnis](Analysis/primary-memory-vs-trio.csv) | −25 % | 6 / 9 | **−0,637** · **−0,720** | −0,461 · −0,353 | −0,094 · −0,022 | 12 · 9 |
| [Wechselfilter](TA10/Comparisons/primary-regime-vs-trio.csv) | +25 % | 7 / 8 | +1,427 · +0,801 | **+0,024** · **+0,011** | 0 · 0 | 10 · 6 |
| [Wechselfilter](TA10/Comparisons/primary-regime-vs-trio.csv) | −25 % | 6 / 9 | **−0,360** · **−0,539** | −0,354 · −0,259 | −0,067 · −0,013 | 10 · 6 |
| [Filter mit Gedächtnis](TA10/Comparisons/primary-regimeMemory-vs-trio.csv) | +25 % | 7 / 8 | +1,427 · +0,792 | **+0,024** · **+0,011** | 0 · 0 | 10 · 6 |
| [Filter mit Gedächtnis](TA10/Comparisons/primary-regimeMemory-vs-trio.csv) | −25 % | 6 / 9 | **−0,564** · **−0,703** | −0,411 · −0,295 | −0,078 · −0,020 | 10 · 6 |
| [Gewichtete Prognosen](TA21/Analysis/primary-pool-vs-trio.csv) | +25 % | 5 / 8 | +0,606 · +0,615 | −0,038 · −0,009 | 0 · 0 | 12 · 7 |
| [Gewichtete Prognosen](TA21/Analysis/primary-pool-vs-trio.csv) | −25 % | 7 / 9 | **−0,233** · **−0,228** | −0,259 · −0,192 | −0,063 · −0,002 | 12 · 7 |
| [Lernende Grenzen](TA22/Analysis/primary-onlineBand-vs-trio.csv) | +25 % | 5 / 8 | +1,260 · +1,260 | −0,033 · −0,013 | 0 · 0 | 12 · 10 |
| [Lernende Grenzen](TA22/Analysis/primary-onlineBand-vs-trio.csv) | −25 % | 6 / 9 | **−0,423** · **−0,307** | −0,425 · −0,307 | −0,065 · −0,009 | 12 · 10 |

## [Dynamische Insulinempfindlichkeit im Original](TA02/README.md)

8 Profile, 32 Paare je Richtung und Prüfregel. Der erste Entwurf ist in beiden Zeilenpaaren derselbe. Gewechselt wird die Vergleichseinstellung in Trio. Die Vorgeschichte der Tagesmengen ist simuliert. Diese Profile und Reize werden auch in der Hauptgruppe verwendet.

| Verfahren | Bedarf | Änderungen | Im Ziel | Unter 70 | Unter 54 | Erfüllt |
|---|---:|---:|---:|---:|---:|---:|
| [Trio logarithmisch](Analysis/primary-vs-logarithmic.csv) | +25 % | 5 / 6 | +1,356 · +1,456 | −0,060 · −0,049 | 0 · 0 | 12 · 8 |
| [Trio logarithmisch](Analysis/primary-vs-logarithmic.csv) | −25 % | 6 / 10 | **−0,354** · **−0,192** | −0,318 · −0,237 | −0,061 · −0,022 | 12 · 8 |
| [Trio sigmoid](Analysis/primary-vs-sigmoid.csv) | +25 % | **5 / 4** | +1,062 · +1,036 | −0,052 · −0,038 | 0 · 0 | 11 · 8 |
| [Trio sigmoid](Analysis/primary-vs-sigmoid.csv) | −25 % | 6 / 9 | **−0,295** · **−0,260** | −0,436 · −0,248 | −0,072 · −0,011 | 11 · 8 |

## [Wechsel der Modellfamilie](TA03/README.md)

8 Profile, 16 Paare je Richtung und Prüfregel. Hier wird der erste Entwurf in einem Modell nach Hovorka erprobt. Die Wirkungsdynamik unterscheidet sich von der Hauptgruppe.

| Verfahren | Bedarf | Änderungen | Im Ziel | Unter 70 | Unter 54 | Erfüllt |
|---|---:|---:|---:|---:|---:|---:|
| [Erster Entwurf](Analysis/transfer-vs-trio.csv) | +25 % | 10 / 12 | +0,861 · +0,521 | **+0,644** · **+0,347** | **+0,011** · **+0,011** | 4 · 0 |
| [Erster Entwurf](Analysis/transfer-vs-trio.csv) | −25 % | **23 / 20** | **−0,984** · **−1,841** | **+0,072** · **+1,132** | −0,047 · **+0,087** | 4 · 0 |
| [Kombination](Analysis/transfer-combined-vs-trio.csv) | +25 % | 10 / 12 | +1,139 · +0,691 | **+0,105** · **+0,127** | 0 · 0 | 10 · 5 |
| [Kombination](Analysis/transfer-combined-vs-trio.csv) | −25 % | 19 / 20 | +0,101 · **−0,734** | −1,248 · **+0,145** | −0,188 · −0,123 | 10 · 5 |
| [Mahlzeitengedächtnis](Analysis/transfer-memory-vs-trio.csv) | +25 % | 11 / 12 | +1,060 · +0,553 | **+0,112** · **+0,083** | 0 · 0 | 11 · 6 |
| [Mahlzeitengedächtnis](Analysis/transfer-memory-vs-trio.csv) | −25 % | 10 / 20 | +0,669 · **−0,004** | −2,836 · −1,136 | −0,564 · −0,210 | 11 · 6 |
| [Wechselfilter](TA10/Comparisons/transfer-regime-vs-trio.csv) | +25 % | 10 / 12 | +1,671 · +1,074 | **+0,170** · **+0,239** | 0 · **+0,004** | 7 · 5 |
| [Wechselfilter](TA10/Comparisons/transfer-regime-vs-trio.csv) | −25 % | **20 / 20** | **−0,279** · **−1,197** | −1,100 · **+0,130** | −0,156 · −0,061 | 7 · 5 |
| [Filter mit Gedächtnis](TA10/Comparisons/transfer-regimeMemory-vs-trio.csv) | +25 % | 10 / 12 | +1,646 · +0,951 | **+0,159** · **+0,206** | 0 · 0 | 11 · 5 |
| [Filter mit Gedächtnis](TA10/Comparisons/transfer-regimeMemory-vs-trio.csv) | −25 % | 14 / 20 | +0,463 · **−0,242** | −2,781 · −0,864 | −0,510 · −0,184 | 11 · 5 |
| [Gewichtete Prognosen](TA21/Analysis/transfer-pool-vs-trio.csv) | +25 % | 9 / 12 | +0,127 · **−0,094** | **+0,184** · **+0,333** | 0 · **+0,004** | 6 · 2 |
| [Gewichtete Prognosen](TA21/Analysis/transfer-pool-vs-trio.csv) | −25 % | **20 / 20** | **−0,676** · **−1,081** | −0,174 · **+0,586** | −0,119 · −0,051 | 6 · 2 |
| [Lernende Grenzen](TA22/Analysis/transfer-onlineBand-vs-trio.csv) | +25 % | 10 / 12 | **−0,007** · **−0,076** | **+0,691** · **+0,401** | 0 · 0 | 4 · 2 |
| [Lernende Grenzen](TA22/Analysis/transfer-onlineBand-vs-trio.csv) | −25 % | **23 / 20** | **−1,566** · **−2,337** | **+0,300** · **+1,374** | −0,014 · **+0,094** | 4 · 2 |

## [Neue Profile für die Prognose](TA04/README.md)

8 Profile, 8 Paare je Richtung und Prüfregel. Die Kombination stand bei dieser Gruppe im Mittelpunkt. Der Versuchsname validation bezeichnet eine Modellprüfung.

| Verfahren | Bedarf | Änderungen | Im Ziel | Unter 70 | Unter 54 | Erfüllt |
|---|---:|---:|---:|---:|---:|---:|
| [Erster Entwurf](Analysis/validation-vs-trio.csv) | +25 % | **3 / 2** | +1,997 · +1,374 | **+0,434** · **+0,268** | 0 · 0 | 7 · 5 |
| [Erster Entwurf](Analysis/validation-vs-trio.csv) | −25 % | **9 / 9** | **−1,121** · **−1,866** | −0,340 · **+1,034** | −0,304 · −0,137 | 7 · 5 |
| [Kombination](Analysis/validation-combined-vs-trio.csv) | +25 % | **2 / 2** | +2,112 · +1,794 | 0 · **+0,014** | 0 · 0 | 10 · 7 |
| [Kombination](Analysis/validation-combined-vs-trio.csv) | −25 % | 7 / 9 | **−0,159** · **−0,803** | −1,121 · −0,109 | −0,340 · −0,145 | 10 · 7 |
| [Mahlzeitengedächtnis](Analysis/validation-memory-vs-trio.csv) | +25 % | **2 / 2** | +2,076 · +1,765 | 0 · **+0,014** | 0 · 0 | 11 · 10 |
| [Mahlzeitengedächtnis](Analysis/validation-memory-vs-trio.csv) | −25 % | 5 / 9 | +0,890 · **−0,282** | −2,836 · −0,709 | −0,702 · −0,282 | 11 · 10 |
| [Wechselfilter](TA10/Comparisons/validation-regime-vs-trio.csv) | +25 % | **2 / 2** | +2,951 · +2,604 | **+0,007** · **+0,022** | 0 · 0 | 9 · 6 |
| [Wechselfilter](TA10/Comparisons/validation-regime-vs-trio.csv) | −25 % | 8 / 9 | **−0,485** · **−0,629** | −1,121 · −0,137 | −0,297 · −0,130 | 9 · 6 |
| [Filter mit Gedächtnis](TA10/Comparisons/validation-regimeMemory-vs-trio.csv) | +25 % | **2 / 2** | +2,915 · +2,554 | **+0,007** · **+0,029** | 0 · 0 | 10 · 8 |
| [Filter mit Gedächtnis](TA10/Comparisons/validation-regimeMemory-vs-trio.csv) | −25 % | 6 / 9 | +0,376 · **−0,745** | −2,799 · −0,543 | −0,673 · −0,297 | 10 · 8 |

## [Neue Profile für das Mahlzeitengedächtnis](TA07/README.md)

8 Profile, 8 Paare je Richtung und Prüfregel. Diese acht Profile waren von der Auswahl des Mahlzeitengedächtnisses getrennt.

| Verfahren | Bedarf | Änderungen | Im Ziel | Unter 70 | Unter 54 | Erfüllt |
|---|---:|---:|---:|---:|---:|---:|
| [Kombination](Analysis/coordination-combined-vs-trio.csv) | +25 % | 6 / 7 | +1,939 · +1,157 | 0 · **+0,043** | 0 · 0 | 12 · 6 |
| [Kombination](Analysis/coordination-combined-vs-trio.csv) | −25 % | 11 / 12 | +0,557 · **−0,926** | −1,338 · −0,109 | −0,463 · −0,137 | 12 · 6 |
| [Mahlzeitengedächtnis](Analysis/coordination-memory-vs-trio.csv) | +25 % | 6 / 7 | +1,845 · +1,063 | 0 · **+0,043** | 0 · 0 | 13 · 9 |
| [Mahlzeitengedächtnis](Analysis/coordination-memory-vs-trio.csv) | −25 % | 8 / 12 | +2,416 · +0,043 | −3,899 · −1,447 | −1,179 · −0,463 | 13 · 9 |
| [Wechselfilter](TA10/Comparisons/coordination-regime-vs-trio.csv) | +25 % | 6 / 7 | +2,771 · +1,939 | 0 · **+0,014** | 0 · 0 | 12 · 7 |
| [Wechselfilter](TA10/Comparisons/coordination-regime-vs-trio.csv) | −25 % | 11 / 12 | +0,080 · **−0,723** | −1,179 · −0,383 | −0,463 · −0,181 | 12 · 7 |
| [Filter mit Gedächtnis](TA10/Comparisons/coordination-regimeMemory-vs-trio.csv) | +25 % | 6 / 7 | +2,568 · +1,722 | 0 · **+0,014** | 0 · 0 | 12 · 9 |
| [Filter mit Gedächtnis](TA10/Comparisons/coordination-regimeMemory-vs-trio.csv) | −25 % | 9 / 12 | +1,801 · **−0,109** | −3,566 · −1,324 | −1,085 · −0,485 | 12 · 9 |

## [Absichtlich verschobener Profilstart](TA11/README.md)

4 Profile, 8 Paare je Richtung und Prüfregel. Vier Profile beginnen jeweils einmal 15 % zu tief und einmal 15 % zu hoch. Untersucht wurde vor allem der Wechselfilter.

| Verfahren | Bedarf | Änderungen | Im Ziel | Unter 70 | Unter 54 | Erfüllt |
|---|---:|---:|---:|---:|---:|---:|
| [Erster Entwurf](TA11/Comparisons/trio-effects.csv) | +25 % | 5 / 8 | +4,319 · +2,387 | **+0,253** · **+0,260** | 0 · 0 | 7 · 5 |
| [Erster Entwurf](TA11/Comparisons/trio-effects.csv) | −25 % | **11 / 10** | **−1,620** · **−1,722** | **+0,521** · **+1,237** | −0,174 · −0,123 | 7 · 5 |
| [Kombination](TA11/Comparisons/trio-effects.csv) | +25 % | 5 / 8 | +4,767 · +2,951 | −0,022 · **+0,036** | 0 · 0 | 10 · 6 |
| [Kombination](TA11/Comparisons/trio-effects.csv) | −25 % | 8 / 10 | **−0,123** · **−0,506** | −0,702 · **+0,260** | −0,253 · −0,188 | 10 · 6 |
| [Mahlzeitengedächtnis](TA11/Comparisons/trio-effects.csv) | +25 % | 5 / 8 | +4,832 · +3,009 | −0,065 · −0,007 | 0 · 0 | 13 · 7 |
| [Mahlzeitengedächtnis](TA11/Comparisons/trio-effects.csv) | −25 % | 8 / 10 | +0,767 · **−0,318** | −2,025 · −0,094 | −0,571 · −0,383 | 13 · 7 |
| [Wechselfilter](TA11/Comparisons/trio-effects.csv) | +25 % | 5 / 8 | +5,259 · +3,479 | **+0,014** · **+0,065** | 0 · 0 | 8 · 5 |
| [Wechselfilter](TA11/Comparisons/trio-effects.csv) | −25 % | **10 / 10** | **−0,441** · **−0,615** | −0,571 · **+0,253** | −0,231 · −0,152 | 8 · 5 |
| [Filter mit Gedächtnis](TA11/Comparisons/trio-effects.csv) | +25 % | 5 / 8 | +5,259 · +3,530 | −0,022 · **+0,058** | 0 · 0 | 11 · 7 |
| [Filter mit Gedächtnis](TA11/Comparisons/trio-effects.csv) | −25 % | **10 / 10** | +0,463 · **−0,441** | −1,816 · −0,130 | −0,492 · −0,297 | 11 · 7 |

## Fragen außerhalb dieser 14 Bedingungen

- [Wann folgt der interne Faktor dem Wechsel?](TA16/README.md) Und [wann klingt die Wirkung einer kurzen Änderung ab?](TA13/README.md)
- [Wie viele mögliche Prüftermine bleiben?](TA18/README.md) Und [wie viel der Einsparung gibt es bereits bei konstantem Bedarf?](TA25/README.md)
- [Wann unterscheiden sich Sensor und Modell?](Exposure/README.md) Und [wie oft erfüllt dasselbe Paar alle Ziele?](TA15/README.md)
- [Welche Rolle spielen andere Prüfschwellen?](TA25c/README.md) Und [hilft die freie Wahl eines Verfahrens je Profil?](TA26/README.md)

Die Tabelle enthält nur vollständige Vergleiche mit allen 14 Bedingungen und beiden dauerhaften Bedarfsrichtungen. Weitere Kontrollen, Störungen und Fragestellungen stehen im [Wegweiser](../ATLAS.md). [Nachbau dieser Übersicht](../../Website/README.md).
