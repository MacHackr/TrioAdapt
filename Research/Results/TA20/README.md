# TA‑20 · Was kostet es, die Dauer erst später zu erkennen?

**Manchmal lässt sich die beste erste Prüfung für einen kurzen
und einen dauerhaften Wechsel nicht vereinbaren.** Zur
Entscheidungszeit sehen beide Verläufe gleich aus. Auch ein
Verfahren, das alle späteren Ereignisse ab dem zweiten Termin
kennt, kann dann mindestens eines der beiden Einzeloptima
nicht mehr erreichen.

[Versuchsplan](../../Study/FIRST_REVIEW.md) ·
[Programme und Spalten](../../Study/FIRST_REVIEW_RUN.md) ·
[Alle Terminpläne](../TA12/README.md) ·
[Identische erste 24 Stunden](../TA13/README.md)

## Ein Fall mit zwei unterschiedlichen Antworten

Beim ersten Entwurf in der zweiten Modellfamilie, Profil 102,
Startwert 8101, steigt der Bedarf im Modell um 25 %. Die
Ausgangsregel mit fünf täglichen Prüfungen bewirkt **je drei**
Profiländerungen, ob die Störung einen Tag oder sechs Tage
anhält. Wir verlangen, dass jeder Verlauf seine eigene
Zielzeit erreicht und keine der beiden Tiefzeiten zunimmt.
Über alle fünf Prüftermine ist jedes Teilmuster zugelassen.

| Erste Prüfung | Sechs Tage Mehrbedarf | Ein Tag Mehrbedarf |
|---|---:|---:|
| Auslassen | Kein zulässiger Verlauf | 0 Änderungen |
| Anbieten | Mindestens 2 Änderungen | Mindestens 2 Änderungen |

Bei vorher bekannter Dauer lässt sich der erste Termin beim
kurzen Wechsel auslassen. Zusammen genügen dann zwei Änderungen.
Tatsächlich ist das Ende der kurzen Störung beim ersten Termin
noch nicht am Sensor zu sehen. Für den langen Wechsel muss
die erste Prüfung bleiben. Die einzig mögliche gemeinsame
Anfangswahl führt über **beide** Versuche zu mindestens vier
Änderungen. Die zwei zusätzlichen Änderungen entstehen hier im
kurzen Verlauf. Das ist eine Zählung über zwei verschiedene
Verläufe, keine erwartete Zahl für einen einzelnen Menschen.

Es gibt auch den **umgekehrten** Fall. Bei Profil 104, Startwert
8101, und Abfall ist die erste Prüfung für den kurzen Verlauf
unerlässlich, wenn die drei Sensorbedingungen erhalten bleiben
sollen. Der dauerhafte Wechsel könnte ganz ohne Eingriff
auskommen. Bei gemeinsamer erster Prüfung benötigt er einen.
Beide Fälle stehen in der [vollständigen Paartabelle](transfer-own-pairs.csv)
unter `adapt`, `sensor`. Diese Beispiele sind eine nachträgliche
Veranschaulichung der Rechenregel.

## Das eigene Ergebnis der täglichen Prüfung halten

Pro Zelle steht die Zahl der Paare, in denen eine gemeinsame
erste Entscheidung zusätzliche Änderungen erzwingt. Dazu die
Summe dieser zusätzlichen Änderungen über alle Paare der Zelle.
Erster Entwurf für 003–010 und 101–108, dann Kombination,
Gedächtnis und Wechselfilter wie im Gruppenvergleich der App.
Beide Richtungen getrennt. Nur die drei CGM-Kriterien.

| Gruppe | Paare je Richtung | Anstieg · Paare / Summe | Abfall · Paare / Summe |
|---|---:|---:|---:|
| [003–010](primary-own-groups.csv) | 32 | 0 / 0 | 0 / 0 |
| [101–108](transfer-own-groups.csv) | 16 | 3 / 6 | 6 / 6 |
| [201–208](validation-own-groups.csv) | 8 | 0 / 0 | 1 / 2 |
| [301–308](coordination-own-groups.csv) | 8 | 0 / 0 | 2 / 2 |
| [401–404 bei zwei Startlagen](offset-own-groups.csv) | 8 | 0 / 0 | 0 / 0 |

Für das eigene Tagesergebnis bleibt der vollständige tägliche
Plan definitionsgemäß immer zulässig. Keine zusätzlichen Kosten
bedeuten nur, dass die beiden Einzelminima an der ersten
Entscheidung nicht scheitern. Ein Verfahren ohne Vorwissen
für die späteren Tage ist damit noch nicht gefunden.

### Vollständigkeitsprüfung über alle Verfahren

Die 832 Paare über alle Verfahren und Richtungen enthalten
wiederholt dieselben Profile. Die Summen dienen der Prüfung
der Auswertung. Es handelt sich nicht um 832 unabhängige
Versuchspersonen. 201 Paare haben am ersten Termin einen
möglichen Änderungsanlass. In 593 Paaren bleibt schon bei
täglicher Prüfung mindestens eine Welt ohne Profiländerung.

| Bedingungen je Welt | Mehr Änderungen bei gemeinsamem Start · Paare | Zusätzliche Änderungen | Beidseits weniger mit Vorwissen / bei gemeinsamem Start |
|---|---:|---:|---:|
| CGM über sechs Tage | 76 | 88 | 48 / 40 |
| Zusätzlich Modellplasma und Rettungen | 69 | 80 | 37 / 31 |
| Zusätzlich jeder Tag am CGM | 33 | 37 | 12 / 9 |

Die strengeren Glukoseziele verringern auch die Menge der
Verbesserungen, die mit Vorwissen überhaupt noch möglich
sind. Ein kleinerer Unterschied bei strengeren Zielen belegt
daher keine bessere Lernfähigkeit.

Wer bei allen Paaren die **erste Prüfung weglässt**, verfehlt
in 173 Fällen in mindestens einer Welt die Glukosekriterien in der
ersten Tabellenzeile, selbst bei freier nachträglicher Wahl
aller weiteren Termine. Wer sie **immer anbietet**, muss in
104 Paaren zusammen 159 zusätzliche Änderungen in Kauf nehmen,
verglichen mit den jeweils getrennten Minima. Bei einem
identischen Kalender über alle fünf Termine sind es 105 Paare
und 135 zusätzliche Änderungen. Der Kalender kann je Paar mit
oder ohne ersten Termin beginnen.

[Paare 003–010](primary-own-pairs.csv) ·
[101–108](transfer-own-pairs.csv) ·
[201–208](validation-own-pairs.csv) ·
[301–308](coordination-own-pairs.csv) ·
[401–404](offset-own-pairs.csv)
