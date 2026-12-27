# TA‑01 · Rechenweg für Störungen und alternative Prüfschwellen

[Voraussetzungen und direkte Kontrollfälle](SENSITIVITY_EXECUTION.md)

Diese Befehle gelten ausschließlich für die Originalreferenz in
`stress` und `settings`. Die Hauptgruppe und `model` bleiben
Einzelfallmessungen. Die früheren Messungen der lernenden Regler
und ihre Auswertungsprogramme werden unverändert eingelesen.

## Versionen

- Direkte Referenz von `40664087d1d816cb9a429cbafd20d9551df3af57`
  unter `Research/.build/pilot-v4/trio-study` mit der im
  Versuchsplan genannten Prüfsumme.
- Die frühere Einzelserie 003/4101 muss im Originalordner
  `Research/.build/confirm` vollständig vorliegen. Zusätzlich
  die früheren `adapt`- und `ablation`-Tabellen für beide neuen
  Gruppen und die unberührte Baseline als Git-Objekt.
- Referenz für die gemeinsame Berechnung als Linux-Release aus
  der vollständigen Momentaufnahme `7c408bf463f7cc1ee4555cd7ea96012b1351b482`.
  SHA-256 der konkret verwendeten Datei
  `a22fc1182bbe6bd38d1f5bd98ad561b72018ccbb30436008b9c5cfb2666ea180`.
  Der gesamte Quellcode für den Algorithmus wird vor der
  ersten Gegenprobe mit einem Archiv von v1.1.0 abgeglichen.
  Der seit TA‑02 optional vorhandene Eingang ist im
  Originalverfahren leer. `sensitivity_batch.bridge()` prüft
  nach Einsetzen dieser Bedingung Quellgleichheit mit 40664087d.
- Die Programme binden ihre gemeinsamen Quelldateien an die
  dokumentierten Git-Stände. Ein neuer lokaler Release kann
  insbesondere durch den Pfad eine andere Prüfsumme erhalten.
  Für einen eigenständigen Nachbau getrennte Arbeits- und
  Ergebnisordner in einer frischen Kopie verwenden. Keine
  historischen Manifeste ändern.

## Einzelläufe und gemeinsame Kontrollrechnung

Mit verfügbarer Swift-6.2-Werkzeugkette und den Linux-Hilfen
des Projekts. Das Beispiel verwendet ein neues Verzeichnis.
Bei einer Fortsetzung die jeweilige vorhandene Datei verwenden.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
rev=7c408bf463f7cc1ee4555cd7ea96012b1351b482
base=Research/.build/sensitivity-build
mkdir -p "$base/snapshot"
git archive "$rev" AlgorithmPackage Trio/Sources TrioTests GlucoseSmoothing | tar -xf - -C "$base/snapshot"
TRIO_PACKAGE="$PWD/$base/snapshot/AlgorithmPackage" Research/swift.sh build -c release --product trio-study
cp "$base/snapshot/AlgorithmPackage/.build/release/trio-study" "$base/trio-study"
sha256sum "$base/trio-study"

python3 Research/Study/sensitivity_direct.py settings stress --build --jobs 2
python3 Research/Study/sensitivity_batch.py primary --revision "$rev" \
  --digest a22fc1182bbe6bd38d1f5bd98ad561b72018ccbb30436008b9c5cfb2666ea180 --write
python3 Research/Study/sensitivity_batch.py primary
```

Der direkte Kontrolllauf und die erneute Berechnung der zehn
früheren Originalkurven können gleichzeitig erfolgen. Erst nach
Bestätigung der zehn früheren Kurven ist die neue Rechnung einer
Kontrollgruppe möglich. Mit `--first-only` kann diese Gruppe
bereits vor Abschluss der direkten Gegenproben berechnet werden.
Dabei wird die Serie nicht freigegeben. Für `--write` müssen
sämtliche direkten Dateien der jeweiligen Gruppe bytegenau passen.

## Gesonderte Messordner

```bash
python3 Research/Study/sensitivity_batch.py settings --write
python3 Research/Study/sensitivity_batch.py stress --write
python3 Research/Study/sensitivity_series.py settings run
python3 Research/Study/sensitivity_series.py stress run --jobs 5
```

Unter `Research/.build/sensitivity-reference/<Gruppe>` liegt
pro Arm, Profil, Startwert, Szenario und Prüfung die vollständige
Einzelkurve. Pro Kombination von Profil und Startwert muss die
Aufteilung jedes der 2.304 Takte in gleiche Vorgeschichten vorliegen.
Ein fehlerhafter oder unvollständiger Satz zählt nicht. Ein
wiederholter Aufruf prüft die vorhandenen Dateien und berechnet
fehlende Gruppen nach. Der Schalter `--subjects` dient der
Aufteilung in disjunkte Profile. Nie zwei schreibende Aufrufe
auf demselben Profil gleichzeitig ausführen.

Nach dem Start der zugehörigen Hauptrechnung folgen die
zusätzlichen Direktproben. Sie dürfen parallel zur restlichen
Serie in eigenen Messordnern entstehen. `check` prüft vollständige
aufeinanderfolgende Profile ab 003 und erzeugt eine vorläufige
Ergebnistabelle. `finish` verlangt alle acht und überprüft die
späteren Kontrollfälle vor Freigabe. Die gewöhnlichen Prüfer für
Einzelläufe werden für diese beiden Serien nicht eingesetzt.

```bash
for plan in settings stress; do
  python3 Research/Study/sensitivity_direct.py "$plan" --late --build
  python3 Research/Study/sensitivity_series.py "$plan" check
  python3 Research/Study/sensitivity_series.py "$plan" finish
done
python3 Research/Study/app_data.py --plan stress --write
python3 Research/Study/app_data.py --plan stress
```

Die endgültigen CSV-Dateien besitzen das bekannte TA‑01-Schema
für `analyze.py`. Das iPhone prüft für den Störfall die eigene
Archivversion, für die Hauptstudie weiterhin 40664087d.

## TA‑10c späterer Vergleich bei Störfällen

```bash
python3 Research/Study/sensitivity_reports.py --write
python3 Research/Study/sensitivity_reports.py
python3 Research/Study/regime_contrasts.py stress --trio
```

Das unveränderte TA‑10c-Auswertungsprogramm erwartet bei Eingabe
eines Rohdatenverzeichnisses die Störfälle unter einem älteren
Unterordnernamen. Der kleine Aufrufer übergibt eine temporäre
Verzeichnisansicht für die neue Gruppe, prüft die Herkunft und
gleicht sämtliche Berichte erneut mit der gesicherten Tabelle ab.
Er schreibt nichts in den Ordner der Hauptstudie. Die abschließende
Prüfung aus dem Repository benötigt keine temporäre Ansicht.
