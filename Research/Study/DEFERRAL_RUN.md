# TA‑14 reproduzieren

[Fragestellung und Design](DEFERRAL.md) ·
[Vergleiche und Zählregeln](DEFERRAL_EVALUATION.md) ·
[Ergebnisse](../Results/TA14/README.md)

## Herkunft und Zugriffsgrenzen

Das Programm für die erste Messung stammt von
`905ff6dbd8e823ebd4f1ebbaa832c4f7342f005b`. Swift 6.2.3 auf
Linux x86_64, Release-Produkt `trio-study`, SHA-256 des
verwendeten Exemplars
`e412625445f2edec028a727b17fea18a8d9aa084af1a4d2376d92cc930e18b18`.
Ein Neubau kann etwa durch andere Pfade eine abweichende
Binärprüfsumme ergeben. In diesem Fall einen eigenen Messordner
mit `--work` und einen eigenen Ergebnisordner mit `--folder`
nutzen und die Ausgabe vergleichen. Keine alten Manifeste ändern.

In diesem Programm enthält die Auswahl keine Koeffizienten.
`defer test` und `defer repeat` werden vor Erzeugung eines
Szenarios abgewiesen. Die ersten drei Befehle akzeptieren nur
vorab definierte Modell- und Startnummern. Sie simulieren
die beiden unabhängigen Verläufe `daily` und `first` je
Verfahren und erzeugen je einen vollständigen Bericht. Keine
Nutzerwerte, Pumpenbefehle oder fremde CSV-Datei werden
als Eingabe akzeptiert.

## Erste Messungen

