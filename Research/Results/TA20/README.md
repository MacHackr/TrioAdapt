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

## Wenn das tägliche Trio die Zielwerte liefert

### 003–010 · Erster Entwurf

**Die unbekannte Dauer ist hier nicht das entscheidende
Hindernis.** Beim Anstieg erreichen nur neun von 32 Paaren
die drei Sensorziele von Trio in beiden Welten. Beim Abfall
sind es acht. Das gilt auch bei freier Wahl aller 1.024
Kombinationen und Kenntnis sämtlicher zukünftiger Werte.
Bei den übrigen Paaren scheitert mindestens eine der beiden
Welten schon für sich. Das prüft ein engeres Ziel als der
Vergleich der Gruppenmittel in TA‑01.

| Bedingungen | Beide Welten erreichbar · Anstieg / Abfall | Beide zusätzlich mit weniger Änderungen · Anstieg / Abfall |
|---|---:|---:|
| CGM über sechs Tage | 9 / 8 | 1 / 3 |
| Zusätzlich Modellplasma und Rettungen | 7 / 4 | 1 / 1 |
| Zusätzlich jeder Tag am CGM | 2 / 2 | 0 / 0 |

Jede Zahl hat den Nenner 32. Bei 28 Paaren je Richtung ändert
Trio in mindestens einer Welt schon nichts. Die gleiche erste
Wahl verhindert keine der erreichbaren Verbesserungen. Bei
diesen Paaren lassen sich sogar die individuellen Minima mit
einem je Paar gemeinsamen Kalender erreichen. Welcher Kalender
das ist, ist erst im Nachhinein bekannt.

Diese Schranke gilt für die Terminwahl des ersten Entwurfs
gegenüber den jeweiligen **täglichen** Glukoseergebnissen
von Trio. Sie sagt nichts über andere mögliche Regelungen aus.
[Einzelpaare](primary-trio-pairs.csv) ·
[Alle Regler](primary-trio-groups.csv)

### 301–308 · Mahlzeitenregel und ein nicht auflösbarer erster Termin

Für das Gedächtnisverfahren sind bei Anstieg und Abfall in je
drei von acht Paaren die drei Sechstagesziele von Trio in beiden
Welten erreichbar. Die gleiche erste Entscheidung ist dafür
jeweils möglich. Unter der zusätzlichen Forderung nach strikt
weniger Änderungen bleiben beim Anstieg null und beim Abfall
drei Paare.

Bei **301, Anstieg** wäre ohne das gemeinsame erste Zeitfenster
das Minimum bei dauerhaftem Bedarf null Änderungen, bei einem
Tag Mehrbedarf eine. In der kurzen Welt muss der erste Termin
stattfinden. Unter derselben ersten Wahl wird dann auch im
dauerhaften Verlauf eine Änderung nötig. Das Beispiel gilt
für die Kombination und die Mahlzeitenregel mit Gedächtnis.

Bei **307, Abfall, Kombination ohne Gedächtnis** genügen
jeweils 16 der 32 Terminpläne den drei Sensorvorgaben.
Im dauerhaften Verlauf ist der erste Termin bei allen 16
erforderlich, beim eintägigen Abfall bei allen 16 ausgeschlossen.
Es bleiben **null** Kombinationen mit derselben ersten Wahl,
auch wenn alle späteren Entscheidungen frei sind. Die beiden
bis dahin beobachteten Vorgeschichten stimmen überein. Das
ist eine konkrete Grenze für die untersuchte Entscheidungsregel
und die Ziele dieser beiden künstlichen Verläufe. Ein anderes
Verfahren könnte andere Verläufe oder Entscheidungen erzeugen.

[Belege für die einzelnen Fallpaare](coordination-trio-pairs.csv) ·
[Zusammenfassung](coordination-trio-groups.csv)

### 201–208 · Was die Unkenntnis der Dauer auf Profil 202 kostet

Bei der Kombination sind die drei Sensorbedingungen über sechs
Tage in beiden Welten bei drei von acht Anstiegen und zwei
von acht Rückgängen erreichbar. Die gleiche erste Entscheidung
bleibt für alle fünf Paare möglich. Weniger Änderungen als Trio
in **beiden** Welten gelingen rückblickend nur für einen
Rückgang. Für sieben Anstiegspaare und vier Rückgangspaare
hat die Referenz bereits in mindestens einer Welt keine Änderung.

