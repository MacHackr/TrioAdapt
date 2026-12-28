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

## Vier Hovorka-Gruppen

Je Zeile alle fünf Szenarien einschließlich eines Tags mit
Wechsel und der stabilen Kontrolle. Zehn Minuten Vorlauf gelten
für beide Regler. Der Pfeil führt vom Vergleich zum links
genannten Lernverfahren. Die letzte Spalte zählt die
Schnittmenge aus strikt weniger Terminen, strikt weniger
Änderungen und erfüllten Glukose- und Rettungsbedingungen.

| Profile und Verfahren | Vergleich | Fälle | Angebote | Änderungen | Beides seltener | Dazu Glukose und Rettungen |
|---|---|---:|---:|---:|---:|---:|
| [101–108, erste Fassung](Analysis/transfer-controllers-comparisons.csv) | Ohne Lernen | 80 | 90 → 83 | 81 → 74 | 8 | 7 |
| [201–208, Kombination](Analysis/validation-controllers-comparisons.csv) | Ohne Lernen | 40 | 43 → 22 | 41 → 18 | 14 | 13 |
| [301–308, Gedächtnis](Analysis/coordination-controllers-comparisons.csv) | Kombination | 40 | 39 → 36 | 36 → 29 | 6 | 5 |
| [401–404, Wechselfilter](Analysis/offset-controllers-comparisons.csv) | Ohne Lernen | 40 | 51 → 35 | 49 → 33 | 12 | 11 |

Anstieg und Abfall können unterschiedliche Ergebnisse liefern.
Auf 101–108 steigt bei dauerhaftem Mehrbedarf die Zahl der
Angebote von zehn auf elf und die Zahl der Änderungen von acht
auf zehn. Bei geringerem Bedarf sinken die Angebote von 33 auf
26 und die Änderungen von 30 auf 23. Auf 301–308 bleiben beim
Rückgang insgesamt elf Angebote trotz acht statt elf Änderungen.
Im Vergleich von 401–404 gehen beide Startabweichungen derselben
vier Modellprofile ein.

Bei 15 Minuten Vorlauf steigt in diesen vier Vergleichen die
Zahl der Angebote von 333 auf 339, 167 auf 184, 170 auf 174 und
163 auf 177. Das illustriert die oben hergeleitete Folge der
Sperre. Es bedeutet keine Verschlechterung der jeweiligen
Glukosezeiten durch die Uhr.

### Wie früh steht eine Änderung fest?

Nur die tatsächlich erfolgten Änderungen der vier oben genannten
Verfahren. 140 Minuten ist der weiteste Vorlauf, mit dem bei
erreichbarer Deckung eine Änderung bereits erzwungen sein kann.
Alle zu diesem Zeitpunkt sicheren Änderungen sind Senkungen.

| Gruppe | Änderungen | Bereits 140 min vorher sicher | Bereits 10 min vorher sicher |
|---|---:|---:|---:|
| [101–108](Analysis/transfer-controllers-deadlines.csv) | 74 | 56 | 71 |
| [201–208](Analysis/validation-controllers-deadlines.csv) | 18 | 14 | 18 |
| [301–308](Analysis/coordination-controllers-deadlines.csv) | 29 | 11 | 28 |
| [401–404](Analysis/offset-controllers-deadlines.csv) | 33 | 12 | 32 |

Alle fünf Gruppen mit allen internen Reglern einschließlich
der Kontrollen umfassen **2.080 tägliche Verläufe** mit 10.400
Prüftagen. Von 1.000 simulierten Änderungen standen 963 bereits
zehn Minuten vorher fest. Der Vorwärtslauf und die Rechnung über
die möglichen Endzählstände stimmen an 3.005.600 Zeitpunkten
überein. Alle 6.400 überlappenden Prüfungen aus TA‑09b passen.
In allen 1.188 Gruppenzeilen mit mindestens 15 Minuten Vorlauf
ist die Schnittmenge der beiden strikten Entlastungen wie
hergeleitet leer. Diese Zeilen enthalten verschiedene Fristen,
Regler und wiederholt betrachtete Fälle. Daraus folgt keine
statistische Absicherung außerhalb der Regel.

