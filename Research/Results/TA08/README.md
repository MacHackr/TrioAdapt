# TA‑08 · Warum 98 Prozent Messabdeckung zu wenig sein können

Mit zwei Ausfällen von je 15 Minuten täglich bleiben 282 von
288 Messungen pro Tag. Dennoch kann der ursprüngliche Zeitgeber
des lernenden TA‑04-Reglers nach jeder Lücke die komplette
Vergleichshistorie verlieren. Der nächste Ausfall kommt jeweils
vor Abschluss von zwölf brauchbaren Stunden.

Vier Zeitgeber erhalten je Versuch dieselben äußeren Einflüsse.
`restart` ist die bisherige Kombination, `join` rückt Beobachtungen
zusammen, `whole` behält nur vollständige Stunden an der richtigen
Zeitposition. Die vorab bestimmte Variante `partial` berücksichtigt
außerdem ausreichend belegte Teilstunden nach ihrem Beobachtungsgewicht.
Kein Verfahren ergänzt fehlende Glukosedaten. Der [Versuchsplan](../../Study/GAPS.md)
definiert Ausfälle und alle 16 Bedingungen. Es handelt sich um eine
explorative Diagnose auf den bereits verwendeten Modellprofilen.

Der interne Bedarfsfaktor, seine laufende Aktualisierung und das
Erreichen der vorgegebenen Reaktionsschwelle sind drei getrennte
Eigenschaften. Keine davon ist selbst ein Glukoseendpunkt. Der
Vergleich verwendet in allen vier Armen denselben prädiktiven
Regler von TA‑04 und liefert keine Wirksamkeitsaussage zu Trio 1.1.0.

## simglucose 003–010

[8.320 Versuche](primary-observations.csv.gz) ·
[Quellen und Prüfsummen](primary-manifest.json) ·
[alle Zeitmuster](primary-summary.csv) · [16 Bedingungen](primary-gate.csv)

Zwei tägliche Lücken, festes Profil. Pro Situation 32 geschlossene
Läufe mit vier Reizfolgen für jedes der acht Profile. Die Tabelle
zeigt `partial` gegenüber `restart`. Zeitanteile in Prozent.
Die begrenzte Reaktionszeit schließt Nichterkennung mit 144 Stunden
ein. Die letzte Spalte zählt die modellierten Rettungen über alle
32 Läufe, keine durchschnittliche Ereignisrate.

| Bedarf | Reaktion bis 72 h | Zeit begrenzt, h | Im Ziel | Unter 70 | Unter 54 | Rettungen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dauerhaft +25 % | 25 / 0 | 46,06 / 144 | 92,714 / 88,211 | 0,048 / 0,006 | 0 / 0 | 1 / 0 |
| Dauerhaft −25 % | 31 / 0 | 21,69 / 144 | 98,506 / 98,798 | 0,580 / 0,626 | 0,022 / 0,022 | 29 / 34 |

Die ursprüngliche Schätzung blieb in allen 160 Versuchen mit
diesem Lückenmuster ab der ersten Unterbrechung stehen. Mit
gewichteten Teilstunden gab es jeweils 106 Aktualisierungen.
Innerhalb von sechs Tagen reagierten 29 von 32 bei Anstieg und
32 von 32 bei Abfall. Der Median unter den Reagierenden beträgt
25 bzw. 17 Stunden. Ein Endwert auf der falschen Seite des
Ausgangswerts oder exakt darauf blieb bei beiden Richtungen aus.
Bei der ursprünglichen Schätzung betraf das 17 bzw. 15 Läufe.

**13 von 16 Bedingungen** nach Mittelwert und 12 nach den gepaarten
Profilintervallen. Bei Anstieg +4,503 Punkte Zielzeit (Intervall
+2,264 bis +7,135), jedoch mehr gemessene Zeit unter 70 und ein
zusätzliches Rettungsereignis. Bei Abfall −0,292 Punkte Zielzeit
(−0,704 bis +0,013). Während der Messlücken liegen 14 modellierte
Fünf-Minuten-Werte unter 70 gegenüber 15. Mehr erkannte Änderungen
erfüllen die gemeinsame Forderung daher nicht.

**Vorübergehender Bedarf.** Das neue Verfahren erkennt 13 von 32
eintägigen Anstiegen und 27 von 32 eintägigen Abfällen vor deren
Ende. Alle diese Reaktionen kehren zurück, im Mittel in 19,31
bzw. 13,30 Stunden nach dem Ende. Der bisherige Zeitgeber zeigt
keine rechtzeitige Reaktion. Bei unverändertem Bedarf entstehen vier
anhaltende Fehlverschiebungen statt null und neun statt vier Rettungen.

**Gegenproben.** Bei Anstieg reagiert die einfache Aneinanderreihung
in 28 von 32 Versuchen bis Stunde 72, die vollständigen Stunden in
20 von 32. Bei einem fehlenden Takt pro Stunde erreicht auch
`partial` keine einzige Aktualisierung nach der ersten Unterbrechung.
Vier Fälle erreichen trotzdem die Reaktionsschwelle. Die
Schwellenüberschreitung allein belegt also keinen Lernvorgang.
Ohne Ausfall sowie bei einem einzelnen Ausfall von 120 oder 240
Minuten sind die vier Rohverläufe je Fall bytegleich.

### Leseschlüssel

In `*-summary.csv` sind Treffer, Rückkehrzahlen, Fehlverschiebungen,
ausgebliebene Aktualisierungen und Ereignisse summiert.
`updates`, `factor_changes`, die Zeitanteile und Zeitangaben
bezeichnen Mittelwerte, sofern nicht als Median bezeichnet.
`missing_low` und `missing_very` zählen modellierte Zeitpunkte
während des Ausfalls. Leere Felder bezeichnen nicht anwendbare
oder nicht beobachtete Zeiten. Die Intervallrechnung erfolgt wie
in TA‑01 mit ganzen Profilen als Resampling-Einheit.
Die [Reproduktion](../../Study/README.md) erfordert für die
Kreuzkontrolle der früheren Fälle auch die TA‑06b-Messungen.
