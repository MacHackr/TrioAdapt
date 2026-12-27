# TA‑21 · Welcher Schätzer hat zuletzt gut vorausgesagt?

Festlegung vor der ersten Rechnung mit der neuen Mischung.
Die Ergebnisse der früheren Verfahren und der Hauptvergleich mit
Trio sind bekannt. Dieser Zusatz ist eine **neue explorative
Entwicklung**. Keine Suche über die hier festgelegten Parameter,
kein Ersetzen der ursprünglichen Hauptstudie. Nur virtuelle
Regelkreise im selben Trio-Code. Kein Steuerpfad zu Pumpen.

## Idee

TA‑20 zeigt, dass die Terminplanung alleine manche Ziele
selbst mit Vorwissen nicht erfüllen kann. Wir ändern deshalb
wieder den Schätzer selbst. Fünf Modelle können sich über
dieselbe vergangene Stunde uneinig sein. Statt eines Modells
mit fester Zeitskala verwenden wir konkurrierende Hypothesen
darüber, **wie häufig der verlässlichere Schätzer wechselt**.
Auch diese Häufigkeit bleibt während des Laufs unbekannt.

Die fünf Verfahren aus [der gemeinsamen Bibliothek](../../Trio/Sources/APS/TrioAdapt/Control/NeedEstimator.swift)
laufen nebeneinander. Neutral, gleitende Bilanz, Zustandsfilter
mit 37 Stufen, Vergleich mit der zeitlich passend verzögerten
Profileingabe und der in TA‑01 ausgewählte Tagesvergleich.
Jedes erhält dieselben schon beobachteten Messfelder, die
eigenen virtuellen Quittungen des aktiven Systems und dieselben
angekündigten Mahlzeiten. Kein Ansehen von Gegenwelten,
Zufallszuständen, Fallnummern, kommenden Messungen oder dem
wahren Bedarf. Die Modelle werden **nicht** danach bewertet,
was bei ihren jeweiligen eigenen Abgaben geschehen wäre.

## Was wird bewertet?

Zu Beginn jeder auswertbaren Stunde stehen die fünf Faktoren
F(i) fest. Wir speichern sie vor der nächsten Beobachtung.
Bewertet wird der Kehrwert, weil er linear in der Gleichung
für die vorausgesagte Glukoseänderung steht. Die Skala von
a = 1/1,45 bis b = 1/0,65 wird linear auf [0,1] abgebildet.
Die Vorhersage des Modells i lautet x(i) = (1/F(i) − a)/(b − a).

Die reduzierte Bilanz des schon vorhandenen Modells erwartet
für eine Stunde eine Rückstellkraft-bereinigte Glukoseänderung
von S · (B + C − I/F). Die Größen B, C, I, S und die beobachtete
Änderung V stammen aus einem vollständigen `BalanceWindow` und
dem unveränderten virtuellen Profil. I ist die verzögerte
Wirkung der tatsächlich verbuchten Eingaben. C verwendet
gemeldete, nicht die versteckten tatsächlichen Kohlenhydrate.
Bei Abschluss der Stunde wird aus der Bilanz ein Vergleichswert
bestimmt.

```text
z = (B + C − V/S) / I
y = clamp((z − a) / (b − a), 0, 1)
w = min(1, I/B) · B/(B+C)
L(x) = w · (x − y)²
```

Nur für I > 0. Bei I = 0 gibt es keine Information, Gewicht
und Verlust sind null. Eine Stunde mit großer Mahlzeitenwirkung
erhält weniger Gewicht. Der Vergleichswert für die im Nachhinein
beobachteten Eingaben ist ein **Hilfsziel**. Er hängt von der
eigenen Rückkopplung, den Modellannahmen und der Sensorabweichung
ab und kann selbst bei konstantem Bedarf stark streuen.
Es handelt sich weder um eine Beobachtung des wahren Bedarfs
noch um eine im Voraus bekannte Glukoseentwicklung.

## Lernen in jedem abgeschlossenen Zeitschritt

