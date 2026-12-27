# TA‑13 reproduzieren

Die [Fragestellung und Maße](PAIRED_TIME.md) sind getrennt von
der technischen Ausführung festgelegt. Die Programme arbeiten
ausschließlich mit synthetischen Daten und verwenden keine
Verbindung zur App oder zu Geräten.

## Messungen aus vollständigen Rohdaten

Alle Befehle im Repository-Stamm. Die folgenden Beispiele
setzen frühere **abgeschlossene** Messreihen und die
zugehörigen lokalen Rohdaten voraus. Für einen einzelnen
Versuch nur dessen Gruppennamen einsetzen. Eine vollständige
Stufe ist auch vor Vorliegen der anderen Stufe überprüfbar.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 Research/Study/paired_runner.py primary transfer validation coordination offset
python3 Research/Study/paired_runner.py primary transfer validation coordination offset --stage trio
python3 Research/Study/paired_runner.py primary --stage dynamic
```

Ohne `--write` müssen die neuen Dateien vollständig mit den
gesicherten Dateien in `Research/Results/TA13/Measurements`
übereinstimmen. Zum erstmaligen Aufbau in einem neuen Messordner
`--write --output PFAD` anfügen. `--cache` erlaubt einen anderen
Rohdatenbestand mit derselben Verzeichnisstruktur wie
`Research/.build`. Es werden keine neuen Reglerläufe erzeugt.

Die Stufe `controllers` bezieht die ursprünglichen TA‑01-Arme
aus den Ordnern `confirm`, `transfer` und `validation`. Die
anderen Arme stammen aus den vierteiligen Exporten von TA‑10c.
Für TA‑11 werden sechs der acht Verfahren aus dem gesonderten
achtteiligen Export von `offset/predictors` verwendet. Bei
`trio` und `dynamic` dienen nur die bestätigten Originalverläufe
als Quelle. Die Prüfsumme jedes einzelnen CSV-Inhalts muss mit
der jeweiligen früheren Studie übereinstimmen. Weder die
Dateinamen noch die Zugehörigkeit zu einem Archiv genügen.

## Dateien je Gruppe und Stufe

Die Basis ist die Kombination aus Verfahren, virtuellem Modell
und Startwert mit zehn Verläufen. Die Zeitwerte in den folgenden
Dateien sind Fünf-Minuten-Schritte. Leere Zeitangaben stehen für
nicht beobachtete Ereignisse. Eine Dauer von null hat eine andere
Bedeutung und darf nicht anstelle eines leeren Werts eingesetzt werden.

| Datei | Zeilen pro Kombination | Bedeutung |
|---|---:|---|
| `*-sources.csv` | 10 | einzelne Kurven- und Reizprüfsummen, zusätzlich Signatur der identischen äußeren Reize ohne Bedarfssprung und der Einlaufphase |
| `*-forks.csv` | 4 | Puls gegen dauerhaften Wechsel, gemeinsame Vorgeschichte, erste ungleiche Beobachtung und Ausgaben ab Pulsende, je Richtung und Prüfregel |
| `*-reviews.csv` | 2 | tägliche gegen feste Regel beim Puls, erste Prüfung und nächste Änderung nach Versuchstagen sowie Zähler bis zur zweiten Prüfung |
| `*-factors.csv` | 4 | Faktorzeiten bezogen auf den vorherigen Median und auf die ungestörte Parallelwelt |
| `*-distances.csv` | 24 | drei Distanzmaßstäbe für CGM und Modellglukose bei zwei Richtungen und zwei Dauern, nach Pulsende relativ zum Rückkehrzeitpunkt |
| `*-blocks.csv` | 96 | 24 Blöcke von jeweils sechs Stunden für vier Störungen, absolute Zähler beider Welten und Abstände |
| `*.json` | eine Datei je Stufe | Versionen der Prüfer, Quell- und Tabellenidentität, Zeilenzahlen und Ausgabeprüfsummen |

## Prüfung der gesicherten Messreihen

`paired_evidence.evidence(plan, stage)` verlangt die vollständigen
früheren Ergebniszahlen, die richtige Reihenfolge aller Gruppen
und die zugehörigen Quell-, Rohdaten- und Tabellenprüfsummen.
Die Prüfung benötigt dazu keine lokalen Kurvenarchive. Sie
vergleicht auch die täglichen Sensorzähler, die absoluten
Plasmawerte über sechs Tage und die Summe der Rettungen mit
den früheren Experimenten. Aus den veröffentlichten Tageswerten
berechnet sie die fünf Profilentscheidungen des Pulsszenarios
unabhängig nach. Die Sperrfrist von zwei Tagen bleibt wirksam.
Die Grenze von drei Schritten je Richtung kann bei fünf
Terminen nie überschritten werden.

Zur Auswertung der gleitenden Zeitfenster prüft dieses Programm
die Konsistenz zwischen den einzelnen Maßstäben und den
unabhängig aufsummierten Abständen in den Sechsstundenblöcken.
Die vollständige Nachrechnung einzelner Fenster und der
inhaltliche Vergleich der bytegleichen Vorgeschichte benötigen
weiterhin die oben beschriebenen Rohdateien.

## Zusammenfassungen

`paired_tables.py` beschreibt jedes Verfahren separat. Die
Zeitangaben bleiben in Fünf-Minuten-Schritten, auch bei
Mittelwerten. Die Spalten `by24`, `by48` usw. zählen Ereignisse
bis zur jeweiligen Stunde. Die Zeitpunkte für die erste
Abweichung tragen die Einheit im Namen, z. B. `by15min` für
alle Fälle mit einer ersten Abweichung binnen 15 Minuten.
Die Medianwerte beziehen sich nur auf beobachtete Ereignisse.
Die begrenzten Mittelwerte beziehen alle Fälle ein.
`responses_and_return` zählt beide Ereignisse im selben Fall.

In den Tabellen mit absoluten Werten und Zeitblöcken sind
`tir`, `tbr70` und `tbr54` Prozentanteile. `rescues` ist die
Anzahl simulierter Rettungen **über alle Fälle**. Die
Distanzspalten verwenden mg/dl. `difference` bezeichnet den
Mittelwert aus gestörter minus ungestörter Welt.
Bei Eingriffen bedeuten `delta` tägliche minus feste Regel,
`next_down_3` z. B. als nächste Änderung eine Absenkung nach
drei Tagen. Die Zeilen für geänderte, unveränderte und nach
Richtung aufgeteilte Fälle enthalten nebeneinander die gesamte
Zahl `pairs` und die jeweilige Untergruppe `cases`. In leeren
Untergruppen werden keine Ergebniswerte berechnet.

## Vollständige Tabellen ohne lokale Rohdaten prüfen

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 Research/Study/paired_analysis.py primary transfer validation coordination offset
python3 Research/Study/paired_analysis.py primary transfer validation coordination offset --stage trio
python3 Research/Study/paired_analysis.py primary --stage dynamic
```

