# TA‑10b · Wirkt die neue Schätzung auch unter Rückkopplung?

Festgelegt vor der Erzeugung der entsprechenden Verläufe und
vor der Auswahl des Stundenmodells und der Zeitskalen. Diese
Stufe ist an die vorangegangenen numerischen Kontrollen gebunden.
Nur selbstständige numerische Modellwelten, keinerlei reale Abgabe.
[Entwicklungsgruppen](REGIMES.md) und [Zustandsfilter](REGIME_TRACKING.md).

## Eingriffspunkt im Versuchsaufbau

Nur der globale Schätzer und seine Unsicherheitsgröße werden
ausgetauscht. Der virtuelle Planer, seine Grenzen, die online
korrigierte Prognose mit den gewählten Werten von TA‑04, die
Eingabeauflösung und die Ereignisregeln bleiben erhalten. Die
erste Paarung verwendet die gemeinsame Mahlzeitenvorgabe beider
Arme. Die zweite Paarung behält auf beiden Seiten das gewählte
Gedächtnis von TA‑07. Grundverfahren der jeweiligen Kontrolle sind
damit `combined` und `memory`. Die zweite Paarung ist eine
Systemprüfung, keine isolierte Veränderung des Mahlzeitenverfahrens.

Das Stundenmodell liefert unter allen Ursachen einen gemeinsamen
Mittelwert für die anfängliche Abweichung und einen für die
Veränderung. Bezeichne sie mit B und Z. G ist die
Standardabweichung der **Summe** der beiden Größen, also
einschließlich des Zusammenhangs. E ist der Logarithmus der
bekannten Profiländerung seit Beginn. Das innere Modell erhält
bei einem Profilwechsel zuerst die bis dahin abgeschlossene
Stunde unter der alten Einstellung. Der Ausgang des Schätzers
kehrt beim Wechsel auf neutral zurück. Im weiteren Verlauf geht
die Änderung nur noch relativ zum nun benutzten Profil ein.
Bei einem Bruch von Zeit oder Quittungen vollständiger Neubeginn.

Die Versuchsgröße ist L = Z + b × B − E. Betrag um k × G
verringern, bei null abschneiden, das Vorzeichen erhalten. Den
verbleibenden Wert je nach Richtung mit r oder f gewichten
und exponentieren. Die virtuelle Größe trägt dasselbe begrenzte
Intervall und dieselben maximalen stündlichen Schritte wie die
bisherige Kombination. Erste Aktualisierung frühestens nach drei
verwertbaren Stunden. Eine nicht verwendbare Stunde erzeugt
keine neue Anpassung. Sechs in Folge setzen den Schätzer zurück.
Für Glukose-Schutzlogik und Umgang mit Messlücken gelten
unverändert die Entscheidungen des numerischen Planers. Bei
einem Stundentief unter 94 keine Aufwärtsänderung, unter 78
zusätzlich höchstens neutral. Die Unsicherheitsgröße für den
virtuellen Planer ist 0,04 + G, begrenzt auf 0,06 bis 0,24,
vor ausreichenden Daten 0,15 und nach verworfener Stunde 0,22.
Alle Größen sind Eigenschaften der Simulation, keine Ratschläge
für Geräte oder Einstellungen.

## Auswahlversuch

Über 36 vorab bestimmte Kombinationen, ein und dieselbe
Parameterauswahl für beide Modellfamilien und Mahlzeitenpfade.
In dieser Reihenfolge kartesisch durchnummerieren, Index ab
null, letzte Dimension am schnellsten.

| Größe | Werte |
|---|---|
| b, Beitrag der Anfangsabweichung | 0 / 0,5 / 1 |
| k, Abschwächung mit Unsicherheit | 0 / 0,35 |
| r, positive Richtung | 0,62 / 0,92 / 1,22 |
| f, negative Richtung | 0,84 / 1,14 |

- Alle 384 neuen Geschichten mit 10576–10639 aus
  `RegimeDevelopment`. Die frühere Reglerzuweisung ist in
  diesem Schritt ohne Funktion. Je Geschichte beide
  Mahlzeitenpfade, jeweils bei festem Profil und mit täglicher
  Standardprüfung. Allen vier Kombinationen je einen eigenen
  unveränderten Kontrolllauf zuordnen. Damit 1.536 frühere
  Kontrollen und 55.296 Kandidatenläufe, zusammen **56.832**
  Verläufe. Keine Weitergabe der Steuerhistorie zwischen Armen.
