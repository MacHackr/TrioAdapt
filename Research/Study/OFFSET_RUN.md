# TA‑11 reproduzieren

Die Festlegung steht in [OFFSET.md](OFFSET.md). Die vier Profile
werden ausschließlich anhand des dort angegebenen Stichprobenplans
erzeugt, **erst nach** der überprüften und gesicherten Auswahl
[TA‑10b](REGIME_FEEDBACK.md). Weder die Simulation noch die
Auswertung lesen Therapieeinstellungen oder Messdaten eines Menschen.

## Bereits veröffentlichte Zahlen überprüfen

Ab dem Vorliegen der zugehörigen vollständigen Dateien im Ordner
`Research/Results/TA11` im Projektstamm ausführen. Für den ersten
Befehl genügen die acht prädiktiven Arme. Der zweite erfordert
zusätzlich die 80 ursprünglichen Trio-Verläufe und ihre Prüfbelege.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 Research/Study/offset_analysis.py
python3 Research/Study/offset_analysis.py --trio
```

Die Programme erzeugen die Berichte im Arbeitsspeicher und
vergleichen sie mit den archivierten Bytes. Dies prüft die
Zähler, Paarungen, Zeitfenster und Auswertung, ersetzt aber keine
Neuberechnung der physiologischen und regulatorischen Zustände.

| Datei in `Comparisons` | Einheit |
|---|---|
| `*-summary.csv` | je Paarung und Ausgangslage Anzahl erfüllter Bedingungen der 14 vorgegebenen Vergleiche und Zahl der 12 zusätzlichen Warnsignale |
| `*-details.json` | Einzelbedingungen, Reaktionszeiten, Nichterkennung und Rückkehr nach vorherigem Treffer |
| `*-effects.csv` | Mittel links minus rechts, Unsicherheit und Einzelverluste, auch erster voller Tag nach einem Puls |
| `*-enumeration.csv` | alle 256 Ziehungen auf Ebene der Profile, Intervallgrenzen auch als Bruch |
| `*-losses.csv` | einzelne ungünstigere Paarungen und Ereigniszahlen nach Vergleich und Aufgabe |
| `*-events.csv` | je Verlauf tatsächlich simulierte Prüfungen, Auslöser, Sperren, Änderungen, Rettungen und ausgefallene Messzeitpunkte |
| `*-condition.csv` | derselbe Regler und dasselbe Modell, höhere minus niedrigere Startbedingung sowie separat niedrigere und höhere minus neutrale Startbedingung |
| `profiles.csv` | nominale und tatsächliche Startabweichung nach Rundung je virtuellem Eingang |
| `errors.csv` | mittlerer Fehler mit Vorzeichen, mittlerer absoluter Fehler, Wurzel des mittleren quadratischen Fehlers und größter absoluter Fehler der drei logarithmischen Größen |

`controllers` enthält 6 Verfahrensvergleiche in 4 Gruppen.
`trio` enthält 5 Verfahrensvergleiche in 3 Gruppen. Der neutrale
Eingang 9300 hat keinen Trio-Arm. Die Kombination `offset`
verwendet 8 Paare je Szenario und Prüfregel mit **4** unabhängigen
Profilen. `offset-low`, `offset-high` und `offset-neutral`
umfassen jeweils 4 Paare. Die beiden Grenzen der Perzentilintervalle
sind deskriptiv. Es gibt keine Korrektur für Mehrfachvergleiche.

## Ursprüngliche Messung nach erneuter Kompilierung prüfen

Mit dem gesicherten Quellstand und den im Ergebnisbeleg genannten
Werkzeugen arbeiten. Ein Build auf einer anderen Maschine kann eine
andere Binärprüfsumme ergeben. In diesem Fall einen getrennten
Export des gesicherten Quellstands ohne Branchwechsel verwenden.
Die archivierten Ergebnisse und Binäridentitäten beibehalten. Die lokalen
Einzelfall-Archive von TA‑01 und TA‑04 sind für die technische
Kontrolle nötig. Siehe [PREFIX.md](PREFIX.md). Git muss die
Quellstände der Kontrollläufe und der unveränderten Basis kennen.

1. `python3 Research/Study/regime_freeze.py` und
   `python3 Research/Model/offset_design.py` prüfen die festgelegten
   Verfahren und die vier Parametersätze. Die vorgesehene separate
   Kopie des Swift-Programms liegt in
   `Research/.build/regime-reference/trio-study`.
2. `python3 Research/Study/offset_runner.py --probe` prüft die
   acht Arme eines Falls. Danach `python3 Research/Study/offset_runner.py`
   ohne Einschränkung ausführen. Mit `--cache-only` liest es
   ausschließlich bereits vollständige Rohdaten.
3. `python3 Research/Study/offset_original.py controls --revision "$REVISION" --digest "$SHA256"`
   verwendet den vollständigen Git-Hash des Release-Quellstands
   und die SHA-256-Prüfsumme der dazugehörigen Programmdatei.
   Die 20 historischen Einzelkontrollen müssen vollständig
   übereinstimmen. Auch die 73 algorithmischen Dateien werden
   gegen das Git-Archiv geprüft.
4. `python3 Research/Study/offset_original.py run` berechnet die
   acht Stapel. Erst nach einem vollständigen Stapel mit
   `python3 Research/Study/offset_original.py spots` die zusätzlichen
   zwei Kontrollen berechnen. `check` sichert nur vollständig
   vorliegende Profile in der vorgegebenen Reihenfolge.
   `finish` prüft sämtliche Zustandsfolgen, die beiden Stichproben
   und alle vier Profilpaare erneut und erzeugt die endgültige
   Tabelle. Die Auswertung ignoriert Teilergebnisse.
5. Beim erstmaligen Speichern der prädiktiven Messreihe und der
   beiden vollständigen Auswertungen ist jeweils `--write`
   erforderlich. Der direkte Originalversuch schreibt die
   Prüfbelege nur nach Bestehen seiner Kontrollen. Vergleiche
   anschließend alle Dateien nochmals ohne Schreiboption.