Paket an diesem Programmstand bauen und ausführbare Datei
unter `Research/.build/deferral-setup/trio-study` aufbewahren.
Sie wird mit dem späteren Auswertungsstand aufgerufen.
Für alle Vergleiche wird die Zeitzone Europe/Berlin verwendet.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -m unittest discover -s Research/Study -p 'test_deferral*.py'
python3 Research/Study/deferral_runner.py pilot --write
python3 Research/Study/deferral_archive.py pilot
python3 Research/Study/deferral_runner.py fit select --write
python3 Research/Study/deferral_archive.py fit select
```

Der Zusatz `--probe` prüft nur die erste Aufgabe ohne Archivierung
in den Ergebnissen. `--cache-only` wiederholt alle Rohdatenprüfungen
des jeweiligen Laufs ohne neue Simulation. In einem bereits mit
Messungen belegten Verzeichnis sind ausschließlich Aufrufe mit
identischer Programm- und Eingabeversion zulässig. Dateien
unter `Research/.build` gehören nicht ins Repository.

## Prüfschritte und Tabellen

- `deferral_runner.py` liest aus dem Studienprogramm nur die
  bekannten zwei beziehungsweise vier vollständigen Abläufe pro
  Verfahren. Die Binärdatei, die eigenen Mess- und Prüfroutinen,
  die Entscheidungen und mehrere gemeinsame Eingaben sind durch
  Prüfsummen gebunden. Die Exportfunktion muss mit der früheren
  Funktion für die Originalstudien übereinstimmen.
- `deferral_check.py` erzeugt die exogenen Modellreize für
  die neuen Serien in Python erneut. Geprüft werden unter anderem
  Mahlzeitenrotation, Rauschen, Lücken, Verlauf der verborgenen
  Störung, Gerätequittung im Modell und simulierte Rettungen.
  Die Tagesprüfung wird getrennt von der Vorausentscheidung
  nachgerechnet. Das Protokoll enthält fünf Prüfgelegenheiten.
- Je Gruppe enthält `Measurements/<Gruppe>.csv` eine Zeile pro
  vollständiger Kurve. `opportunity` ist der erste geeignete
  Tag von eins bis vier oder null. `deferred` steht für die
  tatsächlich ausgelassene Gelegenheit, auch wenn am Tagesende
  keine Änderung anstand. `directions` enthält fünf Zeichen,
  null für keine Änderung, eins für mögliche Absenkung, zwei für
  mögliche Erhöhung und drei für beides. `offered` und `executed`
  sind Fünf-Bit-Masken mit Tag eins an der niedrigsten Stelle.
- `potential` bezeichnet den vollständigen Tag im jeweils eigenen
  Modellzustand, `actual` das tatsächliche Prüfergebnis. Die
  Zeichen stehen für Erhöhung (+), Absenkung (d), stabil (s),
  ungenügende Messabdeckung (i), gesperrt (b), an der Grenze (l)
  oder ausgelassen (−, ASCII-Minus in der Datei). x1 bis x15
  gibt es nur bei einer Gelegenheit. Das Modell liefert einen
  Score ausschließlich im späteren erlernten Zweig.
- Alle Glukosezähler beziehen sich auf Fünf-Minuten-Felder.
  `outside` ist die Zahl **außerhalb** von 70–180 mg/dl.
  Für die Zielzeit gilt 100 × (1 − outside / observed).
  Die Felder `next_…` beziehen sich auf die ersten 24 Stunden
  ab dem betrachteten Termin, unabhängig von seiner Ausführung.
  Bei einer Messlücke bleiben die unbeobachteten Felder aus
  dem CGM-Nenner heraus. Für Modellplasma zählen alle Takte.
- Die volle numerische Prüfsumme neutralisiert ausschließlich
  die fünf Prüfvermerke. Die Prüfung des gemeinsamen Anfangs
  endet unmittelbar vor der betreffenden Ausführung, ohne
  Gelegenheit erst am Kurvenende. Die Datei mit Endung
  `-links.csv` verbindet die Kurven mit den vollständigen
  Protokollen und den Ausgangsprofilen. `deferral_archive.py`
  prüft aus dem Repository erneut Vollständigkeit, Zuordnung,
  verfügbare Merkmale, Verzweigungen und Zähler. Nur mit den
  lokalen Rohdaten lassen sich die Einzelpunkte wieder abgleichen.

## Gewichte und Auslöseschwelle

```sh
python3 Research/Study/deferral_fit.py --write
python3 Research/Study/deferral_fit.py
```

Der erste Aufruf darf nur nach beiden vollständigen Messreihen
erfolgen. Der zweite vergleicht nach erneuter Berechnung alle
Ergebnisse und die erzeugte Quelldatei. Die Routine liest weder
Pilotdaten noch reservierte Testdaten oder frühere Ergebnisgruppen
ein. Die strikte Bestandsprüfung wäre auch dann erforderlich,
wenn alle Gewichte null wären.

`Selection/fit-labels.csv` und `select-labels.csv` führen jede
Aufgabe auf. Ein fehlendes Ziel bedeutet keine Gelegenheit.
`coefficients.csv` enthält die exakten Brüche und die gerundeten
Gewichte. `domains.csv` zerlegt jede Kandidatenregel und beide
Kontrollen in sechs Gruppen. In den Spalten mit Endung `_pp`
sind Zunahmen von Zeiten außerhalb oder unterhalb der Grenzwerte
positiv. `candidates.csv` enthält die Zählungen der tatsächlich
aufgeschobenen Änderungen je Modellfamilie und die fünf
Vergleichswerte. `choice.json` enthält zusätzlich die ganzzahligen
Normalgleichungen, die rationale Lösung und die exakten Brüche
der Auswahlrechnung. Die Auswahl erfolgt vor der Dezimalanzeige.

Nur die ganzzahligen Gewichte und die eine Grenzprüfung gehen
in die Entscheidung ein. Positionsnummer und ausreichende
Stützung kennzeichnen die Auswahl. Daten und erzeugten Quelltext
gemeinsam sichern, **vor** dem Erstellen der Testversion und
dem Öffnen der reservierten Messung.

## Gegenrechnung vor der Öffnung des Tests

```sh
python3 Research/Study/deferral_verify.py --write
python3 Research/Study/deferral_verify.py
```

Der zweite Rechenweg liest die beiden vollständigen Eingabetabellen
paarweise erneut. Er leitet die Zielgrößen aus den tatsächlichen
Prüfvermerken und den Zählern ab. Die Prüfung nutzt ein rechteckiges
Ausgleichsproblem mit 14 zusätzlichen Zeilen der Höhe 200 zur
Darstellung der Ridge-Strafe von 40.000. Die zulässige numerische
Abweichung gegenüber der exakten Lösung beträgt 10⁻¹⁰ je Gewicht.
Die Entscheidung fällt weiterhin anhand der gerundeten exakten
Lösung. Die Schwellen werden durch Partition der Trainingswerte
erneut ermittelt. Beide Nenner der CGM-Zeiten (1.728 und 1.440)
werden auf das kleinste gemeinsame Vielfache 8.640 abgebildet.
Die Zähler für alle acht Optionen, die exakten fünf Zielgrößen,
Stützung und ausgewählte Schwelle müssen übereinstimmen.

## Reservierte Messung und Schlussauswertung

Erst mit einem neuen Release **nach** Sicherung des ausgewählten
Quelltexts und seiner Gegenprüfung. Die neue Datei gehört unter
`Research/.build/deferral-selected/trio-study`.
Hier aus einem Git-Archiv des gesicherten Stands
`f5d3dd7e0552a2171c7a0f4853a7469de6c09b14` mit Swift 6.2.3 auf
Linux x86_64 gebaut. Die verwendete Datei hat die SHA-256
`df48d171028e482e56420ad98c72473291b3a247e96fbc346b3ab174b8012576`.
Vor dem ersten Aufruf hat `Research/Support/check_study_commands.py`
56 unzulässige Eingaben ohne Ausgabe von Messreihen abgewiesen.

```bash
python3 Research/Study/deferral_runner.py test --write
python3 Research/Study/deferral_archive.py test
python3 Research/Study/deferral_analysis.py test --write
python3 Research/Study/deferral_analysis.py test
for group in primary transfer validation coordination offset; do
  python3 Research/Study/deferral_runner.py "$group" --write
  python3 Research/Study/deferral_archive.py "$group"
  python3 Research/Study/deferral_analysis.py "$group" --write
  python3 Research/Study/deferral_analysis.py "$group"
done
```

Der zweite Satz Anforderungen betrifft die **jeweils vollständige**
Originalserie. Hier beispielhaft für die Hauptgruppe.

```bash
python3 Research/Study/deferral_analysis.py primary --trio --write
python3 Research/Study/deferral_analysis.py primary --trio
```

Die Auswertung der Wiederholungen setzt die archivierten
Terminpläne von TA‑12 voraus. Alle 25 Zähler pro Terminplan, die
tatsächlichen Änderungen und die Prüfsumme des täglichen Ablaufs
müssen bei der erneuten Berechnung übereinstimmen. In
`Analysis` enthalten die Dateien mit `-pairs` Einzelunterschiede,
`-summary` die Gruppen und `-profiles` die nach Profil getrennten
Hauptvergleiche. Der jeweilige neue Ablauf steht in `after`.
`next_delta` ist **nur** für wirklich aufgeschobene Gelegenheiten
definiert, ausgehend von der sonst gleichen Prüfmethode. Die
Gesamtwirkung gegenüber Trio besitzt kein derartiges Gegenpaar
und wird separat ausgewiesen. Nicht berechenbare Felder bleiben
leer. Alle Gruppenregeln werden vor der Dezimalrundung geprüft.
