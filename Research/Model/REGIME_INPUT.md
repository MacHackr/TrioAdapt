# Stundenbeobachtungen für TA‑10

[Versuchsplan](../Study/REGIMES.md) ·
[Swift](../../Trio/Sources/APS/TrioAdapt/Control/RegimeWindow.swift) ·
[Unabhängige Kontrolle](../Study/regime_audit.py)

## Eine Beobachtung zur richtigen Zeit

Zur Stunde mit Endtakt t gehören zwölf Quittungen zu t−12 bis
einschließlich t−1 und die zwölf darauf folgenden Messungen zu
t−11 bis t. Eine Meldung am Takt t geht erst in die nächste
Stunde ein. Eine geänderte Profileinstellung genau an der Grenze
verändert die alte Stunde nicht. Bei Änderung mitten in der
Stunde bleibt dieser Block ohne Klassifikation. Eine fehlerhafte
Zeitfolge oder fehlende Quittung unterbricht die ganze Kette.

Die zwei Verzögerungsfilter für tatsächlichen und nominellen
Verlauf starten im stationären Zustand des simulierten Profils.
Sie verarbeiten alle Quittungen auch während fehlender
Glukosemessungen. Die Referenzwirkung verwendet das nominelle
Profil und das gemeldete Essen, ohne Rettungen oder eventuelle
Reduktion eines Mahlzeitenanteils. Für die beobachtete Wirkung
zählen die virtuell ausgeführten Eingaben und sowohl Meldungen
als auch simulierte Rettungen. Beide Filter verwenden den bereits
in [TA‑01 dokumentierten](README.md) reduzierten Modellansatz.
Kein Zugriff auf die Zustände des simulierenden Organismus.

Fehlende Werte, Werte außerhalb von 39–400, Sprünge über 44
innerhalb von fünf Minuten und der neunte oder spätere identische
Wert in Folge sind für diese Rechnung nicht nutzbar. Es wird
weder interpoliert noch ein künstlicher Nullwert erzeugt.
Mindestens acht der zwölf zugehörigen Messungen müssen vorliegen.
Bei dieser Mindestzahl gibt es in beiden Hälften Beobachtungen.
Auch verworfene Stunden haben einen Zeitpunkt und eine Zahl
tatsächlich berücksichtigter Werte. Alle Grenzen sind Annahmen
des technischen Versuchs.

## 25 Eingaben

Alle Gleitkommazahlen werden nach Skalierung auf ±12 begrenzt und
auf ganzzahlige Zehntausendstel gerundet. Die Tabelle enthält
auch die in den Auswertedateien benutzten Bezeichnungen. Für
jede Stunde bezeichnet B den summierten nominellen Grundbedarf,
M die Summe der nominal zu den Meldungen gehörenden Mengen, I
die summierte verzögerte Wirkung der tatsächlichen Eingaben,
R die entsprechende Wirkung des Referenzfilters und C die
verzögert wirkenden Kohlenhydrate im Äquivalent des Profils.
S ist der Sensitivitätsparameter im synthetischen Profil. Die
Bilanz D ist die Summe von S mal der je Takt aufgelösten Größe
B + C − I. Alle Einheiten sind intern für die virtuelle Welt.

| Feld | Vor der Begrenzung |
| --- | --- |
| coverage | Anteil verfügbarer Messungen |
| mean, min, max, first, last | Jeweils (Messgröße − 120) / 50 |
| slope | Stundensteigung aus linearer Regression über die echten Zeitpunkte, geteilt durch 50 |
| sd | Populationsstandardabweichung / 20 |
| half_change | Differenz der Mittelwerte der zweiten und ersten Hälfte / 50 |
| variation | Mittlerer Betrag benachbarter Differenzen / 10, keine Differenz über eine Lücke |
| below_85 | Anteil unter 85 unter den beobachteten Werten |
| announced, rescue | ln(1 + gemeldete Gramm / 30), Gramm aus Rettungen / 15 |
| delivered | ln(1 + gesamte quittierte Menge / B) |
| rate | Aus quittierter zeitverteilter Rate resultierende Menge / B |
| meal_residual | (Quittierter Mahlzeitenanteil − M) / (B + M) |
| expected, insulin, carbs | Jeweils ln(1 + X/B) für R, I und C |
| delayed_ratio | I/R − 1 |
| pending_insulin | ln(1 + noch nicht wirksame Menge / B) |
| pending_carbs | ln(1 + noch nicht wirksames Nahrungsäquivalent / B) |
| balance | D / 50 |
| innovation | (Stundensteigung − D) / (S × I) |
| rise | Unterschied von I der zweiten und ersten Hälfte, geteilt durch I der gesamten Stunde |

Die Spalten zu Profilnummer, Startwert, Schritt, Störungsverlauf,
eingesetztem früherem Regler und Zielgrößen sind **keine Eingaben**.
Das Programm hält die zulässigen 25 Spalten in einer festen
Reihenfolge. Die Skalierung des wirklichen Bedarfs darf nur
der Erzeuger der synthetischen Labels sehen.

## Rekonstruktion und Abgrenzung

Aus der öffentlichen [Entwicklungswelt](../../Trio/Sources/APS/TrioAdapt/RegimeDevelopment.swift)
lassen sich alle zufälligen Zuteilungen neu erzeugen. Das
[Studienprogramm](../../Trio/Sources/APS/TrioAdapt/RegimeCapture.swift)
zeichnet während der Simulation die Merkmale vor der nächsten
Steuerentscheidung auf. Es erzeugt daneben eine vollständige
Rohdatentabelle einschließlich der verdeckten Störung. Diese
zweite Datei erhält allein die Auswertung.

Die Python-Kontrolle reproduziert die Parameter aus den
Zufallszahlen, alle Bedarfswechsel, die Ausfallfolge, die drei
Verzögerungsketten, die unregelmäßige Stundenregression und jedes
ganzzahlige Eingabefeld aus dieser Rohdatentabelle. Geprüft werden
auch das Profilverhältnis und die ausgeführten Quittungen. Die
Herkunftstabelle dokumentiert je Verlauf den Hash beider Dateien.
In den komprimierten Stundentabellen sind `target` (Logarithmus
des Bedarfs relativ zum jeweiligen Profil im vergangenen Block),
`last_log` (letzter vergangener Logarithmus der verdeckten
Änderung) und `previous_factor` (Schätzung des ausführenden Reglers
am Endtakt) jeweils in Hundertmillionsteln abgelegt. Das letzte
Feld ist ein Vergleichswert, keine Eingabe. Alle
Zwischenwerte stammen aus künstlichen Modellverläufen.

Die Gegenrechnung ist ein Softwaretest. Sie belegt keine
Identifizierbarkeit des wirklichen Bedarfs und keine unabhängige
Bestätigung durch eine andere Forschungsgruppe.
