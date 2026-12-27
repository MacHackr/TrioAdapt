# TA‑24 · Was verbirgt eine kleine Zeitdifferenz?

**Ergänzende Beschreibung vor der Berechnung festgelegt.** Die
Ergebnisse der Hauptstudie und die bislang verfügbaren Zusatzvergleiche
sind bekannt. Insbesondere zeigte [die Auswertung der Tiefphasen](EXPOSURE.md)
bereits, dass die Dauer, die Zahl der Folgen und die Zahl der virtuellen
Rettungen nicht immer in dieselbe Richtung weisen. Hier untersuchen wir
die Übereinstimmung der beiden Regler zur selben Modellminute. Keine
Änderung der ursprünglichen Kriterien, der Reglerwahl oder der
Auswertungszeit. Keine neue Wirksamkeitsprüfung.

## Umfang

Alle 1.016 Vergleichspaare, für die der Prüfstand ein Original aus
Trio 1.1.0 erhält. Eine ganze Gruppe wird erst nach Vollständigkeit
ihrer beiden Seiten ausgewertet. Für die linke Seite gilt dieselbe
vorab benannte Auswahl wie in der Auswertung der Tiefphasen.

| Gruppe | Linke Seite | Paare |
|---|---|---:|
| Hauptgruppe | TA‑01 erster Entwurf | 320 |
| Störungen | TA‑01 erster Entwurf | 256 |
| Zweite Modellfamilie | TA‑03 erster Entwurf | 160 |
| Profile 201–208 | TA‑04 Kombination | 80 |
| Größerer Prüfabstand | TA‑05 Kombination | 40 |
| Profile 301–308 | TA‑07 Mahlzeitengedächtnis | 80 |
| Startabweichung | TA‑11 Zustandsmodell | 80 |

Rechts steht das jeweilige unveränderte Trio v1.1.0. Es gelten jeweils
gleiches Profil, gleiche Reizfolge und Prüfregel. Bei Startabweichung
werden die beiden Ausgangsprofile getrennt gehalten. Weder TA‑02 noch
andere Regler mit einer zusätzlichen Variantenwahl werden zugemischt.

## Zeitlich gepaarte Bereiche

Nach den beiden Einlauftagen je Paar die folgenden 1.728
Fünf-Minuten-Punkte in derselben Reihenfolge mit identischen
Reizen abgleichen. Zeiten weder verschieben noch interpolieren. Für
jeden der sechs Tage und die Summe getrennt zählen. Tag 1 beginnt
mit dem vorgesehenen Wechsel, bei einem 24-Stunden-Puls ist Tag 2
der erste Tag nach der Rückkehr.

Je eine 4 × 4 Tabelle für Sensor und Modellplasma. Zeilen stehen
für Trio, Spalten für das lernende Verfahren. Beide Achsen nutzen
in dieser Reihenfolge die Bereiche unter 54, ab 54 und unter 70,
70 bis einschließlich 180 und über 180 mg/dl. Das Modellplasma
wird am gleichen Zeitpunkt **vor Rundung** ausgewertet. Es ist
eine zweite Modellgröße und keine Messung an einem Menschen.
Bei Sensorausfällen müssen die Lücken auf beiden Seiten exakt
zusammenfallen. Gesondert zählen, aus allen vier Bereichen und
dem beobachteten Nenner ausschließen. Die Modelluhr läuft weiter.

Für die Zielzeit, Zeit unter 70 und Zeit unter 54 jeweils die
Minuten nur links, nur rechts und gleichzeitig ausweisen. Die
Differenz der beiden einseitigen Zeiten ergibt den Nettovergleich
in Minuten. Die Summe misst die zeitliche Uneinigkeit. Für jede
Gruppe außerdem die Zahl der Paare, in denen beide einseitigen
Zeiten positiv sind. So bleibt sichtbar, ob schon im einzelnen
Verlauf Vorteile und Nachteile zu unterschiedlichen Zeitpunkten
auftreten. Durchschnittszeiten sind Minuten pro Vergleichspaar,
nicht Minuten pro Profil oder pro Tag. Den Nenner immer mitführen.

Die Tabellen sind **keine Übergänge zwischen Zeitpunkten**. Der
Unterschied zweier geschlossener Regelkreise ist keine isolierte
Wirkung einer einzelnen Entscheidung. Gleiche Reize schließen
unterschiedliche Rückmeldungen, simulierte Rettungen und spätere
Profiländerungen ausdrücklich nicht aus. Ein niedriger Wert in nur
einem Verlauf belegt keine verhinderte oder ausgelöste Episode.

## Nachvollziehbarkeit

Aus den archivierten synthetischen Verläufen zusätzlich die Kurven
der linken Seite als reine Anzeigedaten sichern. Sie enthalten
Sensormessungen, Faktor, Zeitpunkte von Änderungen, Anzahl der
simulierten Rettungen und eine Folge der Modellbereiche. Keine
numerischen Aktionen oder externen Gerätewerte. Neu erzeugte Kurven
müssen die veröffentlichten Rohdaten- und Reizprüfsummen erfüllen.
Die rechte Seite wird aus den vorhandenen unveränderten
Anzeigedateien des iPhone-Targets gelesen. Die beiden veröffentlichten
Messreihen bleiben für alle zeitlichen und aggregierten Vergleiche
maßgeblich.

Im Offline-Abgleich alle Tagesanteile des Sensors, alle sechs Tage
zusammen und die Anteile des Modellplasmas gegen ihre ursprünglichen
Messwerte prüfen. Die Zählung über die Matrix, direkt aus beiden
Bereichsfolgen und über die einzelnen Tage muss übereinstimmen.
Nur ganzzahlige Zeitabschnitte addieren. Die einzelnen Zeitpunkte
gelten nicht als unabhängige Stichproben.
