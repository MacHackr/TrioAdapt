# TA‑04 · Schätzung der Rückkehr und Prognosefehler

Der [Versuchsplan](../../Study/FORECAST.md) beschreibt die zusätzlich
gebildete Gruppe 201–208 mit einem Startwert pro künstlichem Profil und
fünf Szenarien. Der Begriff `validation` bezeichnet ausschließlich diese
Simulation. Keine klinische Prüfung. Die [systematische Auswahl](../Forecast/Search/)
wurde vor der Öffnung der Gruppe abgeschlossen.

Messprogramm `98ed190012c85233d633048f2e64aa2e45074fc4`, Swift 6.2.3
unter Linux. SHA‑256 des Programms
`9caf4850bfe25d3b3e7d3e62aaf8f5c59e846bbc6077d89de5c461d8019065fe`.
Die [Sicherung](../../Study/README.md#sicherung-der-folgestudien) prüft
Rohdaten, Kennzahlen und Übereinstimmung der äußeren Einflüsse.

| Datensatz | Vollständige Läufe | Inhalt |
|---|---:|---|
| [Regler aus TA‑01 und ausgeschaltetes Lernen](validation-adapt-ablation.csv) | 160 | Historische Parameter in der neuen Gruppe |
| [Drei zusätzliche Varianten](validation-reversible-calibrated-combined.csv) | 240 | Rückkehrschätzung, Prognosekorrektur, Kombination |

Ein Fall umfasst 48 Stunden Einlauf und 144 Stunden Auswertung.
Variante und Prüfregel werden getrennt simuliert. Der Vergleich mit
dem unveränderten Trio erfordert weitere 80 vollständig abgeschlossene
Fälle des Arms `trio`. Die Variante ohne Lernen gehört zur neuen
Reglerarchitektur. Sie ist keine Trio-Referenz.
