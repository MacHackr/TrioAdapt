# TA‑26 · Lässt sich der Zielkonflikt durch eine Wahl je Profil lösen?

[Festlegung](../../Study/PROFILE_ASSIGNMENT.md) ·
[Nachbau und Spalten](../../Study/PROFILE_ASSIGNMENT_RUN.md)

Die Aufzählung kennt im Rückblick alle Ergebnisse. Nur die getrennte
Wahl mit zurückgehaltenem Startwert verbirgt die Ergebnisse dieses
Startwerts vor der Entscheidung. Auch dort sind die Resultate
alternativer virtueller Regelkreise desselben Profils verfügbar.
Das ist eine nachträgliche Modelluntersuchung ohne Entsprechung in
einer realen Behandlung.

## TA26 · Kein durchgehender Ersatz für alle acht Profile

[Alle Zuordnungen](primary-counts.csv) · [Prüfergebnisse](primary-folds.csv) ·
[Einzelprofile](primary-held.csv) · [Wechsel](primary-variation.csv) ·
[Prüfsummen](primary.json)

**Selbst im Rückblick scheitern alle 5.764.801 Zuordnungen ohne
Original.** Davon senken 5.529.503 zwar die Änderungszahl in beiden
Richtungen. Unter diesen erfüllen die besten nur zehn der zwölf
Zeitbedingungen. Die Zusammensetzung der Gruppe bleibt dabei gleich.
Bei jedem Profil müssen alle Startwerte, beide Profilweisen und alle
Szenarien dasselbe Verfahren verwenden.

### Was ändert sich, wenn einzelne Profile bei Trio bleiben?

Über alle 16.777.216 Zuordnungen einschließlich der Ausgangsoption
sparen 13.107.200 in beiden Richtungen Änderungen ein. 262.472
erfüllen die zwölf Zeitbedingungen. Die folgende Tabelle zählt die
Schnittmenge und jeweils eine zusätzliche Forderung.

| Bedingungen | Anzahl |
|---|---:|
| Alle 14 Hauptbedingungen | 224.167 |
| Hauptbedingungen und zwölf Zeitbedingungen je Einzelprofil | 160 |
| Hauptbedingungen und Schutz der Modellzeiten und Rettungszahlen | 33.536 |
| Hauptbedingungen und beide Änderungen zusätzlich zum konstanten Abstand eingespart | 61.840 |
| Hauptbedingungen und Schutz nach beiden vorübergehenden Wechseln | 0 |
| Hauptbedingungen und alle vier Zusatzprüfungen | 0 |

Jede Zahl beschreibt mögliche Kombinationen innerhalb dieser
synthetischen Stichprobe. Die Zusatzzeilen überlappen sich und
dürfen nicht addiert werden. Bei den 160 Wahlen ohne Ausgleich
zwischen Profilen bleiben stets mindestens vier Profile beim
Original. Die strengere Prüfung der Rückkehr fordert nicht
verschlechterte Ziel- und Tiefzeiten an Tag zwei in beiden
Profilweisen sowie höchstens gleich viele Änderungen über sechs
Tage. Keine der 224.167 Möglichkeiten genügt dieser Verbindung.

### Was lässt sich auf einen anderen Startwert übertragen?

Jeder der vier Startwerte ist einmal vollständig ausgeblendet.
Auswahl anhand der drei übrigen Startwerte, anschließend Bewertung
nur auf den ausgeblendeten 32 Profil-Startwert-Paaren insgesamt.
Die Änderungen sind Differenzen zur Referenz je Richtung.

| Wahl | Profilwechsel zwischen Aufteilungen | Zeitbedingungen | Änderungen Anstieg / Rückgang | Alle Bedingungen |
|---|---:|---:|---:|---:|
| Je Profil, sieben Lernverfahren | 5 von 8 | 10/12 | −3 / −4 | 12/14 |
| Je Profil, Original erlaubt | 4 von 8 | 12/12 | 0 / −4 | 13/14 |
| Einheitlich, sieben Lernverfahren | 8 von 8 | 10/12 | −3 / −1 | 12/14 |
| Einheitlich, Original erlaubt | 0 von 8 | 12/12 | 0 / 0 | 12/14 |

Bei der profilabhängigen Auswahl mit Original bleibt es in 13 von
32 Einzelentscheidungen beim Original. Bei täglicher Prüfung gewinnt
der Gruppenmittelwert rechnerisch 56,72 Minuten im Ziel bei Anstieg
und 8,75 Minuten bei Rückgang. Beim Anstieg gibt es aber keine
zusätzliche Einsparung an Änderungen gegenüber Trio. Keine der
vier Regeln erreicht in einer einzelnen Aufteilung alle 14 Bedingungen.
Eine gemeinsame Wahl mit erlaubtem Original wählt durchgehend Trio.
Die verschiedenen Aufteilungen sind voneinander abhängig.
