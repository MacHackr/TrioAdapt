# TA‑10 · Lernen bei unbekannter Ausgangslage und Dauer

[Plan](../../Study/REGIMES.md) · [Klassifikation](../../Study/REGIME_FIT.md) ·
[Zeitliche Entwicklung](../../Study/REGIME_TRACKING.md) ·
[Rückkopplung](../../Study/REGIME_FEEDBACK.md)

Diese Untersuchung unterscheidet drei Fragen. Was verraten die
Ereignisse innerhalb einer einzigen Stunde? Wie verändert sich die
Schätzung durch die Erinnerung an frühere Stunden? Welche Wirkung
hat sie, wenn der virtuelle Regler tatsächlich von ihr abhängt?
Nur der letzte Schritt kann in der Simulation Auskunft über geänderte
Glukoseverläufe geben. Ein besser geschätzter Zustand muss die
Steuerung nicht verbessern.

## Erzeugung der Lerndaten

Die [2.304 Ausgangsverläufe](Training/fit-sources.csv) stammen
von den sechs künstlichen Entwicklungsprofilen mit den Startwerten
10000–10383. Das [Manifest](Training/fit-manifest.json) verzeichnet
die Hashwerte der Programme und Tabellen. Der isolierte Erzeuger
zu `68046dfe74cbfd69cd7b18d8c9803f33813b4df6` hat unter Swift 6.2.3
auf Linux die Prüfsumme
`a0675fddac951bf1989f476bbbb101559b093f06c022d3eecbb70dae09d698f9`.
Die [komprimierte Stundentabelle](Training/fit-hours.csv.gz)
enthält Messmerkmale und synthetische Lernziele, keine
personenbezogenen Daten.

Alle 440.064 abgeschlossenen Stunden wurden unabhängig aus den
Quittungen, Signalen und Meldeverläufen rekonstruiert. Die 25
gerundeten [Merkmale](../../Model/REGIME_INPUT.md) stimmen bei
allen **439.778 verwertbaren Stunden** überein. Kein Wert für
eine der übrigen 286 Stunden wurde ergänzt.

| Signalmuster | Geschichten | Unverwertbare Stunden |
| --- | ---: | ---: |
| Grundmuster | 384 | 2 |
| Häufigere fehlende Essensmeldungen | 384 | 40 |
| Zeitlich begrenzte Messabweichung | 384 | 10 |
| Druckartefakt | 384 | 14 |
| Verstreute Messausfälle | 384 | 220 |
| Regelmäßig zwei fehlende Messungen pro Stunde | 384 | 0 |

„Verwertbar“ setzt mindestens acht akzeptierte Messungen je
Stunde voraus. Auch in einer verwertbaren Stunde können Messungen
fehlen. Eine Stunde mit Messfehler kann alle Kriterien erfüllen.
Umgekehrt können wiederholt identische oder sprunghaft geänderte
Werte auch ohne Ausfall zur Ablehnung führen. In den Häufigkeiten
steckt daher keine Aussage über die Korrektheit einer Schätzung.
Für die beiden Modellfamilien gelten getrennte Gewichte. Die
vielen Stunden desselben Verlaufs sind zeitlich abhängig.

## Getrennte Gruppe für den Trainingsstopp

Die [384 weiteren Geschichten](Training/stopping-sources.csv)
verwenden ausschließlich 10384–10447. Von ihren 73.344
[Stunden](Training/stopping-hours.csv.gz) waren 73.293 nutzbar.
Der vollständige Abgleich entspricht dem der Lerngruppe.
[Manifest](Training/stopping-manifest.json). Diese Daten bestimmen
den Zeitpunkt, an dem die gespeicherten Gewichte entnommen werden.
Sie dürfen die Gewichte weder unmittelbar mitlernen noch eine
unabhängige Prüfung ersetzen. Seltene Randwerte können in
einzelnen Gruppen nahezu fehlen. Die sehr geringe Lernmasse
dort begrenzt die Aussagekraft einer Randschätzung.

