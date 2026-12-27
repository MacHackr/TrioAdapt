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

## Reservierte Reizfolgen

**Ein Großteil der Termine ist nachweislich entbehrlich. Welche
Profiländerung sich ohne Nachteil verschieben lässt, sagt das
gelernte Verfahren in diesem Test nicht voraus.** Wir vergleichen
hier die Terminwahl **innerhalb** desselben Reglers. Der
[Versuchsplan](../../Study/DEFERRAL_EVALUATION.md) trennt dies
vom späteren Vergleich mit Trio v1.1.0.

Sechs bereits bekannte Entwicklungsprofile, 16 Szenarien und
sechs neue Reizfolgen ergeben 576 Aufgaben. Drei Regler ergeben
1.728 Fälle mit je vier vollständigen Abläufen. Die
[Fallpaare](Analysis/test-scheduling-pairs.csv) verweisen auf
die jeweiligen Prüfsummen. Kein Ergebnis floss in die Auswahl ein.

| Terminregel | Angebotene Prüfungen | Tatsächliche Profiländerungen |
|---|---:|---:|
| Täglich | 8.640 | 1.013 |
| Nur bei rechnerisch möglicher Änderung, zehn Minuten Vorlauf | 1.216 | 1.013 |
| Zusätzlich die gelernte Auslassregel | 1.014 | 851 |
| Zusätzlich immer die erste geeignete Gelegenheit auslassen | 1.014 | 851 |

Die reine Erreichbarkeitsprüfung spart 7.424 Angebote (85,93 %).
Sie lässt alle Eingriffe, Glukoseverläufe und simulierten Rettungen
unverändert. Erst die Auslassregeln verändern die Verläufe.
Sie entscheiden in allen 277 geeigneten Fällen gleich. Alle
1.728 ausgewählten Kurven haben jeweils dieselbe Prüfsumme
wie bei der einfachen Erstauslassung.

Bei 49 ausgelassenen Terminen wäre nichts geändert worden.
228 Erhöhungen unterbleiben zunächst. Im weiteren Verlauf kommen
136 geänderte Entscheidungen neu hinzu und 70 entfallen
(Richtungswechsel zählen auf beiden Seiten). In 118 der 228
Fälle tritt später mindestens eine Erhöhung auf. Daraus lässt
sich nicht bestimmen, welche Änderung nachgeholt wurde.
Über sechs Tage ergeben sich 161 Fälle mit weniger, 1.561 mit
gleich vielen und sechs mit mehr Änderungen. 53 der 161 erreichen
die günstige Bilanz über sechs Tage. Mit der zusätzlichen
Prüfung des Folgetags bleiben von 277 Auslassungen **46 günstig,
56 neutral und 175 ungünstig**.

### Wie verändert die Auslassung die Glukosezeiten?

Auslassregel minus reine Erreichbarkeitsprüfung. Mittlere CGM-
Differenz in Prozentpunkten über alle Fälle je Zeile, einschließlich
der Fälle ohne Auslassung. Als absolute Zahlen stehen links die
Änderungen und rechts die simulierten Rettungen.

| Modell und Regler | Fälle | Änderungen | Zielzeit | Unter 70 | Unter 54 | Rettungen |
|---|---:|---:|---:|---:|---:|---:|
| Hovorka, erste Fassung | 384 | 368 → 338 | −0,03843 | −0,06149 | −0,02110 | 1.930 → 1.859 |
| Hovorka, Kombination | 384 | 302 → 248 | +0,00754 | −0,13729 | −0,02833 | 1.489 → 1.371 |
| Hovorka, Mahlzeitengedächtnis | 384 | 268 → 212 | +0,01808 | −0,11529 | −0,01462 | 1.127 → 1.036 |
| simglucose, erste Fassung | 192 | 26 → 20 | +0,00603 | −0,00060 | 0 | 62 → 62 |
| simglucose, Kombination | 192 | 25 → 17 | −0,07686 | −0,00301 | 0 | 45 → 45 |
| simglucose, Mahlzeitengedächtnis | 192 | 24 → 16 | −0,07686 | −0,00301 | 0 | 39 → 39 |