Jede Zeile prüft nur vollständige Stufen. Bis zum Abschluss aller
Gruppen den jeweiligen Einzelversuch angeben. Mit
`--write --output PFAD` lassen sich die Dateien in einen neuen
Ordner schreiben. Die Eingaben wählt `--source PFAD` aus.

Die Vergleiche unter `Analysis` setzen die in
[PAIRED_TIME.md](PAIRED_TIME.md) bestimmten Maßstäbe um. Die
ursprüngliche Fragestellung bleibt die Gegenüberstellung von
TA‑01 mit Trio. Dazu kommen die vorab bestimmten Ergänzungen.
Die Vergleiche der prädiktiven Regeln untereinander sind
explorativ und dienen zum Verständnis der Einzelkomponenten.
Bei `trio` werden alle verfügbaren Verfahren direkt mit dem
Original verglichen. Die separate Stufe `dynamic` enthält TA‑01
gegen die beiden dynamischen Varianten.

- In `*-effects.csv` ist die Differenz immer links minus rechts.
  Die 10.000 Ziehungen mit Zurücklegen erfolgen gemeinsam für
  alle Startwerte eines Profils. 2,5. und 97,5. Perzentil der
  Differenzmittelwerte sind beschreibend. Keine Korrektur für
  Mehrfachvergleiche und keine klinische Verallgemeinerung.
- Die Messgröße `restricted_h` verwendet Stunden. Ereignisse
  wie `censored` sind Anteile von 0 bis 1. `violation_pct` ist
  der Prozentanteil verletzter Fenster. Bei Glukosezonen ist
  die Einheit Prozent bzw. Prozentpunkte. Für Rettungen und
  Profiländerungen verwenden die Vergleiche **Mittel pro Fall**.
  Die Einzeltabellen enthalten weiterhin Summen.
- Bei `daily / first_post_vs_fixed` wird für jedes Verfahren
  zuerst die Differenz zwischen täglicher und fester Regel nach
  Pulsende gebildet. Verglichen werden diese Differenzen über
  **alle** Fälle. Die Untergruppe mit tatsächlich geänderter
  Einstellung kann je Verfahren anders zusammengesetzt sein.
- `*-losses.csv` zeigt, wie häufig eine frühere dauerhafte
  Annäherung an die jeweils ungestörte Kurve mit weniger
  Zielzeit, mehr Tiefs oder mehr Rettungen als beim anderen
  Verfahren einhergeht. `earlier` vergleicht streng die beiden
  **begrenzten** Zeiten. `smaller` vergleicht den mittleren
  absoluten Abstand. `resolved` zählt alle erreichten Endfenster
  einschließlich nie verletzter Reihen. Für alle drei gelten
  dieselben Einzelfälle, bei denen ein schlechterer Messwert
  genügt. Die Zeitfenster entsprechen bei dauerhaftem Wechsel
  sechs Tagen und bei Pulsen den fünf Tagen nach Rückkehr.
