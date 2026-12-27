# Entwicklungsläufe

Die Ergebnisse hier stammen aus den bewusst zur Entwicklung verwendeten
Profilen 001 und 002 und den Startwerten 101 und 102. Vier Fälle pro
Szenario und Arm. Keine Fälle der zurückgehaltenen Schlussauswertung.

## Erster Entwurf

`initial.csv` enthält alle 120 vollständigen Läufe des ersten prädiktiven
Entwurfs im selben Commit wie diese Datei. SHA256 des Swift-Programms
`f8aad9b9a45f154b386a1404709ca87ac19d6bce5e4887bbf9420272831bb705`.
Die drei Varianten unterscheiden sich nur in der Schätzung von Bedarf und
Unsicherheit. `frozen` arbeitet mit festem Bedarfsfaktor, `balance` verwendet
die gewichtete Bilanz, `bayes` den diskreten Filter.

| Feste Profile | TIR bei Anstieg | TBR < 70 bei Abfall | Fehlreaktion bei konstantem Bedarf |
|---|---:|---:|---:|
| Ohne Lernen | 94,69 % | 1,81 % | 0/4 |
| Bilanz | 91,91 % | 0,90 % | 3/4 |
| Bayes | 88,32 % | 1,68 % | 4/4 |

Die Tagesgänge des geschätzten Bedarfs sind zu stark. Im Fall 001/101,
dauerhafter Anstieg, liegt der Bayes-Faktor zeitweise am selben Tag
unter 0,8 und über 1,4. Die Trennung von Mahlzeitenwirkung und Änderung
des Bedarfs funktioniert nicht hinreichend. Dieser Entwurf wird nicht
aufgrund einer schnellen Reaktion zum Sieger erklärt. Eine bessere
Schätzung muss gegen die Variante ohne Lernen bestehen.

```bash
python3 Research/Study/campaign.py pilot --arms frozen balance bayes --jobs 1 --output Research/.build/pilot-v1
```

## Zeitlich angeglichene Referenzzufuhr

`aligned.csv` enthält alle 40 Pilotläufe mit der zusätzlich verzögerten
Profilzufuhr. Binär-SHA256
`4423bb71fd2bad1a56703e67723c0b96cedca5dbce3a9cb0810c7ae053b9480b`.
Beide Verläufe durchlaufen denselben Verzögerungsfilter. Bei vollständiger
Abdeckung kürzt sich der Mahlzeitenbolus aus dem Vergleich heraus. Ein
begrenzter Korrekturterm berücksichtigt die zurückliegende Glukose.

Mit festen Profilen beträgt die mittlere TIR bei Anstieg 95,95 %, die
TBR unter 70 bei Abfall 1,04 %. Gegenüber dem ersten Entwurf ist die
Anpassung bei steigendem Bedarf besser. Bei konstantem Bedarf entstehen
weiterhin Fehlreaktionen in 3 von 4 Fällen. Das kurze Fenster ist anfällig
für die wiederkehrenden Wechsel zwischen Mahlzeiten und Nacht.

```bash
python3 Research/Study/campaign.py pilot --arms matched --jobs 1 --output Research/.build/pilot-v2
```

## Verschiebung zwischen Tagen

`daily.csv` umfasst 40 weitere Pilotläufe. Binär-SHA256
`8fefe5471a79de377d08c01a88c131f185ca45dda0fd175d7facc39f1f26e4f2`.
Ein gleitender ganzer Tag und der Vergleich der letzten acht Stunden mit
demselben Vorzeitraum des Vortags ersetzen den kurzen Filter. Der Schätzer
ändert das Vorhersagemodell in dieser Ausführung mit 72 % seines Ausschlags.

Bei festen Profilen liegt die TIR bei Anstieg im Mittel bei 96,64 %,
die TBR unter 70 bei Abfall bei 0,80 %. In allen vier konstanten Fällen
bleibt die definierte Fehlreaktion aus. Alle vier Anstiege und alle vier
Abfälle erfüllen die Erkennungsschwelle innerhalb von 48 Stunden. Der
Mittelwert der Zeiten für Anstieg bzw. Abfall beträgt 24,75 bzw. 21,5 h.
Nur drei von vier kurzen Änderungen je Richtung werden innerhalb des
24-Stunden-Impulses erkannt. Spätere Änderungen sind keine rechtzeitige
Erkennung. Der Tagesfilter kann auch nach Rückkehr noch beeinflusst sein.