Drei der sechs Gruppen erfüllen die beschreibende Mittelwertregel
einschließlich Modellplasma. Drei verlieren Zielzeit. Die
[Einzelszenarien](Analysis/test-scheduling-summary.csv) und
[Profilmittel](Analysis/test-scheduling-profiles.csv) zeigen die
Streuung. Beim dauerhaften Anstieg sind 24 von 34 Auslassungen
ungünstig, beim dauerhaften Rückgang eine von sechs. Bei
vorübergehenden Änderungen sind es 19 von 31 bzw. zehn von 15.
Auch bei konstantem Bedarf entstehen drei ungünstige Verläufe
bei 13 Auslassungen. Die wenigen Fälle bei sinkendem Bedarf
spiegeln die auf mögliche Erhöhungen beschränkte Auswahl wider.

Die Zahlen beschreiben den simulierten Prüfablauf. Die
tatsächliche Aufmerksamkeit, das Vertrauen oder das Handeln
eines Menschen wurden nicht erfasst.

## Wiederholung auf 003–010

Die [1.920 Wiederholungen](Measurements/primary.csv) auf den
acht simglucose-Profilen lassen sich auf die entsprechenden
[TA‑12-Terminpläne](../TA12/README.md) zurückführen. Drei
Regler, 32 Kombinationen aus Profil und Startwert sowie fünf
Szenarien ergeben 480 Fälle. Der [Vergleich](Analysis/primary-scheduling-summary.csv)
bezieht sich auf den jeweiligen Regler mit identischen Reizen.

| Regler | Angebote mit Schranke → mit Auslassung | Änderungen | Δ Zielzeit | Δ unter 70 | Δ unter 54 |
|---|---:|---:|---:|---:|---:|
| Erste Fassung | 23 → 10 | 20 → 9 | −0,173 | −0,026 | 0 |
| Kombination | 19 → 12 | 14 → 6 | −0,047 | −0,007 | 0 |
| Gedächtnis | 18 → 11 | 16 → 8 | −0,047 | −0,007 | 0 |

Mittlere CGM-Zeit je Regler über alle 160 Fälle in
Prozentpunkten, mit Auslassung minus reine Schranke.
Alle drei verlieren auch im Modellplasma Zielzeit.

Die reine Zehn-Minuten-Schranke reduziert 2.400 tägliche
Angebote auf 60 und bewahrt alle 50 Änderungen. Mit der
gelernten Regel bleiben 33 Angebote und 23 Änderungen. Alle
25 geeigneten Termine werden ausgelassen, wie bei der einfachen
Erstauslassung. Zwei waren leer. Alle 23 tatsächlich zunächst
verhinderten Änderungen führen zu einer ungünstigen Einstufung,
13 beim Anstieg und zehn beim Tagesanstieg. Die übrigen
Szenarien ergeben keine geeigneten Auslassungen. In 22 der
480 Fälle gibt es am Ende weniger Änderungen. Kein einziger
erfüllt zugleich die vorab geforderten Glukose- und
Rettungskriterien über die sechs Tage. Die
[Fallpaare](Analysis/primary-scheduling-pairs.csv) und
[Profilmittel](Analysis/primary-scheduling-profiles.csv) erlauben
die Prüfung jedes einzelnen Unterschieds.

## Wiederholungen mit dem Hovorka-Modell

Vergleich der erlernten Auslassung mit der rechnerisch
verlustfreien Zehn-Minuten-Schranke. Die Zahlen jeder Zeile
beziehen sich auf **alle** Fälle des Verfahrens einschließlich
derer ohne Auslassung. Glukosezeiten in Prozentpunkten,
„Ungünstig“ jeweils mit zusätzlicher Prüfung des Folgetags.

### Profile 101–108

| Regler | Angebote | Änderungen | Δ Zielzeit | Δ unter 70 | Δ unter 54 | Ungünstig je Auslassung |
|---|---:|---:|---:|---:|---:|---:|
| Erste Fassung | 83 → 77 | 74 → 65 | −0,035 | −0,048 | −0,001 | 8/9 |
| Kombination | 70 → 55 | 63 → 45 | +0,017 | −0,161 | −0,006 | 11/15 |
| Gedächtnis | 50 → 37 | 48 → 33 | +0,072 | −0,080 | −0,007 | 7/15 |

