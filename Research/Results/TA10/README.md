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
