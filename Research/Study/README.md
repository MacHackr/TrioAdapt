# Reproduktion der Messungen

Der [Wegweiser](../ATLAS.md) ordnet die Namen der Datensätze, die
Reglervarianten und die unterschiedlichen Untersuchungen ein.

Python 3.12. Im Repository-Stamm ausführen. Für lokale Rohdaten
`Research/.build` nutzen. Die Messdaten stammen ausschließlich aus der
Simulation. Keine Eingabemöglichkeit für externe Messwerte.

### Lokale Python-Umgebung

Die [Testumgebung](../requirements-study.txt) umfasst auch
die Abhängigkeiten für Schätzungen und Modellanpassungen. Wer
nur die archivierten Auswertungen mit `final_check.py` prüft,
kann stattdessen die [kleinere Umgebung](../requirements-audit.txt)
verwenden. Der Aufruf von TA‑13 lädt über die Prüfung von TA‑11
auch die Tabellendefinitionen von TA‑10. Deshalb gehört pandas
auch in die kleinere Umgebung.

```bash
python3 -m venv Research/.build/python
source Research/.build/python/bin/activate
python -m pip install --only-binary=:all: -r Research/requirements-study.txt
python -m pip check
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
```

Die Installationsbefehle brauchen Zugang zu den Paketen oder
zu einer bereits vorbereiteten lokalen Quelle. Die anschließende
Prüfung der gespeicherten Tabellen läuft offline. Beide Listen
legen die tatsächlich genutzten numerischen Versionen fest.
Abhängigkeiten etwa der Zeitzonendaten löst pip auf. Die
[separate Referenzdatei für simglucose](../Model/README.md)
wird nur zur erneuten Erzeugung der unabhängigen Modellwerte
benötigt.

### Einzelne Versuchsreihen

Für die **Originalreferenz** in `stress` und `settings`
gilt der [technische Zusatz](SENSITIVITY_EXECUTION.md)
mit [gesonderten Befehlen](SENSITIVITY_RUN.md). Für
TA‑14 siehe [Ablauf](DEFERRAL_RUN.md) und
[Vergleichsregeln](DEFERRAL_EVALUATION.md).
Die ergänzenden Auswertungen haben eigene Anleitungen zur
[gemeinsamen Erfüllung](JOINT_CASES_RUN.md),
[Grenze der Zeitmessung](FACTOR_RUN.md),
[virtuellen Tagesmenge](ACTUATION_RUN.md), zu
[gleichen Vorlaufzeiten für alle Verfahren](CERTAINTY_RUN.md) und zur
[Neugewichtung der acht Profile](PROFILE_WEIGHTS_RUN.md).

```bash
Research/swift.sh build -c release --product trio-study
python3 -m unittest discover -s Research/Study -p 'test_*.py'
python3 Research/Study/campaign.py pilot --arms trio --jobs 3 --output Research/.build/pilot-oref
```

Jeder Prozess führt genau einen acht Tage langen Verlauf über 2 304
Zeitschritte aus. Der erste Lauf kopiert die ausführbare Datei ins
Ausgabeverzeichnis. Dort stehen ein Manifest, eine komprimierte CSV-Datei
pro Verlauf und nach vollständigem Erfolg die Zusammenfassung. Ein erneuter
Aufruf liest vorhandene Dateien ein und führt fehlende Versuche nach.
Ein abweichender Binärstand wird abgelehnt. Zum Fortsetzen eines älteren
Laufs dessen `trio-study` explizit mit `--binary` angeben. Pro Ausgabeordner
nur ein laufendes Kommando. Eine abgebrochene oder fehlerhafte Kampagne
darf nicht als vollständig ausgewertet werden.

`metrics.py` kontrolliert Reihenfolge, Messbereich, Endlichkeit und
Abgabebilanz. Die Hashwerte je Zeile betreffen die komplette unkomprimierte
CSV und die externen Reize einschließlich der Messlücken. Identische Reize
sind Voraussetzung für einen gepaarten Vergleich. Zeitanteile werden vor
dem Mitteln je Verlauf bestimmt. Eine über mindestens drei Messpunkte
anhaltende Unterschreitung ist eine Episode. Fehlende Messungen unterbrechen
Episoden. Ein leerer Zeitwert für die Erkennung oder Rückkehr bedeutet
zensiert oder für diesen Fall nicht definiert. `hit24` bis `hit144`
schließen alle Läufe der entsprechenden Richtung im Nenner ein.

Die Fälle und Eingriffsschwellen sind in [TA‑01](../PROTOCOL.md) beschrieben.
`pilot` nutzt nur 001–002, die Schlussauswertung `primary` nur 003–010.
`stress` prüft zusätzliche Störungen, `settings` die Abhängigkeit von
Prüfschwellen und `model` die Wahl der Ausgangs-ISF bzw. der simulierten
Rettung. Die ergänzenden Pläne verwenden eigene Startwerte.

## Veröffentlichte Ergebnisse ohne Simulation reproduzieren

Aus einem festen Stand des Repositorys mit Python 3.12,
NumPy 2.3.5 und pandas 2.2.3. Die beiden Befehle lesen ausschließlich vorhandene
Dateien. Kein lokaler Swift-Build und kein Rohdatenverzeichnis
erforderlich.

```bash
OPENBLAS_NUM_THREADS=1 python3 Research/Study/verify_results.py
OPENBLAS_NUM_THREADS=1 python3 Research/Study/verify_results.py --profiles --reports
```

Der erste Aufruf kontrolliert die Referenzgruppen, die
iPhone-Pakete und die in den Berechnungsprotokollen mit
`outputs` referenzierten Dateien. Er kontrolliert auch, dass in
`Results/Analysis` für jedes CSV-Ergebnis ein gleichnamiger
JSON-Bericht vorliegt und die zugeordnete Referenzgruppe
vollständig ist. Zwischenstände sind ausdrücklich gekennzeichnet.
Existiert `Results/ResultsIndex.json`, gilt automatisch die
strenge Prüfung aller dort erfassten Dateien. Eine zusätzliche,
veränderte oder fehlende wissenschaftliche Ergebnisdatei
führt dann zum Abbruch. Die erklärenden Markdown-Dateien
bleiben separat über Git versioniert.

Der zweite Aufruf ergänzt zwei unabhängige Prüfschritte.

- `--profiles` berechnet die [14 gemeinsamen Bedingungen](PROFILE_WEIGHTS_RUN.md)
  für alle veröffentlichten TA‑19-Gruppen aus den Falldateien,
  einschließlich beider Arten der Neugewichtung. Dafür wird
  ein zweites Auswertungsprogramm verwendet.
- `--reports` führt die ursprüngliche Auswertung aller
  gespeicherten Vergleiche unter `Results/Analysis` aus. Die
  Programme rekonstruieren die CSV- und JSON-Dateien im Speicher
  und müssen sie Byte für Byte bestätigen. Enthalten sind auch
  Zeitverläufe, Extremfälle, Warnungen und weitere Kenngrößen.

Die ergänzenden Verzeichnisse TA‑03 bis TA‑28 haben eigene
Nachprüfungen, unter anderem die [Kontrolle der ersten Prüfung](FIRST_REVIEW_RUN.md),
die [Stundenrechnung für die Modellmischung](POOLING_RUN.md),
die [Rekonstruktion der Prognosegrenzen](BANDS_RUN.md),
die [Prüfung der Tagesregeln](REVIEW_SENSITIVITY_RUN.md),
die [Dauer der erkannten Änderung](SIGNAL_PERSISTENCE.md)
und die [Gegenprobe am bekannten Ende einer Störung](RETURN_STATE.md).
Nicht jedes Ergebnis dieser Verzeichnisse wird
durch die beiden Optionen numerisch neu berechnet. Die
Übereinstimmung von Prüfsummen allein ist kein unabhängiger
Beleg für die Messverfahren. Für die Wiederholung der
Simulationen gelten weiterhin die jeweiligen archivierten
Programmfassungen.

Erst nach allen vollständigen Vergleichsreihen und dem
Referenzindex darf `verify_results.py --seal` den
Gesamtindex erstmals schreiben. Der Befehl führt vorher beide
Nachrechnungen aus und überschreibt keinen abweichenden Stand.
`--strict` verlangt diesen vollständigen Index.

### Schlussprüfung aus einer frischen Kopie

Nach Veröffentlichung beider Indizes prüft
[`final_check.py`](final_check.py) zusätzlich die
[niedrigen Abschnitte](EXPOSURE.md), die 96 Paare aus
Sensorarchiv und Modellbereichen und die [zeitliche Aufteilung der
1.016 direkten Vergleichspaare](CLOCK_OVERLAP_RUN.md). Alle Varianten prüfen
auch die [sieben separat berechneten App-Verläufe](../PHONE_REPLAY.md)
gegen die beiden iPhone-Archive. Ein vollständiger Lauf auf
einem **festen Commit** verwendet Python 3.12 mit
[NumPy und pandas](../requirements-audit.txt). Die Prüfung
benötigt weder Apple-Dienste noch die Arbeitsordner der Simulationen.
Die Python-Umgebung vor dem Wechsel in die Momentaufnahme aktivieren.

```bash
set -eo pipefail
snapshot=$(mktemp -d)
git archive HEAD Research/Results Research/Study Research/Model Research/Support \
    Trio/Sources Trio/Resources/TrioAdapt Trio/Resources/TrioAdaptPlasma \
    | tar -xf - -C "$snapshot"
cd "$snapshot"
python3 -B Research/Study/final_check.py --scope all
```

