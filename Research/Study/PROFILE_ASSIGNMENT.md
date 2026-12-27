# TA‑26 · Könnte eine profilabhängige Auswahl die gemeinsame Zielverfehlung auflösen?

**Nachträgliche Machbarkeitsanalyse.** Stand der Frage nach
[`b5539c453`](../../Website/tools/alternatives.py). Die Ergebnisse
der Hauptgruppe sind bekannt. In der dort gezeigten Auswahl reduzieren
alle sieben Lernverfahren bei beiden dauerhaften Bedarfswechseln die
Anzahl der Änderungen. Alle sieben verlieren beim Rückgang sowohl bei
festem als auch bei täglich geprüftem Profil im Mittel Zeit im Ziel.
Eine vorab ausgeloste Mischung mit **denselben Gewichten für alle
Profile** kann diesen mittleren Verlust im Erwartungswert nicht
beseitigen. Für die Kombination aus einer anderen Wahl je Profil und
gleicher Gewichtung der acht Profile folgt das noch nicht.

Die Frage und die folgenden Regeln werden vor der Berechnung der
Zuordnungen festgehalten. Kein Nachtrainieren, keine weitere Variante,
keine Änderung der ursprünglichen Kriterien. Es geht um die Grenzen der
vorliegenden synthetischen Regelkreise, nicht um eine Zuweisung für
Menschen oder eine zur Laufzeit verfügbare Entscheidung.

## Zwei getrennte Gruppen

- Hauptgruppe 003–010 mit je vier Startwerten 4101–4104.
- Übertragungsgruppe 101–108 mit je zwei Startwerten 8101 und 8102.
  Nur nach vollständiger eigener Trio-Referenz und allen sieben
  veröffentlichten Paarvergleichen auswerten. Vor der Festlegung
  sind die internen Vergleiche der Varianten teilweise bekannt.
- Jede Gruppe für sich. Je Verfahren pro Profil alle Startwerte, fünf
  Szenarien und beide Profilweisen. Gleiche äußere Einflüsse mittels
  `stimuli` und die 14 Originaldifferenzen jedes homogenen Vergleichs
  gegen die jeweiligen Ergebnisdateien prüfen. Vollständige Messzeit
  verlangen. Prozente in ganze Abtastschritte zurückrechnen und
  Rückübersetzung prüfen. Ein Schritt entspricht fünf Minuten.

## Rückblickende Grenze

In fester Reihenfolge stehen `trio`, `adapt`, `combined`, `memory`,
`regime`, `regimeMemory`, `pool`, `onlineBand` zur Wahl. Pro Profil
wird **genau ein** Verfahren verwendet. Die Entscheidung bleibt für alle
Startwerte, Wechselrichtungen, Profilweisen und Zeitpunkte gleich.
Kein Zusammenfügen von Teilen unterschiedlicher Rückkopplungen.

Alle 8⁸ = 16.777.216 Zuordnungen je Gruppe vollständig zählen. Getrennt
nach der Zahl k der Profile mit einem der sieben neuen Verfahren zählen.
Die Zeile k = 8 umfasst 7⁸ = 5.764.801 Zuordnungen ohne Rückgriff auf das
Original. k = 0 muss alle Zeitbedingungen bei Gleichstand erfüllen, aber
beide strikten Änderungsbedingungen verfehlen. Die Zahl der Möglichkeiten
je Zeile muss dem Binomialkoeffizienten (8 über k) mal 7ᵏ entsprechen.

* **Hauptbedingung** sind die 14 ursprünglichen Vorzeichen im
  Gruppenmittel. Zeit im Ziel mindestens gleich, unter 70 und unter
  54 jeweils höchstens gleich für dauerhaften Anstieg und Rückgang
  bei festem und täglich geprüftem Profil. Bei täglicher Prüfung in
  beiden Richtungen strikt weniger Änderungen. Ganze Summen bei
  gleicher Gruppengröße. Die Referenz ist immer Trio 1.1.0.
