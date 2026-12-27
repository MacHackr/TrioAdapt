# TA‑11 · Anfangseinstellung und späterer Bedarfswechsel

[Plan](../../Study/OFFSET.md) · [Berechnung und Datenschema](../../Study/OFFSET_RUN.md) · [Prüfsummen](predictors.json)

Kann das Verfahren einen zu Beginn falsch eingestellten Modellregler
von einem späteren Wechsel des Bedarfs unterscheiden? Vier neu
erzeugte Hovorka-Modelle beginnen jeweils mit drei unterschiedlichen
Einstellungen. Physiologischer Startzustand, Mahlzeiten, Meldungen und
Messfehler sind innerhalb eines Modells die gleichen. Die Reaktionen
nach dem Start entstehen in getrennten virtuellen Regelkreisen.

Die Hauptfrage in dieser Zusatzstudie betrifft den gemeinsamen
Wechselfilter mit derselben Mahlzeitenvorgabe wie beim ursprünglichen
Trio. Der Vergleich mit Trio benötigt die vollständige eigene Serie
von 80 Referenzläufen. Die neutralen Fälle sind nur eine technische
Gegenprobe für die prädiktiven Verfahren.

## Was aus nominell 15 Prozent Abweichung wird

Das simulierte Pumpenraster rundet das vorgegebene Profil.
Die Tabelle zeigt die tatsächlichen Startabweichungen gegenüber
dem ungerundeten stationären Referenzwert im jeweiligen Modell.
Gezählt werden vier Modelle. Die unterschiedlichen Eingänge
sind **keine unabhängigen Personen**.

| Modell | Niedrigerer Start 9301 | Neutraler Start 9300 | Höherer Start 9302 |
|---|---:|---:|---:|
| 401 | −17,98 % | −4,31 % | +9,36 % |
| 402 | −9,99 % | +1,26 % | +12,51 % |
| 403 | −16,23 % | −4,26 % | +19,67 % |
| 404 | −16,20 % | −0,96 % | +14,27 % |

Ein konkretes Beispiel zeigt eine Grenze der Modellannahmen.
Bei 401/9301 beträgt der Logarithmus des Verhältnisses
Bedarf zu Startprofil **+0,19816**. Der Startanteil im
[Wechselfilter](../../../Trio/Sources/APS/TrioAdapt/Control/RegimePosterior.swift)
reicht nur von −0,18 bis +0,18. Auch bei eindeutigem Signal kann
sein Mittelwert die wahre Startabweichung hier um mindestens 0,01816
logarithmische Einheiten unterschätzen. Ein Teil der Differenz
könnte stattdessen als späterer Wechsel erscheinen. Bei 403/9302
liegt der Wert mit −0,17958 noch knapp innerhalb der Grenze.
Wegen der umgekehrten Bezugsgröße sind die beiden Grenzen als
Prozentwerte nicht symmetrisch. Auch das neutrale Profil kann
durch die Rundung leicht abweichen.

## Technische Ausführung

Der gesicherte Quellstand
`b1b3de15dc24db874079df4c22db8416c6995e63` verwendet die
in [TA‑10b](../TA10/Feedback/choice.json) gewählte Reaktion.
Swift 6.2.3 unter Linux. [960 Verläufe](predictors.csv)
mit 2.211.840 Fünf-Minuten-Schritten, 120 Fälle mit je acht
Verfahren. Je Verfahren und Ausgangslage fünf Bedarfsverläufe,
jeweils mit festem und täglich geprüftem Profil. Die acht
Verfahren umfassen auch die zwei Gegenproben, die eine
Startabweichung im Schätzer ausschließen.

- [Einzelbelege](checks.csv) für die äußeren Einflüsse, die
  Vorgeschichte und die Rechenprüfung. Bei 480 Verläufen mit
  Wechselfilter betrug der größte absolute Unterschied im
  nachgerechneten Signal 4,82 × 10⁻¹⁵.
- [1.728 Schätzpunkte](estimates.csv) für die getrennten
  Start- und Wechselanteile bei festem Profil. Die gemeinsame
  Vorgeschichte zählt je Modell, Start und Verfahren nur einmal.
- [384 Nachfenster](recovery.csv) ab dem Ende eines
  24-Stunden-Pulses, unabhängig davon, ob der interne Faktor
  zuvor die Reaktionsschwelle erreicht hatte.

Alle Angaben beziehen sich ausschließlich auf synthetische
Modelle. Die simulierten Profileingriffe sind keine beobachteten
Handlungen von Menschen.
