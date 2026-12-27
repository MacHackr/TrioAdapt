# TA‑18 · Wenn weniger Änderungen mehr Termine bedeuten

[Fragestellung](../../Study/CERTAINTY.md) ·
[Programme und Spalten](../../Study/CERTAINTY_RUN.md)

**Fünf Minuten Unterschied im Vorlauf können das Ergebnis der
Aufwandsmessung umkehren.** Gezählt wird, wann der künstliche
Beobachter noch eine Profiländerung veranlassen könnte. Der
Regler arbeitet mit der vollständigen täglichen Prüfung weiter.
Hier wird weder ein Termin an einen Menschen geschickt noch eine
Änderung vorgezogen.

## Beispiel 006, Startwert 4102, dauerhaft höherer Bedarf

| Vorlauf für die Zusage | Mögliche Termine ohne Lernen | Mit Lernen | Tatsächliche Änderungen ohne → mit Lernen |
|---|---:|---:|---:|
| 15 min | 4 | 5 | 1 → 0 |
| 10 min | 2 | 0 | 1 → 0 |
| 5 min | 1 | 0 | 1 → 0 |
| Unmittelbar zur Prüfung | 1 | 0 | 1 → 0 |

Ohne Lernen bleibt am ersten Tag eine Änderung bis fünf Minuten
vor der Prüfung möglich. An Tag zwei steht die Änderung bereits
zehn Minuten vorher fest. An Tag drei wirkt die Sperre aus Tag
zwei. Mit Lernen steht an allen fünf Tagen zehn Minuten vorher
fest, dass keine Änderung erfolgen wird. Bei 15 Minuten Vorlauf
sind in beiden Verläufen an allen entsperrten Tagen noch drei
sehr niedrige Messungen möglich. Dann ist der **einzige**
entfallene Termin der gesperrte dritte Tag ohne Lernen.
[Alle Tagesbelege](Measurements/primary-controllers-days.csv).

### Warum dieser Effekt unvermeidbar ist

Die folgende Folgerung wurde bei der Sichtung der Messung
ergänzt. Sie gilt für die vollständigen Messreihen und die
fünf Termine der normalen Versuchsregel. Bei mindestens
15 Minuten Vorlauf muss an jedem entsperrten Tag ein Angebot
bleiben. Jede Änderung an Tag eins bis vier sperrt genau den
nächsten Tag. An Tag fünf hat die Sperre keine Folge im Versuch.

Bezeichnet E die Zahl der Änderungen und F die Änderung am
letzten Tag (0 oder 1), gilt für die Zahl der Angebote
**A = 5 − E + F**. Sinkt E um mindestens eins, kann F
höchstens um eins sinken. Für E₁ < E₂ gilt daher stets
A₁ ≥ A₂. Weniger Änderungen **und** weniger
Angebote sind damit ausgeschlossen. Eine Aufzählung aller
13 zulässigen Änderungsfolgen und 53 geordneten Paare mit
E₁ < E₂ ergibt A₁ − A₂ zwischen null und zwei.

```python
from itertools import product
plans = [a for a in product((0, 1), repeat=5)
         if all(x+y <= 1 for x, y in zip(a, a[1:]))]
delta = [sum(b[:4])-sum(a[:4]) for a, b in product(plans, repeat=2)
         if sum(a) < sum(b)]
assert (len(plans), len(delta), min(delta), max(delta)) == (13, 53, 0, 2)
```

Das ist eine Grenze des programmierten Prüfaufwands. Andere
Sperrzeiten, Datenlücken oder die Möglichkeit einer späteren
Ergänzung verändern diese Rechnung.

## 003–010 mit und ohne Lernen

Die [960 täglichen Verläufe](Measurements/primary-controllers.json)
umfassen 4.800 Prüftage und 1.387.200 bekannte Tagesanfänge
einschließlich des vollständig beobachteten Tages. Zwei
unabhängige Berechnungen ergeben immer dieselben zulässigen
Handlungen. Alle 3.200 überlappenden Prüfungen aus TA‑09b
stimmen mit dem neuen Verlauf der Richtungsmöglichkeiten überein.

Die Hauptdarstellung bezieht sich auf den ersten Entwurf gegen
denselben Regler ohne Lernen. Beide haben dieselbe Terminregel.
Bei zehn Minuten Vorlauf sind die Zahlen wie folgt verteilt.

| Bedarf | Fälle | Angebote ohne → mit | Änderungen ohne → mit | Beides seltener | Dazu CGM erfüllt | Dazu Plasma und Rettungen |
|---|---:|---:|---:|---:|---:|---:|
| Anstieg | 32 | 12 → 7 | 11 → 5 | 5 | 5 | 5 |
| Rückgang | 32 | 14 → 6 | 13 → 6 | 6 | 6 | 6 |
| Alle fünf Szenarien | 160 | 47 → 23 | 32 → 20 | 14 | 14 | 12 |

Von 800 ursprünglich täglichen Terminen spart schon die
Zehn-Minuten-Regel ohne Lernen **753**. Auf den Reglerwechsel
entfallen weitere **24** bei gleicher Terminwahl. Bei
15 Minuten Vorlauf ergeben sich dagegen 772 Angebote ohne
Lernen und 782 mit Lernen. An der Zahl der tatsächlichen
Änderungen ändert sich durch den Vorlauf nichts. Diese
Aufteilung ist eine Rechenidentität im Modell. Sie misst
keine menschliche Zeitersparnis.

[Alle Fristen](Analysis/primary-controllers-deadlines.csv) ·
[Zeitpunkte](Analysis/primary-controllers-times.csv) ·
[Gruppenergebnisse](Analysis/primary-controllers-comparisons.csv) ·
[Fallpaare bei zehn Minuten](Analysis/primary-controllers-pairs.csv).
Die getrennten Gruppen der unveränderten Referenz bleiben
für die Beurteilung gegenüber Trio v1.1.0 maßgeblich.