## Wie viele Termine entfallen tatsächlich gegenüber Trio 1.1.0?

**Mit 15 Minuten Vorlauf gibt es sechs Angebote mehr, mit zehn
Minuten Vorlauf 13 weniger.** Beide Seiten erhalten dieselbe
Gelegenheit, Termine abzusagen, wenn eine Änderung nach der
täglichen Modellregel bereits unmöglich ist. Die Glukoseverläufe
und die ausgeführten Änderungen bleiben daher jeweils genau die
der ursprünglichen täglichen Prüfung.

Alle fünf Szenarien der Hauptgruppe zusammen umfassen 160
Fallpaare mit je fünf möglichen Prüfungen pro Seite. Das sind
800 Termine ohne Vorprüfung. Die Tabelle zeigt Angebote im
ersten Entwurf und in Trio. Die Änderungen bleiben bei 20 bzw.
28 über diese 160 Verläufe. Das ist eine Ergänzung der
getrennten Auswertung der dauerhaften Richtungen.

| Vorlauf | Anstieg TrioAdapt / Trio | Abfall TrioAdapt / Trio | Alle Szenarien TrioAdapt / Trio |
|---|---:|---:|---:|
| 15 Minuten | 155 / 153 | 155 / 154 | 782 / 776 |
| 10 Minuten | 7 / 8 | 6 / 12 | 23 / 36 |
| 5 Minuten | 6 / 8 | 6 / 11 | 21 / 33 |
| Zur Tagesgrenze | 5 / 8 | 6 / 9 | 20 / 28 |

Von 800 bis auf 36 Angebote kommt bereits die Anwendung der
Terminregel auf Trio allein. Erst der Unterschied von 36 auf 23
bei zehn Minuten Vorlauf ist ein Vergleich der Regler mit
gleicher Vorprüfung. In 13 von 160 Fällen gibt es dann sowohl
weniger Angebote als auch weniger Änderungen und mindestens
erhaltene Sensorzeitanteile im **täglich geprüften** Verlauf.
Mit den zusätzlichen Kriterien für Modellplasma und Rettungen
sind es elf. [TA‑15](../TA15/README.md) stellt darüber hinaus
Anforderungen an den Verlauf mit festem Profil.

Die Berechnung kennt alle 289 möglichen Zeitpunkte je Tag, aber
jeweils nur die schon vorliegenden Werte. Sie prüft die verbleibenden
Möglichkeiten der **programmierten** Tagesregel. Eine kurze
Entscheidungsfrist ist weder eine Empfehlung, wie oft eine App
kontrolliert werden sollte, noch ein Nachweis einer Zeitersparnis
im Alltag.

[Vergleiche](Analysis/primary-trio-comparisons.csv) ·
[Fälle bei zehn Minuten](Analysis/primary-trio-pairs.csv) ·
[Tagesbelege](Measurements/primary-trio-days.csv)

## Gleiche Frist für das Mahlzeitengedächtnis und Trio auf 301–308

Über die fünf Situationen mit je acht Profilen hat die
Mahlzeitenregel 29 Änderungen und Trio 38. Beide erhalten dieselben
200 ursprünglichen Prüftermine und dürfen mit denselben Regeln
einen wirkungslosen Termin absagen. Alle 57.800 Zeitpunkte der
200 Originaltage wurden geprüft.

| Vorlauf | Angebote mit Gedächtnis / Trio | Beide Zahlen kleiner | Zusätzlich drei Sensorziele | Zusätzlich Plasma und Rettungen |
|---|---:|---:|---:|---:|
| 15 min | 174 / 170 | 0 | 0 | 0 |
| 10 min | 36 / 45 | 8 | 8 | 5 |
| 5 min | 34 / 40 | 9 | 9 | 6 |
| 0 min | 29 / 38 | 12 | 10 | 7 |

