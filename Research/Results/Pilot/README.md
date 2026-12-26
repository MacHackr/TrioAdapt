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