## Wie informativ ist eine Stunde?

Die beiden Lernverfahren erreichen ihr jeweiliges Minimum im
**35. von 36 Durchgängen**. Alle [72 Zwischenwerte](Training/epochs.csv)
und die [getrennten Fehler je Untergruppe](Training/indicators.csv)
sind dokumentiert. Die Tabelle gilt für die Gruppe zum Trainingsstopp.
Das Ziel ist die logarithmische Veränderung des simulierten
Bedarfs **relativ zum zugehörigen Profil**, einschließlich des
zusätzlich eingestellten Anfangsfehlers. Der mittlere absolute
Fehler ist daher keine Anzahl von Glukoseeinheiten und keine
unmittelbare Prozentangabe. Bei der Kreuzentropie und dem
kumulierten Verteilungsfehler sind kleinere Werte günstiger.

| Verfahren | Kreuzentropie | Absoluter Fehler | Gerichteter Fehler | Verteilungsfehler |
| --- | ---: | ---: | ---: | ---: |
| Häufigkeit allein | 1,887106 | 0,148753 | +0,001179 | 0,073916 |
| Lineare Klassifikation | 1,687063 | 0,118995 | +0,001016 | 0,056620 |
| Netz mit 24 verdeckten Einheiten | 1,539254 | 0,101163 | +0,002591 | 0,046406 |
| Ganzzahlige Umsetzung | 1,539254 | 0,101163 | +0,002590 | 0,046406 |

Beim ganzzahligen Modell beträgt der mittlere absolute Fehler
0,108261 in simglucose und 0,094065 in Hovorka. Die gemeinsame
Richtung nahe null verdeckt Fehler mit entgegengesetztem
Vorzeichen. Bei häufiger ausgelassenen Essensmeldungen sind es
+0,025241, bei verstreuten Ausfällen +0,020591 und bei
zeitlich begrenztem Messversatz −0,014837. Diese Teilgruppen
enthalten auch verschiedene Störungsverläufe. Ein unmittelbarer
Kausaleffekt der jeweiligen Störung ist daraus nicht ableitbar.

Die [Übertragung](Training/fit-report.json) in ein
[ganzzahliges Format](Training/classifier.json) erhöht die
Kreuzentropie der Lerngruppe um rund 0,00000045. In der
Stoppgruppe fällt sie um rund 0,00000017. Die größte Änderung
einer einzelnen Klassenzuordnung beträgt rund 0,000139 auf
einer Skala von null bis eins. Der Unterschied zum ungerundeten
Modell und die Übereinstimmung der beiden ganzzahligen
Implementierungen sind verschiedene Prüfungen.

Für jede der 513.071 zulässigen Stunden wurden alle elf
Ausgangswerte aus der [Swift-Rechnung](../../../Trio/Sources/APS/TrioAdapt/Control/RegimeEvidence.swift)
mit dem unabhängigen ganzzahligen Python-Programm verglichen.
[5.643.781 von 5.643.781 Werten](Training/parity.json)
stimmen exakt überein. Das ist eine technische Übereinstimmung
auf den dokumentierten Eingaben. Sie sagt noch nichts über die
Erkennung von Wechseln oder die Glukosewirkung aus.

## Wie viel Vergangenheit bleibt nützlich?

Für die [Abstimmungsgruppe](Training/calibration-manifest.json)
mit weiteren 384 Verläufen lagen 73.305 verwertbare und 39
nicht verwertbare Stunden vor. Für die zeitliche Auswertung
zählen alle 73.344 Zeitpunkte. Die Schätzung soll die **Änderung
des Bedarfs** vom Ausgangsfehler des Profils trennen. Deshalb ist
ihre Zielgröße anders als diejenige der einzelnen Stunde.

Der [vorher festgelegte Vergleich](../../Study/REGIME_TRACKING.md)
minimiert zuerst den jeweils größeren kumulierten Verteilungsfehler
der beiden Modellfamilien. Die folgende Auswahl aus der
[vollständigen Rangfolge](Tracking/search.csv) zeigt, welche
Rolle dieses Kriterium spielt.

