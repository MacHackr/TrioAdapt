# Virtuelle Stoffwechselstrecke

Grundlage ist Jinyu Xie, [simglucose](https://github.com/jxx123/simglucose),
Python-Ausgabe 0.2.11, abgerufen am 26. Dezember 2026. Übertragen wurden
`patient/t1dpatient.py` und die zehn simulierten Erwachsenen aus
`params/vpatient_params.csv` und `params/Quest.csv` unter der
[MIT-Lizenz](LICENSE-simglucose.txt). Es gibt keinen Bezug zu konkreten Personen.

[Metabolism.swift](../../Trio/Sources/APS/TrioAdapt/Metabolism.swift)
integriert die 13 Zustände in der Reihenfolge
des Originalmodells. Die ersten drei bilden die Nahrungsaufnahme ab, zwei
weitere den Glukoseaustausch zwischen Plasma und Gewebe. Es folgen
Plasmainsulin, drei verzögerte Wirkgrößen, Leberinsulin, zwei subkutane
Insulinkompartimente und der verzögerte interstitielle Glukosezustand.
Nur der daraus abgeleitete, verrauschte Sensorwert erreicht die Regler.
Die plasmatische Glukose dient als unabhängige Auswertungsgröße.

Im primären Versuch teilt D das wirksame Plasmainsulin am Eingang der
peripheren und hepatischen Verzögerungen. Bei konstantem D und ebenfalls
mit D multiplizierter Basiszufuhr kehrt das nüchterne Modell langfristig
zum gleichen Ausgangszustand der Glukose zurück. Der stationäre Test
prüft dies für alle zehn Profile und D = 0,75, 1 und 1,25. Der Zeitpunkt
eines Sprungs und D selbst bleiben dem Regler verborgen. Separate
Störungen einzelner Wirkungspfade sind nur für Belastungstests vorgesehen.

## Numerische Überprüfung

Zehn virtuelle Profile × neun Zeitpunkte × zwei Glukosegrößen ergeben 180
Vergleichswerte pro Integrator. Das Programm testet ein Sechs-Stunden-Signal
mit drei Mahlzeiten, zusätzlichem Impuls sowie zeitweiser Unterbrechung der
Zufuhr. Die Python-Referenzen verwenden unveränderte Gleichungen, D = 1.

| Lösung | Maximale absolute Differenz zum Swift-Lauf in mg/dl |
|---|---:|
| Originales simglucose mit SciPy dopri5 | 0,001141 |
| DOP853 mit Neustart nach jeder Minute | 0,001135 |

Die Angaben sind aufgerundete Obergrenzen. Ein erster RK4-Schritt von einer
Minute verfehlte die zunächst gesetzte Grenze 0,01 um ein Vielfaches
(maximal 0,088464). Vier Teilschritte pro Minute senkten den Fehler, die
Testgrenze wurde auf 0,003 verschärft. Der Test prüft die Portierung, keine
physiologische oder klinische Gültigkeit. Ein besonders wichtiges Defizit
ist die stark vereinfachte Gegenregulation bei niedriger Glukose.

## Reproduktion

Die Vergleichswerte sind eingecheckt. Der normale Test benötigt nur Swift.

```bash
Research/swift.sh test --filter TrioAdaptTests
```

Optionale Prüfung der Generierung mit Python 3.12.14, NumPy 2.3.5,
SciPy 1.17.0 und pandas 2.2.3. Die Prüfsumme der veröffentlichten Wheel-Datei
ist im Skript fest hinterlegt. Zur Testzeit läuft keine Python-Bibliothek auf
dem iPhone. Die Referenzgenerierung lädt nur das Patientenmodell des
Simulators, ohne die getrennte Gym-Registrierung. `pkg_resources` dient dort
nur zur Dateisuche und wird durch eine lokale Pfadauflösung ersetzt.

```bash
mkdir -p Research/.build
python3 -m pip download --only-binary=:all: --no-deps simglucose==0.2.11 -d Research/.build
python3 Research/Model/generate.py Research/.build/simglucose-0.2.11-py3-none-any.whl --check
```

Das Skript prüft den generierten Swift-Text exakt. Andere Plattformen oder
SciPy-Versionen können in den letzten Dezimalstellen abweichen. Die
Swift-Tests vergleichen die numerischen Werte mit absoluter Toleranz.

## Andere Modellfamilie

TA‑03 verwendet zusätzlich [eine eigene Hovorka-Variante](HOVORKA.md)
mit veränderter Insulinelimination. Dort sind die unabhängigen numerischen
Kontrollen und eine unerwartet langsame Rückkehr dokumentiert.
