# TA‑21 · Drei gekoppelte Versuchsreihen reproduzieren

[Verfahren](POOLING.md) · [Vorabplan](POOLING_EVALUATION.md)

Jeder Eintrag besteht aus drei eigenen geschlossenen Modellläufen.
Die Reihenfolge ist `adapt`, `pool`, `equal`. Jeder Lauf umfasst
2.304 Fünf-Minuten-Schritte einschließlich der 48 Stunden vor dem
Ereignis. Die Stundenprüfung umfasst auch diese Einlaufzeit. Die
Glukosekennzahlen beziehen sich wie bisher auf die sechs Folgetage.
Beim gleich gewichteten Arm lernen die fünf Einzelmodelle weiter,
soweit sie eine Zustandsänderung vorsehen. Fest sind nur die
Mischgewichte von je einem Fünftel.

## Festgelegten Stand bauen

Aus dem Wurzelverzeichnis mit Swift 6.2.3 unter Linux,
Python 3.12.14 und NumPy 2.3.5. Build-Verzeichnisse außerhalb
des Git-Index verwenden. Bestehende Ordner nur mit demselben
Programm fortsetzen.

```bash
set -eu
rev=3342fc7388107bf405da5ae18ee592c8a9166b61
mkdir -p Research/.build/pool-release
dest=$(realpath Research/.build/pool-release)
src=$(mktemp -d)
git archive "$rev" AlgorithmPackage Trio/Sources TrioTests/TrioAdaptTests \
    TrioTests/OpenAPSSwiftTests Research/swift.sh Research/Support | tar -xf - -C "$src"
(
    cd "$src"
    SWIFT_JOBS=2 Research/swift.sh build -c release --product trio-pool
    cp AlgorithmPackage/.build/release/trio-pool "$dest/trio-pool"
    echo "$rev" > "$dest/revision"
)
export OPENBLAS_NUM_THREADS=1
python3 -m unittest discover -s Research/Study -p 'test_pool_*.py'
```

Der lokale Binärhash kann von Pfad und Werkzeugkette abhängen.
In einem eigenen Ausgabeordner erzeugen und zuerst die Messdateien
vergleichen. Die Programme akzeptieren ausschließlich die
vorab benannten synthetischen Fälle.

```bash
for p in pilot freshS freshH primary transfer
do
    python3 Research/Study/pool_runner.py "$p" --write --output Research/.build/pool-copy
    python3 Research/Study/pool_runner.py "$p" --cache-only --output Research/.build/pool-copy
    python3 Research/Study/pool_runner.py "$p" --verify --output Research/.build/pool-copy
done
```

## Prüfung aus der veröffentlichten Kopie

```bash
python3 Research/Study/pool_runner.py pilot --verify
```

Für die übrigen Pläne jeweils den Namen einsetzen. Diese Prüfung
benötigt weder ein Swift-Programm noch einen lokalen Simulationscache.

- `*-measurements.csv` enthält dieselben vollständigen Kennzahlen und
  Prüfsummen wie TA‑01. Beide Einstellungsregeln, alle drei Arme und
  alle fünf Ereignisse müssen für jeden Versuchsfall vorhanden sein.
  Für unveränderte frühere Fälle muss die komplette Ausgabedatei des
  ersten Entwurfs übereinstimmen, einschließlich jeder Entscheidung.
- `*-hours.csv.gz` enthält die fünf vor Beginn jeder Stunde abgegebenen
  Vorhersagen, Zielwert, Gewicht, beide Mischungen und Schranke.
  `step` bezeichnet den **Abschluss** der Stunde. `block` beginnt
  nach jeder Unterbrechung wieder bei 0. Die Abschnittsnummer kann
  springen, wenn ein Abschnitt nie eine vollständige Stunde erreicht.
- `*-audit.csv` lässt sich allein aus den Stunden wiederherstellen.
  `uniform` misst die gleich gewichtete Vorhersage auf denselben
  Eingängen. `bestPath` schließt die Kosten für Anfangsmasse und
  Wechsel ein. Die Mittelwerte `avg_*` verwenden die vorab gültigen
  Gewichte. `leaderChanges` zählt den Wechsel des Modells mit dem
  größten Gewicht innerhalb eines Abschnitts, bei Gleichstand gilt
  die Reihenfolge der fünf Spalten.
- Das Manifest enthält Prüfsummen der Mess- und Prüfprogramme,
  der Fallmatrix, der Referenzmessungen und der Ausgaben.
  Bei einer lokalen Rohdatenprüfung werden zusätzlich die Sensoruhr,
  die gemessene Änderung, die Gewichtsfaktoren, die jeweils nächste
  abgegebene Vorhersage sowie das
  begrenzte Signal mit der Swift-Ausführung abgeglichen.

Die Pilotgruppe ist eine technische Kontrolle. Sie wird nicht
mit den neuen Reizfolgen und den explorativen Wiederholungen
zusammengefasst.

## Paarvergleiche

```bash
for p in freshS freshH primary transfer
do
    python3 Research/Study/pool_analysis.py "$p"
done
for p in primary transfer
do
    python3 Research/Study/pool_analysis.py "$p" --trio
done
```

Jeder Befehl überprüft zuerst die Stunden und die Vergleichsfälle.
Beim Erstellen der ursprünglichen Ausgaben wurde zusätzlich
`--write` verwendet. Dieselben Analyseeinstellungen gelten
für alle vier Gruppen. Die Messwerte `d2_*` der eintägigen
Änderungen beziehen sich auf die ersten 24 Stunden nach Ende
der Störung. Für die beiden früheren Gruppen ist die vollständige
Gleichheit mit dem bestehenden TA‑01-Auswerter erforderlich.
Die technische Pilotreihe hat keinen Wirksamkeitsvergleich.

In `*-agreement.csv` bedeutet `lowerLoss` eine streng kleinere
Verlustsumme als mit gleich gewichteten Vorhersagen auf exakt
demselben Strom des aktiven Reglers. `anyWorse` bezeichnet
mindestens einen ungünstigeren Sensoranteil in diesem Verlauf
gegenüber dem **separaten** geschlossenen Versuch mit festen
Mischgewichten. Die Schnittmenge steht in `lowerLossAndWorse`.
Die Spalte `lowerLossAndFewerWithoutWorse` erfordert den kleineren
Verlust und zusätzlich weniger Änderungen ohne Einbußen bei
allen drei Sensoranteilen. Diese Zahl kann bei festem Profil
nur null sein. Die Zusatzspalten erläutern den Zusammenhang.
Entscheidend bleiben die vorab festgelegten 14 Einzelbedingungen.

## Gegenprobe des lokalen iPhone-Rechenwegs

Sobald beide Wiederholungsserien vollständig vorliegen, lässt
sich der bereitgestellte Swift-Code der [Einzelansicht](../BENCH.md#fünf-modelle-im-vergleich)
gegen 960 veröffentlichte Verläufe prüfen.

```bash
TRIOADAPT_COMPLETE_POOLS=1 Research/swift.sh test -c release --filter PoolArchiveTests
```

Der Test prüft die drei ganzzahligen Sensorzähler, Profiländerungen,
Rettungen, Reaktions- und Rückkehrzeiten sowie die abschließenden
Fehlersummen der lernenden Mischung. Er verwendet die beiden
eigenständigen Simulationen aus der geteilten Swift-Schicht.
Eine bestandene Prüfung ersetzt keinen Xcode-Build und keine
Kontrolle der Darstellung auf dem iPhone.