| Index | simglucose | Hovorka | Größerer Fehler | Mittel |
| ---: | ---: | ---: | ---: | ---: |
| 31 | 0,065843 | 0,055183 | 0,065843 | 0,060513 |
| 27 | 0,066224 | 0,055201 | 0,066224 | 0,060712 |
| 29 | 0,066365 | 0,053104 | 0,066365 | 0,059734 |

[Variante 31](Tracking/parameters.json) gewinnt unter den
120 Varianten. Der kleinste Mittelwert hätte 29 gewählt,
der kleinste mittlere absolute Fehler 65. Die Abstände erlauben
keinen Schluss auf eine sichere Überlegenheit. Eine einzelne
vollständig beobachtete Stunde erhält das Gewicht 0,25 auf
der logarithmischen Skala. Die Anfangsabweichung hat eine
gleichmäßige Masse über die fünf Alternativen. Je Stunde wechseln
1/48 des neutralen Anteils auf eine der anderen Möglichkeiten.
Von den als kurz bezeichneten Zuständen kehrt 1/15 der Masse
zum Ausgangsniveau zurück, von den länger anhaltenden 1/192.
Zusätzlich bleibt ein erneuter Wechsel möglich. Das sind
**Annahmen eines Modellfilters**. Die Nenner sind keine
beobachteten Störungsdauern.

[Swift und Python](Tracking/calibration-parity.json) stimmen
in vier Varianten über 19.069.440 geprüfte Zustandsgewichte
hinweg überein. Größte absolute Differenz 2,11 × 10⁻¹⁵.
Für acht abgeleitete Größen liegt das Maximum bei 6,47 × 10⁻¹⁵.
Die vierte Kontrolle verändert gedanklich die Profile und
Messausfälle in der Schätzung. Das ist eine Funktionsprüfung
ohne neue Glukoseverläufe.

## Neue Startwerte für den passiven Test

[384 Geschichten](Training/test-sources.csv) auf den bereits
bekannten sechs Entwicklungsprofilen mit den Startwerten 10512–10575.
Von 73.344 Stunden waren 73.294 auswertbar. Die 50 übrigen zählen
mit der jeweiligen Vorhersage ohne neue Beobachtung. Die größte
absolute Abweichung im [zweiten Swift-Abgleich](Tracking/test-parity.json)
lag unter 7,2 × 10⁻¹⁵. Der [vollständige Bericht](Tracking/test-tracking.csv)
enthält die beiden Modellfamilien getrennt. Der [Einzelfall](Tracking/test-cases.csv)
bleibt die Einheit der jeweiligen Zusammenfassung.

**Das gemeinsame Modell hat den kleinsten mittleren Fehler der
Bedarfsänderung. Es erkennt weniger erste Wechsel als der Filter
ohne Kurzzeitzustände.** Der reine Stundenschätzer reagiert häufig
früher, reagiert aber auch in 24 von 48 stabilen Geschichten.
Das gemeinsame Modell tut dies in 8 von 48. Ein kleinerer Fehler
bedeutet damit weder eine schnellere Reaktion noch zwangsläufig
ein besseres Glukoseergebnis.

