# TA‑10b · Darstellung des zurückgehaltenen Rückkopplungstests

Ergänzt vor Ende der Auswahl und vor Erzeugung von 10640–10703
die Darstellung in [REGIME_FEEDBACK.md](REGIME_FEEDBACK.md).
Unverändert bleiben der Suchraum, seine Reihenfolge und die
Entscheidungsbedingungen für frühere Studien. Keine erneute
Auswahl nach diesem Test. Entwicklungsmodelle mit neuen
Geschichten bleiben ein technischer Versuch.

## Welten und Bezug

Die beiden Modellfamilien, Mahlzeitenpfade und Prüfregeln bleiben
getrennt. `control` ist in jeder Zelle das bisherige Verfahren,
also TA‑04 bei gemeinsamer Mahlzeitenvorgabe oder TA‑07 bei
Mahlzeitengedächtnis. `joint`, `long` und `zero` nutzen die
gleiche ausgewählte Reaktion. Die beiden vereinfachten Varianten
entfernen jeweils nur die kurzen Zustände oder die Ungewissheit
der Ausgangslage. Der Vorteil eines Bestandteils ist auch anhand
der gepaarten Abweichung von der entsprechenden Vereinfachung
darzustellen. Weder die Vorgänger noch die vereinfachten Varianten
sind die Referenz Trio v1.1.0.

Die acht Gruppen enthalten je 128 bzw. 256 Geschichten auf zwei
bzw. vier bekannten Profilen. Jeweils getrennt für Messung und
unverrauschtes Modell berichten.

- Mittelwert der einzelnen Zeitanteile, paarweise Differenz
  in Prozentpunkten und Zahl verschlechterter Einzelgeschichten.
  Ein Paar kann sich in einem Bereich verbessern und im anderen
  verschlechtern. Gleichstände aus ganzzahligen Zählern bestimmen.
  Zusätzlich die Zahl der Geschichten mit mindestens einem Verlust
  an Zielzeit oder einer Zunahme der beiden niedrigen Bereiche.
- Rettungen, ausgeführte simulierte Profileingriffe, durch
  die Sperrzeit verhinderte Änderungen und reduzierte
  Mahlzeitenaktionen als Summen und mittlere Differenzen je
  Geschichte. Bei der täglichen Regel bleiben alle fünf
  Prüftermine bestehen. Die Eingriffszahl misst keine
  selbst berichtete Belastung.
- Die acht Formen zusätzlich einzeln und für einen anhaltenden
  Sprung und die beiden Arten von Pulsen auch nach Richtung
  aufteilen. P, R, A, M und S auf dem ganzen Test nur zur
  Einordnung der zuvor festgelegten Reihenfolge angeben.
  Keine Änderungen an der Wahl wegen dieser Kennzahlen.

## Erholung und Zeit

Bei den festen Profilen die Zeitkriterien des
[passiven Versuchs](REGIME_TRACKING.md) auf den Logarithmus
des tatsächlich gemeldeten, begrenzten Faktors anwenden.
Das misst die Bewegung des automatischen Signals. Werte bei
täglicher Profilprüfung bleiben wegen des veränderlichen
Bezugspunktes von dieser Zeitrechnung ausgeschlossen. Treffer,
Fehlreaktionen, Gegenrichtung, Fristen, zweiter Wechsel und
Rückkehr auch bedingt auf tatsächlich erkannte erste Störung
ausgeben. Die Zeit bis zur Erkennung nur unter den Treffern
zusammenfassen, nicht erreichte Änderungen im Nenner behalten.

Nach einem einzelnen Puls die ersten 288 Fünf-Minuten-Punkte ab
dem Ende betrachten. Bei getrennten Pulsen endet das halboffene
Fenster vor dem zweiten Puls oder nach 288 Punkten, je nachdem,
was früher eintritt. Beide Fenster und beide Richtungen getrennt
nach Modell, Mahlzeiten- und Prüfregel ausweisen. Zeitanteile
durch die tatsächlich verfügbaren Schritte teilen. Die mögliche
unterschiedliche Zahl auswertbarer Punkte zwischen Geschichten
hat keinen Einfluss auf das Gewicht der Geschichte. Keine
Geschichte wegen einer fehlenden oder falschen Reaktion entfernen.

Die zusätzliche Aufteilung dient dem Erkennen von Gegenbeispielen.
Die Daten tragen keine formale Aussage über eine Population.
Die vielen Wiederholungen ersetzen keine zusätzlichen unabhängigen
Profile und sind keine Grundlage für persönliche Einstellungen.