Die Methode verbindet den
[Aggregating Algorithm](https://doi.org/10.1016/B978-1-55860-146-8.50032-1)
für die [quadratische Verlustfunktion](https://doi.org/10.1145/1390156.1390295)
mit dem [Fixed-Share-Verfahren](https://doi.org/10.1023/A:1007424614876).
Neu ist hier die konkrete Verwendung mit der verzögerten Bilanz,
der unbekannten Wechselrate und den gekoppelten TrioAdapt-Modellen.
Die zugrunde liegenden mathematischen Verfahren sind bekannte
Literatur.

- Vier mögliche Wechselparameter r = 0, 1/96, 1/24 und 1/6
  pro abgeschlossener Stunde. Gleichverteilung über r und die
  fünf Modelle am Anfang. Insgesamt 20 Gewichte p(r,i).
- Vor jeder Stunde ist q(i) die Summe der vier zugehörigen
  Gewichte. Mit P(j) = Σ q(i) exp(−2(x(i)−j)²) ist die gemischte
  Prognose x = 1/2 + log(P(1)/P(0))/4. Damit liegt die Prognose
  innerhalb des Intervalls der fünf Einzelwerte.
- Die spätere Beobachtung liefert Z = Σ p(r,i) exp(−2 L(x(i))).
  Die aktualisierten Gewichte h(r,i) sind die entsprechenden
  Summanden geteilt durch Z. Für die nächste Stunde gilt
  p'(r,i) = (1−r) h(r,i) + r Σ h(r,k)/5. Der zweite Term
  verteilt innerhalb derselben Rate gleichmäßig neu, inklusive
  der Möglichkeit, wieder dasselbe Modell zu ziehen.
- Erst nach der Bewertung die fünf Modelle mit der abgeschlossenen
  Stunde aktualisieren und die nächste Prognose bilden.
  Die Variante `equal` nutzt dieselbe Mischformel, dieselben
  Modelle und denselben Planer. Ausschließlich ihre Gewichte
  bleiben gleich. Die adaptive Variante heißt `pool`.

## Aussage und Beweis der Grenze

Für alle vollständigen Abschnitte gilt in exakter Arithmetik

```text
Σ L(x) ≤ −½ Σ log Z
       ≤ Σ L(x(i_t)) − ½ log Pr(i_1, …, i_T, r).
```

Der zweite Vergleich gilt für jeden Modellpfad und jede Rate
mit positivem Prior. Seine Anfangsmasse ist 1/20. Die Übergänge
zum selben Modell haben Masse 1−r+r/5, zu einem anderen r/5.
Das Produkt aller Z ist die Summe der Anfangs- und Übergangsmassen
aller Pfade, jeweils mal exp(−2 Σ L) des entsprechenden Pfads.
Das folgt durch Ausmultiplizieren der Rekursion. Ein einzelner
Summand ist höchstens so groß wie diese Summe.

Für die erste Ungleichung betrachten wir die Kurve
(u,v) = (exp(−2s²), exp(−2(1−s)²)) mit 0 ≤ s ≤ 1.
Ihre Steigung ist negativ. Die Ableitung des Logarithmus ihres
Betrags nach s ist 4 − 1/(s(1−s)) ≤ 0. Da u mit s fällt, ist
v als Funktion von u konkav. Die Endpunkte folgen durch
Stetigkeit. Der gemittelte Punkt (P(0),P(1)) liegt daher
unter oder auf der Kurve. Es gibt ein s, das für beide
Endpunkte die beiden Verlustschranken −½ log P(j) einhält.
Die gewählte Prognose x gleicht die beiden verbleibenden
Abstände zur Schranke aus und erfüllt damit beide. Für
Zwischenwerte y ist die Differenz zwischen der logarithmischen
Schranke und (x−y)² konkav in y. Die quadratischen Terme heben
sich auf, zurück bleibt eine affine Funktion minus der
Logarithmus einer Summe von Exponentialfunktionen affiner
Funktionen. Die Endpunkte genügen. Für 0 ≤ w ≤ 1 folgt die
gewichtete Aussage aus der Konkavität von t hoch w für t > 0.

Diese Grenze betrifft die **rohe Prognose vor der Regelung**
bei derselben Eingabefolge für alle fünf Modelle. Sie ist
keine Grenze für Glukosezeiten, Profiländerungen oder das
Verhalten im eigenen geschlossenen Regelkreis eines anderen
Schätzers. Für `equal` gilt die einzelne Ungleichung mit dem
jeweils gleich gewichteten Z. Der Pfadvergleich wird nur für
`pool` geltend gemacht.

## Rückkopplung und Unterbrechung

Die gemischte Prognose wird in einen Faktor zurückübersetzt.
Die Unsicherheitsgröße ist die Wurzel der gewichteten Summe
aus quadrierter Einzelunsicherheit und quadrierter Abweichung
vom Mischfaktor, auf [0,075, 0,24] begrenzt. Die vorhandenen
Schrittgrenzen und Sperren des Schätzers aus TA‑01 bleiben
für die tatsächliche Weitergabe erhalten. Die Planung nutzt
die festgelegte TA‑01-Regel und die gemeinsame virtuelle
Mahlzeiteneingabe. Keine Veränderung der Profilprüfung.

Keine Wertung unvollständiger Stunden. Messverlust, Wechsel
des virtuellen Profils, ungültige Bestätigung oder Zeitsprung
beenden den laufenden Lernabschnitt. Die Modellgewichte und
ihre Zustände beginnen wieder neutral. Solange die Folge der
Quittungen vollständig ist, werden die Verzögerungsspeicher
fortgeführt. Nach einem Bruch der Quittungsfolge werden sie
neu initialisiert. Die mathematische Aussage gilt getrennt
je neu begonnenem Abschnitt. Kein Lernen zwischen Versuchen.
