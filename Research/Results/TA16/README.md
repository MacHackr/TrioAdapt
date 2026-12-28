# Wenn ein Faktor die Messgrenze nicht erreichen kann

[Auswertungsplan](../../Study/FACTOR_BOUNDS.md) ·
[Nachrechnung und Spalten](../../Study/FACTOR_RUN.md) ·
[Andere Zeitmessung mit stabiler Gegenwelt](../TA13/README.md)

**Bei einem Teil der fehlenden Signale liegt die Messgrenze
außerhalb der Skala des Reglers.** Ob der Regler die Glukose
stabilisiert, ist davon unabhängig zu prüfen. Die Grenze ist keine
Vorgabe für eine Einstellung oder für eine Abgabe.

## Lernende Verfahren

Die beiden Prüfer bestätigen alle 3.536 gerichteten Einzelfälle
der sechs Auswertungsgruppen. Acht rechnerische Ausschlüsse betreffen
**ein einziges Modell**, 305 mit Startwert 9201. Es handelt sich
um zwei Verfahren, zwei Arten von Abfall
(dauerhaft oder 24 Stunden) und je zwei Eingriffsregeln. In allen
übrigen untersuchten Fällen lässt die jeweilige Skala den Ausschlag
zu. Das bedeutet nicht, dass er eintritt.

### Warum das Ergebnis für 305 offen bleibt

Der Zeitmesser verlangt für den Abfall einen relativen Faktor von
höchstens 0,875 in mindestens 58 von 72 aufeinanderfolgenden Takten.
Beide Verfahren können als kleinsten Faktor 0,65 ausgeben.

| Modell 305 mit fallendem Bedarf | Ausgangsmedian | Kleinster möglicher Quotient | Treffer möglich |
|---|---:|---:|---|
| Kombination | 0,74159 | 0,87649 | nein |
| Mahlzeitengedächtnis | 0,70244 | 0,92535 | nein |

Die Skala der Kombination verfehlt die Grenze nur knapp. Die
Berechnung rundet vor der Entscheidung nicht. Bei dauerhaftem
Abfall und festem Profil liegen die beiden Verfahren dennoch bei
87,96 und 92,30 % Zielzeit. Die Zeit unter 54 mg/dl beträgt
2,14 und 0,00 %. Dieselbe fehlende Erkennung kann also mit
deutlich unterschiedlichen Glukoseergebnissen verbunden sein.
In der App öffnet **Beispiel auswählen → Gedächtnis für Mahlzeiten**
diesen [Einzelfall](../TA07/coordination-combined-constant-current-memory.csv).

### Eine offene Grenze kann auch mit vielen verpassten Reaktionen einhergehen

Für die **lernenden Verfahren** der Hauptgruppe ist der verlangte
Ausschlag bei festem Profil für alle 32 Fälle je Richtung auf der jeweiligen
Skala möglich. Ein Beispiel für einen 24-stündigen Anstieg
zeigt [die Einzeltabelle](primary-controllers-signals.csv).
Der erste Entwurf erreicht die Grenze innerhalb des Pulses
28-mal, die Kombination 19-mal und der Wechselfilter 2-mal.
Bei dauerhaftem Anstieg liegen die Zahlen bis zum sechsten Tag
bei 32, 31 und 32. Die Skala erklärt die ausbleibenden frühen
Signale des Wechselfilters hier nicht.

Die Auswertung verändert keinen Messwert und schließt keine
fehlende Reaktion aus dem Hauptvergleich aus. Die Tabellen mit
`controllers` belegen ausschließlich die Eigenschaften der
lernenden Verfahren.

## Wie groß ist der Einfluss in TA‑01 gegenüber Trio?

Bei dauerhaftem Mehrbedarf gilt für **15 von 32** Paaren bereits
vor Beginn des Wechsels, dass der Autosens-Faktor im Original
die geforderte relative Änderung nicht erreichen kann. Bei
003/4101 beträgt der Median am Vortag etwa 1,14. Selbst mit
dem konfigurierten Maximum 1,20 wäre der Quotient nur 1,053.
Die Messung verlangt 1,125. Das schließt eine Anpassung der
Glukose über andere Bestandteile des Verfahrens nicht aus.