| Modell | Schätzer | RPS ↓ | MAE des Wechsels ↓ | MAE insgesamt ↓ | erste Treffer (bis 24 h) | Median h bei Treffern | Fehlreaktion stabil |
|---|---|---:|---:|---:|---:|---:|---:|
| simglucose | gemeinsam | 0,06873 | 0,08247 | 0,08973 | 71/96 (43) | 19,1 | 6/16 |
| | ohne kurze Zustände | 0,07458 | 0,08799 | 0,09041 | 73/96 (46) | 18,8 | 6/16 |
| | ohne Anfangsabweichung | 0,08544 | 0,09470 | 0,08969 | 72/96 (46) | 18,3 | 6/16 |
| | letzte Stunde | 0,08987 | 0,10545 | 0,10670 | 72/96 (52) | 14,7 | 11/16 |
| | früherer Reglerausgang | 0,13234 | 0,11490 | 0,13489 | 35/96 (27) | 15,5 | 8/16 |
| Hovorka | gemeinsam | 0,05114 | 0,06472 | 0,07811 | 151/192 (101) | 19,8 | 2/32 |
| | ohne kurze Zustände | 0,05781 | 0,07179 | 0,07995 | 156/192 (109) | 17,7 | 6/32 |
| | ohne Anfangsabweichung | 0,07880 | 0,08613 | 0,07910 | 150/192 (98) | 18,4 | 7/32 |
| | letzte Stunde | 0,08180 | 0,09683 | 0,09371 | 157/192 (121) | 13,4 | 13/32 |
| | früherer Reglerausgang | 0,11669 | 0,10095 | 0,12286 | 81/192 (59) | 15,9 | 9/32 |

RPS bewertet den Fehler der kumulierten Klassenverteilung,
MAE den mittleren absoluten Abstand in logarithmischen Einheiten.
Der Gesamtfehler schließt eine von Beginn an falsche
Profileinstellung mit ein. Der mittlere gerichtete Fehler des
gemeinsamen Modells für den Wechsel beträgt −0,0230 und −0,0031.
Der unveränderte Neutralwert allein hätte einen MAE des Wechsels
von 0,10803 und 0,10199. Der Ausgang der vier früheren
Erzeugungsverfahren ist teils absichtlich konstant oder begrenzt.
Auf Verläufen mit der tatsächlichen Schätzung aus TA‑04 bleiben
bei gemeinsamer Mahlzeitenvorgabe 19 zu 11 Treffer auf 24
und 35 zu 27 auf 48. Mit Mahlzeitengedächtnis sind es 19 zu 11
und 39 zu 31. Das sind Vergleiche der Signale **auf derselben
Geschichte**, kein Vergleich mit dem ursprünglichen Trio.

### Richtung und Dauer

Eine Reaktion erfordert fünf von sechs Stunden oberhalb der
halben Änderung in der richtigen Richtung. Die [Definition](../../Study/REGIME_TRACKING.md)
berücksichtigt den Start auch außerhalb ganzer Stunden.

- Aufwärts erfasste der gemeinsame Filter 33/53 und 78/97,
  abwärts 38/43 und 73/95. Bei einem dauerhaften Sprung waren
  es 15/16 und 32/32 mit Median 18,5 bzw. 21,0 Stunden. Ein
  allmählicher Wechsel benötigte unter den Treffern 46,0 bzw.
  33,0 Stunden. Die zweite Änderung nach Umkehr oder weiterer
  Stufe traf der Filter in 30/32 bzw. 57/64 Fällen.
- Bei einzelnen Pulsen erfüllten 8/16 und 14/32 zuerst das
  Reaktionskriterium. Alle davon erreichten danach wieder die
  Ausgangsnähe. Bei getrennten Pulsen gelang das nur in 3/6
  und 7/14 Fällen vor der nächsten Störung. Die reine Zahl
  der Rückkehrtreffer wäre irreführend. Selbst die konstante
  Schätzung erreicht 32/32 und 64/64 ohne einen einzigen
  ursprünglichen Treffer.

### Wie oft täuscht sich ein scheinbar sicheres Modell?

Bei mindestens 80 % Masse für eine Änderungsrichtung lagen
687 von 5.018 und 628 von 10.650 Stunden falsch. Davon war die
Richtung tatsächlich entgegengesetzt in 196 und 173 Stunden,
der tatsächliche Wechsel null in 491 und 455 Stunden. Die
zentralen 90%-Klassenbereiche deckten 22.619/24.448 und
47.011/48.896 Stunden ab. Beides sind zeitlich abhängige Werte.