[240 Fälle](Analysis/transfer-scheduling-pairs.csv) aus vier
Abläufen mit je drei Reglern, 16 Kombinationen aus Profil
und Startwert und fünf Szenarien. Erneut entspricht der
gelernte Ablauf der einfachen Erstauslassung in allen 240
Fällen. Alle 39 geeigneten Termine werden ausgelassen.
Elf Auslassungen sind günstig, zwei neutral und 26 ungünstig.
Zwei Gruppen erfüllen die [Mittelwertregel](Analysis/transfer-scheduling-summary.csv).
Beim dauerhaften Anstieg sind dennoch elf von 13 Auslassungen
ungünstig. Für den dauerhaften Rückgang gab es insgesamt nur zwei
Gelegenheiten, eine davon günstig. [Streuung je Profil](Analysis/transfer-scheduling-profiles.csv).

### Profile 201–208

| Regler | Angebote | Änderungen | Δ Zielzeit | Δ unter 70 | Δ unter 54 | Ungünstig je Auslassung |
|---|---:|---:|---:|---:|---:|---:|
| Erste Fassung | 36 → 31 | 29 → 24 | −0,061 | −0,030 | 0 | 3/4 |
| Kombination | 22 → 19 | 18 → 15 | −0,045 | −0,014 | 0 | 3/3 |
| Gedächtnis | 16 → 13 | 14 → 11 | −0,026 | −0,009 | 0 | 3/3 |

[120 Fälle](Analysis/validation-scheduling-pairs.csv). Zehn
Gelegenheiten, alle von der gelernten und der einfachen
Erstauslassung gewählt. Es entfallen zunächst neun Änderungen.
Eine Auslassung ist neutral, die anderen neun sind ungünstig.
Nur ein Fall erfüllt bei weniger Änderungen die Bedingungen
über sechs Tage. Mit der zusätzlichen Prüfung des Folgetags
verbleibt kein günstiger Fall. [Alle Gruppen](Analysis/validation-scheduling-summary.csv) ·
[Profilmittel](Analysis/validation-scheduling-profiles.csv).

### Profile 301–308

| Regler | Angebote | Änderungen | Δ Zielzeit | Δ unter 70 | Δ unter 54 | Ungünstig je Auslassung |
|---|---:|---:|---:|---:|---:|---:|
| Kombination | 39 → 28 | 36 → 26 | −0,087 | −0,078 | −0,007 | 8/12 |
| Gedächtnis | 36 → 23 | 29 → 19 | −0,145 | −0,026 | +0,004 | 10/14 |

[80 Fälle](Analysis/coordination-scheduling-pairs.csv). Hier
werden nur die beiden vorab festgelegten Verfahren verglichen,
ohne den ersten Entwurf. Die gelernte Auswahl lässt wie die
einfache Regel alle 26 geeigneten Termine aus. Drei Auslassungen
sind günstig, fünf neutral, 18 ungünstig. Bei eintägigem Anstieg
sind alle fünf, bei eintägigem Rückgang fünf von sechs ungünstig.
Mit Mahlzeitengedächtnis steigt zudem die mittlere Zeit unter
54 beim CGM und im Modellplasma. [Gruppenergebnisse](Analysis/coordination-scheduling-summary.csv) ·
[Profilmittel](Analysis/coordination-scheduling-profiles.csv).

### Profile 401–404 bei Startabweichung

| Regler | Angebote | Änderungen | Δ Zielzeit | Δ unter 70 | Δ unter 54 | Ungünstig je Auslassung |
|---|---:|---:|---:|---:|---:|---:|
| Erste Fassung | 38 → 33 | 38 → 33 | +0,027 | −0,012 | 0 | 3/3 |
| Kombination | 34 → 29 | 32 → 27 | −0,122 | −0,061 | −0,001 | 6/7 |
| Gedächtnis | 31 → 27 | 30 → 26 | −0,084 | −0,062 | 0 | 6/7 |