| Dauerhafter Wechsel, festes Profil | Alle Fälle TrioAdapt / Trio | Beide Seiten erreichbar | Treffer in diesen Paaren | Unterschied in Prozentpunkten über alle Fälle |
|---|---:|---:|---:|---:|
| Anstieg bis 24 h | 28 / 3 | 17 | 15 / 3 | 37,500 + 40,625 = 78,125 |
| Anstieg bis 144 h | 32 / 13 | 17 | 17 / 13 | 12,500 + 46,875 = 59,375 |
| Abfall bis 24 h | 29 / 18 | 32 | 29 / 18 | 34,375 + 0 = 34,375 |
| Abfall bis 144 h | 32 / 30 | 32 | 32 / 30 | 6,250 + 0 = 6,250 |

Der erste Summand bezieht sich auf Paare mit beidseitig
erreichbarer Schwelle, der zweite auf alle übrigen Paare. Beide
haben den Nenner 32. Von den 25 zusätzlichen Treffern am
ersten Tag stammen 12 aus beidseitig erreichbaren Fällen und
13 aus Fällen mit für Trio unerreichbarer Schwelle. Diese Zählung
ist **keine kausale Zerlegung**. Sie beantwortet nicht, was Trio
unter anderen Grenzen getan hätte. Kein Fall wird nachträglich
aus der Hauptauswertung herausgenommen.

[Einzelfälle](primary-trio-signals.csv) ·
[Gruppen](primary-trio-groups.csv) ·
[Gepaarte Beiträge](primary-trio-contrasts.csv)

## Gegenprobe auf 301–308

Bei festem Profil können **in beiden Richtungen** jeweils sieben
von acht Profilen die relative Schwelle bei beiden Verfahren
rechnerisch erreichen. Die Ausnahmen liegen auf
verschiedenen Seiten.

- Beim Anstieg ist für Trio auf Profil 306 vom Vortagswert 1,085
  aus höchstens das 1,106-Fache möglich. Gefordert ist das
  1,125-Fache. Alle vier zusätzlichen Treffer des Gedächtnisarms
  binnen 24 Stunden stammen dennoch aus den sieben beidseitig
  offenen Paaren (5 gegenüber 1). Am Ende sind es auf allen
  Profilen 8 gegenüber 4, davon 7 gegenüber 4 in den offenen.
- Beim Abfall hat der Gedächtnisarm auf Profil 305 einen
  Ausgangswert von 0,7024. An der Untergrenze erreicht er relativ
  0,9254. Die Schwelle 0,875 bleibt unerreichbar. Binnen 24 Stunden
  zählt die Auswertung 7 gegenüber 5 Treffern, nach sechs Tagen
  7 gegenüber 8. In den sieben offenen Paaren erreichen beide
  Systeme bis zum Ende die Schwelle.

Das ursprüngliche Kriterium behält den Nenner acht. Der Vergleich
auf den offenen Paaren erklärt, wo die gezählten Unterschiede
auftreten. Er prüft keine angepassten Grenzen.
[Einzelfälle](coordination-trio-signals.csv) ·
[Gruppen](coordination-trio-groups.csv) ·
[Beiträge](coordination-trio-contrasts.csv)

## Wie viel des Zeitvorsprungs auf 201–208 ist erreichbar?

Bei festem Profil reagiert die Kombination auf einen
dauerhaften Anstieg binnen 24 Stunden in sieben gegenüber vier
Fällen. **Alle drei zusätzlichen Treffer** entfallen auf
Profile, in denen die relative Schwelle für Trio bereits
durch den Ausgangswert unerreichbar ist. Bei 201, 205 und
206 lässt die Obergrenze von 1,2 relativ höchstens 1,053,
1,081 und 1,091 zu. Verlangt ist 1,125. In den fünf für
beide Seiten erreichbaren Fällen stehen vier gegen vier
Treffer, nach sechs Tagen fünf gegen fünf.

Beim Rückgang liegt 208 mit 0,7 bereits an der Untergrenze.
Die Kombination erreicht binnen 24 Stunden alle acht Fälle,
Trio fünf. In den sieben für beide erreichbaren Fällen sind
es sieben gegen fünf, am Ende sieben gegen sechs. Hier bleibt
ein Teil des Unterschieds auch innerhalb der gemeinsamen
Grenzen bestehen. Dass der Faktor eine Schwelle nicht erreichen
kann, sagt noch nichts über die Änderungen der simulierten
Abgabe aus. Siehe [TA‑17](../TA17/README.md).

[Einzelfälle](validation-trio-signals.csv) ·
[Gruppen](validation-trio-groups.csv) ·
[Beiträge](validation-trio-contrasts.csv)

## Bei 401–404 verschwindet der Unterschied am Ende im gemeinsam erreichbaren Bereich

