# TA‑22 · Prognosegrenzen reproduzieren

[Definition und Zählgesetz](BANDS.md) · [Vorabplan](BANDS_EVALUATION.md)

Ein Versuch besteht aus drei eigenen geschlossenen Modellläufen.
Die Reihenfolge lautet `adapt`, `onlineBand`, `staticBand`. Die
beiden zusätzlichen Läufe liefern je 2.304 Entscheidungen, die
unabhängig in Python geprüft werden. Der erste Lauf liefert die
Vergleichswerte und den vollständigen historischen Fingerabdruck.
Die Bewertung der Prognosen umfasst auch die beiden Einlauftage.
Die Bewertung der Glukose erfolgt wie bisher an den sechs Folgetagen.

## Archivstand bauen

Getestete Umgebung für die Rechenschicht unter Linux mit Swift
6.2.3, Python 3.12.14 und NumPy 2.3.5. Im Wurzelverzeichnis eines
sauberen Klons ausführen. Für lokale Wiederholungen getrennte
Ausgabeverzeichnisse verwenden. Werkzeugkette und Arbeitsverzeichnis
können den Hash der ausführbaren Datei beeinflussen.

```bash
set -eu
rev=bc108aeaf366342a5e68abf3256641960dbf1c86
mkdir -p Research/.build/band-release
dest=$(realpath Research/.build/band-release)
src=$(mktemp -d)
git archive "$rev" AlgorithmPackage Trio/Sources TrioTests/TrioAdaptTests \
    TrioTests/OpenAPSSwiftTests Research/swift.sh Research/Support | tar -xf - -C "$src"
(
    cd "$src"
    SWIFT_JOBS=2 Research/swift.sh build -c release --product trio-bands
    cp AlgorithmPackage/.build/release/trio-bands "$dest/trio-bands"
    echo "$rev" > "$dest/revision"
)
export OPENBLAS_NUM_THREADS=1
python3 -m unittest discover -s Research/Study -p 'test_band_*.py'
```

## Versuche rechnen und prüfen

```bash
out=Research/.build/local-bands
for plan in pilot freshS freshH primary transfer stress
do
    python3 Research/Study/band_runner.py "$plan" --output "$out" --write
    python3 Research/Study/band_runner.py "$plan" --output "$out" --cache-only
    python3 Research/Study/band_runner.py "$plan" --output "$out" --verify
done
```

Alle Versuche sind an ihre Quellen, den Binärhash, ihre Reihenfolge,
die Zeitzone Europe/Berlin und gegebenenfalls das Vorliegen der
historischen Rohdatei-Prüfsummen gebunden. Fortsetzen durch Wiederholen
desselben Befehls. Bei einem neuen Build ein eigenes Verzeichnis
mit `--cache` angeben. Vorhandene Ausgaben werden nur akzeptiert,
wenn sie genau übereinstimmen. Komprimierte Rohläufe bleiben in
`Research/.build/bands` oder dem angegebenen Cache.

### Was die Vollprüfung zusätzlich leistet

Die ursprüngliche virtuelle Rasterposition je Schritt steht nur in der
Studienfassung zur Verfügung. Die Prüfroutine baut den verzögerten
Speicher aus den tatsächlich zurückgemeldeten Mengen auf. Die
Impulsantwort berechnet sie separat aus der negativen Binomialfolge
dreier gleicher Speicher und dem Rückstellterm. Sie vergleicht jeden
übernommenen Vorschlag mit allen Ausschlussregeln.

Bei einer freigegebenen Suche bilden die zulässigen Rasterpositionen
ein Intervall um den Grundvorschlag. Die Verschiebungen sind linear.
Alle Zusatzschranken für eine Erhöhung schneiden nur das obere Ende
ab. Die Kosten sind streng konvex, da die Quadrate positiver Teile
konvex sind und ein strikt positiver quadratischer Term hinzukommt.
Deshalb reicht es, den gewählten zulässigen Punkt mit beiden
zulässigen Nachbarn und dem Grundvorschlag zu vergleichen. Bei
Gleichstand gelten die ausdrücklich festgelegten Prioritäten.
Die zweite Rechnung wiederholt damit keine vollständige Rastersuche.
Eine Testreihe vergleicht diese lokale Prüfung mit vollständiger
Suche an 350 fest reproduzierbaren Aufgaben.

### Prüfung ohne Rohcache

```bash
python3 Research/Study/band_runner.py pilot --verify
```