* Jede der folgenden Verschärfungen getrennt zusammen mit der
  Hauptbedingung zählen, zusätzlich die Schnittmenge aller vier.
  1. Kein schlechteres Vorzeichen der zwölf Sensorzeitvergleiche
     **in einem einzelnen Profil** nach Summierung seiner Startwerte.
     Ein Ausgleich zwischen Profilen ist hierfür unzulässig.
  2. Dieselben zwölf Zeitvergleiche im Modell und keine zusätzlichen
     Rettungen in jeder der vier Situationen, jeweils in der Gruppe.
  3. Auch nach Abzug der Differenz bei konstantem Bedarf für beide
     Richtungen strikt weniger Änderungen wie in TA‑25.
  4. Keine schlechteren drei Sensorzeiten am **Tag nach** einem
     eintägigen Anstieg bzw. Rückgang bei beiden Profilweisen,
     keine zusätzlichen Änderungen über die sechs Tage bei beiden
     kurzen Wechseln mit täglicher Prüfung, jeweils in der Gruppe.
* Als Ortsangabe der Grenze separat zählen, wie oft die zwölf
  Zeitbedingungen allein und die beiden Änderungsbedingungen allein
  erfüllt sind. Für Zuordnungen mit zwei Einsparungen die maximale
  Anzahl erfüllter Zeitbedingungen ausweisen. Bei erfüllter
  Hauptbedingung die größte kleinere der beiden Einsparungen bestimmen.
  Keine Auszeichnung einer nachträglich optimierten Zuordnung.
  Die Häufigkeiten hängen von den gewählten Kandidaten ab und sind
  keine geschätzten Erfolgswahrscheinlichkeiten.

## Zurückgehaltene Startwerte

Die nachfolgende feste Regel benötigt historische Ergebnisse anderer
simulierter Welten desselben Profils samt Referenz. Sie ist eine
Diagnose für wiederholbare Unterschiede innerhalb der Simulation.
Sie ist kein klinischer Vorhersagetest. Bereits bekannte Daten aus der
Entwicklung der Verfahren werden dadurch nicht wieder unabhängig.

Für jeden Startwert dessen **sämtliche** Szenarien und Profilweisen
aller Profile zurückhalten. Für jedes Profil getrennt ein Verfahren aus
den sieben neuen anhand der übrigen Startwerte wählen. Nur die vier
dauerhaften Situationen gehen in die Entscheidung ein. Prioritäten in
dieser Reihenfolge, jede Stufe minimiert die angegebene Zahl.

1. Anzahl der zwölf verletzten Zeitbedingungen im Profil.
2. Größte Verletzung in Schritten, dann Summe der positiven
   Verletzungen. Ein Zielzeitverlust zählt positiv, ebenso zusätzliche
   Schritte unter der jeweiligen Grenze. Entgegengesetzte Abweichungen
   dürfen hier keine Verletzung kompensieren.
3. Größere der beiden Differenzen der Änderungszahlen, dann deren Summe.
4. Summe der vier Differenzen der Rettungszahlen, dann negative Summe
   der vier Zielzeitdifferenzen.
5. Frühere Position in der oben genannten Verfahrensfolge.

Als zweite, getrennt ausgewiesene Kontrolle wird Trio als achte
Möglichkeit zugelassen, bei vollständigem Gleichstand mit Vorrang.
Als Vergleich ohne Profilauswahl dieselben zwei Regeln auf den
Summen aller acht Trainingsprofile anwenden und für alle dieselbe
Variante verwenden. Keine Auswahl auf Basis des zurückgehaltenen
Startwerts. Identische Datenaufteilung für alle vier Regeln.

Die Bedingungen je zurückgehaltenem Startwert sowie über die jeweils
einmal zurückgehaltenen Fälle zusammen berechnen. Ausweisen, wie oft
die Auswahl für ein Profil zwischen den Teilungen wechselt. Änderungen,
Zielzeit, niedrige Zeitanteile, Modellgrößen, Rettungen und Rückkehr
als ganze Differenzen gegenüber Trio veröffentlichen. Keine Bewertung
als bessere Therapie oder Änderung der ursprünglichen Hauptaussage.

## Prüfungen

Kleine vollständige Wahltabellen mit einfacher, unabhängiger Aufzählung
vergleichen. Gleichstand, unveränderte Profile, Fallzahl, negative
Einflüsse einzelner Profile, strikte und nichtstrikte Grenzen und
veränderte Testdaten bei unveränderten Trainingswahlen abdecken.
Zwischenstände und Rohdaten unverändert lassen. Bericht und Nachbau nur
aus dem Repository. Gleiches Vorgehen für beide Gruppen.
