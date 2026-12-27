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

### Kurzer unabhängiger Nachweis für die Hauptgruppe

Nach der Auszählung wurde für jedes Profil unabhängig festgestellt,
wie viele Zielschritte die Variante mit der jeweils **besten**
Zielzeit bei Rückgang gegenüber dem Original gewinnen oder verlieren
kann. Die Auswahl kennt in diesem Gedankenexperiment sogar die
Richtung und die Profilweise. Nur die sieben Lernvarianten sind
zugelassen. Die vier Startwerte jedes Profils wurden vorher summiert.

| Profil | Fest | Täglich geprüft |
|---|---:|---:|
| 003 | +45 | +45 |
| 004 | −142 | −142 |
| 005 | +7 | +7 |
| 006 | +5 | +5 |
| 007 | −1 | −1 |
| 008 | 0 | 0 |
| 009 | +74 | +138 |
| 010 | −61 | −61 |
| Beste mögliche Summe in Fünf-Minuten-Schritten | **−73** | **−9** |

Die Summe der jeweiligen Maxima ist eine Obergrenze für jede
feste Wahl pro Profil. Schon diese Grenze ist negativ. Auch ein
zufälliges Mischen je Profil kann sie im Mittel nicht übertreffen.
Das sind 365 bzw. 45 Minuten Verlust **über 32 Fälle**, also
mindestens 11,41 bzw. 1,41 Minuten je Sechstageverlauf im Mittel.
Es geht um ein striktes rechnerisches Ziel. Daraus lässt sich
keine klinische Relevanz der Größenordnung ableiten. Die Grenze
betrifft diese sieben Varianten und die beschriebene Auswahl.
Ein Regler mit einer anderen Rückkopplung ist damit nicht widerlegt.

[Alle 14 Einzelgrenzen](primary-limits.csv) ·
[Separate Berechnung](../../Study/assignment_bounds.py)

## Zweites Modell · Eine unvermeidbare Zunahme niedriger Werte ohne Original

In der zweiten Modellfamilie erreicht bei steigendem Bedarf
**keine** der 5.764.801 festen Zuordnungen ausschließlich neuer
Regler die geforderte Zeit unter 70. Hier liegt das Hindernis an
einer anderen Stelle als in der Hauptgruppe. Wieder werden beide
Startwerte je Profil vor der Wahl zusammengefasst.

| Niedrige Fünfminutenwerte gegenüber Trio | 101 | 102 | 103 | 104 | 105 | 106 | 107 | 108 | Günstigstes Ergebnis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Ohne Nachstellen | 0 | 0 | 0 | 0 | 0 | 0 | +27 | 0 | **+27** |
| Tägliche Prüfung | 0 | +7 | 0 | −25 | 0 | 0 | +41 | 0 | **+23** |

Selbst wenn für dieses einzelne Ziel je Profil die günstigste
Variante gewählt werden darf, bleiben 135 bzw. 115 zusätzliche
niedrige Minuten über alle 16 Verläufe. Das entspricht mindestens
8,44 bzw. 7,19 Minuten je Fall. Bei fester Einstellung ist das
Original in allen 16 Anstiegen ohne niedrige Sensorminute. Damit
muss Profil 107 bei jeder erfolgreichen Zuordnung das Original
behalten. Das ist eine Grenze für die untersuchten Verfahren.

### Mit dem Original als achter Möglichkeit

Von 16.777.216 Zuordnungen erfüllen 125.601 die zwölf Sensorkriterien,
9.846.784 sparen in beiden Richtungen Änderungen. Die Schnittmenge
enthält 67.163 Zuordnungen. Keine dieser 67.163 erhält zugleich
alle Sensorkriterien in jedem Profil. Auch jede der zusätzlichen
Prüfungen auf Modellglukose und Rettungen, Ersparnis gegenüber
konstantem Bedarf oder Erholung nach den kurzen Störungen lässt
einzeln keine dieser Lösungen übrig.

### Auswahl mit zurückgehaltenem Startwert

| Wahl | Profilwechsel zwischen Aufteilungen | Zeitbedingungen | Änderungen Anstieg / Rückgang | Alle Bedingungen |
|---|---:|---:|---:|---:|
| Je Profil, sieben Lernverfahren | 4 von 8 | 9/12 | −2 / −5 | 11/14 |
| Je Profil, Original erlaubt | 3 von 8 | 12/12 | 0 / −5 | 13/14 |
| Einheitlich, sieben Lernverfahren | 0 von 8 | 9/12 | −1 / −10 | 11/14 |
| Einheitlich, Original erlaubt | 0 von 8 | 12/12 | 0 / 0 | 12/14 |

Zur Zahl der erfüllten Zeitbedingungen kommt pro Richtung genau
ein Punkt hinzu, wenn die Zahl der Änderungen strikt sinkt. Die
profilabhängige Auswahl mit zugelassenem Original erfüllt alle
zwölf Zeitbedingungen. Sie spart fünf Änderungen bei Rückgang,
aber keine bei Anstieg. Das ergibt **13 von 14**.

Jeder der beiden Startwerte wird einmal zum Prüfen zurückgehalten.
Die Angaben fassen 16 Vorhersagen je Regel zusammen. Die einheitliche
Auswahl mit zugelassenem Original verwendet immer Trio. Die
profilspezifische Regel mit Original verwendet es neunmal. Die
Regeln wurden an bekannten Profilen mit anderen Störungen geprüft.
Das ist kein Nachweis der Übertragbarkeit auf neue Personen.

[Auszählung](transfer-counts.csv) · [Einzelgrenzen](transfer-limits.csv) ·
[Zurückgehaltene Fälle](transfer-held.csv) · [Aufteilungen](transfer-folds.csv) ·
[Wechsel der Wahl](transfer-variation.csv) · [Prüfsummen](transfer.json)