[120 Fälle](Analysis/offset-scheduling-pairs.csv). Bei allen
17 Auslassungen wäre eine Erhöhung erfolgt und in allen
17 Fällen findet später eine Erhöhung statt. Dennoch sinkt
die Gesamtzahl der Änderungen von 100 auf 86. Beim ersten
Entwurf sind die mittleren CGM-Zeiten günstiger, die Zahl der
simulierten Rettungen steigt aber von 103 auf 104.

Bei niedrigem Ausgangsprofil sind alle 13 Auslassungen ungünstig,
bei hohem Ausgangsprofil zwei von vier. Eine ist günstig und eine
neutral. Beide [Startbedingungen](Analysis/offset-scheduling-summary.csv)
werden an denselben vier [Modellprofilen](Analysis/offset-scheduling-profiles.csv)
untersucht. Keine Gruppe erfüllt alle Mittelwertbedingungen.

## Bilanz der fünf Wiederholungen

Die 1.040 Fälle der fünf früheren Serien umfassen 4.160 Abläufe.
Sie sind getrennt von den reservierten Entwicklungsreizfolgen
zu lesen. Das Zusammenzählen hier dokumentiert die
Programmausführung. Es gewichtet die unterschiedlichen
Modellfamilien und Profilgruppen nicht gleich.

- Täglich 5.200 Termine. Die reine Zehn-Minuten-Schranke
  lässt 515 Angebote übrig und bewahrt alle 461 Änderungen.
- Die gelernte Regel entscheidet in sämtlichen Wiederholungen
  wie die einfache Erstauslassung. Von 117 Auslassungen sind
  neun leer und 108 betreffen eine sonst folgende Erhöhung.
  Später treten 51 Änderungen neu auf und 57 entfallen.
  Damit bleiben 405 Angebote mit 347 Änderungen.
- Bei 97 Fällen sinkt die Änderungszahl, bei 943 bleibt sie
  gleich. Nur 20 Fälle erfüllen mit der Verringerung alle
  Anforderungen an den Sechs-Tage-Verlauf. Unter Einbezug
  des Folgetags sind von 117 Auslassungen **15 günstig, elf
  neutral und 91 ungünstig**.

Die Zielfunktion und die feste Schwelle liefern damit keine
belastbare Auswahl für den Aufschub. Dass die rechnerische
Schranke Termine sparen kann, gilt auch für Vergleichsregler.
Die [symmetrische Prüfung mit gleicher Frist](../TA18/README.md)
trennt diesen Anteil von Unterschieden der Regler selbst.

## Kombination aus Regler und Terminwahl gegenüber Trio

Wenn beim ersten Entwurf zur Zehn-Minuten-Schranke noch das
gelernte einmalige Auslassen hinzukommt, bleiben in der
simglucose-Hauptgruppe **zehn Angebote und neun Änderungen**.
Das tägliche Trio hat 800 Termine und 28 Änderungen. Bereits
die gleiche Schranke allein reduziert Trio auf 36 Angebote bei
weiterhin 28 Änderungen. Deshalb darf die Differenz von 790
Angeboten nicht als Wirkung des Lernverfahrens gelten.

| Je 32 Fälle | Änderungen mit Aufschub / Trio | Δ TIR | Δ unter 70 | Δ unter 54 |
|---|---:|---:|---:|---:|
| Dauerhafter Anstieg | 1 / 8 | +0,736 | −0,049 | 0 |
| Dauerhafter Abfall | 6 / 9 | −0,148 | −0,288 | −0,013 |
| Eintägiger Anstieg | 0 / 4 | −0,481 | −0,139 | 0 |
| Eintägiger Abfall | 2 / 4 | −0,689 | −0,190 | −0,029 |

Die Differenzen beziehen sich auf die sechs Tage in
Prozentpunkten, höhere Zielzeit und niedrigere Tiefzeiten sind
günstiger. Nur der dauerhafte Anstieg unter diesen vier Störungen
erfüllt alle Mittelwertbedingungen des Vergleichs. Über die
160 Fälle einschließlich der stabilen Verläufe sinkt die
Zielzeit um 0,240 Punkte. 18 Fälle haben weniger Änderungen,
davon erfüllen elf die zusätzlichen Verlaufsanforderungen.