Bei **202, Rückgang** hat das täglich geprüfte Trio zwei
Änderungen in jeder Welt. Dauert die Veränderung an, erreichen
16 von 32 Plänen die drei Glukoseziele. Sie setzen alle die
erste Prüfung voraus und benötigen mindestens eine Änderung.
Dauert sie nur einen Tag, erreichen alle 32 Pläne das Ziel,
darunter auch ein Plan ohne Änderung. Die Vorgeschichte bis
zur ersten Entscheidung ist gleich. Die günstigste gemeinsame
erste Entscheidung kostet in der kurzen Welt deshalb eine
zusätzliche Änderung, insgesamt **zwei statt einer** über
die beiden Welten. Unter 256 zulässigen Planpaaren mit
derselben ersten Wahl liegen 128 in beiden Welten unter
der jeweiligen Änderungszahl von Trio.

Das gemeinsame Ziel hier umfasst nur die drei Sensoranteile.
Beim [Abgleich des täglichen Verlaufs](../Exposure/README.md#kombination-auf-den-profilen-201208)
zeigt gerade Profil 202 eine gegenläufige niedrige Plasmazeit.

[Alle Planpaare je Fall](validation-trio-pairs.csv) ·
[Zusammenfassung](validation-trio-groups.csv)

## 404/9302 · Identischer erster Tag und gegensätzliche Entscheidungen

Beim ersten Entwurf führt ein zu hohes Ausgangsprofil bei
fallendem Bedarf zu einem Konflikt. Für den **dauerhaften**
Rückgang erreichen acht von 32 Kalendern alle drei
Sechstagesziele des täglich geprüften Trio. Alle acht benötigen
den ersten Termin. Für den **eintägigen** Rückgang sind es
wieder acht von 32. Diesmal müssen alle acht den ersten Termin
auslassen. Beide Welten sind bis zu dieser Entscheidung
ununterscheidbar. Sogar mit nachträglicher Kenntnis aller
späteren Daten gibt es keine gemeinsame erste Wahl, die beide
Ziele erreichbar hält.

Mit dem Wechselfilter bleibt der lange Rückgang nur bei
angebotenem ersten Termin erreichbar. Beim kurzen Rückgang
reichen hingegen 24 Kalender, darunter auch welche mit diesem
Termin. Die günstigste gemeinsame erste Entscheidung kostet
jetzt zusammen drei Änderungen, gegenüber zwei bei vorab
bekannter Dauer. Das ist eine zusätzliche Änderung in den
zwei getrennten Modellwelten. Dieser Einzelfall belegt keine
allgemeine Unmöglichkeit für andere Regler oder Regeln.

[Einzelentscheidungen](offset-trio-pairs.csv) ·
[Gruppenergebnisse](offset-trio-groups.csv) ·
[Nachweis](offset-trio.json)

## Zweites Modell · Gegensätzliche erste Entscheidung bei Profil 105

Für 105/8102 ist beim ersten Prüftermin noch nicht erkennbar,
ob der Bedarf anhaltend oder nur für einen Tag fällt. Der erste
Entwurf sieht in beiden Fällen dieselbe Vorgeschichte. Als Ziel
gelten die drei Sensorzeiten des jeweils täglich geprüften Trio.

- **Anhaltender Rückgang**. Genau 16 der 32 Terminpläne erreichen
  das Ziel. Alle erfordern den ersten Termin, mindestens eine
  Änderung ist nötig. Trio hat zwei Änderungen.
- **Eintägiger Rückgang**. Die übrigen 16 Terminpläne erreichen
  das Ziel. Alle lassen den ersten Termin aus, das Minimum liegt
  bei null Änderungen. Trio hat eine Änderung.

Mit Vorwissen gäbe es 256 Kombinationen erfolgreicher Pläne, alle
mit weniger Änderungen. Keine davon hat dieselbe erste Entscheidung.
Auch eine spätere perfekte Kenntnis der Störungsdauer löst diesen
Konflikt nach dem ersten Schritt nicht mehr. Die Aussage gilt für
diese Regel, diesen Fall und die festgelegten Ziele. Bei Anstieg
verfehlt der erste Entwurf in allen 16 Paaren mindestens eines der
beiden Ziele bereits bei bekannter Dauer.

[Einzelentscheidungen](transfer-trio-pairs.csv) ·
[Gruppenergebnisse](transfer-trio-groups.csv) ·
[Nachweis](transfer-trio.json)
