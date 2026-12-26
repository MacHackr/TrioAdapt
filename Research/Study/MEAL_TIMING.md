# TA‑06c · Wann treten die niedrigen Werte auf?

Explorative mechanistische Auswertung. In den bisherigen Versuchen
erzeugt eine Mahlzeitenmeldung bei gegebenem Profil **für jeden Regler
dieselbe** einmalige Eingabe. Das hält eine wichtige Störgröße konstant.
Bei sinkendem Bedarf kann diese Festlegung den Handlungsspielraum des
Reglers aber beschränken. Die bisherige simulierte Intervention lässt
sich nach der Abgabe nicht zurückholen. Bevor eine andere Architektur
geprüft wird, beschreiben wir die zeitliche Verteilung der Tiefs.

## Festgelegte Auswertung

Für alle vollständigen unveränderten Kernfälle mit festem Profil aus
TA‑01, TA‑03 und TA‑04. Jede Population und Richtung für sich. Je 280
Verläufe für den ersten Entwurf und die Kombination. Zusätzlich die
jeweils vollständige Original-Trio-Referenz derselben Population, sobald
sie vorliegt. Das Verhältnis von Zeit mit niedrigen Werten zu
beobachtbarer Zeit ist deskriptiv. Es gibt keine nachträgliche Auswahl
von Szenarien oder Ausschlüsse bei fehlenden Ereignissen.

- An jedem der 1.728 Messzeitpunkte pro Verlauf zählt die Zeit seit der
  letzten **früheren** Mahlzeitenmeldung. Eine gleichzeitige Meldung kann
  den bereits vorliegenden Sensorwert nicht verursacht haben. Meldungen
  aus dem Einlauf werden berücksichtigt. Simulierte Rettungen eröffnen
  kein neues Zeitfenster.
- Die vier disjunkten Zeitfenster sind 5 bis 60, 65 bis 180, 185 bis
  300 und mehr als 300 Minuten. Gibt es keine frühere Meldung im Verlauf,
  wäre das letzte Fenster zu verwenden. Die Kernfälle enthalten keine
  Messlücken. Fälle mit Lücken gehören nicht in diese Auswertung.
- Je Fenster und Verlauf alle Takte, Takte im Ziel, unter 70, unter 54
  und über 180 mg/dl für Sensor und Modell zählen. Rettungen nach ihrem
  Auslösezeitpunkt zuordnen. Über alle Zeitfenster müssen die ursprünglichen
  Ergebnisse bis zum einzelnen Takt bzw. Ereignis rekonstruierbar sein.
- Zuerst über die vollständigen Verlaufspaare je Modell, Verfahren
  und Szenario summieren. Dann Zeitanteile bezogen auf das jeweilige
  Zeitfenster bilden. Daneben die Anteile des Fensters an allen Takten,
  allen Tiefs und allen Rettungen angeben. Bei null Ereignissen bleibt
  der Anteil an diesen Ereignissen undefiniert. Die früheren Messungen
  stammen aus demselben Versuchsprogramm, die Simulation wird für diese
  Beschreibung nicht erneut gestartet.

## Grenzen

Ein hoher zeitlicher Anteil nach Mahlzeiten ist bei drei Meldungen
pro Tag allein durch die Länge des Fensters möglich. Zeitraum, Tageszeit,
Meldefehler, Sensornachlauf und bereits laufende Reglerentscheidungen sind
miteinander verknüpft. Weder die vorangegangene Mahlzeit noch der
zugehörige Regleranteil lässt sich als Einzelursache identifizieren.
Die Gegenprobe braucht getrennte vollständige Simulationen. Die früheren
Ergebnisse und die gemeinsame Mahlzeitenregel in TA‑01 bis TA‑05 bleiben
unverändert.

## Hintergrund

- [Herrero et al., 2017](https://doi.org/10.1016/j.cmpb.2017.05.010)
  kombinierten fallbasiertes und wiederholtes Lernen in einer Simulation.
  Sie betonen die Koordination mit der nachfolgenden Regelung.
- [Shi et al., 2019](https://doi.org/10.1002/btm2.10119) untersuchten
  langsame gemeinsame Parameteranpassung durch Bayes-Optimierung in
  simulierten Störungsszenarien.
- [Resalat et al., 2019](https://doi.org/10.1177/1932296819881467) trennen
  die Schätzung der Empfindlichkeit außerhalb von Mahlzeiten von einer
  zusätzlichen Reaktion auf postprandiale Tiefs.
- [Palisaitis et al., 2020](https://doi.org/10.1089/dia.2019.0270)
  fanden in einer kleinen Crossover-Studie trotz teils großer
  Einstellungsänderungen und ärztlich geprüfter Empfehlungen keinen
  Unterschied der Zielzeit. Eine rechnerisch plausiblere Einstellung
  ist kein Ersatz für ein gutes Ergebnis.

Hier wurden die Abstracts über Europe PMC zur Einordnung ausgewertet.
Keine Übernahme eines klinischen Protokolls, keine Therapieempfehlung.