Auch der kombinierte Regler und die Variante mit Gedächtnis
bestehen in der Gesamtsicht nicht. Beim kombinierten Regler
steigt die mittlere Sensorzielzeit um 0,027 Punkte, die
Zielzeit im Modellplasma sinkt.
[Paare](Analysis/primary-trio-pairs.csv) ·
[Mittelwerte](Analysis/primary-trio-summary.csv) ·
[Profile](Analysis/primary-trio-profiles.csv)

## Gegen Trio auf 301–308 · Die Gesamtsicht verdeckt vier Fehlschläge

Die Mahlzeitenregel mit möglichem Aufschub hat 19 statt 38
Änderungen in 40 Versuchen. Über alle fünf Situationen gemittelt
steigt die Zielzeit um 0,239 Prozentpunkte, die Zeiten unter 70
und unter 54 sinken um 0,592 bzw. 0,161 Punkte. Diese zusammengefasste
Sicht erfüllt die Mittelwertforderung. Die einzeln betrachteten
Störungen verfehlen sie jedoch **alle vier**.

| Je acht Fälle | Änderungen mit Aufschub / Trio | Δ TIR | Δ unter 70 | Δ unter 54 |
|---|---:|---:|---:|---:|
| Dauerhafter Anstieg | 3 / 7 | +0,825 | +0,043 | 0 |
| Dauerhafter Abfall | 8 / 12 | −0,007 | −1,432 | −0,441 |
| Eintägiger Anstieg | 1 / 6 | −0,029 | −0,470 | −0,029 |
| Eintägiger Abfall | 5 / 7 | −0,014 | −0,760 | −0,304 |
| Stabil | 2 / 6 | +0,420 | −0,340 | −0,029 |

Nur die stabile Situation erfüllt alle Anforderungen im Mittel.
Beim dauerhaften Abfall entspricht der kleine Zielzeitverlust
insgesamt einem einzigen Fünf-Minuten-Schritt. Für das Urteil
zählen die exakten Zähler. In 17 von 40 Einzelfällen sinkt die
Änderungszahl, acht von ihnen erfüllen die übrigen Anforderungen.
In 22 von 40 Fällen verschlechtert sich wenigstens eine
Verlaufsgröße. Bei der Kombination ohne Mahlzeitengedächtnis
bleiben 26 Änderungen und ein mittlerer Verlust von 0,00145
Prozentpunkten Zielzeit. Das Resultat bleibt explorativ.

[Paare](Analysis/coordination-trio-pairs.csv) ·
[Mittelwerte](Analysis/coordination-trio-summary.csv) ·
[Profile](Analysis/coordination-trio-profiles.csv)

## Einmaliger Aufschub auf den Profilen 201–208

Je 40 tägliche Verläufe aus fünf Situationen. Der Vergleich
mit Trio umfasst sowohl den Wechsel des Reglers als auch das
Auslassen eines geeigneten Termins. Für die isolierte Wirkung
des Aufschubs gilt der frühere Vergleich desselben Reglers
mit und ohne Aufschub.

| Variante | Angebote / 200 | Änderungen / 19 | Δ Zielzeit | Δ unter 70 | Δ unter 54 |
|---|---:|---:|---:|---:|---:|
| Erster Entwurf | 31 | 24 | −0,893 | +0,592 | −0,049 |
| Kombination | 19 | 15 | +0,084 | −0,104 | −0,055 |
| Mit Gedächtnis | 13 | 11 | +0,328 | −0,302 | −0,103 |

Über die fünf Situationen **zusammen** sind die Mittelwerte der
beiden letzten Zeilen in allen verlangten Richtungen günstig.
Bei der Kombination erfüllt nur einer der 40 Einzelfälle alle
Anforderungen, mit Gedächtnis zwei. Bei mindestens einer der
geprüften Verlaufsgrößen schneiden 24 bzw. 20 Fälle schlechter
ab. Es gibt je eine Änderung statt zwei bei dauerhaftem Anstieg.
Beim Abfall sinkt die Änderungszahl von neun auf sieben bzw.
fünf, die Zielzeit aber ebenfalls um 0,803 bzw. 0,282 Punkte.
Bei stabilem Bedarf gibt es zwei bzw. eine Änderung gegenüber
einer bei Trio. Die Unterschiede der Angebote enthalten die
asymmetrische Vorprüfung. Siehe auch [TA‑18](../TA18/README.md).

