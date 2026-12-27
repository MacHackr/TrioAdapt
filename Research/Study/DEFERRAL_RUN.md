# TA‑14 reproduzieren

[Fragestellung, Design und Auswertung](DEFERRAL.md) ·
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
