# TA‑03 · Übertragung auf eine zweite Modellfamilie

Festgelegt nach der Reglerwahl und ersten Gegenproben von TA‑01. TA‑01 und
TA‑02 laufen parallel weiter. Vor Auswertung der folgenden Reglerläufe
wird die neue Strecke für sich geprüft. Hier geht es um Übertragbarkeit
und denkbare Modellfehler. Auch gute Ergebnisse in zwei Simulatoren
wären kein Beleg für die Verwendung an Menschen.

## Warum noch eine Strecke?

Die Entwicklung benutzte die ersten beiden virtuellen Erwachsenen von
simglucose. Ein Verfahren kann Eigenschaften dieser Modellfamilie ausnutzen,
selbst wenn es weitere Profile und Zufallsfolgen vorher nie gesehen hat.
Außerdem erfolgt der Wechsel in TA‑01 immer um Mitternacht. TA‑03 prüft
eine andere Glukosekinetik, einen anderen Mechanismus der Bedarfsänderung
und unterschiedliche Tageszeiten. Der neue Regler und alle seine
Koeffizienten bleiben gegenüber TA‑01 unverändert. Auch die Variante ohne
Lernfunktion und der Trio-Arm bleiben erhalten.

## Modellwahl vor dem Vergleich

Eigene Variante des Hovorka-Modells, orientiert an
[Hovorka et al. 2004](https://doi.org/10.1088/0967-3334/25/4/010),
[Pompa et al. 2021, Tabelle 3 und Anhang, Gln. 165–197](https://doi.org/10.1371/journal.pone.0257789)
und [Beneyto et al. 2021, Tabelle 1](https://doi.org/10.3390/s21217117).
Beneyto beschreibt ein **reduziertes** Modell. Herangezogen wird dort die
Parameterübersicht, nicht die Vereinfachung auf weniger Zustände.

- Zwei austauschende Glukosemengen, drei verzögerte Wirkungen, zwei
  subkutane Insulinmengen, eine Insulinkonzentration und zwei
  Verdauungskompartimente. Ergänzt wird ein durch einen Filter erster Ordnung verzögerter
  Glukosesensor. Die unverrauschte Plasmaglukose wird getrennt bewertet.
- Einheitenprüfung der Quellen erforderlich. In der XML-Fassung der
  Gleichung 183 bei Pompa steht 0,161 mal Körpermasse. Verwendet wird
  0,0161 mmol pro kg und Minute wie bei Beneyto. Zusammen mit dem
  insulinunabhängigen Umsatz 0,0097 ergibt das beim 70-kg-Nominalmodell
  einen Nüchternzufluss nahe dem in Tabelle 3 von Pompa angegebenen
  Beispielwert. Für die Zufuhr ins Plasma gilt unmittelbar S2 / τS wie
  bei der Anfangsbedingung in Gleichung 190. Eine weitere Integration
  wie in der Druckform von Gleichung 180 wäre dimensionswidrig.
- Eigene Modellentscheidungen sind eine bei null begrenzte endogene
  Produktion, der Sensor und die folgenden Profilvariationen. Ein höherer
  Bedarf D erhöht die modellierte Insulinelimination auf D mal die
  Grundrate. Bei dauerhafter Änderung und D-facher Zufuhr stellt sich
  nüchtern dasselbe Gleichgewicht ein. Die Einschwingphase unterscheidet
  sich von TA‑01, wo die Konzentration am Eingang der Wirkungspfade
  skaliert wird.
- Ausgangsgleichgewicht für 120 mg/dl aus der stationären Stoffbilanz.
  Eingabe für den synthetischen Test aus der Gleichgewichtszufuhr mit
  vorgegebenem Profilfehler, auf den virtuellen Pumpenschritt gerundet.
  Nur für das Modell gilt als Näherung der Tagesmenge das 2,15-Fache
  der so eingegebenen täglichen Basismenge. Aus dieser Näherung werden
  Eingabewerte für Empfindlichkeit (1800 geteilt durch Tagesmenge) und
  Kohlenhydratverhältnis (450 geteilt durch Tagesmenge) berechnet, auf
  ganze Zahlen gerundet. Bei einem Eingriff gelten dieselben Skalierungen
  wie in TA‑01. Keine Parameterwahl nach dem erzielten Regelverhalten.

## Festgelegte Profile

Die acht Zeilen sind bewusst konstruierte technische Varianten. Sie
beschreiben weder einzelne Menschen noch eine repräsentative Verteilung.
Die drei Multiplikatoren beziehen sich auf die in Tabelle 1 bei Beneyto
genannten Grundwerte für Transport, Verbrauch und Produktion. Zeiten in
Minuten. Der Faktor in der letzten Spalte verändert nur das Startprofil.

| ID | kg | Transport | Verbrauch | Produktion | Insulin | Mahlzeit | Sensor | Profil |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 101 | 70 | 1 | 1 | 1 | 55 | 40 | 10 | 1 |
| 102 | 62 | 0,80 | 0,75 | 0,85 | 65 | 32 | 13 | 0,96 |
| 103 | 82 | 1,10 | 1,15 | 1,05 | 45 | 52 | 7 | 1,04 |
| 104 | 95 | 0,60 | 0,70 | 0,65 | 72 | 35 | 12 | 1,02 |
| 105 | 76 | 1,15 | 0,80 | 0,75 | 43 | 47 | 9 | 0,94 |
| 106 | 88 | 0,70 | 0,60 | 1,10 | 60 | 56 | 15 | 1,06 |
| 107 | 68 | 0,90 | 1,20 | 0,62 | 75 | 30 | 8 | 1 |
| 108 | 79 | 0,65 | 0,90 | 0,82 | 49 | 42 | 11 | 0,98 |

## Fallmatrix und Auswertung

- Je Profil die neuen Startwerte 8101 und 8102. Der erste beginnt für
  die acht Profile jeweils um 0, 3, 6, 9, 12, 15, 18 und 21 Uhr, der
  zweite um zwölf Stunden versetzt. Mahlzeitenzeiten bleiben an die
  Tagesuhr gebunden. Dazu Mahlzeiten im Tagesraster zyklisch verschieben,
  Sensorrauschen in zeitlicher Reihenfolge beibehalten. Die Uhr der
  Auswertung und die fünf möglichen Prüfungen laufen ab dem neuen Beginn.
- Dauerhafte Änderungen auf 1,25 und 0,75, eintägige Impulse in beiden
  Richtungen und unveränderter Bedarf. Jeweils festes Profil oder
  Standard-Prüfregel. 8 × 2 × 5 × 2 = 160 Verläufe pro Arm, je 16 Paare
  pro Vergleich innerhalb einer Kombination. Zwei Einlauftage und sechs
  Auswertungstage. Gleiche äußere Reize, Gerätegrenzen, Meldefehler und
  modellierte Rettungen wie in TA‑01. Keine dynamische Tagesmengenoption
  im Vergleichsarm.
- Dieselben 14 Prüfkriterien und ergänzenden Zielgrößen wie in
  [TA‑01](../PROTOCOL.md). Die Ergebnisse der Modellfamilien getrennt
  ausweisen. Alle ungünstigen Vergleiche beibehalten. Die Tageszeiten
  sind über die Kohorte verteilt. Einzelne Tageszeiten und Profile sind
  verknüpft, ein isolierter Effekt der Uhrzeit lässt sich weder daraus
  noch aus dem Vergleich zweier Modellfamilien ableiten.
- Prüfungen vor der Messung umfassen stationären Zustand, Richtung der
  beiden Störungen, Ausgleich nach langer Zeit mit passender virtueller
  Zufuhr, Massenbilanz, Verdauung und numerischen Vergleich mit einer
  separaten Python-Implementierung. Die Referenz verwendet einen
  adaptiven ODE-Löser. Maximal zulässige absolute Abweichung für
  Glukose an den Kontrollpunkten 0,01 mg/dl. Keine veränderte
  Sensorstreuung oder Nachkalibrierung anhand der geschlossenen Läufe.

## Ausführung

Der [zweite Modellbericht](../Model/HOVORKA.md) enthält die unabhängigen
Kontrollrechnungen. [TransferTrial.swift](../../Trio/Sources/APS/TrioAdapt/TransferTrial.swift)
erzeugt die Welt mit dem gemeinsamen Ablauf aus
[Trial.swift](../../Trio/Sources/APS/TrioAdapt/Trial.swift).
Ausschließlich Profilnummern 101 bis 108, beide angegebenen Startwerte
und die vereinbarten fünf Szenarien und zwei Prüfregeln sind zulässig.

```bash
Research/swift.sh test --filter TrioAdapt
Research/swift.sh build -c release --product trio-study
python3 Research/Study/replay_audit.py --sample-trio
python3 Research/Study/campaign.py transfer --arms adapt ablation --jobs 1 --output Research/.build/transfer
python3 Research/Study/campaign.py transfer --arms trio --jobs 3 --output Research/.build/transfer
```

Der zweite Lauf im selben Ordner muss dieselbe Release-Datei verwenden.
Für eine Prüfung der versionierten Zusammenfassungen nach Abschluss beider
Serien gelten die Kommandos

```bash
python3 Research/Study/analyze.py transfer --against ablation --output Research/.build/analysis
python3 Research/Study/analyze.py transfer --against trio --output Research/.build/analysis
```