[Paare](Analysis/validation-trio-pairs.csv) ·
[Mittelwerte](Analysis/validation-trio-summary.csv) ·
[Profile](Analysis/validation-trio-profiles.csv)

## TA‑11 · Das gemeinsame Mittel erfüllt Bedingungen, die in jeder Startlage scheitern

Bei 401–404 verbindet die Zusatzprüfung die gelernte Auswahl der
Prüftermine mit drei früheren Reglern. Die ungefilterte Referenz
hat 200 mögliche Termine und 34 Änderungen über 40 Modellfälle.
Mit dem Mahlzeitengedächtnis bleiben **27 Termine und 26 Änderungen**.
Die Zielzeit steigt im Mittel um 1,163 Prozentpunkte, die Zeit
unter 70 fällt um 0,0014 und die Zeit unter 54 um 0,148 Punkte.

Diese Mittelwerte überdecken zwei unterschiedliche Befunde.
Bei zu niedrigem Startprofil steigen die Zeit unter 70 und die
Zahl simulierter Rettungen. Bei zu hohem Startprofil sinkt
die Zielzeit im Modellplasma. Keine der beiden Startlagen
erfüllt die gesamten Mittelwertbedingungen. Auch getrennt
nach den fünf Ereignissen verfehlt jede Gruppe mindestens eine
Bedingung. In 21 von 40 Einzelfällen verschlechtert sich
mindestens ein Verlaufsmaß. Sechs erfüllen alle Anforderungen
einschließlich der Ersparnis.

Beim dauerhaften Anstieg stehen vier gegenüber acht Änderungen,
aber +0,043 Punkte unter 70. Bei Rückgang sind es sieben
gegenüber zehn bei −0,3255 Punkten Zielzeit. Die geringere
Zahl der Angebote enthält die Vorprüfung, die nur für den neuen
Regler gilt. [TA‑18](../TA18/README.md) prüft beide Seiten gleich.

[Paare](Analysis/offset-trio-pairs.csv) ·
[Gruppenergebnisse](Analysis/offset-trio-summary.csv) ·
[Profile](Analysis/offset-trio-profiles.csv)

## Zweites Modell · Bilanz der verschobenen Termine

Über 80 Fälle mit je fünf möglichen Prüfungen ergeben sich beim
täglichen Trio 400 Termine und 67 Änderungen. Die folgenden Werte
enthalten die Vorprüfung und die Entscheidung zum Aufschub nur auf
Seiten des neuen Reglers. Glukosezeiten sind Differenzen in
Prozentpunkten zum täglich geprüften Original.

| Verfahren | Termine | Änderungen | Zielzeit | Unter 70 | Unter 54 |
|---|---:|---:|---:|---:|---:|
| Erster Entwurf | 77 | 65 | −0,987 | +0,610 | +0,035 |
| Kombination | 55 | 45 | −0,268 | +0,038 | −0,037 |
| Gedächtnis | 37 | 33 | −0,060 | −0,328 | −0,065 |

Beim Gedächtnis sinkt die Zahl der Änderungen in 32 Fällen, bleibt
in 45 gleich und steigt in drei. In 55 der 80 Fälle verschlechtert
sich mindestens ein Verlaufsmaß. Nur 13 erfüllen alle Anforderungen
einschließlich der Ersparnis. Bei einem eintägigen Anstieg sind es
null von 16. Die zusätzliche Vorprüfung beider Seiten untersucht
[TA‑18](../TA18/README.md).

[Paare](Analysis/transfer-trio-pairs.csv) ·
[Gruppenergebnisse](Analysis/transfer-trio-summary.csv) ·
[Profile](Analysis/transfer-trio-profiles.csv)
