# Was ein adaptiver Regler tatsächlich lernen kann

Die Frage ist enger als „lernt das System?“. Schon das unveränderte
[Trio 1.1.0](README.md) passt sein Verhalten an. Entscheidend ist,
wann aus einer beobachteten Abweichung auf einen **anhaltend**
veränderten Bedarf geschlossen werden kann. Drei Größen können sich
unabhängig voneinander verbessern oder verschlechtern.

- Die Übereinstimmung eines internen Faktors mit der verborgenen
  Störung im Simulator.
- Die Glukosezeit im Ziel- und im niedrigen Bereich einschließlich
  der Situationen, in denen eine zusätzliche Rettung den Verlauf
  verändert.
- Die Zahl der Eingriffe und die Zahl der dafür nötigen Prüfungen.

Diese Lesart entstand als Einordnung der ersten Experimente und als
Grundlage für die weiteren Entwürfe. Sie ändert keine frühere Auswahl.

## Mehr als ein Zeithorizont

**Wiederkehrende Muster.** [Toffanin et al. (2018)](https://doi.org/10.1109/TBME.2017.2652062)
untersuchen im Simulator die Anpassung von Mahlzeitenparametern
und nächtlicher Basis über mehrere Durchläufe. Bei
[Shi, Dassau und Doyle (2019)](https://doi.org/10.1002/btm2.10119)
werden unterschiedliche Parameter schrittweise und unter
Nebenbedingungen gelernt. Im [Volltext, Abschnitte 2.1.3 und 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC6336673/)
ist beschrieben, warum eng gekoppelte Stellgrößen eine eindeutige
Zuordnung von Fehlern erschweren. Eine Verbesserung über viele
Wochen beantwortet die Frage nach dem ersten oder zweiten Tag
einer plötzlich auftretenden Störung nur teilweise. Deshalb sind
bei TrioAdapt die Zeit bis zur Reaktion und die Glukosewerte am
Folgetag eigens messbar.

**Abweichung oder Wechsel?** [El Youssef et al. (2011)](https://doi.org/10.1177/193229681100500602)
untersuchten bei 14 Personen eine vorübergehend veränderte
Empfindlichkeit in einem kontrollierten Versuch. Sie stellten eine
adaptive Regelung einer Variante mit festen Verstärkungen gegenüber.
[Kaur et al. (2022)](https://doi.org/10.1089/dia.2021.0436)
unterschieden in einer Crossover-Untersuchung psychische und
pharmakologische Belastungen. Die dort gemessene von Nutzern
angeforderte Insulinmenge ist ein anderer Endpunkt als eine
manuelle Profiländerung. Unsere Sprünge und Rampen bilden keinen
dieser realen Auslöser physiologisch nach. Sie ermöglichen einen
Versuch mit bekanntem Beginn und bekannter Rückkehr.

**Rekursive Modellkorrektur.** Bei
[Sun et al. (2022)](https://doi.org/10.1177/19322968211059149)
fließt Vorwissen in die regelmäßige Anpassung eines prädiktiven
Modells ein. [Resalat et al. (2019)](https://doi.org/10.1177/1932296819881467)
trennen unter anderem die Anpassung der Empfindlichkeit außerhalb
von Mahlzeiten und die Vermeidung später Tiefs nach Mahlzeiten.
Das motiviert eine konkrete Gegenprobe. In TrioAdapt kann die
[Vorhersagekorrektur](Model/CALIBRATION.md) bei unveränderter
Bedarfsschätzung und die [Rückkehrschätzung](Model/RETURN.md)
bei unveränderter Prognose getestet werden. Die
[Mahlzeitenentscheidung](Model/MEAL_MEMORY.md) ist eine dritte,
abtrennbare Intervention. Die in der Literatur berichteten Effekte
lassen sich zwischen verschiedenen Modellen und Eingriffen nicht
als Prozentsätze übertragen.

## Konkurrierende Erklärungen

[Forlenza et al. (2018)](https://doi.org/10.1089/dia.2017.0424)
beschreiben einen probabilistischen Regler mit mehreren Modellen
für die Erkennung von Mahlzeiten. [Ramkissoon et al. (2020)](https://doi.org/10.1109/JBHI.2019.2898558)
untersuchen im Simulator die Erkennung nicht angekündigter
Bewegung über einen geschätzten Störterm. Solche Ansätze können
auf einen unerwarteten Verlauf reagieren, bevor dessen Ursache
feststeht. Die physikalische Bezeichnung eines latenten Zustands
macht seine Ursache aber nicht beobachtbar.

Zwei methodische Bezugspunkte sind die Vorwärtsrechnung in einem
verdeckten Markov-Modell, etwa bei [Rabiner (1989)](https://doi.org/10.1109/5.18626),
und die laufende Verteilung der Zeit seit dem letzten Wechsel
bei [Adams und MacKay (2007)](https://arxiv.org/abs/0710.3742).
Vorwärtsrechnung heißt hier, dass eine Entscheidung zum Zeitpunkt
t nur Informationen bis t verwendet. Im geschlossenen
Regelkreis verändert jede Aktion auch die künftigen Messwerte.
Ein guter Klassifikator auf der Geschichte eines anderen Reglers
ist deshalb allein kein Nachweis für eine bessere Regelung.

[TA‑06](Results/TA06/README.md) konstruiert hierzu zwei getrennte
Welten mit unterschiedlichen Bedarfsänderungen, die unter
begrenztem Messfehler zunächst dieselben Beobachtungen liefern.
Eine sichere Entscheidung über ihre Ursache ist während dieser
Zeit unmöglich. Sinnvolle Testgrößen sind die Reaktion bei
tatsächlichen Änderungen, eine unbegründete Anpassung bei
unverändertem Bedarf und die Rückkehr nach einer kurzen Störung.
Eine Regel, die nie reagiert, kann nur die zweite Größe trivial
günstig aussehen lassen.

## Modellvielfalt und Sensorqualität

- [Visentin et al. (2015)](https://doi.org/10.1089/dia.2014.0192)
  untersuchten Tagesmuster der Insulinempfindlichkeit.
  [Visentin et al. (2018)](https://doi.org/10.1177/1932296818757747)
  beschreiben eine erweiterte UVA/Padova-Version mit
  tageszeitabhängiger Empfindlichkeit und weiteren Eingangs- und
  Sensormodellen. Das hier verwendete
  [simglucose](Model/README.md) ist eine ältere Nachbildung mit
  eigenen Störungen. Die [Hovorka-Übertragung](Model/HOVORKA.md)
  ist eine eigenständige Implementierung. Eine etwaige Anerkennung
  anderer Simulatorversionen gilt für keine unserer Strecken.
- [Emami, Rabasa-Lhoret und Haidar (2015)](https://doi.org/10.1089/dia.2014.0309)
  betrachten Abfälle des Sensors durch Druck.
  [Feng et al. (2019)](https://doi.org/10.1002/aic.16435)
  beschreiben eine mehrmodellbasierte Fehlererkennung. Die
  [Sensorversuche](Study/SENSOR.md) unterscheiden deshalb ein
  vorhandenes verfälschtes Signal und die Reaktion der virtuellen
  Rettungsregel darauf. [TA‑08](Study/GAPS.md) fragt getrennt,
  was bei gänzlich fehlenden Messungen passiert. Weder unsere
  Muster noch ihre Häufigkeit schätzen die Ausfallrate konkreter
  Geräte.
- [Viceconti et al. (2017)](https://doi.org/10.1177/0954411917702931)
  erörtern seltene ungünstige Verläufe in virtuellen
  Untersuchungen. In TrioAdapt dienen besonders schlechte
  Einzelfälle als Gegenbeispiele. Häufigkeiten aus bewusst
  zusammengestellten Belastungstests dürfen nicht auf eine
  Versorgungspopulation hochgerechnet werden.

## Messgrößen und tatsächlicher Aufwand

Die Glukosebereiche entsprechen den Definitionen in
[Battelino et al. (2019), Tabellen 2 und 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6973648/).
Es gibt zwei verschachtelte niedrige Bereiche. Jeder Wert unter 54
mg/dl zählt auch unter 70 mg/dl. Eine reine Summe beider Zeiten
würde doppelt zählen. Der hier gewählte Beobachtungszeitraum von
sechs Tagen mit zwei vorgelagerten Einlauftagen untersucht rasche
Wechsel. Er ist kürzer als der im Konsens für die klinische
Zusammenfassung genannte Zeitraum von 14 Tagen. Ein einzelner
Versuchstag ist keine Grundlage für eine Änderung bei einem
Menschen. [Unser täglicher Beobachter](PROTOCOL.md) ist eine
ausdrücklich künstliche Operationalisierung. Seine Schwellen,
Eingriffsschritte und Sperren sind keine Konsensregel.

[Sehgal et al. (2023)](https://doi.org/10.3389/fendo.2023.1214975)
untersuchen Geräteerfahrungen durch qualitative Interviews.
Vertrauen, Integration in den Alltag und wahrgenommene Entlastung
sind eigenständige Fragen. Die [Terminversuche](Study/NOTICE.md)
und ihre [Folgeuntersuchung](Study/REVIEW_BOUND.md) zählen
Einladungen, kurzfristige Ergänzungen, ausgelassene Anlässe und
tatsächlich ausgeführte Simulationsänderungen. Ein ausbleibender
Eingriff kann auf einen stabilen Verlauf, eine Sperre, einen
Datenausfall oder einen ausgelassenen Termin zurückgehen.
Aus der Zahl der Eingriffe allein folgt keine Entlastung.

## Sich an veränderliche Prognosefehler anpassen

Im fünffachen [Modellvergleich](Study/POOLING.md) spielen zwei
unterschiedliche Lernaufgaben eine Rolle. Ein Modell lernt aus den
Messungen. Die Mischung lernt anschließend, welchem Modell sie
mehr Gewicht geben kann. Die Verknüpfung von Vorhersagen mit
einer Schranke für ihre gemeinsame Verlustsumme geht auf
[Vovk (1990)](https://doi.org/10.1016/B978-1-55860-146-8.50032-1)
zurück. [Vovk und Zhdanov (2008)](https://doi.org/10.1145/1390156.1390295)
behandeln die quadratische Bewertung im Brier-Spiel.
[Herbster und Warmuth (1998)](https://doi.org/10.1023/A:1007424614876)
entwickeln den Vergleich mit einer wechselnden Folge von Experten.
In TA‑21 kann deshalb auch ein zeitweise schlechtes Modell wieder
Gewicht gewinnen. Die Bewertung bezieht sich auf ein stündliches
Hilfsziel. Die [neuen Versuche](Results/TA21/README.md) zeigen,
wie oft ein kleinerer Verlust mit ungünstigeren Glukosezeiten
zusammenfällt.

Für [TA‑22](Study/BANDS.md) ist eine andere Frage wichtig.
Wie oft liegt eine spätere Messung oberhalb oder unterhalb einer
zuvor ausgegebenen Grenze, wenn sich die Verteilung mit der Zeit
verschiebt? [Gibbs und Candès (2021)](https://arxiv.org/abs/2106.00170)
untersuchen die langfristige Häufigkeit unter Verteilungswechseln.
[Angelopoulos, Candès und Tibshirani (2023)](https://arxiv.org/abs/2307.16895)
verbinden die fortlaufende Anpassung von Prognosebereichen mit
Methoden der Regelungstechnik. Das dortige Regelproblem betrifft
die **Prognosefehler**. Eine automatische Regelung der Glukose
ist eine weitere, eigenständige Rückkopplung.

In TrioAdapt werden die Ränder getrennt und mit fester Verzögerung
aktualisiert. Die [diskrete Zählgrenze](Study/BANDS.md) wird direkt
aus der eigenen Rekursion hergeleitet. Sie kann über einen Zeitraum
von wenigen Tagen sehr weit sein. Sie liefert weder eine bedingte
Wahrscheinlichkeit für die nächste Messung noch eine Zusicherung
über niedrige Glukosebereiche. Die Ergebnisse auf demselben
Messverlauf und die Ergebnisse getrennter Modellläufe beantworten
verschiedene Fragen.

## Umfang der Recherche

Gezielte methodische Einordnung am 27. Dezember 2026, keine
systematische Übersichtsarbeit. Berücksichtigt wurden über
Europe PMC auffindbare Originalarbeiten zu adaptiver Regelung,
Sensormodellen, Variabilität, Belastungssituationen und
Bedienerfahrung. Die Arbeiten von Shi und Battelino wurden im
offen verfügbaren Volltext geprüft. Sonstige medizinische
Arbeiten sind auf Grundlage der bibliografischen Angaben und
der jeweiligen Zusammenfassung eingeordnet. Für die neueren
Prognoseversuche wurden zusätzlich die bibliografischen Angaben
der drei Arbeiten zur Modellmischung über Crossref und die beiden
Zusammenfassungen zur zeitlichen Anpassung von Prognosebereichen
über arXiv geprüft. Die Auswahl ist nicht vollständig und belegt
keine Priorität oder Neuheit im patentrechtlichen Sinn.
