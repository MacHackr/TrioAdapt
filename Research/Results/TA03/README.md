# TA‑03 · Übertragbarkeit

Der [vorab definierte Plan](../../Study/TRANSFER.md) prüft eine
[zweite Modellfamilie](../../Model/HOVORKA.md). Softwarestand
für die adaptiven Arme und die technischen Einzelkontrollen
`d83535dabcc7ca1ba9946d0220156a3fa3bdbb06`, Swift 6.2.3 unter Linux,
SHA-256 `767a5ffee6a3172f3486dceb428e219dfcb32a6fb5f8bea10276065bbd36b007`.
Identische Parameter des Reglers wie in der Hauptauswertung. Pro Feld
16 Fallpaare aus acht künstlichen Profilen und zwei Startwerten. Alle
Ergebnisse sind Simulationen. Kein Einsatz an Menschen.

Für den ursprünglichen Trio-Algorithmus gilt die
[Ergänzung zur Ausführung](../../Study/TRANSFER_EXECUTION.md).
Der zweite Softwarestand `8972ad3096917365c084a48184013cb9dd38374e`
(SHA-256 `251f6161831362591715d17f35293e90204503690ee7cba80990a6022826991a`)
hat alle 320 adaptiven Verläufe bytegenau reproduziert.
Vor Beginn der Messung stimmten alle [40 Einzelkontrollen](prefix-controls.json)
mit den vier gemeinsam berechneten Gruppen überein. Das umfasst
je zehn Verläufe von TA‑01, TA‑04, der sigmoidalen Variante und
dem ersten TA‑03-Modell. Die beiden Softwarestände werden getrennt
geführt. Auch beide späteren Einzelkontrollen stimmten bytegenau
überein. Das betrifft 104/8102 mit ansteigendem Bedarf ohne Änderung
sowie 108/8101 mit sinkendem Bedarf unter täglicher Prüfung.

## Beitrag des Lernens

[320 vollständige Verläufe](transfer-adapt-ablation.csv) ·
[gepaarte Schätzungen](../Analysis/transfer-vs-ablation.csv) ·
[Entscheidung und Zeitfenster](../Analysis/transfer-vs-ablation.json)

Bei festen Einstellungen bezeichnen alle Zahlen in den drei mittleren
Spalten **Prozentpunkte**, mit Lernen minus ohne Lernen. Die letzte Spalte
zählt Eingriffe unter der täglichen Prüfregel über alle 16 Verläufe.

| Bedarf | Δ TIR | Δ unter 70 | Δ unter 54 | Änderungen mit / ohne Lernen |
|---|---:|---:|---:|---:|
| Anstieg | +2,984 | +0,430 | +0,011 | 10 / 8 |
| Abfall | +5,545 | −5,422 | −1,928 | 23 / 30 |
| Anstieg für 24 h | −0,047 | −0,532 | −0,040 | 13 / 11 |
| Abfall für 24 h | +0,300 | −1,400 | −0,282 | 19 / 20 |
| Konstant | +0,271 | −0,991 | −0,065 | 9 / 12 |

Bei anhaltendem Anstieg steigt die Zeit unter 70 von 0,213 % auf 0,644 %.
Das Intervall der Differenz liegt bei +0,101 bis +0,868 Punkten. Auch mit
Eingriffsregel steigen beide niedrigen Zeitanteile. Zusammen mit zwei
zusätzlichen Einstellungen verfehlt das Lernen fünf der 14 Kriterien.
Der Befund aus der ersten Modellfamilie ist **nicht übertragbar**.

Bei Abfall gewinnt das Lernen im Mittel an Zielzeit. Trotzdem liegen
die Werte im Mittel 4,71 % der Zeit unter 70 und 0,56 % unter 54 mg/dl.
Durchschnittlich 9,31 simulierte Rettungen in sechs Tagen sind eine
zusätzliche Belastung. In acht von 16 Fällen lag auch die unverrauschte
Plasmaglukose zeitweise unter 54. Bei 107/8101 beträgt das Minutenminimum
41,9995 mg/dl, trotz insgesamt 21 Rettungen. Bei 107/8102 liegt schon bei
unverändertem Bedarf die Zeit unter 70 bei 6,71 %. Solche Extremfälle
dürfen nicht durch günstige Mittelwerte verdeckt werden.

Beide anhaltenden Änderungen werden in jeweils 16/16 Fällen innerhalb
von 48 Stunden erkannt. Die Mediane liegen bei 17 und 14,5 Stunden.
Bei eintägigen Impulsen sind es bis zu deren Ende 12 bzw. 15 von 16.
Ein Fehlalarm in der konstanten Kontrolle. Erkennung des internen
Faktors allein reicht offenkundig nicht aus.

Diese Auswertung isoliert die Lernwirkung innerhalb der prädiktiven
Architektur. Der direkte Vergleich mit Trio nutzt die
[160 vollständigen Referenzverläufe](transfer-trio.csv).

## Unveränderte Referenz

Die [Prüfsummen und Zahl der Funktionsaufrufe](transfer-trio-history.json)
belegen 368.640 Zeitschritte in 16 Gruppen mit je zehn Verläufen.
192.590 Aufrufe der Originalfunktion waren nötig. Für 176.050 weitere
Zeitschritte war die bisherige Eingabehistorie vollständig gleich.
Eine gemeinsame Berechnung endet bei der ersten Abweichung.
Alle 16 App-Pakete enthalten die sechs Auswertungstage pro Fall.
Die beiden vorangestellten Tage bleiben in den Rohverläufen enthalten.

## Wie schnell reagiert welches System?

Ohne externe Änderungen trifft der geschätzte Faktor das vorab
definierte Kriterium bei Anstieg nach 24 Stunden in 12 statt 7,
bei Rückgang in 15 statt 6 der 16 Fälle. Nach 48 Stunden sind es
16 statt 10 und 16 statt 9. Bei gleichbleibendem Bedarf finden sich
ein bzw. elf Fehlalarme. Auch hier beschränkt der Wertebereich von
Trio den Faktorvergleich. Die [Sensordaten und Änderungen](../Analysis/transfer-vs-trio.csv)
ergeben ein ungünstigeres Bild. Der erste Entwurf verfehlt zehn
der 14 gemeinsamen Bedingungen.

Nach einem eintägigen Anstieg liegt die Zielzeit am ersten Tag nach
dem Ende des Impulses bei täglicher Prüfung um 2,28 Punkte niedriger.
Die Zeit unter 70 liegt 1,54 Punkte höher. Nach eintägigem Rückgang
sind es −0,78 und +0,41 Punkte. Über sechs Tage führen beide Impulse
zu jeweils drei zusätzlichen Änderungen gegenüber dem Original.
[Ergebnisse der drei Entwürfe](../Analysis/README.md)