| Signal | simglucose falsch / bestimmt | Hovorka falsch / bestimmt |
|---|---:|---:|
| regulär | 91/972 | 41/1.870 |
| Drift | 231/1.131 | 159/1.791 |
| lückenhafte Meldungen | 250/1.080 | 106/1.985 |
| Druckartefakt | 70/1.064 | 233/1.826 |
| periodische Lücke | 10/367 | 69/1.637 |
| verstreute Ausfälle | 35/404 | 20/1.541 |

Alle vier stabilen simglucose-Verläufe mit lückenhaften
Mahlzeitenmeldungen lösten eine Fehlreaktion aus. Die kleinen
Untergruppen unterscheiden sich auch in den eingestreuten
Veränderungen. Ein ursächlicher Effekt einzelner Störungen
lässt sich daraus nicht ableiten. Die Unsicherheit bleibt
eine Eigenschaft des synthetischen Modells.

## TA‑10b · Welche Reaktion funktioniert im geschlossenen Kreis?

**In der Entwicklung erfüllt keine der 36 Varianten alle
48 Glukosebedingungen.** Die geringste maximale Verschlechterung
hat Index 1. Das Verfahren erhöht im Mittel die Zielzeit in
allen acht Gruppen. Bei simglucose steigt jedoch in allen vier
Gruppen auch die beobachtete Zeit unter 54 mg/dl. Eine bessere
Zielzeit reicht deshalb nach dem [vorab festgelegten Verfahren](../../Study/REGIME_FEEDBACK.md)
nicht aus.

Dieser Abschnitt beschreibt die **Auswahlgruppe**, keine unabhängige
Prüfung und keinen Vergleich mit dem ursprünglichen Trio. Jeweilige
Kontrolle ist die bisherige Kombination aus TA‑04 bei gemeinsamer
Mahlzeitenregel oder das Mahlzeitengedächtnis aus TA‑07. Die zwei
bzw. vier bekannten Modelle wurden mit je 64 neuen Startwerten
gerechnet. Die ersten 20 Stunden zählen nicht, dann folgen hier
**172 Stunden** je Verlauf. Bei früheren Ergebnisgruppen sind es
144 Stunden.

| Modell, Mahlzeiten, Profil | Δ TIR | Δ <70 | Δ <54 | Eingriffe neu / vorher | Rettungen neu / vorher |
|---|---:|---:|---:|---:|---:|
| simglucose, gemeinsam, fest | +0,256 | −0,025 | +0,014 | 0 / 0 | 187 / 197 |
| simglucose, gemeinsam, täglich | +0,242 | −0,005 | +0,023 | 62 / 59 | 183 / 185 |
| simglucose, Gedächtnis, fest | +0,269 | −0,026 | +0,015 | 0 / 0 | 187 / 196 |
| simglucose, Gedächtnis, täglich | +0,249 | −0,005 | +0,023 | 62 / 58 | 183 / 184 |
| Hovorka, gemeinsam, fest | +0,488 | −0,141 | −0,075 | 0 / 0 | 1.119 / 1.207 |
| Hovorka, gemeinsam, täglich | +0,500 | −0,121 | −0,059 | 199 / 203 | 1.183 / 1.263 |
| Hovorka, Gedächtnis, fest | +0,425 | −0,120 | −0,050 | 0 / 0 | 857 / 929 |
| Hovorka, Gedächtnis, täglich | +0,558 | −0,169 | −0,040 | 178 / 189 | 910 / 1.033 |

Alle drei Differenzen sind Mittel gepaarter **Sensoranteile in
Prozentpunkten**, Index 1 minus jeweiliger Vorgänger. Ereignisse
sind Summen in 128 simglucose- oder 256 Hovorka-Paaren je Zeile.
Eine Rettung ist eine zusätzliche virtuelle Kohlenhydratgabe.
Dieselben Geschichten treten in mehreren Zeilen auf. Bei einer
Prüfung pro Tag gibt es fünf Gelegenheiten für eine Änderung.

