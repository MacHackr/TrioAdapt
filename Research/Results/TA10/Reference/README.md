# TA‑10c · Hält der Wechselfilter auf früheren Aufgaben stand?

[Versuchsplan](../../../Study/REGIME_REFERENCE.md) ·
[Auswahl des Verfahrens](../README.md) · [Tabellen](../Comparisons/)

Diese Wiederholung ist explorativ. Die Parameter sind aus der
Entwicklung festgelegt. Kein Wechsel der ausgewählten Varianten
nach Einsicht in diese Fälle. Für jeden Versuch wird ein vollständiger
virtueller Regelkreis neu gestartet. Es gibt keine Übernahme
geschätzter Zustände zwischen den Läufen.

Die ersten beiden Vergleiche wechseln jeweils die globale
Bedarfsschätzung, bei gleichbleibender Mahlzeitenregel. Rechts
steht die frühere Kombination aus TA‑04 oder das
Mahlzeitengedächtnis aus TA‑07. Der dritte Vergleich ändert die
Mahlzeitenregel innerhalb von TA‑10. Dies sind Vergleiche **zwischen
TrioAdapt-Verfahren**. Für die Nutzerfrage ist zusätzlich jeweils
die vollständige ursprüngliche Trio-Referenz erforderlich.

Der gemeinsame Swift-Release ist
`b1b3de15dc24db874079df4c22db8416c6995e63` unter Linux mit
Swift 6.2.3. Dateien `*-verification.csv` enthalten Nachweise
für die neuen und die erneut berechneten früheren Verfahren.
Alle Unterschiede in Glukosezeiten sind Prozentpunkte.
Die Intervalle sind gepaarte 95-Prozent-Perzentilintervalle mit
10.000 Ziehungen ganzer Modellprofile. Keine klinische Aussage.

## simglucose · Hauptserie 003–010

[640 neue Verläufe](primary.csv) · [1.280 Prüfbelege](primary-verification.csv) ·
[512 Nachfenster](primary-recovery.csv) · [Herkunft](primary.json)

**Der Wechselfilter reagiert auf einen Anstieg später.** Bei
festem Profil erreicht er die Schwelle nach 24 Stunden in 2 von
32 Fällen. Die bisherige Kombination schafft es in 19 von 32.
Nach 48 Stunden sind es 16 gegen 27. Erst am Ende der sechs Tage
liegt er mit 32 gegen 31 knapp vorn. Die auf 144 Stunden
begrenzte Zeit bis zur Faktorreaktion beträgt 55,24 gegen
33,47 Stunden. Die Differenz von +21,77 Stunden hat ein
Intervall von +9,58 bis +37,86. Bei geringerem Bedarf trifft
der Filter nach 24 Stunden 22 von 32, der Vorgänger 31.
Beide erreichen hier 32 Treffer nach 48 Stunden.

| Dauerhafter Bedarf | Profil | Δ TIR | Δ unter 70 | Δ unter 54 | Eingriffe neu / bisher | Rettungen neu / bisher |
|---|---|---:|---:|---:|---:|---:|
| höher | fest | −0,132 | +0,060 | 0 | 0 / 0 | 0 / 0 |
| höher | täglich geprüft | −0,322 | +0,042 | 0 | 7 / 4 | 1 / 0 |
| niedriger | fest | +0,058 | +0,036 | +0,013 | 0 / 0 | 33 / 25 |
| niedriger | täglich geprüft | −0,107 | +0,087 | +0,002 | 6 / 4 | 31 / 21 |

Bei unverändertem Bedarf verschiebt sich der Faktor in fünf
gegen sechs Fällen fälschlich über die Schwelle. Nach dem
eintägigen Rückgang steigt die auf 120 Stunden begrenzte
Rückkehrzeit von 15,63 auf 39,34 Stunden. Das Intervall der
Differenz reicht von +6,96 bis +45,76 Stunden. Auch die
Zeit unter 70 am ersten Tag nach Rückkehr nimmt leicht zu
(+0,076 Punkte). Nach dem Tagesanstieg ist die begrenzte
Rückkehrzeit mit 11,02 gegenüber 12,84 Stunden kürzer.
Nur zwei Fälle erreichten zuvor die Reaktionsschwelle.
Eine schnelle Rückkehr allein belegt daher keinen Vorteil.

Der [Filter gegen die frühere Kombination](../Comparisons/primary-regime-vs-combined.json)
erreicht 3 von 14 Bedingungen. [Mit Mahlzeitengedächtnis gegen TA‑07](../Comparisons/primary-regimeMemory-vs-memory.json)
sind es 4 von 14. Bei [unverändertem Filter mit gegen ohne Gedächtnis](../Comparisons/primary-regimeMemory-vs-regime.json)
sind es 9 von 14. In dieser letzten Paarung ergeben sich bei
geringerem Bedarf und festem Profil weniger Tiefs unter 70
(−0,056 Punkte) bei zugleich weniger Zielzeit (−0,204 Punkte).
Die Eingriffe mit täglicher Prüfung bleiben in beiden Richtungen
gleich. [Alle Einzeleffekte des Filtervergleichs](../Comparisons/primary-regime-vs-combined.csv) ·
[Betroffene Fälle](../Comparisons/primary-regime-vs-combined-losses.csv).