Für jede veröffentlichte Gruppe den Plannamen einsetzen. Die
Messwerte stehen in `*-measurements.csv`, die Entscheidungen nach
Grund und Richtung in `*-audit.csv`, die vier Kombinationen aus
Horizont und Kontext pro Verlauf in `*-cells.csv`. Die Spalten
`low`, `pending` und `edges` zählen mögliche Einschränkungen bei
der ersten höheren Rasterposition. Sie können gleichzeitig gelten
und gehören innerhalb der freigegebenen Suchen zu den Richtungen
gleich oder kleiner. Alle anderen Entscheidungsgründe schließen
sich gegenseitig aus.

Die Datei `*-signals.bin.gz` enthält je Versuch zwei Folgen in der
Reihenfolge lernend und fest. Die Reihenfolge der Fälle steht in
`band_runner.design` und ist in der Messdatei sichtbar. Je Folge
2.304 vorzeichenlose 16-Bit-Werte in Netzwerk-Bytefolge. Die
unteren neun Bits sind der synthetische Sensorwert oder null bei
fehlender Messung. Bit 9 markiert Mahlzeit oder Rettung, Bit 10
einen Profilwechsel. Alle übrigen Bits sind null. Damit lassen sich
Filter, alle Ausgabezeitpunkte, Kontexte, Grenzwerte, Überkreuzungen,
Fälligkeiten, Fehler und Verluste unabhängig nachrechnen. Die
Entscheidungszähler werden dabei auf Konsistenz und die Dateien
auf Prüfsummen geprüft. Zur erneuten **inhaltlichen** Prüfung
jeder einzelnen Suchentscheidung sind die Rohläufe erforderlich.

## Festgelegte Vergleiche

Im Verzeichnis `Research/Results/TA22` müssen die veröffentlichten
Messreihen und ihre Manifeste vollständig vorliegen. Das Skript
wiederholt die Prognoseprüfung vor jedem Vergleich. Zum Erzeugen
neuer Tabellen nur beim ersten Aufruf des jeweiligen Plans
`--write` anhängen. Bei bereits vorhandenen abweichenden Dateien bricht es ab.

```bash
export OPENBLAS_NUM_THREADS=1
for plan in freshS freshH primary transfer stress
do
    python3 Research/Study/band_analysis.py "$plan"
done
for plan in primary transfer stress
do
    python3 Research/Study/band_analysis.py "$plan" --trio
done
```

Die Auswertung `*-forecast.csv` gibt je Ereignis, Prüfregel,
Horizont und Kontext die Anzahl aller Prognosen und Verluste an.
Die mittleren Quantilverluste sind Summen für die drei Quantile
geteilt durch die dreifache Zahl tatsächlich aufgelöster Prognosen.
Feste Vergleichsgrenzen gelten auf genau dem angegebenen Verlauf.
Der feste geschlossene Arm liefert einen eigenen Verlauf.

`*-search.csv` enthält dieselben Summen der Entscheidungsgründe
wie die Einzelprotokolle, getrennt nach Versuchsbedingungen.
Die deskriptive Tabelle `*-agreement.csv` zählt Fälle mit geringerem
Verlust auf dem eigenen Verlauf und deren Überschneidung mit
besseren oder schlechteren Glukosezeiten im geschlossenen Versuch.
Diese Zusatzfrage folgt TA‑21 und ändert kein Urteil über die
14 vorab festgelegten Anforderungen. Für die 16 Störungen mit
ausschließlich festem Profil gibt es kein Gesamturteil. Bei den
regelmäßigen Lücken werden je Tag nur die tatsächlich beobachteten
20 Stunden für die Sensorzeiten berücksichtigt. Die Plasmaauswertung
umfasst weiterhin alle 24 Stunden.

## Anzeige im iPhone-Projekt

Im Verzeichnis des Repositorys prüft die folgende optimierte
SwiftPM-Suite die [Anzeigedaten](../BENCH.md#lernende-prognosegrenzen)
gegen alle veröffentlichten Mess-, Prüf- und Zellentabellen der
drei ursprünglichen Gruppen. Sie läuft vollständig, sobald die
Ergebnisse für `primary`, `transfer` und `stress` vorliegen.

```sh
TRIOADAPT_COMPLETE_BANDS=1 Research/swift.sh test -c release --filter BandArchiveTests
```

Der Schalter verlangt alle 1.472 virtuellen Verläufe. Ohne ihn
überspringt der Test noch nicht veröffentlichte Gruppen vollständig.
Das SwiftUI-Rendering wird auf dem Apple-Host separat geprüft. Der
Test liest die Tabellen ausschließlich im Paket und packt sie nicht
in den App-Bestand. Die zusätzlichen Reizfolgen `freshS` und
`freshH` sind nur Teil der maschinellen Auswertung.