Der entscheidende Anstieg unter 54 in der zweiten Zeile ist
exakt 95/4.128 Prozentpunkte. Mit dem vorab festgelegten
Gewicht 10 ergibt sich P = 475/2.064. Die unverrauschte
Modellglukose zeigt in dieser Gruppe eine leichte Abnahme unter
54 um 0,0038 Punkte. Dass sich die beiden Messgrößen unterscheiden,
macht eine getrennte Bewertung wichtig. In jeder der vier
simglucose-Gruppen nimmt die mittlere Modellzeit unter 54 um
denselben Betrag ab. Bei Hovorka sinkt sie um 0,043 bis 0,077 Punkte.

Die erste Position der [Rangliste](Feedback/ranking.csv)
verwendet keinen direkten Beitrag der geschätzten Anfangsabweichung
und keinen zusätzlichen Abzug der Unsicherheit im Ausgang.
Das Modell schätzt dennoch beide Größen. Die Anfangsannahme kann
die Schätzung späterer Wechsel beeinflussen, und die Unsicherheit
wirkt weiterhin im virtuellen Planer. Ob diese Trennung nützt, prüfen
die späteren Ablationen und [TA‑11](../../Study/OFFSET.md).
Die gewählte Variante verfehlt das vorab gesetzte Glukoseziel
und bleibt eine experimentelle Vergleichsbedingung.

### Prüfpfad der Suche

Die 56.832 Zeilen der [Auswahlmatrix](Feedback/search.csv) bestehen
aus 1.536 Kontrollen und 55.296 Kandidatenläufen. Die
[gepaarten Mittel](Feedback/paired.csv) enthalten auch die
Plasmabereiche und die verhinderten Eingriffe. Die
[Falleingänge](Feedback/sources.csv) und der
[Herkunftsnachweis](Feedback/search.json) binden die Auswahl an den
gesonderten Swift-Release. Die [unabhängige Prüfung](Feedback/audit.json)
der Kontrollen und von Index 1 umfasste 3.072 vollständige
Verläufe mit 7.077.888 Zeitschritten. Sie prüft unter anderem die
äußeren Reize, den Messzeitpunkt, die virtuellen Quittungen,
die simulierten Profiländerungen und den zeitlichen Filter.
Die größte absolute Differenz im nachgerechneten Signal betrug
4,58 × 10⁻¹⁵ bei einer Grenze von 10⁻⁹. Die
[Einzelnachweise](Feedback/audit.csv) enthalten die Prüfsummen
der Verläufe und ihrer Vorgeschichte vor der ersten Prüfung.

Mit diesem Nachweis ist [Index 1 festgelegt](Feedback/choice.json).
Diese technische Prüfung bestätigt die Ausführung der gewählten
Regel. Die oben beschriebenen Verfehlungen der Glukoseziele
bleiben bestehen. Die getrennten Prüfgruppen verwenden die Auswahl
unabhängig vom Ausgang der nachfolgenden Vergleiche.

### Test mit 384 weiteren Störungsfolgen

Im [Rückkopplungstest](Feedback/README.md) erfüllt keine
der drei Varianten alle 48 Glukosebedingungen. Der ausgewählte
Filter erkennt mehr Wechsel als die jeweiligen Vorgänger.
Die mittlere Zielzeit sinkt in allen vier simglucose-Gruppen
und steigt in allen vier Hovorka-Gruppen. Unter täglicher
Prüfung folgen bei simglucose mehr und bei Hovorka weniger
Eingriffe. Die 6.144 Verläufe stammen von sechs bereits
verwendeten Entwicklungsprofilen mit neuen Störungsfolgen.

## TA‑10c · Übertragung auf die früheren Aufgaben

Die [Auswertung der früheren Modellreihen](Reference/README.md)
trennt die Vergleiche mit den jeweiligen TrioAdapt-Vorgängern
von den Vergleichen mit dem unveränderten Trio 1.1.0.
[TA‑11](../TA11/README.md) untersucht vier weitere Profile mit
unterschiedlichen Anfangseinstellungen.