Die letzten drei Spalten zählen Fälle von 40. „Beide Zahlen“
bezeichnet weniger Termine und weniger ausgeführte Änderungen
beim selben Profil und Ereignis. Die zusätzliche Glukoseprüfung
gilt für die täglich geprüften Verläufe. Bei zehn Minuten und
dauerhaftem Anstieg erfüllt ein Fall alle diese Bedingungen,
bei dauerhaftem Abfall sind es zwei. Die Zählung mit Vorlauf null
ist nur ein rechnerischer Grenzfall. Die Zahl der wirklich
durchgeführten Änderungen ändert sich in keiner Zeile.

[Vergleiche](Analysis/coordination-trio-comparisons.csv) ·
[Fälle](Analysis/coordination-trio-pairs.csv) ·
[Tagesbelege](Measurements/coordination-trio-days.csv)

## Gleiche Frist für Kombination und Trio auf 201–208

Je 40 täglich geprüfte Verläufe mit zusammen 200 möglichen
Terminen. Die Kombination führt 18 Änderungen aus, Trio 19.
Die simulierte Vorprüfung verbraucht hierfür keine zukünftige
Beobachtung. Beide Verfahren behalten bei allen Fristen ihre
bisherigen Änderungen.

| Vorlauf | Angebote Kombination / Trio | Beide Zahlen kleiner | Zusätzlich drei Sensorziele | Zusätzlich Plasma und Rettungen |
|---|---:|---:|---:|---:|
| 15 min | 184 / 184 | 0 | 0 | 0 |
| 10 min | 22 / 29 | 1 | 1 | 0 |
| 5 min | 19 / 22 | 2 | 1 | 0 |
| 0 min | 18 / 19 | 2 | 1 | 0 |

Mit 15 Minuten Vorlauf verschwinden durch **dieselbe** Vorprüfung
auf beiden Seiten 16 Termine. Beim dauerhaften Anstieg sind es
je 38 von 40 verbleibenden Terminen, beim Rückgang 35 gegenüber
34. Der Vergleich mit allen 200 Angeboten des ungefilterten Trio
überschätzt also die Wirkung der Regelung. Bei zehn Minuten und
Rückgang bleiben neun gegenüber elf Terminen und sieben gegenüber
neun Änderungen. Nur bei einem Profil sinken beide Zahlen
zugleich und bleiben die Sensoranteile günstig oder gleich.
Dieser Fall verfehlt die zusätzliche Bedingung für Plasma und
Rettungen. Null Minuten ist eine rechnerische Grenzbetrachtung.

[Vergleiche](Analysis/validation-trio-comparisons.csv) ·
[Fälle](Analysis/validation-trio-pairs.csv) ·
[Tagesbelege](Measurements/validation-trio-days.csv)

## TA‑11 · Eine Änderung weniger und vier mögliche Prüfungen mehr

Bei derselben Vorprüfung auf beiden Seiten bleiben über alle 40
Fälle **33 statt 34 Änderungen**. Wie viele Termine tatsächlich
eine Prüfung erfordern könnten, hängt davon ab, wann die
Entscheidung über das Auslassen eines Termins fallen muss.

| Vorlauf | Mögliche Prüfungen Wechselfilter / Trio | Beide Zahlen kleiner | Dazu alle sechs Sensorbedingungen | Dazu Modellplasma und Rettungen |
|---|---:|---:|---:|---:|
| 15 min | 177 / 173 | 0 | 0 | 0 |
| 10 min | 35 / 39 | 4 | 3 | 3 |
| 5 min | 34 / 35 | 5 | 3 | 3 |
| 0 min | 33 / 34 | 6 | 3 | 3 |

