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
