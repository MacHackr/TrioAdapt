# TA‑14 · Eine einzige mögliche Änderung auslassen

[Versuchsplan](../../Study/DEFERRAL.md) ·
[Programme und Prüfschritte](../../Study/DEFERRAL_RUN.md)

Die simulierte Tagesprüfung kann auch dann eine Erhöhung
erwägen, wenn zwei Messungen vor der Tagesgrenze noch fehlen.
Bei der **ersten geeigneten Gelegenheit** prüfen wir, was ein
einmaliger Aufschub verändert. Beide Modellwelten erhalten ab
dann ihre eigenen Messwerte. Spätere Änderungen, niedrige
Glukosezeiten und die modellierte Rettungsregel zählen mit.

Ein ausgelassener Termin ist keine eingesparte Profiländerung.
Auch eine zunächst vermiedene Erhöhung kann an einem späteren
Tag erfolgen. Der Versuch bildet keine persönlichen Entscheidungen
oder tatsächlichen Arbeitszeiten ab. Es wird keine Therapie
verändert und keine Erinnerung für reale Nutzer unterdrückt.

## Programmprüfung

[48 Modellaufgaben](Measurements/pilot.json) mit je drei
Verfahren und zwei bisher nicht gewichteten Entscheidungen,
insgesamt [288 vollständige Verläufe](Measurements/pilot.csv).
Die [Eingangs- und Ausgabeprüfsummen](Measurements/pilot-links.csv)
verknüpfen die 144 Paare mit der unabhängigen Kontrolle. Die
Programmprobe gehört zu keiner der späteren Ergebnisgruppen.

## Trainingsmessung

[768 Aufgaben](Measurements/fit.json) aus sechs Entwicklungsprofilen
mit je 128 Startwerten. Je Aufgabe drei Regler und zwei Abläufe
ergeben [4.608 Verläufe](Measurements/fit.csv) und
[2.304 geprüfte Paare](Measurements/fit-links.csv). Ein Paar teilt
sich den äußeren Verlauf. Es ist kein zusätzliches unabhängiges Profil.

Die erste geeignete Gelegenheit trat in **373 von 2.304 Paaren** auf.
An den vier möglichen Tagesgrenzen waren es 246, 41, 53 und 33.
Von den 373 Gelegenheiten hätten 338 bei vollständiger Tagesmessung
tatsächlich eine Erhöhung ausgelöst. Diese Eigenschaft wird erst
nach der Terminentscheidung ausgewertet. Für die anderen 1.931
Paare ohne Gelegenheit wird kein Lernziel ergänzt.

| Modellfamilie | Paare | Geeignet | Davon mit tatsächlichem Anlass |
|---|---:|---:|---:|
| simglucose | 768 | 43 | 37 |
| Hovorka | 1.536 | 330 | 301 |

Die zweite Modellfamilie stellt 330 von 373 für das Lernen
verwertbaren Paaren. Modellfamilien und Regler werden nicht
nachträglich umgewichtet. Diese Asymmetrie und die geringe Zahl
künstlicher Profile begrenzen die Aussagekraft hinsichtlich neuer
Systeme. Für die Wirksamkeitsfrage zählt diese Reihe nicht.

## Reihe zur Wahl der Schwelle

Weitere [384 Aufgaben](Measurements/select.json) mit neuen
Startwerten 11128–11191. Die [2.304 Verläufe](Measurements/select.csv)
bilden [1.152 Paare](Measurements/select-links.csv) aus derselben
Programmversion. Sie gehen nicht in die Berechnung der Gewichte ein.

| Modellfamilie | Paare | Geeignet | Davon mit tatsächlichem Anlass |
|---|---:|---:|---:|
| simglucose | 384 | 21 | 15 |
| Hovorka | 768 | 157 | 135 |

In 178 von 1.152 Paaren gibt es die zulässige Gelegenheit.
113, 27, 25 und 13 davon entfallen auf die vier möglichen Tage.
In 28 der 178 Fälle entfiele auch bei einem Verzicht auf die
Prüfung keine tatsächlich anstehende Änderung. Die Auswahl der
Schwelle stützt sich auf die im Voraus festgelegten Folgen für
die Messungen und Änderungen.

## Festgelegte Regel vor dem reservierten Test

[Auswahl](Selection/choice.json) ·
[Gewichte](Selection/coefficients.csv) ·
[Schwellen](Selection/candidates.csv) ·
[Modellgruppen](Selection/domains.csv) ·
[Gegenrechnung](Selection/verification.json)

**In der Auswahlreihe unterscheidet die erlernte Regel nicht
zwischen geeigneten Gelegenheiten.** Nur die Grenze am unteren
Ende der Trainingswerte erfüllt die vorab verlangte Mindestzahl
von vier tatsächlich bevorstehenden, ausgelassenen Änderungen
je Modellfamilie. Die fünf strengeren Grenzen erreichen bei
simglucose nur 0, 1, 3, 3 und 3. Die festgelegte Grenze erreicht
15 in simglucose und 135 in Hovorka.

| Reihe | Geeignet | Vorteil | Neutral | Nachteil |
|---|---:|---:|---:|---:|
| [Training](Selection/fit-labels.csv) | 373 | 56 | 43 | 274 |
| [Schwellenwahl](Selection/select-labels.csv) | 178 | 21 | 31 | 126 |

Die Einteilung prüft die tatsächliche Wirkung eines Aufschubs
gegenüber der täglichen Prüfung pro Paar. Schon ein zusätzlicher
ungünstiger Fünf-Minuten-Schritt beim CGM oder im Modellplasma
genügt für einen Nachteil. Zielzeit und beide Niedrigbereiche
zählen für sechs Tage und den Folgetag. Mehr Änderungen oder
mehr modellierte Rettungen sind weitere Ausschlussgründe.
Die 21 günstigen Fälle sind keine Messung der Vorhersagegüte.

Das Modell liefert in beiden Reihen ausschließlich negative
Rechenwerte. Position 100 entspricht **−90.918.900** in der
ganzzahligen Rechnung bzw. −90,918900 nach der Anzeigeskalierung.
In der Auswahlreihe liegt jeder Wert darüber. Alle 178 geeigneten
Termine entfallen, genau wie bei der einfachen Vergleichsregel
„erste Gelegenheit immer auslassen“. Fünf der sechs
Verfahrens- und Modellgruppen verlieren im Mittel CGM-Zielzeit.
Der größte gewichtete Nachteil ist ein Verlust an Zielzeit im
Modellplasma um 0,08635 Prozentpunkte bei simglucose mit
Kombination oder Mahlzeitengedächtnis. Ein kleineres Gewicht
dieser Gruppe wird nicht nachträglich verwendet.

Die zweite Berechnung mit einer Singulärwertzerlegung weicht
um höchstens 5 × 10⁻¹⁶ je Koeffizient von der exakten Berechnung
ab. Alle acht Alternativen und fünf Auswahlgrößen stimmen überein.
Die [Swift-Fassung](../../../Trio/Sources/APS/TrioAdapt/Generated/DeferralChoice.swift)
enthält nur die 15 ganzzahligen Gewichte und diese eine Schwelle.
Die Auswahl bleibt für den reservierten Test unverändert.
