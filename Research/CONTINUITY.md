# TrioAdapt nach einem Abbruch weiterführen

Aktueller Stand im [Entwicklungsprotokoll](../DEVELOPMENT_LOG.md).
[AGENTS.md](../AGENTS.md) enthält Branch, Prüfregeln und
Zuständigkeiten der Rechenordner. Die folgenden Schritte betreffen
ausschließlich die synthetischen Versuche. Kein Gerät anschließen.

## Gesicherter Abschluss

Die beiden Verzeichnisse mit Prüfsummen gehören zum selben
Versuchsstand. Der [Referenzindex](Results/ReferenceIndex.json)
umfasst **zwölf Reihen mit 1.856 vollständigen Originalverläufen**.
Der [Gesamtindex](Results/ResultsIndex.json) enthält die zugehörigen
Auswertungen und ergänzenden Dateien. Die Darstellung in der App
nutzt sieben Reihen mit 1.016 Verläufen in 96 Paaren aus
Sensor- und Modellpaket. Diese Verlaufszahlen sind keine Anzahl
unabhängiger Versuchspersonen.

Aus einem sauberen Stand die
[Prüfung der gespeicherten Ergebnisse](Study/README.md#schlussprüfung-aus-einer-frischen-kopie)
ohne Simulationsordner und ohne angeschlossenes Gerät ausführen.
Die beiden folgenden Befehle setzen die dokumentierten Python-
und Node-Umgebungen voraus.

```bash
python3 -B Research/Study/final_check.py --scope all --jobs 3
python3 -B Website/tools/verify_site.py --complete
```

Die [Websiteprüfung](../Website/README.md) kann mit `--render`
beide Ausgabeformen im Browser bedienen. Für den
[optimierten Swift-Test](README.md#vollständiger-test-mit-den-veröffentlichten-ressourcen)
werden die tatsächlichen App-Ressourcen benötigt. Die
[Apple-Prüfung](IPHONE.md) umfasst davon getrennt Simulator,
Gerätebau, Signierung und physisch isolierte Hardware.

### Nachgewiesener Stand vom 28. Dezember 2026

- Der [Datenstand](https://github.com/MacHackr/TrioAdapt/commit/d11370b3e89706d60d364632556f8fbab5b81052)
  wurde mit `git archive` ohne lokale Berechnungsordner entpackt.
  `final_check.py --scope all --jobs 3` bestand mit 1.794 unveränderten
  Datendateien einschließlich beider Verzeichnisse. Die Prüfung umfasst
  auch die 51 Berichte in `Results/Analysis` mit 28.583 Kennzahlen und
  die erneute Auswertung aller 1.856 CSV-Verläufe des Originals.
  Die [30 direkten Vergleiche](Results/README.md) mit 14 Bedingungen
  sind eine eigenständige Auswahl. In den 51 Berichten kommen auch
  Vergleiche zwischen zwei Entwürfen vor.
- In einer [zweiten Git-Kopie](https://github.com/MacHackr/TrioAdapt/commit/1c6217b5a09224bb314393f204ae3ec50b7d5400)
  ohne installierte Python-Zusatzpakete bestätigten Python 3.12.14
  und Node 24.22.3 den vollständigen Website-Bestand, die 53 Webtests
  und die eigenständige HTML-Datei. Bei der Browserprüfung mit
  Playwright und axe-core wurden Quellseite und Einzeldatei getrennt
  geprüft. SHA‑256 von `TrioAdapt.html` ist
  `f8d04bfe288be166da552ff890f871bee935a742d398f49afcd733ae418874e2`.
- Die [Softwareprüfung](README.md) unter Linux, der
  [Abgleich des App-Codes](PHONE_REPLAY.md) und die
  [ausstehende Abnahme auf Apple-Hardware](IPHONE.md) beantworten
  unterschiedliche Fragen. Die isolierte Gerätekopplung wurde mit
  Testdoppeln erprobt. Es gab keinen Kontakt mit Menschen, Insulin
  oder realen Geräten.

**Für die Fortsetzung** zuerst die offenen Fragen im
[Wegweiser](ATLAS.md) lesen. Für neue Untersuchungen die bestehenden
Fälle als bereits ausgewertet behandeln. Für eine unabhängige
Bestätigung Protokoll und neue Fälle vor der Auswertung festlegen,
die ursprünglichen Vergleichsarme und die versiegelten Dateien
erhalten. Keine geschützte Ausgabe mit `--seal` neu erzeugen, um
eine Abweichung zu übergehen.

Die folgenden Angaben dokumentieren auch frühere, unvollständige
Rechenstände und dienen im Bedarfsfall der Reproduktion. In der
fertigen Fassung muss keine dieser Serien neu gestartet werden.

## Bestand prüfen und frühere Arbeitsstände einordnen

Im Repository-Stamm mit den [Auswertungspaketen](requirements-audit.txt)
prüfen. Die ersten beiden Befehle benötigen weder den lokalen
Rechenordner noch eine Apple-Umgebung.

```bash
export OPENBLAS_NUM_THREADS=1
python3 -B Research/Study/reference_index.py
python3 -B Research/Study/verify_results.py --profiles --reports
git status --short --branch
git log -3 --oneline
git ls-remote origin refs/heads/experimental/development refs/heads/baseline/v1.1.0 refs/heads/main
```

Der Referenzindex zählt nur veröffentlichte vollständige Profile.
Eine Arbeitskopie kann weitere bereits berechnete Fälle haben. Die
vorhandenen Zwischenstände bewahren. Vor einem erneuten Start prüfen,
ob noch Prozesse auf dieselben Dateien schreiben. Ein Verbindungsfehler
des Clients ist kein Beleg dafür, dass ein Programm beendet wurde.

### Historische Bestandsaufnahme nach 24 Stunden

Dieser Ausschnitt bezieht sich auf [babb2396d](https://github.com/MacHackr/TrioAdapt/commit/babb2396df7c08320d82ae808c0f30ee6e331c78).
Bei neueren Commits zählt die Ausgabe des Referenzindex. Die beiden
dynamischen Vergleichsarme bleiben getrennt vom ursprünglichen
Autosens-Vergleich.

| Reihe | Veröffentlicht / geplant | App-Verläufe veröffentlicht |
|---|---:|---:|
| Pilot | 40 / 40 | – |
| Hauptstudie | 320 / 320 | 320 |
| Störungen | 160 / 256 | 160 |
| Prüfschwellen | 64 / 64 | – |
| Modellannahmen | 60 / 96 | – |
| Logarithmische Option | 200 / 320 | – |
| Sigmoid-Option | 160 / 320 | – |
| Übertragung | 100 / 160 | 100 |
| Zweite Prüfgruppe | 80 / 80 | 80 |
| Zwei Prüftermine | 25 / 40 | 25 |
| Koordination | 80 / 80 | 80 |
| Versetzter Profilstart | 80 / 80 | 80 |
| Gesamt | 1.369 / 1.856 | 845 / 1.016 |

Der Hauptvergleich war zu diesem Zeitpunkt vollständig. Die übrigen
Teiltabellen sind ausschließlich zur Sicherung bestimmt.

## Vorhandenen Rechenordner verwenden

Die Befehle setzen die unveränderten historischen Binärdateien und ihre
Prüfnachweise voraus. Den Anleitungen für die jeweilige Gruppe folgen.
Nur unvollständige Serien starten. Die Beispiele führen jede Serie mit
ihren ursprünglichen Eingaben aus. Die Zahl der gleichzeitigen Prozesse
ändert die Reihenfolge der Fertigstellung, nicht die Fallauswahl.

### Direkt gerechnete Originalfälle

```bash
python3 -B Research/Study/campaign.py model --arms trio --jobs 2 \
  --binary Research/.build/pilot-v4/trio-study --output Research/.build/confirm
python3 -B Research/Study/campaign.py cadence --arms trio --jobs 1 \
  --binary Research/.build/forecast-selected/trio-study --output Research/.build/cadence
python3 -B Research/Study/campaign.py primary --arms logarithmic --jobs 1 \
  --binary Research/.build/dynamic/trio-study --output Research/.build/dynamic
```

Die Kampagne prüft vollständige Dateien beim Einlesen erneut.
Nach Zeitüberschreitungen die Ursache klären und die Kampagne
erneut vollständig durchlaufen lassen. Ein Fehlermanifest nie
von Hand leeren. Den jeweiligen Zwischenstand mit
[checkpoint.py](Study/checkpoint.py) bilden. Erst nach beendeter,
fehlerfreier Kampagne mit demselben Aufruf und `--finish` abschließen.

```bash
python3 -B Research/Study/checkpoint.py model trio Research/.build/confirm
python3 -B Research/Study/checkpoint.py cadence trio Research/.build/cadence
python3 -B Research/Study/checkpoint.py primary logarithmic Research/.build/dynamic
```

### Reihen mit gemeinsamen Anfangsverläufen

Diese drei Reihen benötigen eigene Nachweise über gleiche Vorgeschichten.
Jede muss ihre vollständigen direkten Kontrollen und die späten
Gegenproben bestehen. Einen gemeinsamen Anfang nur bei exakt gleichen
Eingaben verwenden. Die jeweiligen Optionen `check` und `finish` anstelle
von `run` benutzen, ohne `--jobs` oder Teilauswahl.

```bash
python3 -B Research/Study/transfer_series.py run
python3 -B Research/Study/prefix_series.py primary run \
  --product Research/.build/prefix --cache Research/.build/sigmoid
python3 -B Research/Study/sensitivity_series.py stress run --jobs 6
```

[Übertragungsprotokoll](Study/TRANSFER_EXECUTION.md) ·
[Sigmoid und Gegenproben](Study/README.md) ·
[Prüfplan der Belastungsfälle](Study/SENSITIVITY_RUN.md).
Für diese Belastungsfälle weder die Einzelkampagne noch ihre
Vorausberechnung verwenden. Auch die anschließende TA‑10c-Rechnung
verwendet hierfür [sensitivity_reports.py](Study/sensitivity_reports.py).

## Ohne erhaltenen Rechenordner

Vollständig veröffentlichte Originalkurven können mit
[original_archive.py](Results/Originals/README.md) einzeln gelesen,
in einen neuen Ordner entpackt und frisch ausgewertet werden.
Der Ordner enthält die Original-CSV-Daten. Er ersetzt weder die
Prüfnachweise über gemeinsame Vorgeschichten noch ein Build-Manifest.
Eine Teiltabelle allein reicht nicht aus, um fehlende Zeitreihen zu
rekonstruieren. Dafür die [festgehaltenen Revisionen](Study/README.md)
getrennt nachbauen. Erst nach dokumentierter Gleichheitsprüfung
gemeinsam auswerten. Vorhandene Prüfsummen bleiben erhalten.

## Nach einer vollständigen Reihe

1. Rohkurven und Zusammenfassung gegen die gesicherte Teiltabelle prüfen.
   Originale je Profil [archivieren](Results/Originals/README.md).
   Die vollständige Gruppe und ihren Nachweis gemeinsam sichern.
2. Zugehörige [Paarvergleiche und Gegenproben](Study/README.md) erzeugen.
   Bei App-Reihen die Sensorpakete, Modellbereiche und TA‑24-Zeittabellen
   kontrollieren. Für TA‑25c gibt es außerdem
   `node Research/Study/sustained_audit.cjs --compare`.
3. Erst nach sämtlichen Referenzgruppen die beiden Indizes in der
   [festgelegten Reihenfolge](Study/README.md#schlussprüfung-aus-einer-frischen-kopie)
   erstellen. Bei bereits vorliegenden Indizes nur prüfen. Die
   Schlussprüfung in eine frische Arbeitskopie einbeziehen.
4. [App-Neuberechnung](PHONE_REPLAY.md), [Apple-Prüfungen](IPHONE.md)
   und [Website](../Website/README.md) getrennt ausweisen. Die HTML-Datei
   im Stamm lässt sich bei einem neuen Veröffentlichungsstand mit
   `python3 -B Website/tools/standalone.py --output TrioAdapt.html`
   erzeugen und mit dem zusätzlichen Schalter `--verify` kontrollieren.
   Keine Zwischenstände als Studienergebnis zeigen.

Quell- und Ergebnisänderungen mit dem Entwicklungsprotokoll sichern und
unmittelbar auf den vereinbarten Entwicklungszweig übertragen.
