# TA‑25b · Wie robust ist der zusätzliche Abstand?

Rückblickende Erweiterung nach TA‑23 und TA‑25. Wir kennen bereits
die direkten Ergebnisse der Sensitivitätsanalyse für die Hauptgruppe,
201–208 und 301–308 und die konstanten Vergleiche der Ausgangsregel
für den ersten Entwurf in der Hauptgruppe und bei 201–208. Die
folgende Rechnung wird vor ihrer ersten Ausführung festgelegt.
Sie ändert kein Verfahren, keine Versuchsauswahl und keine
Annahme der ursprünglichen Hauptstudie.

## Auswahl und Frage

Wir übernehmen alle acht getrennten Gruppenvergleiche aus
[TA‑23](REVIEW_SENSITIVITY.md) einschließlich beider Startlagen
von TA‑11 und der zwei dynamischen Konfigurationen von Trio.
Jeder Vergleich bleibt an seinen eigenen Regler gebunden. Bei
201–208 ist dies die Kombination aus TA‑04. In der
[Dreierauswertung](LEARNING_CONTRAST.md) wurde dort der erste
Entwurf untersucht. Diese Zahlen sind daher nicht austauschbar.

Wir fragen für jede der 81 Regeln, was die **Gesamtverfahren**
bei täglicher Modellprüfung unterscheidet. Gibt es in jeder
dauerhaften Richtung weniger Änderungen? Und wird dieser Abstand
gegenüber konstantem Bedarf noch günstiger? Dieselbe Rechnung
erfolgt getrennt für die beiden 24-Stunden-Wechsel. Es geht um
ausgeführte Modelländerungen über sechs Tage. Die Zahl der
Prüfungen bleibt fest. Es gibt keine Auswahl der besten Regel.

## Gemeinsame Kontrolle

Für jede Kombination aus Gruppe, Regel und Profilwahl ist D
die Summe der Änderungen im experimentellen Arm minus der Summe
in der Referenz. Wir verwenden die fünf D-Werte für konstanten
Bedarf K und die vier Wechsel. Die Vorzeichenrichtung bleibt
immer gleich. Eine strikte Einsparung hat ein negatives Vorzeichen.

Für einen einzelnen Wechsel W ist die zusätzliche Differenz
**D(W) − D(K)**. Für den Anstieg und den Rückgang derselben
Dauer betrachten wir drei Größen.

- Direkt zählt der ungünstigere Abstand M = max(D(Anstieg), D(Rückgang)).
- Zusätzlich zählt M − D(K). Der konstante Verlauf ist in beiden
  Richtungen derselbe.
- Für beide Bedingungen zusammen zählt max(M, M − D(K)), also
  M − min(0, D(K)). Bei einem Nachteil unter konstantem Bedarf
  reicht es nicht aus, ihn nur zu verkleinern. Bei einem Vorteil
  unter konstantem Bedarf reicht es nicht aus, ihn zu erhalten.

Für die Summen verwenden wir ausschließlich die Unter- und Obergrenzen
aus TA‑23. Das Maximum der beiden unteren Enden begrenzt M von unten,
das der oberen von oben. Für die zusätzliche Differenz subtrahieren wir
vom unteren Ende von M das obere Ende von D(K) und umgekehrt. Bei der
gemeinsamen Bedingung schneiden wir nur die beiden Enden von D(K)
zuvor durch min(0, ·) ab. Die Monotonie macht diese Schranken gültig,
auch wenn die drei unbekannten Verläufe voneinander abhängen.
Kein unbekannter Teil einer Messreihe wird wiederverwendet.

Ist die Obergrenze negativ, ist das jeweilige Kriterium gesichert.
Ist die Untergrenze null oder positiv, ist es ausgeschlossen.
Alles andere bleibt offen. Zusätzlich unterscheiden wir ein genaues
Nullergebnis von einem Intervall mit null als möglichem Wert.
Offenheit garantiert keine physiologische Erreichbarkeit.

## Prüfung und Darstellung

Für jedes Ergebnis müssen die Kombinationen aus Profil und Startwert
bei K und allen vier Wechseln übereinstimmen. Wir rechnen mit allen
Profilen zusammen und anschließend separat für jedes Profil.
Die Gruppenwerte entstehen aus Summen **vor** der Wahl der
ungünstigeren Richtung. Die acht einzelnen Regelabweichungen
und die unveränderte Regel werden zusätzlich ausgewiesen. Für
die Ausgangsregel müssen die unteren und oberen Grenzen mit den
gespeicherten Änderungszahlen übereinstimmen.

Die Rechnungen werden an kleinen ganzzahligen Intervallen durch
vollständiges Aufzählen beider Wechseldifferenzen und **eines**
gemeinsamen konstanten Abstands geprüft. Für die Datenprüfung
werden die TA‑23-Tabellen mit den Eingangsläufen abgeglichen.
Die Häufigkeit unter 81 verschachtelten Regeln ist keine
Wahrscheinlichkeit. Die Auswertung trägt keine neuen Aussagen
zur Glukosewirkung, zur Ursache des Unterschieds oder zur
Belastung von Menschen.