| Umfang | Gegenprüfung |
|---|---|
| `quick` | Strenger Archivbestand, Referenzen, niedrige Abschnitte und Zeitüberschneidungen |
| `standard` | Zusätzlich alle gepaarten Berichte aus `Results/Analysis`, die Profilgewichtung und die Einzelprüfsummen aller [Originalverläufe](../Results/Originals/README.md) |
| `pairs` | Zusätzlich zu `standard` die Vergleiche zu Prüfterminen aus TA‑05 und TA‑09, Auswertungen von TA‑11 bis TA‑18, TA‑20, TA‑23, der [Lernvergleich TA‑25](LEARNING_CONTRAST_RUN.md) sowie die [gemeinsame Kontrolle TA‑25b](../Results/TA25b/README.md), die [ergänzten Verläufe TA‑25c](RULE_COMPLETION_RUN.md), die [Profilwahl mit ihren Einzelgrenzen](PROFILE_ASSIGNMENT.md), die [Faktorverläufe TA‑27](SIGNAL_PERSISTENCE.md) und die [Gegenprobe TA‑28](RETURN_STATE.md) |
| `learning` | Zusätzlich zu `standard` beide Auswertungsreihen der Wechselfilter TA‑10c für sieben Gruppen sowie alle festgelegten Vergleiche und Prognoseprüfungen in TA‑21 und TA‑22 einschließlich beider technischer Pilotgruppen |
| `all` | Alle vorgenannten Prüfungen, die erneute Berechnung aller Fallkennzahlen aus 1.856 CSV-Exporten des Originals sowie der [Neuaufbau der App-Daten und Zeitfenster](../Results/Originals/README.md#vom-originalexport-bis-zur-app) aus den Profilarchiven |

Der Lauf ohne Umfang wählt `standard`. Ohne weitere Optionen läuft
jede Prüfung einzeln. Auf einem Rechner mit ausreichend Speicher
und mehreren Kernen kann beispielsweise
`python3 -B Research/Study/final_check.py --scope all --jobs 3`
bis zu drei unabhängige Prüfprogramme gleichzeitig ausführen.
Die beiden Indizes und die daraus abgeleiteten Vergleiche werden
immer zuerst geprüft. Ein Fehler in einem Teilprogramm bricht die
Gesamtprüfung ab. Bereits gestartete Prüfungen dürfen abschließen,
bevor das Programm endet. Die Zahl der Vergleiche und die geforderten
Nachweise ändern sich durch die Wahl der Parallelität nicht.

Auswertungen, die selbst Dateien erzeugen, schreiben in temporäre Ordner. Der Prüfer
vergleicht die Dateimengen und jedes Byte. Er kontrolliert die
Ergebnisdateien, beide App-Verzeichnisse und die sieben Gegenproben vor und nach dem Lauf
auf Veränderungen. Die zusätzlichen Auswertungen verwenden veröffentlichte
Zwischenergebnisse. Die minutengenaue Neuberechnung der Organmodelle,
die Abfolge der Suchentscheidungen aus allen Rohwerten und ein
Apple-Build sind gesonderte Prüfungen.

## Referenzgruppen und iPhone-Bestand offline prüfen

```bash
OPENBLAS_NUM_THREADS=1 python3 Research/Study/reference_index.py
```

Der Befehl liest ausschließlich den gesicherten Stand aus
`Research/Results` und `Trio/Resources/TrioAdapt`. Er kennzeichnet
ausstehende Reihen, ganze veröffentlichte Profilblöcke und
abgeschlossene Gruppen getrennt. Auch eine Zwischendatei mit
der vollen Zeilenzahl bleibt eine Zwischendatei. Alle Fälle
werden mit den festgelegten Profilen, Startwerten, Szenarien,
Prüfregeln und Modelloptionen abgeglichen. Der Kontrolllauf prüft
zudem die übereinstimmenden äußeren Reize über die zugeordneten
Verfahren und rekonstruiert die angezeigten Kennzahlen aus
jedem zum Prüfstand gehörenden App-Paket. Die Prüfung deckt alle
ursprünglich geplanten zwölf Referenzreihen mit insgesamt 1.856
Verläufen ab. Darin sind Pilot, wiederholte Bedingungen und die
beiden zusätzlichen dynamischen Vergleichsarme enthalten.
Die Anzahl bezeichnet weder unabhängige Profile noch Teilnehmende.

- `--json` schreibt den verifizierten Stand einschließlich
  Prüfsummen auf die Standardausgabe.
- `--strict` erwartet zwölf vollständige Tabellen und 1.016
  projizierte Originalverläufe aus den sieben in der App
  eingebundenen Gruppen. Für eine Prüfung der gespeicherten
  Ergebnisse ist kein lokaler Simulationscache erforderlich.
- `--seal` erstellt nach vollständigem Abschluss erstmals
  `Research/Results/ReferenceIndex.json`. Ein vorhandenes
  Verzeichnis der Prüfsummen wird bei jedem Aufruf geprüft.
  Eine abweichende Datei wird nie überschrieben. Das ist eine
  Konsistenzprüfung gegen den gewählten Git-Stand. Sie ersetzt
  weder die Überprüfung der ursprünglichen Quelltexte noch
  eine erneute Simulation.

Die Projektion enthält nur die für die Ansicht benötigten Daten.
Die Zusammenfassungen und ihre Hashes allein können die übrigen
Schritte einer Rohkurve nicht wiederherstellen. Die [verlustfrei archivierten
Originalexporte](../Results/Originals/README.md) ermöglichen eine Überprüfung aller
Kennzahlen ohne Kompilierung. Die folgende Neuberechnung prüft zusätzlich
die Ausführung des Reglers.

## Originalrechnungen einzeln nachprüfen

[`original_replay.py`](original_replay.py) ist die von den historischen
Messordnern unabhängige Gegenprobe für das Original. Sie schreibt weder
Ergebnisse noch ein neues Manifest. Voraussetzung ist die **fertige**
Falltabelle des Plans im Repository. Eine `*.partial.csv` reicht selbst
für die Wiederholung nur eines Falls nicht aus. Die Standardprüfung des
Schemas umfasst alle geplanten Fälle, ihre Reihenfolge und die
Konsistenz der Glukosezeiten und Prüftermine.

```bash
Research/swift.sh build -c release --product trio-study
binary=AlgorithmPackage/.build/release/trio-study

# Ein neuer vollständiger Originalverlauf aus der Pilotreihe
python3 Research/Study/original_replay.py pilot --index 1 --binary "$binary"

# Aus dem Git-Archiv, ohne neue Simulation
python3 Research/Study/original_archive.py restore pilot-trio --output Research/.build/restored/pilot
python3 Research/Study/original_replay.py pilot --all --traces Research/.build/restored/pilot
```

Der direkte Modus startet **jede** ausgewählte Acht-Tage-Simulation
separat. Das gilt auch dann, wenn die Studie gleiche Rechenwege
mehrerer Fälle zusammengefasst hat. Die Prüfung erwartet für die
vollständige unkomprimierte Ausgabe über 2.304 Takte dieselbe SHA-256
und vergleicht danach alle neu berechneten Kennzahlen und die
Signatur der externen Ereignisse als Zeichenketten. Eine geänderte
Gleitkommaausgabe, Reihenfolge oder leere Zelle wird sichtbar.
Ein abweichender Plattformstand kann eine Abweichung erklären und
muss untersucht werden. Keine automatische Toleranz.

`--index` beginnt mit 1 in der Tabellenreihenfolge. Stattdessen
prüft `--subject` alle Fälle einer Modellnummer oder `--all`
den ganzen Plan. Der Modus `--traces` liest aus dem angegebenen
Ordner jeweils die `*.csv.gz` des Versuchs. Er prüft alte Rohdaten
und kann keine neue Swift-Rechnung belegen. Protokolliert werden
Tabellen- und gegebenenfalls Binärprüfsumme sowie geprüfte Fallzahl.

Verfügbare Plannamen sind `pilot`, `primary`, `stress`, `settings`,
`model`, `transfer`, `validation`, `cadence`, `coordination` und
`offset`. Nur für `primary` sind zusätzlich `--arm logarithmic`
und `--arm sigmoid` möglich. Dieser Aufruf vergleicht mit der
entsprechenden TA‑02-Tabelle. Die Verfügbarkeit der vollständigen
Tabelle entscheidet, ob die jeweilige Prüfung bereits möglich ist.
Die Erst- und Nachkontrollen der gruppierten Serien bleiben separat
verpflichtend. Die einzelnen Wiederholungen zählen nicht erneut in
der Auswertung.

## Anzeige im iPhone-Target

`app_data.py` reduziert vollständige Referenzfälle auf Messungen,
interne Faktoren, Eingriffszeitpunkte und Rettungsanzahl. Kein Profil, keine
Pumpenrate, keine Abgabe. Jeder Block enthält alle Kombinationen eines
Profils und Startwerts. In der Hauptreihe sind es zehn, in der
Belastungsprüfung 16 und bei den zwei Terminen von TA‑05 fünf.
Er wird anhand des Reiz-Hashes gegen die anderen Arme
geprüft. Auch für Teilsicherungen ist der vollständige Einzelhash
verbindlich. Die Projektion wird mit den gespeicherten Ergebniszeilen
abgeglichen. Ohne eine vorhandene Referenzkopie kann der Nutzer den
Vergleich auf dem iPhone selbst berechnen.

```bash
# Ohne Rohcache pro Fall die projizierten Kennzahlen mit den Tabellen vergleichen
python3 Research/Study/app_data.py --tables-only
# Einzelne Datei auch gegen den Rohcache prüfen
python3 Research/Study/app_data.py --subject 3 --seed 4101
# Alle Blöcke nach Vorliegen der kompletten Referenzserie
python3 Research/Study/app_data.py --write
python3 Research/Study/app_data.py
python3 Research/Study/app_data.py --plan stress --write
python3 Research/Study/app_data.py --plan stress
python3 Research/Study/app_data.py --plan transfer --write
python3 Research/Study/app_data.py --plan transfer
```

Die Swift-Ereignisfolge erzeugt die prädiktiven Arme frisch am
Gerät. Ein lokaler Neulauf der Referenz kann von der archivierten
Linux-Berechnung abweichen. Die App vergleicht dann die tatsächlich
angezeigten Daten und kennzeichnet das Ergebnis.

## Gepaarte Auswertung

Python 3.12.14 und NumPy 2.3.5. Die Auswertung arbeitet direkt auf den
gesicherten Falltabellen. Ein separater Zielordner erlaubt einen Vergleich
mit bereits versionierten Ergebnissen.

```bash
python3 Research/Study/analyze.py pilot --against trio --output Research/.build/analysis
for plan in primary stress settings model; do
    python3 Research/Study/analyze.py "$plan" --against ablation --output Research/.build/analysis
done
# Nach Abschluss der jeweiligen Referenzserie
python3 Research/Study/analyze.py primary --against trio --output Research/.build/analysis
```

- Jeder Vergleich benötigt exakt alle geplanten Fälle. Geprüft werden
  u. a. Spalten, Reizgleichheit, ganzzahlige Zeitschritte je Glukosebereich,
  Abdeckung, Tagesbilanz, Prüfereignisse und Zensierung. Eine korrekte
  Prüfsummenform beweist für sich allein keine Herkunft. Eine Neuprüfung
  der Rohwerte erfordert die vollständigen Simulationen.
- Alle Tabellenwerte kommen zuerst vom Arm `left_arm` (Adapt) und dann vom
  Arm `right_arm` (Vergleich). `difference` ist der Mittelwert der
  paarweisen Differenzen links minus rechts. `lower/equal/higher` und
  `profiles_*` zählen Paare und Profilmittel nach Vorzeichen. Größer
  ist bei TIR günstig und bei TBR ungünstig. `min_case` und `max_case`
  nennen je ein Extrembeispiel, bei Gleichstand das erste im Versuchsplan.
- `lo` und `hi` sind deskriptive 2,5- und 97,5-Perzentile aus 10 000
  Ziehungen mit Zurücklegen. PCG64, Start 20261226. Gleich viele virtuelle
  Profile je Ziehung wie beobachtet, alle Startwerte des jeweiligen
  Profils gemeinsam. Dieselbe Ziehungsmatrix für gleich große Gruppen.
  Stützstellen linear interpoliert. Für die Entscheidungsgrößen wird
  bis einschließlich Interpolation mit ganzzahligen Zählwerten und
  Brüchen gerechnet. Kleine Profilzahlen, Mehrfachvergleiche und
  modellbedingte Abhängigkeiten begrenzen jede Interpretation.
- `any_edit`, `any_rescue`, `hit*`, `false_shift` und
  `off_by_10pct_at_end` sind Anteile von 0 bis 1. `review_triggers`
  umfasst Änderungen einschließlich gesperrter und begrenzter Anlässe.
  `final_distance_from_baseline` bezeichnet den absoluten Abstand des
  letzten Tagesmedians vom relativen Startniveau 1. Dieser Abstand misst
  bei fortbestehender Änderung keinen Schätzfehler.
- Die JSON-Dateien enthalten je Richtung 7 Einzelprüfungen für den
  [Hauptentscheid](../PROTOCOL.md) sowie Erkennungszeiten bei festem
  Profil. `median_responders` gilt ausschließlich für Fälle mit Treffer.
  `restricted_mean` zählt alle Fälle bis zum Ende des jeweiligen Fensters.
  Bei einem Impuls werden Rückkehrzeiten für alle Fälle und für die
  Teilgruppe mit rechtzeitiger Reaktion getrennt angegeben. Eine schnelle
  Rückkehr kann auch bedeuten, dass der Regler vorher kaum reagiert hat.
  Beim Richtungswechsel bezieht sich die Erkennung auf die ersten 72 h.
  Bei lokaler Wirkänderung kann ein Ausschlag des globalen Faktors
  teilweise berechtigt sein. Nur bei `stable` wird er als Fehlreaktion gezählt.

## Zwischenstände der langen Referenzläufe

Für die ursprünglichen Binärdateien aus TA‑01 und TA‑02 gibt es eine
gesonderte Sicherung. Sie prüft Binärdatei, Manifest, Vollständigkeit
pro Profil und Reizgleichheit zu beiden prädiktiven Armen. Die Daten
werden aus den Rohverläufen neu berechnet. Es wird nur der lückenlose
Anfang der Profilfolge veröffentlicht. Eine Datei mit der Endung
`.partial.csv` dient ausschließlich der Sicherung. Keine Hochrechnung,
kein Einschluss in die gemeinsame Schlussauswertung.

```bash
python3 Research/Study/checkpoint.py primary trio Research/.build/confirm
# Nach Abschluss der ganzen Serie
python3 Research/Study/checkpoint.py primary trio Research/.build/confirm --finish
```

Der Abschluss verlangt zusätzlich ein leeres Fehlermanifest und bytegenaue
Übereinstimmung der neu bewerteten Ergebnisse mit der abgeschlossenen
Kampagne. Jede vorherige Teildatei muss exakt am Anfang dieses Exports
stehen. Für einen Neuaufbau auf einer anderen Maschine ist kein gleicher
Binär-Hash zu erwarten. Dort mit `campaign.py` in einen eigenen Ordner
schreiben und die vollständigen CSV-Dateien vergleichen. Ein gesicherter
Zwischenstand im Repository enthält komprimierte Kennzahlen. Für eine
vollständige Rekonstruktion noch nicht archivierter Einzelverläufe ohne
lokalen Cache ist ein erneuter Lauf erforderlich. Fertige Originale lassen
sich aus den [Profilarchiven](../Results/Originals/README.md) auslesen.
Die [Wiederaufnahme](../CONTINUITY.md) unterscheidet beide Fälle.

## Regressionsprüfung vollständiger Verläufe

`replay_audit.py` führt die prädiktiven Arme von TA‑01 mit einem neuen
Build aus und prüft die SHA-256-Werte der **vollständigen** Rohverläufe
direkt gegen die gespeicherten Tabellen. Eine erneute Berechnung auf
abweichenden Plattformen kann sich z. B. schon im letzten Dezimalzeichen
unterscheiden. Jede Abweichung bedarf einer gesonderten Untersuchung.

```bash
# Kurze Prüfung pro Plan mit beiden prädiktiven Armen
python3 Research/Study/replay_audit.py --only-sample
# Alle 1472 prädiktiven Läufe und zusätzlich ein vollständiger Trio-Lauf
python3 Research/Study/replay_audit.py --sample-trio
# Bei einer Änderung des gemeinsamen Simulators zusätzlich TA‑03, TA‑04 und TA‑05
python3 Research/Study/replay_audit.py --forecasts --sample-trio \
  --plans primary stress settings model transfer validation
```

Die erweiterte Liste enthält 5.720 prädiktive Läufe und ein
Original-Trio-Beispiel. Die beiden bisherigen prädiktiven Arme und
die drei TA‑04-Varianten werden in den sechs genannten Plänen geprüft.
Für jede der drei Gruppen mit weiteren Prüfplänen kommen die drei
zugehörigen prädiktiven Arme mit je zwei Prüfterminen hinzu.

Die gesonderte [Übertragungsstudie TA‑03](TRANSFER.md) hat eigene
Parameter und Startwerte. Für den zunächst geplanten einzelnen
Referenzlauf bleibt `checkpoint.py transfer trio Research/.build/transfer`
verfügbar. Der [technische Nachtrag vor Messbeginn](TRANSFER_EXECUTION.md)
ergänzt einen bedingten anderen Ablauf. Nur nach den folgenden
Kontrollen darf er die Einzelausführung für diese Messreihe ersetzen.

### Überprüfung der gemeinsamen Anfangsverläufe bei TA‑03

Die historische Einzeldatei unter `Research/.build/transfer/trio-study`
zu `d83535dab` bleibt unverändert. Das Studienprogramm zu
`8972ad309` zusätzlich als `Research/.build/transfer-prefix/trio-study`
bereitstellen. Es gelten die archivierten SHA-256-Werte beider
Linux-Binärdateien. Ein Neubau auf einer anderen Plattform ist ein
getrennter Versuch. Für die ersten drei Kontrollen werden wie bei
[TA‑02](PREFIX.md) die früheren Einzelläufe aus `confirm`,
`validation` und `prefix-single` gebraucht. Swift und Git müssen
auf dem Suchpfad liegen.

```sh
python3 Research/Study/transfer_direct.py --build
python3 Research/Study/transfer_prefix.py --foundation
python3 Research/Study/transfer_prefix.py --build --write
python3 Research/Study/transfer_series.py run
```

Der zweite Befehl erzeugt ein neues Archiv der unveränderten
Vergleichsrevision und wiederholt die 320 früheren Versuche. Der
dritte prüft alle 40 Kontrollfälle und ihre Eingabegeschichten.
Der letzte startet die eigentliche Messung in `transfer-reference`.
Nach der ersten vollständig geprüften Gruppe dort, frühestens
bei Vorliegen einer Datei `histories/*.audit.json`, zusätzlich die
beiden unabhängigen historischen Kontrollen ausführen.

```sh
python3 Research/Study/transfer_direct.py --followup --build
python3 Research/Study/transfer_series.py check
python3 Research/Study/transfer_series.py finish
```

`check` erzeugt Zwischenstände nur für lückenlos abgeschlossene
Profile mit jeweils zwei Startwerten. `finish` setzt alle 160
Fälle und die Übereinstimmung der beiden späteren Kontrollen voraus.
Zwischenstände bleiben von `analyze.py` ausgeschlossen. Nie die
Einzel- und Gruppenordner verbinden oder die Kontrollen in den
Messordner kopieren.

## Zweite Entwicklung TA‑04

Die Auswertung der alten Fehler hat zu einem [neuen Plan](FORECAST.md)
mit eigenen Testprofilen geführt. [Auswahl und Wiederaufnahme der Suche](FORECAST_SEARCH.md)
sind von der Hauptstudie getrennt. Das historische Programm zu Commit
`87448485d` kann die 42 bzw. 504 Entwicklungsfälle in einer einzigen
Ausgabe verdichten. Es verweigert die neuen Arme außerhalb der
Entwicklung. `forecast_audit.py --all` prüft die Messung mit dem
vorherigen TA‑01-Regler und dem Anfangszustand der neuen Kombination
in je 546 vollständigen Einzelläufen.

## Neue Versuchspläne

Die Fallgruppe `validation` bezeichnet hier ausschließlich die acht
reservierten synthetischen Profile von TA‑04. Jede Variante erhält 80
Verläufe. Der Name ist keine klinische Validierung. Die drei
[Pläne zur Prüfhäufigkeit](CADENCE.md) übernehmen die gleichen Profil-,
Zeit- und Ereigniskombinationen und verwenden jeweils zwei Prüftermine.

| Plan | Entsprechender Vergleich | Fälle je Arm |
|---|---|---:|
| `cadence` | `validation` | 40 |
| `cadence-primary` | `primary` | 160 |
| `cadence-transfer` | `transfer` | 80 |

Für TA‑04 liest `analyze.py --arm combined` die drei zusätzlichen
Varianten aus `Results/TA04`. Die unveränderten Auswertungen ohne diese
Angabe verwenden weiterhin den bereits festgelegten Arm `adapt`.
Dateinamen mit `-combined-vs-` sind stets Ergebnisse der zweiten
Entwicklung. Der Vergleich unterschiedlicher Häufigkeiten erfolgt getrennt
von der Auswertung bei gleich vielen Terminen.

### Sicherung der Folgestudien

Programmstand `98ed190012c85233d633048f2e64aa2e45074fc4`, Swift 6.2.3
unter Linux. Nach jeweils vollständig abgeschlossenen Kampagnen kann
`forecast_export.py` die neuen prädiktiven Arme archivieren. Der Export
erfordert die im Skript festgelegte Linux-Binärdatei, leere Fehlerlisten
und die exakte Reihenfolge der Fälle. Er prüft sämtliche Rohdaten-Hashes,
berechnet alle Kennzahlen neu und verlangt identische Reize, auch zwischen
zwei und fünf Prüfterminen. Der Aufruf ist für die Archivierung dieser
konkreten Messreihe gedacht. Zum unabhängigen Nachrechnen mit einem
neuen Build die Tabellen von `campaign.py` in einem neuen Arbeitsordner
mit den gesicherten Tabellen vergleichen. Keine älteren Resultate ersetzen.

```bash
# Erst tägliche Zeitpläne und zusätzlich bei TA-04 feste Einstellungen
python3 Research/Study/forecast_export.py validation
for plan in primary transfer stress settings model; do
    python3 Research/Study/forecast_export.py "$plan"
done
# Dann die zugehörigen selteneren Termine
for plan in cadence cadence-primary cadence-transfer; do
    python3 Research/Study/forecast_export.py "$plan"
done
```

Der Rohdatenordner der früheren Fallgruppen für die drei Zusatzarme
heißt `Research/.build/retrospective`, der für die drei selteneren
Prüfpläne `Research/.build/cadence`. Die Original-Trio-Läufe der
neuen Gruppe folgen separat den in dieser Datei beschriebenen Regeln
für `checkpoint.py`. Erst die Serie `validation` und dann die Serie
`cadence` abschließen, da die zweite auch die erste gegenprüft. Die
App-Projektionen `app_data.py --plan validation` bzw. `--plan cadence`
umfassen zehn bzw. fünf rein virtuelle Original-Trio-Fälle je Profil.
Letztere lassen Eingriffe nur bei Stunde 48 und 96 zu.

## TA‑06 · Unsichere Messungen

Die [Konstruktion gleicher Eingaben](AMBIGUITY.md) ist von der
[getrennten Störung beider Messkanäle](SENSOR.md) unabhängig.
Beide Aufbauten werden nur für das Studienprogramm kompiliert. Das
iPhone verwendet im Modellversuch weiterhin eine gemeinsame Messquelle.

```bash
Research/swift.sh test --filter 'AmbiguityTests|SensorTrialTests'
Research/swift.sh build -c release --product trio-study
python3 Research/Study/ambiguity.py
python3 Research/Study/sensor_runner.py --cache Research/.build/sensor-replication
python3 Research/Study/sensor_runner.py --cache Research/.build/sensor-replication --cache-only
```

Der zweite Aufbau prüft nach jeder vollständig berechneten Kombination
aus Regler, Profil, Startwert und Szenario alle 22 Verläufe und hält sie
lokal in einem einzelnen komprimierten Eintrag fest. Bei einer
Unterbrechung denselben Befehl für denselben Speicherordner wiederholen.
Mit `--binary` lässt sich explizit die bisherige Kopie im Ordner wählen.
`--plans primary`, `--plans transfer` und `--plans validation` beschränken
die Messung auf eine der drei Gruppen. Die Ordneridentität erfordert
denselben Programmstand, die unveränderte Fallmatrix und dieselben
Dateien `SENSOR.md` und `sensor.py`. Veränderte Versuche in einem neuen
Ordner durchführen.

Das Einzelkommando `trio-study sensor adapt 3 4101 stable` gibt die
ursprüngliche ungestörte CSV-Datei aus. Der getrennte Diagnosekanal liefert
JSON mit den Messungen, Modellzuständen, Bedarfsfaktoren und simulierten
Rettungen für jede vollständige Kombination. `sensor.py` rekonstruiert
beide Messkanäle und die vollständige Folge der simulierten
Kohlenhydratrettungen unabhängig in Python. Das Zusatzrauschen kann in
einem oder in beiden Messkanälen liegen. Die Auswertung hinterlegt die
Hashes beider Ausgaben, Zählwerte und Nenner je Verlauf.

Nach Vorliegen der vollständigen Einzelmatrizen erzeugt
`OPENBLAS_NUM_THREADS=1 python3 Research/Study/sensor_report.py` pro Gruppe
3.906 Effektschätzungen mit gepaarten Profilintervallen. Die Option
`--plans` wählt Gruppen wie bei der Messung aus. Erforderlich sind auch
die archivierten Auswertungen von TA‑01, TA‑03 und TA‑04. Jede Zeile 00
wird gegen diese geprüft. Ein abweichender Nenner, eine Lücke in der
Fallliste oder ein mehrfach verwendeter Diagnosedatensatz stoppt die
Auswertung. Die Zahlen in den Einzelmatrizen sind Takte oder Ereignisse,
`response` ist ein Indikator. Zuordnung für die Effekttabellen

| `contrast` | `left` | `right` |
|---|---|---|
| `controller_channel` | (10 + 11) / 2 | (00 + 01) / 2 |
| `rescue_channel` | (01 + 11) / 2 | (00 + 10) / 2 |
| `interaction` | 11 − 10 | 01 − 00 |
| `both_vs_ordinary` | 11 | 00 |
| `difference_of_changes` | 11 − 00 der Kombination | 11 − 00 des ersten Entwurfs |

`difference` ist jeweils der Mittelwert der gepaarten Differenzen links
minus rechts. `lo` und `hi` beruhen auf ganzen virtuellen Profilen.
Zielzeit, niedrige Zeit, Folgetag und Anteile mit Faktorenreaktion
oder Ausschlag bei stabilem Bedarf werden in Prozentpunkten verglichen.
Die übrigen Größen behalten ihre Einheit pro sechstägigem Verlauf.
Für den Reglerkanal beziehen sich die Anteile ausschließlich auf die
vorhandenen Messungen, für das Modell stets auf alle 1.728 Takte.

Für die explorative [zeitliche Zuordnung von Tiefs](MEAL_TIMING.md)
nach früheren Meldungen müssen die Trace-Ordner aus `confirm`,
`transfer`, `retrospective` und `validation` noch vorliegen. Die
Eingabe `--cache` bezeichnet den gemeinsamen übergeordneten Ordner.
`python3 Research/Study/meal_timing.py` prüft die Rohdaten gegen ihre
gesicherten Hashes, rekonstruiert alle acht Zeitanteile und zählt
die Rettungen erneut. `--trio --plans primary` erzeugt entsprechend nur
die vollständige ursprüngliche Referenzserie dieser Gruppe.

### Zusätzliche Prüfung des Lernstillstands in TA‑06b

`python3 Research/Study/gap_history.py --cache Research/.build/sensor-replication`
benötigt den vollständigen TA‑06b-Cache und die drei Einzelmatrizen.
Es prüft deren Hashes, die genaue Lage aller Lücken und die Zeit der
letzten Änderung des Faktors. Mit `--source` und `--output` sind
abweichende Ordner für die Eingabe- und Ausgabetabellen möglich.
Die nachträgliche Diagnose erhält keine Verbindung zur Auswahl von TA‑07.

## TA‑07 · Fortsetzungen ab einer Mahlzeitenmeldung

[Plan und Fallmatrix](FORKS.md) · [Merkspeicher](../Model/MEAL_MEMORY.md).
Die zusätzliche Planung betrifft ausschließlich die numerische Strecke
und ändert die abgesicherten Vergleiche der älteren Verfahren nicht.

```bash
Research/swift.sh test --filter 'EvolutionTests|MealMemoryTests|MealForkTests|ForecastDesignTests'
Research/swift.sh build -c release --product trio-study
work=Research/.build/forks-replication
python3 Research/Study/fork_runner.py --cache "$work" --pilot
python3 Research/Study/fork_runner.py --cache "$work" --output "$work/tables"
python3 Research/Study/fork_runner.py --cache "$work" --cache-only --output "$work/tables"
```

Der technische Vorlauf prüft je eine Fallkombination pro Vorgeschichte
und veröffentlicht keine Lerntabelle. Das Tagesmodell, die gesamte
Rückkopplung, die 41 Eingangswerte und alle vier möglichen
Fortsetzungen bleiben auf die sechs Entwicklungsprofile begrenzt.
Für den Einzelfall `trio-study forks 901 9033 gap` liefert die
Standardausgabe die acht Tage lange tatsächlich für das Training
verwendete simulierte Vorgeschichte. Auf dem Diagnosekanal stehen
die Merkmale vor jeder Aktion und die jeweiligen späteren
Messfolgen. Diese Schnittstelle besitzt keine Option zum Einlesen
eines Patientenverlaufs.

Die Zuordnung der Stufen hängt nur von Profil, Startwert und Takt ab.
Die beiden Mischungen verwenden einen separaten SplitMix64-Zähler
wie in `meal_forks.action` und `MealForks.schedule`. Erste Mischung
mit Restklasse modulo vier, zweite mit Restklasse modulo sechs
und dreifachem Gewicht für Stufe 0. Der Zähler läuft auch an Takten
ohne Meldung. Die Zuordnung künftiger Takte wird den Merkmalen nie
hinzugefügt.

Pro Ausgangslauf eine atomar gesicherte Datei. Nach Unterbrechung
denselben Aufruf wiederholen. Die Manifestprüfung bindet das Programm,
beide Plandateien, die Liste aller 2.016 Fälle sowie die Auswertung.
Eine andere ausführbare Datei mit `--binary` erfordert einen neuen
Speicherordner. Die Endausgabe enthält Quellenreferenzen, nicht
verwendete späte Meldungen, verlustfrei verdichtete Merkmale und
Ereigniszahlen sowie eine Prüfsumme über die **entpackte** Tabelle.
Nur vollständige, über alle vier Kopien gepaarte Daten gehen in diese
Tabelle ein. Die Rohverläufe bleiben wie bisher im lokalen Cache.

### Fit und Übertragung nach Swift

Erst nach vollständiger [Datenerzeugung](FORKS.md) und Festlegung
der [Auswahl](FORK_SELECTION.md). Python 3.12.14, NumPy 2.3.5,
scikit-learn 1.8.0. Der Prüfer liest die entpackte Zeilenfolge
und alle Quellenbelege. Der erste Fit mit `--write` legt fehlende
Dateien an und verweigert das Überschreiben anderer Ergebnisse.
Ohne diesen Schalter werden die Modell- und Berichtdateien
bytegenau gegen den neu berechneten Fit geprüft.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 Research/Study/meal_forest.py --write
Research/Support/meal_parity.sh
```

Der zweite Befehl erzeugt die Zahlenvektoren in einem temporären
Ordner und baut einen kleinen separaten Prüfer mit derselben
Swift-Implementierung für die Baumauswertung. Dieser vergleicht zwölf
ganzzahlige Vorhersagesummen und 18 Entscheidungen je Vorgeschichte.
Er meldet nur Anzahlen oder einen Fehler. Die vollständige
Reproduktion mit einem lokal neu gebauten Studienprogramm erfolgt
jeweils in einem eigenen Ordner. Dafür bei `meal_forest.py`
`--folder`, `--binary` und `--swift` gemeinsam auf die neuen
Tabellen, die dabei verwendete Datei `trio-study` und eine neue
Ausgabedatei setzen. Rechner- oder Paketunterschiede können auch
bei gleichem Aufbau einen anderen Fit erzeugen.

### Auswahl mit erneuter Simulation jeder Entscheidung

Die Variante TA‑07 verwendet die bisherige Kombination mit Index
477. Der vollständige Swift-Stand der Auswahl ist `fdd7fc429`.
Die Skripte `meal_search.py` und `meal_runner.py` gehören zum
Stand `93f611516`, die unabhängigen Prüfer zu `2e35098ef`.
Genau die im Archiv benannte Binärdatei bleibt für eine Wiederaufnahme
erforderlich. Die Versionsbindung bezieht sich auf den erzeugten
Maschinencode. Bei lokalem Neubau den Vergleich in einem eigenen
Ordner ausführen. Die folgenden Befehle setzen ein vollständiges
Checkout des Entwicklungsbranches einschließlich der archivierten
Modelle voraus. Für die damalige Linux-Umgebung siehe Projektstart.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TZ=Europe/Berlin
Research/swift.sh build -c release --product trio-study
work=Research/.build/meal-independent
bin=AlgorithmPackage/.build/release/trio-study
python3 Research/Study/meal_runner.py --cache "$work" --binary "$bin" --output "$work/tables"
python3 Research/Study/meal_audit.py --cache "$work" --output "$work/tables"
python3 Research/Study/meal_freeze.py --folder "$work/tables" \
  --binary "$work/trio-study" --swift "$work/MealSelection.swift" --write
```

Für den erneuten Vergleich mit einer bereits angelegten lokalen
Messung bei beiden Messskripten `--cache-only` angeben. Ohne diese
Option werden ausschließlich fehlende vollständige Einheiten erzeugt.
Der Schnelltest des archivierten Bestands nach Festschreibung ist
`python3 Research/Study/meal_freeze.py`. Er rechnet die Rangfolge
aus den Zählwerten nach und prüft das vollständige Verzeichnis der
Wiederholungen. Nur `meal_audit.py` wiederholt auch die einzelnen
synthetischen Verläufe bzw. prüft deren vollständige Rohdaten.

Die jeweils ersten beiden Tage gehören zum Lernverlauf. Die
Spalten `counts_0` bis `counts_3` enthalten die Kombination mit
dem Einlauf. `assessed_0` bis `assessed_3` beziehen sich nur auf die
sechs folgenden Tage. Die vier Werte addieren sich pro Lauf zu 24
bzw. 18. Bei der Störung ohne gemeldetes Mittagessen fehlen genau
sechs Meldungen. Bei der Kontrolle für Messausfall fehlen nach
dem Einlauf **täglich vier Stunden**, die Ereignisse bleiben
grundsätzlich erhalten.

Der vollständige Einzelprüfer hält die gespeicherten Takte und Stufen
zunächst zurück. Er baut die Erinnerung nur aus früheren Entscheidungen
und bereits verfügbaren Beobachtungen auf. Die ursprüngliche Eingabe
folgt aus dem künstlichen Profil. Für die zweite Modellfamilie löst der
Prüfer das Gleichgewicht algebraisch, unabhängig von der Halbierung des
Intervalls im Swift-Code. Spätere Schritte und der verborgene Zustand
fließen nur in die nachträgliche Auswertung ein. Als Fehler gilt
auch eine identische Gesamtzahl mit vertauschten Einzelentscheidungen.

### Original-Trio bei identischen Vorgeschichten prüfen

Das [Verfahren zur gemeinsamen Vorgeschichte](PREFIX.md) ist eine
technische Option für neu begonnene Messreihen. Aufbewahrung der
ursprünglichen Direktläufe in den Verzeichnissen `confirm`,
`validation` und `dynamic` unter `Research/.build/` wie oben.
Für die erste Serie ist der Stand des Swift-Programms `83dc60fd4`.
Der Kontrollschritt vergleicht 30 Rohdateien und prüft alle
Äquivalenzklassen. In der Entwicklungsumgebung liegen die drei
Bündel zunächst in `Research/.build/prefix/probes/`. Die folgenden
Aufrufe setzen die archivierten Binärdateien und Direktläufe voraus.

```bash
product=Research/.build/prefix
cache=Research/.build/sigmoid
python3 Research/Study/prefix_controls.py --batch "$product" --build --write
python3 Research/Study/prefix_series.py primary run --product "$product" --cache "$cache"
python3 Research/Study/prefix_series.py primary check --product "$product" --cache "$cache"
python3 Research/Study/prefix_series.py primary finish --product "$product" --cache "$cache"
```

Bei Abbruch übernimmt derselbe Aufruf nur nachgewiesen vollständige
Zehnergruppen. Für parallele, getrennte Gruppen beim Start mit
`--subjects` die Profile explizit ohne Überschneidung zuteilen.
Der Zwischenschritt `check` veröffentlicht vollständige aufeinander
folgende Profilblöcke. Der Abschluss verlangt alle Fälle. Alle
abgelegten Kurven, Vorgeschichten und Reizfolgen werden erneut
gelesen und geprüft. Ein übliches lokales Neubauen kann andere
Maschinencodes liefern. Für eine unabhängige Reproduktion die
frisch erzeugten vollständigen Rohkurven einzeln mit den SHA‑256-Werten
der veröffentlichten Tabelle vergleichen. Die historischen
Signaturprüfungen nie durch das Eintragen anderer Hashes abschalten.

### Zusätzliche Kapazität für laufende Einzelserien

Auf Linux und macOS kann für eine zeitaufwendige bestehende
Einzelserie ein weiterer Prozess mit derselben historischen
Binärdatei komplette künftige Fälle vorab berechnen. Er verändert
keine Programme, Manifeste, abgeschlossenen Messungen oder
Zusammenfassungen. Der Hauptlauf bleibt aktiv und liest diese
Fälle beim Erreichen der betreffenden Stelle wie bei der regulären
Wiederaufnahme. Beispiel für zehn weitere direkt berechnete Fälle
der logarithmischen Option im bisherigen lokalen Messordner.

```bash
python3 Research/Study/prefetch.py primary logarithmic Research/.build/dynamic --lead 8 --limit 10
```

Der zweite Prozess bestätigt vor und nach jedem Fall Binärdatei,
Zeitzone und vollständigen Plan gegen die historischen Kennungen.
Er lässt mindestens vier offene Fälle für die bestehende
Vorwärtsverarbeitung frei. Das Standardpolster beträgt acht.
Die Sperrdatei erlaubt nur einen Zusatzprozess pro Position.
Wenn andere Reihen enden, können weitere freie Kapazitäten an
dieselbe Einzelserie gehen. Dafür mit dem Standardabstand und
zusätzlich `--slot 1` bzw. `--slot 2` starten. Diese Prozesse
lassen 24 bzw. 40 noch offene Fälle vor sich und hören früher auf.
Die erste Position und ihr bestehender Sperrdateiname bleiben
unverändert. Der Abstand allein ist kein Schutz vor Doppelarbeit.
Die abschließende Prüfung bei einer Kollision gilt für alle.
Jeder Helfer berechnet vollständige unabhängige Einzelfälle.
Er veröffentlicht eine fertig bewertete Rohdatei exklusiv über
einen weiteren Verzeichniseintrag auf demselben Dateisystem.
Bei gleichzeitiger Fertigstellung müssen die entpackten Bytes
identisch sein. Nach einer Unterbrechung kann der reguläre
Hauptlauf allein fortfahren. Maßgeblich bleiben seine Fehlerliste
und die unabhängige Prüfung durch `checkpoint.py`. Keine Anwendung
in den Reihen mit gemeinsamer Vorgeschichte.

Bei konkurrierenden Prozessen kann `--extended` die zulässige
Wandzeit eines Hilfslaufs von 1.200 auf 3.600 Sekunden erhöhen.
Aufruf, Messschritte, Zeitachse der Simulation, Zeitzone, Bewertung,
Kompression und exklusives Veröffentlichen bleiben identisch.
Auch bei diesem Modus wird ein abgebrochener oder unvollständiger
Verlauf vollständig verworfen. Ein Test vergleicht Argumente und
Dateien mit dem unveränderten Einzelaufruf in `campaign.py`.

Eine bereits versuchte, wegen Zeitüberschreitung fehlende
Einzeldatei kann im selben geprüften Ordner mit
`--retry VOLLSTÄNDIGER-FALLSCHLÜSSEL` erneut berechnet werden.
Nur ein Eintrag der festgelegten Matrix ist zulässig. Keine
vorhandene Datei wird überschrieben. Nach Ende des Hauptlaufs
muss dessen vollständiger Aufruf wiederholt werden. Er prüft
alle Fälle und erstellt den neuen Fehlerbericht selbst. Mit
einem Fehler im Protokoll ist kein Abschluss zulässig.

Für den Rest einer Einzelserie können frei gewordene Prozesse vom
anderen Ende der Liste aus arbeiten. Das betrifft ausschließlich
`primary` mit der logarithmischen Option und die Originalreihen
`model` und `cadence`. Ein Beispiel für einen Prozess mit höchstens
zwei weiteren vollständigen Verläufen nach Ende der Vorabprozesse
mit großem Abstand.

```bash
python3 Research/Study/tail_cases.py primary Research/.build/dynamic --reserve 4 --limit 2
```

Diese Helfer reservieren ihre Fälle untereinander exklusiv und
nutzen denselben historischen Einzelaufruf wie `--retry`. Sie wählen
allein anhand der feststehenden Reihenfolge und der Existenz von
Dateien. Für die Vorwärtsverarbeitung bleiben mindestens vier offene
Positionen frei. Solange `prefetch.py` mitläuft, den Abstand mit
`--reserve` größer als dessen längsten Vorlauf wählen. Ein Überholen
zwischen den Prozessen bleibt möglich. Bei Kollisionen prüft der
Helfer wie oben die entpackten Bytes. Ausschließlich der normale
Hauptlauf erstellt den Abschlussbericht und `checkpoint.py` prüft ihn.

### TA‑07 und TA‑08 nach der Auswahl

`8042d9fb1` ist der Programmstand der vier prädiktiven Arme und der
Trio-Referenz der dritten Hovorka-Gruppe. Mit der zu diesem Stand
gehörenden Release-Datei und abgeschlossener Auswahl aus TA‑07
für die Kohorten `coordination`, `primary`, `transfer`, `validation`
und `stress` ausführen. Die Aufrufe mit `--cache-only` wiederholen
die Rekonstruktion aus den vollständigen Rohdaten.
Die Serie `coordination` enthält genau die neuen Profile 301–308.
Für TA‑08 ist die zweite Modellfamilie auf 101–108 und 201–208
beschränkt. Die Rohdaten der Sensormessungen TA‑06b sind dort
als zusätzliche Kontrolle erforderlich.

```bash
export OPENBLAS_NUM_THREADS=1
product=Research/.build/coordination
python3 Research/Study/coordination_runner.py --cache "$product" --binary "$product/trio-study"
python3 Research/Study/meal_followup.py
for plan in coordination primary transfer validation stress; do
    for other in combined constant current; do
        python3 Research/Study/analyze.py "$plan" --arm memory --against "$other" --output Research/Results/Analysis
    done
done
# Erst nach allen 30 Kontrollen pro Programm die Originalreferenz starten.
cache=Research/.build/coordination-reference
python3 Research/Study/prefix_controls.py --batch "$product" --build --output Research/Results/TA07/prefix-controls.json --write
python3 Research/Study/prefix_series.py coordination run --product "$product" --cache "$cache"
python3 Research/Study/prefix_series.py coordination finish --product "$product" --cache "$cache"
python3 Research/Study/analyze.py coordination --arm memory --against trio --output Research/Results/Analysis
python3 Research/Study/app_data.py --plan coordination --write
python3 Research/Study/app_data.py --plan coordination
product=Research/.build/gaps
python3 Research/Study/gap_runner.py --cache "$product" --binary "$product/trio-study"
python3 Research/Study/gap_report.py
```

Die Primärverfahren sind an [die Auswahl](FORK_SELECTION.md)
und [die Lückendefinition](GAPS.md) gebunden. Die vorab festgehaltene
Ausführung bleibt unverändert. `meal_followup.py` beschreibt die
Verteilung der Eingriffe über die Tage und ihre Übereinstimmung mit
den unveränderten Kontrollverläufen.

### TA‑09 zum Vorlauf der Modellprüfung

Der [Plan](NOTICE.md) unterscheidet die automatische Prüfung von
der simulierten Einladung. In `Research/.build/notice-training` liegt
das historische Studienprogramm für die Entwicklung dieser Regel.
Es liefert je Aufruf beide täglich geprüften Reglerwelten und die
fünf Tagesfenster samt Eingangsvektoren. Die vollständige
Rekonstruktion überprüft vor jedem Zugriff der Regression die
zeitliche Trennung und alle Ereignislabels erneut.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
product=Research/.build/notice-training
python3 Research/Study/notice_capture.py --cache "$product" --binary "$product/trio-study" --pilot
python3 Research/Study/notice_capture.py --cache "$product" --binary "$product/trio-study"
python3 Research/Study/notice_fit.py --write
python3 Research/Study/notice_lock.py --write
```

Nur für den ersten Erzeugungslauf ist `--write` notwendig.
`notice_fit.py` vergleicht Gewichte, Schwellen, Gruppen und
Quellcode mit dem festgeschriebenen Stand. Die letzte Überprüfung
berechnet die Vektoren in Swift aus den jeweils ersten 216 Werten
neu und kontrolliert 50.400 ganzzahlige Rangwerte. Nur vollständige
Übereinstimmung erzeugt den Prüfvermerk `Training/parity.json`,
ohne den die Folgeauswertung gesperrt bleibt. Als Versionen
für die Reproduktion sind Python 3.12.14, NumPy 2.3.5,
SciPy 1.17.0 und scikit-learn 1.8.0 vorgesehen.

Für die [fünf geschlossenen Terminpläne](NOTICE.md) nach der
Festschreibung wird ein zweites Studienprogramm benötigt. Zu den
Eingaben gehören die Tabellen von TA‑05 (wo vorhanden) und TA‑07.
Die Auswertung prüft pro täglichem Verlauf den Hash über 2.304
Takte. Jede Folgerung über die Terminwahl stützt sich auf die
fünf tatsächlichen Prüfereignisse und ihre ausgelassenen Anlässe.

```bash
product=Research/.build/notice
python3 Research/Study/notice_runner.py --cache "$product" --binary "$product/trio-study" --pilot
python3 Research/Study/notice_runner.py --cache "$product" --binary "$product/trio-study"
python3 Research/Study/notice_report.py
# Zusätzlich je vollständiger unveränderter Trio-Referenz, beispielsweise
python3 Research/Study/notice_report.py --plans coordination --trio
```

Der ursprüngliche Messordner verlangt den hinterlegten Hash der
Binärdatei. Bei einem Neubau jeweils einen eigenen Ordner für
`--cache` und `--output` verwenden. Der Datenauswertung mit
`notice_report.py` dann die neue Binärdatei über `--binary` und
den neuen Ergebnisordner als `--root` und `--output` mitgeben.
Mit `--cache-only` liest der Studienlauf alle fünf Verläufe aus
dem lokalen Archiv und wiederholt die unabhängige Kontrolle.

### TA‑09b zur Erreichbarkeit von Änderungen

Die [Folgeuntersuchung](REVIEW_BOUND.md) verwendet die unveränderten
Ränge aus TA‑09 für die frühe Planung und die algebraische
Entscheidung an einem zweiten Kontrollpunkt. Der reine
Zehnminutenarm erhält keine Ränge. `review_bound.py` überprüft
die Berechnung einschließlich aller relevanten Restfenster bis
15 Minuten und die kombinierte Rangliste der Kalibrierung.

```bash
export OPENBLAS_NUM_THREADS=1
product=Research/.build/timing
python3 Research/Study/review_bound.py
python3 Research/Study/timing_runner.py --cache "$product" --binary "$product/trio-study" --pilot
python3 Research/Study/timing_runner.py --cache "$product" --binary "$product/trio-study"
python3 Research/Study/timing_report.py
# Zusätzlich je vollständiger unveränderter Trio-Referenz
python3 Research/Study/timing_report.py --plans coordination --trio
```

Der vollständige Verlauf wird mit den Tagesereignissen aus dem
unabhängigen Beobachter geprüft. Wenn nur die fünf
Ereigniskennzeichen auf den täglichen Wert gesetzt werden, muss
der ganze Datenstrom exakt den früheren Hash aus TA‑07 ergeben.
Das betrifft auch alle Reglerausgaben und Modellzustände im
Export. Ein im täglichen Verlauf ausgeführter Eingriff darf
niemals ausgelassen werden. Diese Eigenschaft erlaubt, die
unveränderten Glukoseendpunkte und Zeitmaße der täglichen Reihe
zu verwenden. Die Berichte setzen die vollständigen archivierten
TA‑09-Vergleiche je Gruppe voraus. Für einen Neubau gelten die
gleichen separaten Ausgabe- und Messordner wie bei TA‑09.

## Zustandsmodell TA‑10

[Plan und Datentrennung](REGIMES.md) · [Definition der 25 Eingaben](../Model/REGIME_INPUT.md)

Die synthetischen Geschichten für die Beobachtungsschätzung erzeugt
der Swift-Stand `68046dfe74cbfd69cd7b18d8c9803f33813b4df6`. Ein
Release-Exemplar unter `Research/.build/regime-data/trio-study` für
alle Gruppen verwenden. Für einen neuen Build ein eigenes
Cache-Verzeichnis und Ergebnisziel wählen. Der Pilot benutzt einen
eigenen Unterordner im temporären Arbeitsbereich.

```sh
python3 Research/Study/regime_runner.py pilot --write
python3 Research/Study/regime_runner.py fit --write
python3 Research/Study/regime_runner.py stopping --write
```

Der jeweilige Aufruf mit `--cache-only` und ohne `--write` prüft
jede einzelne vollständige Rohdatei neu gegen den veröffentlichten
Stand. Der Hash der Stundentabelle bezieht sich auf die entpackten
Bytes. Eine unterbrochene Erzeugung kann unter derselben Identität
fortgesetzt werden. Leere Eingabefelder bleiben fehlend. Die Spalten
`target`, `last_log` und `previous_factor` dürfen niemals in den
Eingabevektor gelangen.

Die späteren Gruppen `calibration` und `test` erst nach der
jeweils im Plan festgelegten Auswahl öffnen. Die Studienprogramme
verarbeiten hier nur die erlaubten künstlichen Profile und Startwerte.

### TA‑10 · Verteilung über Zustände aus einer Stunde

[Algorithmus, Optimierung und Übertragung](REGIME_FIT.md) sind
getrennt festgelegt. Die Nachrechnung benötigt Python 3.12,
NumPy 2.3.5 und pandas 2.2.3 sowie für die Vergleichsprüfung
Swift. Für eine exakte Wiederholung dieselben BLAS-Bibliotheken
und dieselbe Zielarchitektur verwenden. Die 25 zulässigen
Eingabefelder sind in `regime_audit.FIELDS` festgeschrieben.
Die unveränderten Lerndateien einer archivierten Ausführung
reichen für die folgenden Schritte aus.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 Research/Study/regime_table.py fit
python3 Research/Study/regime_table.py stopping
python3 Research/Study/regime_fit.py --write
python3 Research/Study/regime_parity.py --write
```

Ohne `--write` gegen die archivierten Dateien rechnen.
`regime_fit.py` schreibt bei der Ersterzeugung alle 72
Verlustwerte, beide gewählten Epochen, die auf die Gitterpunkte
verteilte Trainingsmasse, die nach Gruppe und Verfahren
aufgeteilten Fehler sowie die portable Funktion in Python-
und Swift-Darstellung. Eine geänderte Tabelle darf nicht mit
einer älteren Schätzung vermischt werden. `regime_parity.py`
kompiliert nur die ganzzahlige Klassifikation, die generierten
Parameter und den separaten Prüfer. Dieser sieht ausschließlich
die Eingabematrix mit den zu erwartenden elf Werten je Zeile.
Kein Regler, keine simulierte oder physische Pumpe.

### TA‑10a · Getrennte Prüfung der Erinnerung

[Suchraum und sechs festgelegte Verfahren](REGIME_TRACKING.md).
Die Abstimmung folgt auf das eingefrorene Beobachtungsmodell und
dessen vollständigen Swift-Abgleich. Gleiche Python-Umgebung und
gleiche beiden Threadbegrenzungen wie beim Anlernen.

```sh
python3 Research/Study/regime_runner.py calibration --write
python3 Research/Study/regime_select.py --write
python3 Research/Study/regime_state_parity.py calibration --write
```

Suchergebnisse und Swift-Auswahl sichern, **dann erst** die
getrennten Testgeschichten erzeugen. Das System zur Klassifikation
einzelner Stunden bleibt beim bisherigen Stand. Die beiden
Ausführungen des Zustandsmodells verarbeiten dieselben ganzzahligen
Netzausgänge. Der separate Prüfer gleicht alle Zellen und acht
abgeleitete Größen in jedem Schritt ab. Ein vierter technischer
Durchgang ergänzt vorgegebene Profilwechsel und Lücken. Er wird
nicht als Glukoseexperiment gewertet.

```sh
python3 Research/Study/regime_runner.py test --write
python3 Research/Study/regime_state_parity.py test --write
python3 Research/Study/regime_tracking.py --write
```

Der zweite Satz Verläufe hat neue Startwerte in den bekannten
Entwicklungsprofilen. `previous` bezeichnet den tatsächlichen
historischen Regler des jeweiligen Ausgangsverlaufs. Abweichungen
seiner Schätzgröße gegenüber der virtuellen Wahrheit sind keine
TIR-Differenzen. Für die spätere Anwendung ist ein eigener
Versuch mit Rückkopplung erforderlich.

## TA‑10b · Geschlossene Rückkopplung

[Versuchsplan](REGIME_FEEDBACK.md). Die vier Bedingungen bilden
je zwei eigene Welten mit gleicher Mahlzeitenregel und unterschiedlicher
Profilprüfung. Ein Eingriff gilt nur ab seinem Zeitpunkt. Die
Zeitreihen dürfen sich zwischen Prüfregeln frühestens am ersten
Termin unterscheiden. Bei gleicher Ausgangsgeschichte werden
exogene Eingaben und Messlücken byteweise bzw. nach identischer
numerischer Darstellung abgeglichen. Der Zeitraum der Kennzahlen
beginnt bereits nach 20 Stunden.

Das eigentliche Swift-Programm stammt aus
`d9e63abd882d609e5599e371fd776ad22dc353a2` und hat hier die
SHA-256 `1c86b5af419c6266502c86a02e837329d00051acdadd46ffd0e108e77d8668b1`.
Wie bei den übrigen eingefrorenen Studien wird der Originalstand
für das Programm und der spätere Stand für die Auswertung genutzt.
Neue Binärdateien und ihre Metadaten niemals in einen bereits
begonnenen Lauf mischen. Die Prüfsumme kann sich bei einer anderen
Übersetzung unterscheiden. Für eine unabhängige Neuerzeugung
`--binary`, `--cache` und `--output` in einem eigenen Arbeitsbereich
angeben und `regime_freeze.py` mit `--binary`, `--folder` und `--swift`
aufrufen. Beim späteren Test muss die festgeschriebene Swift-Datei
dieses Durchgangs im erwarteten Pfad des eigenen Arbeitsbereichs liegen.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 Research/Study/regime_scan.py pilot
python3 Research/Study/regime_verify.py pilot
python3 Research/Study/regime_scan.py search --write
python3 Research/Study/regime_verify.py search --write
python3 Research/Study/regime_freeze.py --write
```

Der technische Vorlauf prüft zwei gesonderte Startwerte. Geschrieben
werden nur lokale Cachedateien in `Research/.build/regime-feedback/campaign`.
Die Suche umfasst 384 Datensätze mit jeweils 148 Zusammenfassungen.
`regime_selection.py` rechnet die Reihenfolge aus den Zählern mit
exakten Brüchen nach. Die unabhängige Prüfung ruft für die erste
Wahl und die bisherigen Verfahren jeweils vollständige Historien
ab. `regime_check.py` enthält den Nachbau von Profilprüfung,
virtuellen Quittungen, Lernsignalen und Kennzahlen.
`regime_verify.py` sortiert die Paare und bricht bei unvollständigen
oder abweichenden Daten ab. Bei einer Unterbrechung denselben
Befehl mit demselben Programm wiederholen. `--cache-only` erzwingt
bei Suche und Prüfung das erneute Lesen sämtlicher lokalen Daten
ohne neue Läufe. Der Rohdatencache wird nicht versioniert.

Erst nach Prüfung und Sicherung von `choice.json` und
`Generated/RegimeChoice.swift` die neuen Startwerte öffnen.
Für die archivierte Auswahl genügt zur Nachprüfung der erste
Befehl allein. Der zweite Befehl erzeugt bei Bedarf die
6.144 zurückgehaltenen Verläufe.

```sh
python3 Research/Study/regime_freeze.py
python3 Research/Study/regime_verify.py test --write
```

Die getrennten Auswertungen erfassen kurzfristige Reaktionen und
den Zeitraum nach der ersten Störung. Ausschließlich feste Profile
tragen zur Reaktionszeit des automatischen Signals bei. Bei zwei
getrennten Störungen endet die Auswertung des ersten Rückwegs
spätestens am Beginn der nächsten. Der erste Folgetag ist
entsprechend kürzer und wird gesondert behandelt.

Nach erfolgreichem Rückkopplungstest alle Tabellen gemeinsam
gemäß [REGIME_OUTCOMES.md](REGIME_OUTCOMES.md) erzeugen.

```sh
python3 Research/Study/regime_followup.py --write
```

`effects.csv` zeigt die gepaarten Differenzen unter beiden
Glukosegrößen. Für Zeitanteile sind die Ausgangswerte Prozent,
die Differenzen Prozentpunkte. Für Ereignisse sind die
Ausgangswerte Summen, die Differenzen mittlere Änderungen je Fall.
`post-pulse.csv` gilt nur für die begrenzten Rückkehrfenster.
`response.csv` behält fehlende Treffer im Nenner.
`effects.json` enthält die exakten Brüche der Risikogrößen.
Der Aufruf ohne `--write` prüft alle vier veröffentlichten
Dateien. Er erfordert die vollständigen Testbelege.

## TA‑10c · Die früheren Vergleichsreihen wiederholen

[Plan und Fallzahlen](REGIME_REFERENCE.md).
`regime_reference.py` liest aus der festgeschriebenen Auswahl
den Index, den der Prüfstand in seinen Belegen ausweisen muss.
Es gelten die unveränderten alten Falllisten. Die Kontrolle
`combined` muss bei allen sieben Gruppen mit den archivierten
Kurven übereinstimmen, für `memory` gilt das in fünf Gruppen.
Gültige Plannamen sind `primary`, `transfer`, `validation`,
`coordination`, `stress`, `settings` und `model`.
Der Prüfer arbeitet je Plan in einem abgetrennten Verzeichnis.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 Research/Study/regime_reference.py primary --probe
python3 Research/Study/regime_reference.py primary --write
python3 Research/Study/regime_contrasts.py primary --write
```

Der erste Aufruf testet nur die erste Welt. Bei einer
Unterbrechung denselben Befehl für die ganze Reihe wiederholen.
Mit `--cache-only` alle lokalen Rohdaten ohne Neuerzeugung
erneut prüfen. Die Vergleichsberichte verwenden die ursprünglichen
14 Bedingungen. Zusatzzeilen mit `post_` bezeichnen das
24-Stunden-Fenster nach Ende einer zeitweiligen Änderung.
`-losses.csv` gibt ungünstige Einzelpaare, ihre Anzahl und
die gezählten Prüfgelegenheiten, Profileingriffe und Rettungen
an. Eine Geschichte mit mehreren Verschlechterungen trägt
einmal zu `any_worse` bei.

Erst nach Abschluss der jeweiligen Original-Trio-Reihe und
Prüfung ihrer Fallliste den zweiten Vergleich erzeugen.

```sh
python3 Research/Study/regime_contrasts.py primary --trio --write
python3 Research/Study/regime_contrasts.py primary --trio
```

Der erste Befehl benötigt die ursprünglichen Rohdaten für die
Rückkehrfenster. Der zweite reproduziert die Berichte aus den
veröffentlichten Zählern und Kurvenprüfsummen. Mit `--raw`
wieder auf die gespeicherten vollständigen Verläufe zurückgreifen.

## TA‑11 · Gemeinsame Reizfolge und unterschiedliche Startabweichung

[Studienplan](OFFSET.md) · [Ausführung und Datenschema](OFFSET_RUN.md)

Vier neue Modellprofile nach der geprüften TA‑10b-Auswahl.
Die Referenz umfasst 80 Verläufe. Der neutrale Zusatzeingang
ist nur für die acht prädiktiven Arme definiert. Mehrere
Anfangsbedingungen desselben virtuellen Modells müssen in der
Unsicherheitsrechnung zusammenbleiben.

## TA‑12 · Erforderlichkeit im Modell

[Fragestellung, Beweis und Grenzen](NECESSITY.md) ·
[Ausführung und Datenschema](NECESSITY_RUN.md)

Teil A grenzt die benötigten Änderungen aus den beobachteten
Verläufen ein. Teil B bestimmt für prädiktive Verfahren eine
retrospektive Untergrenze unter allen 32 Terminmengen. Das
ursprüngliche Trio behält seine eigenen gesicherten Grenzen.
Die Auswahl eines Plans anhand künftiger Ergebnisse bleibt
außerhalb der App.

## Zusätzliche Einzelproben zu TA‑02 und TA‑07

Die [Kontrollvorgabe](PREFIX.md) verlangt auch nach der ersten
Freigabe weitere Stichproben. Vor der Berechnung der betreffenden
Stapel wurden 008/4103/Anstieg/fest, 010/4104/Abfall/täglich für
die sigmoidale Variante sowie 306/9201/Tagesabfall/fest und
308/9201/Anstieg/täglich für die ursprüngliche TA‑07-Referenz
festgelegt. Die vier Einzelläufe entstehen außerhalb der Messordner
über den normalen Einzelaufruf. Bei TA‑02 dient auch hier die
historische Vorläuferdatei aus `4b94387c0` als Gegenprobe.
Bei TA‑07 werden Einzel- und Stapelpfad desselben Builds verglichen.

```sh
# Nach Freigabe und Beginn der jeweiligen Serie in eigenem Ordner rechnen
python3 Research/Study/prefix_spots.py primary --build
python3 Research/Study/prefix_spots.py coordination --build
# Nach dem vollständigen Abschluss die Bytes vergleichen und den Beleg sichern
python3 Research/Study/prefix_spots.py primary --write
python3 Research/Study/prefix_spots.py coordination --write
```

Ohne Option prüft das Programm die archivierten Belege gegen
die endgültigen Serien und die drei ursprünglichen Kontrollstapel.

## Gemeinsames Swift-Programm für TA‑10c, TA‑11 und TA‑12

Die Auswahl aus `1ceb6a483` bindet den Wechselfilter an Index 1.
Die vier nachfolgend erzeugten Startprofile stehen in
`Generated/OffsetProfiles.swift` im Verzeichnis
`Trio/Sources/APS/TrioAdapt`. Alle drei Studien benutzen denselben
Release. Die frühere Suche von TA‑10b behält ihre eigene Binärdatei.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 Research/Study/regime_freeze.py
python3 Research/Model/offset_design.py
Research/swift.sh test --filter 'Offset(Trial|Evaluation)Tests|RegimeEvaluationTests|ScheduleSearchTests|LockedStudyTests'
Research/swift.sh build -c release --product trio-study
python3 Research/Support/check_study_commands.py AlgorithmPackage/.build/release/trio-study
```

Der letzte Befehl überprüft 30 verbotene oder unvollständige
Aufrufe. Jeder muss eine Fehlermeldung liefern, ohne eine Teilkurve
auszugeben. Auch der neutrale Eingang bleibt für den ursprünglichen
Trio-Arm und die rückblickende Terminplanung gesperrt.

In einem **neuen** Messordner anschließend die überprüfte
Programmdatei einmalig nach
`Research/.build/regime-reference/trio-study` kopieren. Die Rechenwege
prüfen ihre Identität vor der Wiederaufnahme. Eine abweichende
Plattform oder Binärdatei benötigt eigene Messordner. Die
Freigabeschritte der drei Studien bleiben voneinander unabhängig.

## TA‑13 und die Auswertung auf dem iPhone

Die [Zeitmessung mit ungestörter Parallelwelt](PAIRED_TIME.md)
benötigt keinen weiteren Swift-Release. Vorhandene vollständige
Rohdaten werden nach [diesem Ablauf](PAIRED_TIME_RUN.md) geprüft.
Die [Ergebnistabellen](../Results/TA13/README.md) lassen sich
auch ohne die lokal komprimierten Verläufe aus den gesicherten
Messungen nachrechnen. Die [App-Gegenprobe](../BENCH.md#wirkung-einer-störung-nachverfolgen)
erzeugt die prädiktiven Paarungen lokal. Die Tests vergleichen
unter anderem sechs registrierte Einzelfälle mit den unabhängig
berechneten Zeitpunkten.

```sh
Research/swift.sh test --filter 'PairedGlucoseTests|ComparisonTests'
python3 -m unittest discover -s Research/Study -p 'test_paired*.py'
```