Bei Anstieg ergeben sich mit 15 Minuten Vorlauf 37 gegenüber
34 Termine und mit zehn Minuten 5 gegenüber 9. Beim Rückgang
dreht sich die Richtung um, mit 32 gegenüber 33 bzw. 11 gegenüber
10 Terminen. Bei gleicher Änderungszahl im Rückgang erfüllt
bei keiner der vier Fristen ein Einzelfall auch die sechs
Sensorbedingungen und beide Einsparungen. Null Minuten ist
eine rechnerische Grenzbetrachtung. Kein Wert misst die Dauer
einer menschlichen Prüfung.

[Fristen](Analysis/offset-trio-deadlines.csv) ·
[Vergleiche](Analysis/offset-trio-comparisons.csv) ·
[Einzelfälle](Analysis/offset-trio-pairs.csv)

## Zweites Modell · Gemeinsame Fristen für 400 mögliche Prüfungen

Über alle fünf Szenarien ergeben sich 74 Änderungen für den
ersten Entwurf und 67 für das Original. Beide Seiten nutzen hier
dieselbe Vorprüfung. Ein Prüftermin entfällt, wenn zum festgelegten
Zeitpunkt bereits jede mögliche Fortsetzung eine Änderung ausschließt.

| Vorlauf | Termine erster Entwurf | Termine Trio | Fälle mit weniger Terminen und Änderungen |
|---|---:|---:|---:|
| 15 Minuten | 339 | 343 | 0 / 80 |
| 10 Minuten | 83 | 77 | 5 / 80 |
| 5 Minuten | 79 | 70 | 7 / 80 |
| 0 Minuten | 74 | 67 | 9 / 80 |

Bei 15 Minuten Vorlauf stehen vier eingesparten Terminen sieben
zusätzliche Änderungen gegenüber. Kein Einzelfall gewinnt beides.
Bei zehn Minuten sind es bei dauerhaftem Anstieg 11 statt 13
Termine und bei Rückgang 26 statt 26. Die Null-Minuten-Grenze
zählt nur Änderungen. Die Zahlen messen keine Arbeitszeit.

[Fristen](Analysis/transfer-trio-deadlines.csv) ·
[Vergleiche](Analysis/transfer-trio-comparisons.csv) ·
[Einzelfälle](Analysis/transfer-trio-pairs.csv)

## Dynamische Varianten · Prüftermine bei gleicher Vorlaufzeit

Dieselbe Vorprüfung auf beiden Seiten, dieselben 160 Verläufe
aus den fünf Szenarien und je fünf mögliche Termine ergeben
800 Gelegenheiten pro Verfahren.

| Verfahren | Änderungen | Termine bei 15 Minuten | Termine bei 10 Minuten |
|---|---:|---:|---:|
| Erster Entwurf | 20 | 782 | 23 |
| Trio mit Autosens | 28 | 776 | 36 |
| Trio logarithmisch | 28 | 774 | 34 |
| Trio sigmoidal | 26 | 776 | 30 |

Gegenüber den drei Konfigurationen spart der erste Entwurf
insgesamt sechs bis acht Änderungen. Bei 15 Minuten Vorlauf bleiben
sechs bis acht **zusätzliche** mögliche Termine. Bei zehn Minuten
entfallen dagegen sieben bis 13. Die Richtung der Termindifferenz
hängt hier stärker von der Vorlaufzeit als von der Trio-Option ab.

Auch die Summe verdeckt Unterschiede. Mit zehn Minuten Vorlauf
bleiben beim dauerhaften Anstieg sieben mögliche Termine für den
ersten Entwurf und vier für die sigmoidale Option. Beim dauerhaften
Rückgang sind es sechs und zehn. Welche Vorlaufzeit für Menschen
nützlich ist, wurde nicht gemessen.

[Direktvergleiche](Analysis/primary-dynamic-comparisons.csv) ·
[Zeitpunkte](Analysis/primary-dynamic-deadlines.csv) ·
[Tagesbelege](Measurements/primary-dynamic-days.csv)