Bei festem Profil liegen die Ausgangsfaktoren des ursprünglichen
Trio in zwei der acht Anstiegsfälle bereits bei 1,17 bzw. 1,11.
Mit der hier verwendeten Obergrenze von 1,20 können weder 403/9301
noch 404/9301 relativ zum eigenen Vortag den halben Anstieg
abbilden. Beim Rückgang liegt 401/9302 bereits an der Untergrenze
von 0,70. Der Regler kann in all diesen Fällen weiterhin auf
andere Weise reagieren.

| Ereignis | Beide können die Schwelle erreichen | Bis Stunde 24 | Bis Stunde 144 |
|---|---:|---:|---:|
| Anstieg | 6 / 8 | 3 / 1 | 5 / 5 |
| Rückgang | 7 / 8 | 4 / 3 | 7 / 7 |

In den letzten beiden Spalten stehen die Treffer des
Wechselfilters / Trio innerhalb der gemeinsamen Teilmenge.
Am Ende liefert der Vergleich über alle acht Fälle jeweils
einen Treffer mehr für den Filter. Innerhalb der gemeinsamen
Teilmenge erreicht er am Ende in beiden Richtungen dieselbe
Zahl. Beim Anstieg trifft er einen Fall, den Trio auch ohne
die rechnerische Grenze verfehlt, und verfehlt einen, den
Trio trifft. Die Auswahl der Teilmenge hängt vom jeweiligen
Verlauf vor der Störung ab.

[Einzelbelege](offset-trio-signals.csv) ·
[Vergleich](offset-trio-contrasts.csv) · [Gruppen](offset-trio-groups.csv)

## Zweites Modell · Je drei Fälle an der Grenze

Ohne Nachstellen liegt die für den Treffer nötige Veränderung
in jeder Richtung bei drei von 16 Vorgeschichten außerhalb des
Faktorbereichs von Trio. Beim Anstieg betrifft das 103/8102,
105/8101 und 108/8102. Beim Rückgang sind es 104/8102 und beide
Startwerte von 107. Diese Teilmenge ist je Richtung verschieden.

| Anhaltender Bedarf | Stunde 24, alle | Stunde 24, erreichbar | Ende, erreichbar |
|---|---:|---:|---:|
| steigt | 12 / 7 von 16 | 10 / 7 von 13 | 13 / 13 von 13 |
| sinkt | 15 / 6 von 16 | 12 / 6 von 13 | 13 / 11 von 13 |

Jeweils erster Entwurf vor Trio. Bei Anstieg lässt sich die
Differenz am Ende vollständig durch die drei strukturell
unerreichbaren Treffer erklären. Bis Stunde 24 bleibt ein
Vorsprung auch unter den rechnerisch erreichbaren Fällen.
Das beschreibt ein internes Signal. Wie viel virtuell abgegeben
wird, untersucht [TA‑17](../TA17/README.md).

[Einzelbelege](transfer-trio-signals.csv) ·
[Vergleich](transfer-trio-contrasts.csv) · [Gruppen](transfer-trio-groups.csv)

## Belastungen · Bei starkem Anstieg sind sieben Treffer ausgeschlossen

Beim Sprung um +40 % über sechs Tage sind sieben der 16
Faktorschwellen für Trio vom jeweiligen Ausgangswert aus
unerreichbar. Unter allen 16 erreicht der erste Entwurf binnen
24 Stunden elf Treffer und Trio drei. In den neun beidseitig
erreichbaren Fällen sind es sechs und drei. Bis zum Ende lauten
die Zahlen 16 zu sieben insgesamt und neun zu sieben in der
gemeinsamen Teilmenge. Sieben der neun zusätzlichen Treffer
am Ende entfallen somit auf rechnerisch ausgeschlossene Fälle.

Bei −40 % ist die Schwelle in allen Paaren erreichbar. Nach 24
Stunden sind es 15 statt neun, am Ende 16 statt 15 Treffer.
Auch der sechsstündige Rückgang ist in allen 16 Fällen rechnerisch
erreichbar. Beide Regler verfehlen die Schwelle ausnahmslos, bevor
die Störung endet. Andere Veränderungen, etwa der tatsächliche
Verlauf der virtuellen Abgabe, werden durch diesen Test nicht erfasst.

[Einzelbelege](stress-trio-signals.csv) ·
[Vergleich](stress-trio-contrasts.csv) · [Gruppen](stress-trio-groups.csv)
