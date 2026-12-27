# TA‑25 · Was unterscheidet das Lernen beim Wechsel vom Lernen bei konstantem Bedarf?

**Nachträgliche Aufschlüsselung, vor Berechnung der neuen Kontraste
festgelegt.** Die Hauptstudie, ihre Vergleiche mit ausgeschaltetem
Lernen und mehrere Zusatzanalysen sind bereits bekannt. Weder
Parameter noch Erfolgskriterien ändern sich. Keine erneute Auswahl
einer Methode und keine Verrechnung negativer Endpunkte mit anderen
Vorteilen.

## Warum noch eine Gegenrechnung?

Das Experiment verändert gegenüber Trio nicht nur das Lernen. Auch
ohne die laufende Anpassung arbeitet der neue Regler anders. Zudem
kann sich der Regler selbst bei konstantem Modellbedarf an ein
synthetisches Profil, an Mahlzeiten oder Messfehler anpassen.
Ein Unterschied zum Kontrollarm beim Bedarfswechsel könnte also
schon bei konstantem Bedarf bestehen.

Wir stellen drei Verfahren gegenüber.

- **L** ist der erste festgelegte Regler mit laufendem Lernen.
- **O** ist derselbe Regler mit ausgeschaltetem Lernen.
- **T** ist Trio 1.1.0 mit der festgelegten Originalkonfiguration.
  Trio enthält selbst Autosens. O ist keine Fassung von Trio mit
  abgeschaltetem Autosens.

Ein Wechsel erhält das Kürzel **W**, der zugehörige konstante
Verlauf **K**. Pro Kennzahl benutzen wir genau sechs simulierte
Ergebnisse. Die beiden konstanten Welten einer Methode werden
nicht zwischen festem und täglich geprüftem Profil ausgetauscht.

## Auswahl

Alle vollständigen direkten Zeitvergleiche aus TA‑13, für die
die Arme `adapt`, `ablation` und `trio` bei nominellem Start
unter denselben Bedingungen vorliegen. Drei getrennte Gruppen
mit jeweils acht virtuellen Profilen. Hauptgruppe 003–010 mit
32 Profil- und Reizkombinationen, zweite Modellfamilie 101–108
mit 16, zusätzliche Profile 201–208 mit acht. Für die letzte
Gruppe wird ausdrücklich der **erste** Regler verglichen.
Die Kombination aus TA‑04 ist ein anderes Verfahren. TA‑07 hat
keinen vollständigen Dreiervergleich. TA‑11 verändert die
Ausgangslage. Keine weitere Gruppe oder alternative Trio-Option.

Je Kombination fünf Szenarien und zwei Kalender in drei Armen.
Das sind 1.680 zugrunde liegende Verläufe. Die vier Vergleiche
mit dem konstanten Bedarf pro Kalender teilen ihre Kontrollen.
Tage und Startwerte desselben Profils bleiben abhängig.
Die beiden Modellfamilien und die zwei Achtprofilegruppen der
zweiten Familie werden nicht zusammengefasst.

## Rechnung

Für jedes Paar von Verfahren A, B verwenden wir folgende Größen
in **derselben** Einheit.

| Bezeichnung | Rechnung |
|---|---|
| Unterschied bei Wechsel | A(W) − B(W) |
| Unterschied bei konstantem Bedarf | A(K) − B(K) |
| Zusätzlicher Unterschied beim Wechsel | [A(W) − A(K)] − [B(W) − B(K)] |

Der dritte Wert ist die Wechselwirkung zwischen der gewählten
Reglervariante und dem modellierten Verlauf. Er ist auch die
Differenz der ersten beiden Zeilen. Alle Identitäten müssen in
jedem einzelnen Vergleich vor der Mittelung exakt aufgehen.

Wir berechnen diese drei Zeilen für L gegenüber O, O gegenüber T und
L gegenüber T. In jeder Zeile müssen sich die ersten beiden
Vergleiche zum dritten addieren. Damit setzt sich L(W) − T(W)
aus vier Summanden zusammen. Zwei betreffen L gegenüber O und
zwei O gegenüber T, jeweils bei konstantem Bedarf und als
zusätzlicher Unterschied beim Wechsel.

## Endpunkte und Überprüfungen

- Sensorzeit im Ziel, unter 70, unter 54 und über 180 mg/dl.
  Für sechs Tage zusammen und für jeden der sechs Tage. Die
  hohe Zeit ist das Komplement von Zielzeit und Zeit unter 70.
  Tag 1 ist der Tag des Wechsels. Tag 2 ist bei eintägigen
  Änderungen der erste Folgetag.
- Für sechs Tage zusammen zusätzlich dieselben Zeiten im
  Modellplasma, Zahl der virtuellen Rettungen und ausgeführte
  Profiländerungen. Feste Einstellungen bedeuten null Änderungen.
- Minuten und Anzahlen als ganze Zahlen. Die Zeitanteile werden
  über ihren exakten Nenner zurückgerechnet. Je Profil werden
  alle Startwerte gleich gewichtet. Je Gruppe die Summen, Zahl
  der Fälle und Profile mit positivem, negativem oder keinem
  Unterschied sowie kleinster und größter Zähler nach Weglassen
  jeweils eines ganzen Profils sichern. Der zugehörige Nenner
  sinkt entsprechend. Das ist eine Empfindlichkeitsprüfung und
  kein Vertrauensintervall.
- Messzeilen, Einlauf und konstante Reizfolgen über die
  [Prüfsummen aus TA‑13](PAIRED_TIME.md) abgleichen. Je Arm
  müssen Bedarf und Kalender dieselbe Vorgeschichte haben.
  Zwischen unterschiedlichen Reglern dürfen sich die Zustände im
  Einlauf unterscheiden. Gleiche äußere Reize einschließlich
  der Messstörungen sind über alle drei Verfahren erforderlich.

## Grenzen

Ein positiver zusätzlicher Zielzeitunterschied kann bereits dadurch
entstehen, dass der Kontrollvergleich bei konstantem Bedarf für L
ungünstig war. Er ersetzt weder die absolute Zielzeit noch die
direkte Sicherheitsbetrachtung. Jeder Wechsel hat seine eigene
Rückkopplung, Rettungen und gegebenenfalls spätere Profiländerungen.
Wir isolieren den Unterschied zweier vollständiger Verfahren
unter diesen Bedingungen. Die Rechnung liefert keine Aufteilung
nach einzelnen internen Parametern, Entscheidungen oder Ursachen
einer Veränderung bei einem Menschen.