```bash
python3 Research/Study/campaign.py pilot --arms daily --jobs 1 --output Research/.build/pilot-v3
```

## Festgelegter Regler und Kontrollfassung

`selected.csv` enthält die identischen 40 Entwicklungsfälle je Arm nach
[Auswahl](../Search/README.md) mit und ohne Nachlernen. Verwendet wurde
dieselbe Release-Datei wie in [TA‑01](../TA01/README.md).

```bash
python3 Research/Study/campaign.py pilot --arms adapt ablation --jobs 1 --output Research/.build/pilot-v4
```

## Vergleich mit Trio v1.1.0 im Piloten

`reference.csv` enthält alle 40 Läufe des Originalarms. Stand des Adapters
`68bde860ca1e854fb2924de711297c8518289002`, Binär-SHA256
`bc85eb0bbbf817b385b93b7d8643dd29cd98e47e6725db9a1cc82e705059c248`.
Die externen Reize stimmen in allen 40 Gruppen mit beiden ausgewählten
prädiktiven Armen überein. Kein Ausweichpfad und keine fehlenden
Entscheidungen im Auswertungsfenster der Referenz.

| Feste Profile, vier Fälle je Zeile | TIR Trio | TIR Adapt | TBR <70 Trio | TBR <70 Adapt | Erkannt Trio / Adapt |
|---|---:|---:|---:|---:|---:|
| Anstieg | 94,23 % | 95,59 % | 0 % | 0 % | 3 / 4 |
| Abfall | 97,86 % | 98,22 % | 0,68 % | 0,16 % | 4 / 4 |
| 24 h Anstieg | 96,64 % | 96,67 % | 0,01 % | 0 % | 1 / 3 |
| 24 h Abfall | 96,89 % | 96,11 % | 0,09 % | 0,01 % | 3 / 3 |
| Stabil | 97,53 % | 97,31 % | 0,03 % | 0 % | je 0 Fehlreaktionen |

Erkennung bis 48 Stunden bei dauerhaften Wechseln und vor dem Ende bei
Impulsen. Jeweils null Messungen unter 54 mg/dl. Die dauerhafte Erhöhung
erreichte im Mittel nach 33,1 h (Trio) und 21 h (Adapt) die Schwelle.
Beim Abfall war Trio mit 16,25 h schneller als Adapt mit 21 h. Die Faktoren
messen unterschiedliche interne Größen.

In den 20 Fällen mit der separaten Prüfregel gab es insgesamt für jeden
Arm eine Änderung. Bei Trio nach drei Tagen anhaltenden Minderbedarfs
(001/101). Bei Adapt nach zwei Tagen im Szenario mit nur einem Tag
Minderbedarf (001/101), also einen Tag **nach** der Rückkehr, mit einem
Anstieg des Profilfaktors. Dies illustriert eine verzögerte Gegenreaktion.
Die strikte Erfolgsbedingung ist im Pilot bereits durch den Gleichstand
von null Eingriffen beim dauerhaften Mehrbedarf verfehlt. Diese kleine
Entwicklungsserie nimmt das Ergebnis der Hauptauswertung nicht vorweg.

## Kontrolle mit einem späteren Programmstand

Am 27. Dezember 2026 wurde der erste Fall der ursprünglichen
Tabelle nochmals als **vollständige Einzelsimulation** ausgeführt.
Profil 001, Startwert 101, dauerhaft +25 %, festes Profil. Ein
neuer Build aus `f5d3dd7e0552a2171c7a0f4853a7469de6c09b14`
mit SHA‑256
`df48d171028e482e56420ad98c72473291b3a247e96fbc346b3ab174b8012576`
lieferte für die unkomprimierte vollständige Kurve mit 2.304 Takten
die ursprüngliche SHA‑256
`78a3af3925dbc814f31dbbfd61d4e990ef816c0b7f11b000fdfa67bdb90ab19a`.
Auch sämtliche Felder der neu berechneten Fallzeile stimmen
überein. Alle 40 archivierten Kurven wurden separat gegen ihre
eigenen ursprünglichen Hashes und Fallzeilen geprüft. Die
Neuberechnung mit späterem Build bezieht sich nur auf Fall 1.

```bash
python3 Research/Study/original_replay.py pilot --index 1 \
  --binary Research/.build/deferral-selected/trio-study
```

[Programm und Wiederholung](../../Study/README.md)