- Erste mögliche Veränderung nach 20 h. Die Auswertung reicht
  von Takt 240 bis einschließlich 2.303, also 172 Stunden.
  Die fünf Prüftermine bei Stunde 72 bis 168 bleiben unverändert.
  Das schließt die Einlaufabweichung und die Reaktion auf eine
  Änderung schon vor Ende des sonstigen Zweitagesvorlaufs ein.
  Gegenüber den sechstägigen Tabellen an anderer Stelle
  unterschiedliche Nenner deutlich machen.
- In den acht Kombinationen aus Modellfamilie, Mahlzeitenpfad
  und Prüfregel je Verlauf die Anteile 70–180, unter 70 und
  unter 54 für den Sensor und separat für das unverrauschte
  Modellplasma an den Fünf-Minuten-Punkten bilden. Messlücken
  aus dem jeweiligen Nenner entfernen. Rettungen und tatsächlich
  ausgeführte simulierte Profiländerungen zählen. Bei unterschiedlicher
  Zahl von Sensorwerten innerhalb eines Paares abbrechen.

## Reihenfolge, kleinster Wert zuerst

D bezeichnet den Mittelwert gepaarter Differenzen von Anteilen
innerhalb einer der acht Gruppen, in **Prozentpunkten**, Kandidat
minus Kontrolle. Jede Geschichte hat das gleiche Gewicht innerhalb
ihrer Gruppe. Die Reihenfolge verwendet exakte Brüche aus Anzahlen.

1. P ist die größte der folgenden Größen über alle acht Gruppen
   und beide Glukosegrößen, mindestens null. Verlust an Zielzeit
   −D(TIR), 3 × D(unter 70), 10 × D(unter 54). Ein Wert von null
   setzt alle 48 nicht ungünstigeren Gruppenmittel voraus.
2. R ist die größte mittlere Zunahme von Rettungen über die
   acht Gruppen, mindestens null.
3. A ist die größte mittlere Zunahme von Profileingriffen über
   die vier Gruppen mit täglicher Prüfung, mindestens null.
4. M ist das arithmetische Mittel der vier mittleren Unterschiede
   der Eingriffszahl unter der täglichen Prüfung.
5. S ist das arithmetische Mittel über alle acht Gruppen und
   beide Glukosegrößen der Summe −D(TIR) + 3 × D(unter 70) +
   10 × D(unter 54). Eine Beobachtung unter 54 geht dabei
   beabsichtigt in beide niedrigen Bereiche ein.
6. Index.

Die Gewichtung ist eine offen gelegte technische Setzung für diese
Suche. Sie hat keine medizinische Kalibrierung. Die vollständige
Tabelle sowie die Zahl der Kandidaten mit P = 0 ausweisen.
Ein Gewinner mit P > 0 bleibt ein negativer Befund. Diese
Mehrzielreihenfolge darf die 14 ursprünglichen Vergleichsbedingungen
weder lockern noch ersetzen.

## Überprüfung und weitere Anwendung

Vor der Auswahl alle 1.536 Kontrollläufe und alle 1.536 Läufe
der vorläufigen Wahl aus Einzelverläufen unabhängig zurückrechnen.
Die Kennzahlen, äußeren Aufgaben, ausgeführten Änderungen und
zeitlich korrekten Übergänge prüfen. Den endgültigen Index erst
nach erfolgreicher Prüfung festschreiben. Keine Anpassung nach
der nächsten Gruppe.

Auf 10640–10703 das festgelegte System und seine beiden früheren
Kontrollen mit denselben Verfahren ausführen. Zusätzlich mit
unveränderten gewählten Parametern die Varianten ohne kurze
Zustände und ohne unbekannte Ausgangsabweichung prüfen. 384
Geschichten × vier Bedingungen × vier Verfahren = 6.144 neue
Verläufe. Ausweisen, wie oft einzelne Verläufe ungünstiger
werden, wie viele Veränderungen erkannt werden und wie sich
die Zeit nach einer vorübergehenden Änderung entwickelt.
Mit früheren und zusätzlichen Referenzgruppen wieder getrennte
Vergleiche vornehmen. Neue Startwerte auf den sechs bekannten
Modellen sind keine unabhängigen neuen Personen.
