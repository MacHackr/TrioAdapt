# TA‑19 · Wie stark hängt das gemeinsame Ergebnis von einzelnen Profilen ab?

Ergänzende, explorative Prüfung der [14 gemeinsamen Bedingungen](../PROTOCOL.md).
Festgelegt bei laufender Berechnung der Originalreferenz und
bereits bekannten Kontrollen. Keine neue Wirksamkeitsgrenze, keine
nachträgliche Auswahl günstiger Gruppen. Auch die veröffentlichten
10.000 Wiederholungen und die primäre Auswertung bleiben unverändert.

## Grund

Nur acht virtuelle Profile bestimmen die jeweiligen Gruppenmittel.
Mehrere Startwerte desselben Profils sind abhängig. Getrennte
Intervalle für jedes der 14 Kriterien zeigen nicht, wie empfindlich
deren **gemeinsame** Erfüllung gegenüber anderen Gewichten der acht
Profile ist. Wir prüfen, wie viele Resultate von einzelnen Profilen
getragen werden und ob die erste Monte-Carlo-Rechnung bei mehr
Ziehungen ihre Einstufung ändern würde.

## Geltungsbereich

- Nur 003–010, 101–108, 201–208 und 301–308. Jeweils genau
  acht Profile mit vier, zwei, einem bzw. einem Startwert pro
  Profil, beide Bedarfsrichtungen und beide Profilregeln. Alle
  vollständigen zehn Szenario-Regel-Kombinationen einlesen.
  Die vier Profile mit Startabweichung haben bereits eine eigene
  [Vollzählung](OFFSET.md). Die Pilotgruppe der Entwicklung zählt
  nicht als eigenständige Prüfung.
- Interne Kontrollen je Gruppe. Erster Entwurf gegenüber Lernen aus
  und Kombination gegenüber erstem Entwurf, soweit vorhanden.
  Mahlzeitengedächtnis gegenüber Kombination, Wechselfilter
  gegenüber Kombination und Wechselfilter mit Gedächtnis gegenüber
  Gedächtnis. Die Unterschiede zwischen Verfahren mit veränderter
  Mahlzeitenbehandlung gelten weiterhin für das Gesamtsystem.
- Je vollständiger Gruppe alle fünf bzw. auf 301–308 vier dieser
  lernenden Verfahren gegenüber Trio v1.1.0. Zusätzlich auf
  003–010 der erste Entwurf gegenüber den beiden dynamischen
  Vergleichsoptionen nach Abschluss beider Reihen. Nur bereits
  im jeweiligen Vergleich definierte Ziele und Kontraste.
- Die 14 Werte sind die vier Kombinationen aus Anstieg oder
  Rückgang und festem oder täglich geprüftem Profil, je mit CGM-
  Zielzeit, Zeit unter 70 und unter 54, dazu die Anzahl der
  tatsächlichen Änderungen bei täglicher Prüfung pro Richtung.
  Zielzeit mindestens gleich, Niedrigbereiche höchstens gleich
  und Änderungen strikt seltener. Gleichheit bei den Glukosezeiten
  bleibt eine eigene, zulässige Kategorie. Die 12 Warnzeichen zu
  Plasma und Rettungen und weitere Studien behalten separate
  Bedeutung. TA‑19 bewertet ausdrücklich **nur** diese 14.

## Unabhängige Nachrechnung

Die standardisierten Falltabellen und JSON-/CSV-Vergleiche
direkt aus dem Repository lesen. Hier die Verfahren für
Fallwahl, Paarung, Zählstände, Schwellen, Schätzung und
Intervallbildung getrennt vom ursprünglichen Auswertungsprogramm
implementieren. Keine lokalen Rohkurven voraussetzen. Fälle,
Reizgleichheit, vollständige Abdeckung und mögliche ganzzahlige
Taktzahlen prüfen. Für jeden Tag und alle sechs Tage die CGM-
Angaben abgleichen. Pro Profil die Differenzen der Anzahl
Fünf-Minuten-Intervalle bzw. Eingriffe über alle zugehörigen
Startwerte summieren. Vorzeichen beziehen sich auf das
Lernverfahren minus den jeweiligen Vergleich.

Die bisherige Ziehung von acht Profilen mit Zurücklegen 10.000
Mal aus PCG64 mit Startwert 20261226 reproduzieren. Zweite
Rechnung mit **allen 8⁸ = 16.777.216 geordneten Ziehungen**.
Die 6.435 verschiedenen Häufigkeitsvektoren (k₁, …, k₈) mit
Summe acht erhalten Gewicht 8! / ∏ kᵢ!. Je Vektor für alle 14
Größen **dieselben** acht Gewichte verwenden, um die Abhängigkeit
zu erhalten. Je Vektor bleibt der Nenner einer Größe konstant.
Erst am Ende in Prozentpunkte bzw. Eingriffe je Verlauf umrechnen.

- Für jede Größe Mittelwert, lineares 2,5- und 97,5-Perzentil
  der vollständigen Ziehung und der ersten 10.000 Wiederholungen
  berichten. Die ursprüngliche Richtung und Einstufung beider
  Grenzen unabhängig bestätigen. Abweichende Intervallurteile
  zwischen 10.000 und vollständiger Zählung sichtbar machen.
- Zählen, wie viele **geordnete** Ziehungen alle 14 Bedingungen
  gemeinsam erfüllen. Zusätzlich beide Siebenergruppen getrennt
  sowie die zwölf Glukosegrößen und zwei Änderungsgrößen.
  Die vollständige Häufigkeit der Zahl erfüllter Bedingungen
  von 0 bis 14 dokumentieren.
- Achtmal jeweils ein vollständiges Profil mit allen zugehörigen
  Startwerten auslassen, die übrigen sieben gleich gewichten und
  die 14 Punktaussagen erneut bewerten. Alle weggelassenen Profile
  ausweisen, auch bei unverändertem Urteil. Für einzelne Profile
  zusätzlich die Zahl positiv, gleich und negativ abweichender
  Kriterienbeiträge anhand der gespeicherten Zählstände zugänglich
  machen. Die Einzelprofile sind keine unabhängigen Bestätigungen
  einer Methode.
- Zähler und Intervallgrenzen der gewichteten Vollzählung gegen
  eine zweite kombinatorische Rechnung bzw. kleine vollständige
  Aufzählungen prüfen. Bereits eine abweichende Paarung, ein
  abweichendes Kriterium oder ein nicht reproduziertes ursprüngliches
  Intervall stoppt die Übernahme.

**Grenze der Aussage.** Die Gewichte betreffen die vorhandenen
acht Modellprofile. Die Häufigkeit eines gemeinsamen Erfolgs beim
Neugewichten ist weder eine klinische Erfolgswahrscheinlichkeit
noch ein Signifikanztest, eine gemeinsame Konfidenzgrenze oder
ein Ersatz für den vorab bestimmten Hauptvergleich. Diese Rechnung
entfernt nur den Zufallsfehler der wiederholten Profilziehung.
Die Unsicherheit der Modelle und der Auswahl der Profile bleibt.
