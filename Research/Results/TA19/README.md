# TA‑19 · Hängt der gemeinsame Befund an einzelnen Profilen?

[Fragestellung](../../Study/PROFILE_WEIGHTS.md) ·
[Reproduktion und Tabellen](../../Study/PROFILE_WEIGHTS_RUN.md) ·
[Ursprüngliche Vergleiche](../Analysis/README.md)

**Acht Modellprofile sind wenig.** Selbst wenn alle 14
Punktschätzungen das vorgegebene Ziel erfüllen, kann der Befund
schon beim Weglassen eines einzigen Profils wechseln. Wir lassen
jedes Profil einmal mit allen seinen Startwerten weg. Zusätzlich
zählen wir alle 8⁸ = 16.777.216 geordneten Ziehungen von acht
Profilen mit Zurücklegen. Alle 14 Größen erhalten bei jeder
Ziehung genau dieselben Profilgewichte.

Diese Rechnung zeigt die Empfindlichkeit gegenüber den
vorhandenen Profilen. Sie sagt nicht voraus, wie häufig
ein künftiger Nutzer profitieren würde. Die Intervalle der
Hauptauswertung werden durch diese Zusatzrechnung nicht ersetzt.

## Interne Kontrollvergleiche

Alle 252 Bedingungen in 18 internen Vergleichen sind mit den
früheren Mittelwerten und Intervallen aus 10.000 Ziehungen
identisch rekonstruierbar. Die Übersicht zeigt je eine zuvor
untersuchte Paarung pro Gruppe. Die letzte Spalte zählt die
vollständigen gemeinsamen Erfolge bei allen 16.777.216 Ziehungen.
„Ohne je ein Profil“ zählt, bei wie vielen der acht Auslassungen
die übrigen sieben Profile zusammen alle Bedingungen erfüllen.

| Profile und Vergleich | Punkte | Stützende Intervalle bei Vollzählung | Ohne je ein Profil | Alle Bedingungen bei Neugewichtung |
|---|---:|---:|---:|---:|
| [003–010, erster Entwurf gegen Lernen aus](primary-controllers-summary.csv) | 14/14 | 9/14 | 6/8 | 5.697.602 (33,96 %) |
| [101–108, erster Entwurf gegen Lernen aus](transfer-controllers-summary.csv) | 9/14 | 9/14 | 0/8 | 325.089 (1,94 %) |
| [201–208, Kombination gegen ersten Entwurf](validation-controllers-summary.csv) | 14/14 | 6/14 | 4/8 | 3.665.040 (21,85 %) |
| [301–308, Gedächtnis gegen Kombination](coordination-controllers-summary.csv) | 11/14 | 11/14 | 0/8 | 0 |

Jede verlinkte Tabelle enthält sämtliche festgelegten Vergleiche
der Gruppe. Die übrigen 14 internen Paarungen erreichen bei
keiner Neugewichtung alle Bedingungen. Eine Beschränkung auf nur
eine Bedarfsrichtung kann ein anderes Bild ergeben.

### Welche Profile ändern die Entscheidung?

- [003–010](primary-controllers-profiles.csv). Ohne 006 sinkt die
  mittlere Zielzeit bei geringerem Bedarf in beiden Prüfregeln.
  Ohne 009 steigt die Zeit unter 70 beim Anstieg mit festen
  Einstellungen. Außerdem sinkt die Zielzeit beim Rückgang
  mit täglicher Prüfung. In beiden Fällen bleiben zwölf von
  14 Bedingungen erfüllt.
- [201–208](validation-controllers-profiles.csv). Ohne 202 oder
  ohne 203 erhöht sich die Zeit unter 54 beim Rückgang mit
  täglicher Prüfung. Ohne 206 sinkt beim Anstieg die Zielzeit
  bei festem Profil. Ohne 208 scheitern die Zielzeit und das
  Kriterium für weniger Änderungen beim Anstieg mit täglicher
  Prüfung.
- [301–308](coordination-controllers-distributions.csv). Bei
  geringerer Anforderung erfüllen 16.307.449 der 16.777.216
  Neugewichtungen die sieben Bedingungen. Bei steigender
  Anforderung ist die Zahl null. Das Gedächtnis kann bei
  Anstieg auf diesen Profilen die Zahl der Veränderungen
  gegenüber der Kombination nicht verringern.

### Warum zwei Intervalle ihre Einstufung ändern

Bei 250 von 252 Bedingungen stimmt die Intervallentscheidung
zwischen 10.000 Ziehungen und vollständiger Zählung überein.
Beide Abweichungen betreffen dieselben acht [Profilbeiträge](coordination-controllers-profiles.csv)
für den Anstieg auf 301–308 mit und ohne tägliche Prüfung.

Die Unterschiede der Zielzeit, in Fünf-Minuten-Einheiten, sind
0, 0, 0, −6, −2, 0, −5 und 0. Für ein durchschnittliches
Ergebnis von null müssen alle acht gezogenen Profile aus den
fünf mit Gleichstand stammen. Das trifft in der ursprünglichen
Ziehung 251-mal unter 10.000 zu (2,51 %). Bei vollständiger
Zählung sind es genau 5⁸ von 8⁸ (2,33 %). Daher liegt das
97,5-Perzentil einmal bei null und einmal knapp darunter.

| Berechnung | Differenz | 2,5-Perzentil | 97,5-Perzentil |
|---|---:|---:|---:|
| Ursprüngliche 10.000 Wiederholungen | −0,09404 | −0,19531 | 0 |
| Vollständige Zählung | −0,09404 | −0,19531 | −0,01447 |

Alle Werte in Prozentpunkten. Beide [Intervalle bei Vollzählung](coordination-controllers-conditions.csv)
liegen vollständig unter dem Ziel. Die ursprüngliche negative
Punktaussage und die Gesamtzahl stützender Intervalle ändern
sich dadurch nicht. Die beiden Beobachtungen sind wegen der
gemeinsamen Profilbeiträge abhängig.

## Wie empfindlich ist der Vergleich mit Trio in TA‑01?

**Nur der Verzicht auf Profil 004 ließe den ersten Entwurf alle
14 Punktschätzungen erfüllen.** Profil 004 bleibt wie alle anderen
in der Hauptgruppe. Ohne Profil 009 erfüllen sich nur zehn Kriterien.
Dann entfällt die gesamte Einsparung beim Abfall und die Zeit unter
70 steigt im festen Versuch mit Mehrbedarf geringfügig. Ohne 006
verschwindet die Einsparung beim Anstieg. Bei keinem einzelnen
Modellprofil erreicht der erste Entwurf allein alle 14 Bedingungen.

| Verfahren gegenüber Trio | Punkte | Intervalle | Punkte bei Auslassen eines Profils | Neugewichtungen mit 14/14 |
|---|---:|---:|---:|---:|
| Erster Entwurf | 12 | 7 | 10–14 | 2.312.634 (13,78 %) |
| Kombination | 12 | 9 | 10–12 | 1.191.045 (7,10 %) |
| Mahlzeitengedächtnis | 12 | 9 | 10–12 | 256.866 (1,53 %) |
| Wechselmodell | 10 | 6 | 9–10 | 0 |
| Wechselmodell mit Gedächtnis | 10 | 6 | 9–10 | 0 |

Jede letzte Spalte bezieht sich auf alle 16.777.216 geordneten
Ziehungen mit Zurücklegen **derselben acht** Profile. Das ist eine
Beschreibung dieser endlichen Gruppe. Die Anteile schätzen keine
Erfolgswahrscheinlichkeit für andere Menschen oder Modelle. Die
exakte Zählung und die 10.000 ursprünglichen Ziehungen ergeben für
alle 70 einzelnen Intervallentscheidungen dieselbe Einordnung.

[Zusammenfassung](primary-trio-summary.csv) ·
[Einzelprofile](primary-trio-profiles.csv) ·
[Einzelne Kriterien](primary-trio-conditions.csv) ·
[Verteilung](primary-trio-distributions.csv)

## Wie stabil sind die Befunde der acht Profile 301–308?

Ein einzelnes Profil genügt, um das Urteil zu ändern. Ließe man
308 weg, erfüllten das Gedächtnisverfahren und das Wechselmodell
mit Gedächtnis alle 14 Mittelwertbedingungen. Bei den übrigen
sieben Auslassungen gelingt das keinem der vier Verfahren.
Das Profil gehört zur vorab festgelegten Auswertung und bleibt
in allen maßgeblichen Vergleichen enthalten.

| Verfahren gegenüber Trio | Punkte | Intervalle | Punkte bei Auslassen eines Profils | Neugewichtungen mit 14/14 |
|---|---:|---:|---:|---:|
| Kombination | 12 | 6 | 11–13 | 47.880 (0,29 %) |
| Mahlzeitengedächtnis | 13 | 9 | 12–14 | 3.047.976 (18,17 %) |
| Wechselmodell | 12 | 7 | 10–13 | 1.357.748 (8,09 %) |
| Wechselmodell mit Gedächtnis | 12 | 9 | 11–14 | 3.444.500 (20,53 %) |

Alle 56 Intervallentscheidungen stimmen zwischen der exakten
Rechnung und den 10.000 ursprünglichen Ziehungen überein.
Die letzte Spalte zählt wiederum nur mögliche Ziehungen derselben
acht Profile. Sie dient weder als Erfolgswahrscheinlichkeit noch
als nachträgliche Auswahlregel für eines der Verfahren.

[Zusammenfassung](coordination-trio-summary.csv) ·
[Einzelprofile](coordination-trio-profiles.csv) ·
[Kriterien](coordination-trio-conditions.csv) ·
[Verteilung](coordination-trio-distributions.csv)

## Profile 201–208 gegenüber Trio

Für diese acht Profile lässt sich das Scheitern der gemeinsamen
Vorgabe **ohne Simulation weiterer Stichproben** erklären.
Bei dauerhaftem Anstieg spart kein Verfahren bei auch nur einem
Profil eine Änderung gegenüber Trio. Beim ersten Entwurf ist es
bei einem Profil eine Änderung mehr, bei den vier anderen
Verfahren sind es jeweils genau gleich viele wie bei Trio.
Keine nichtnegative Gewichtung dieser acht Profile kann daraus
eine strikte Einsparung machen.

| Verfahren | Punkte | Intervalle | Punkte bei Auslassen eines Profils |
|---|---:|---:|---:|
| Erster Entwurf | 7 | 5 | 7–8 |
| Kombination | 10 | 7 | 10–11 |
| Gedächtnis | 11 | 10 | 11–12 |
| Wechselfilter | 9 | 6 | 8–10 |
| Wechselfilter mit Gedächtnis | 10 | 8 | 10–11 |

Die vollständige Rechnung mit allen 16.777.216 geordneten
Ziehungen ergibt je Verfahren null Fälle mit allen 14
Punktbedingungen. Bei den 70 einzelnen Intervallentscheidungen
stimmen die exakte Verteilung und die 10.000 ursprünglichen
Ziehungen überein. Das ist eine Aussage über die vorliegenden
acht Profile und keine Ausschlussaussage über neue Profile.

[Zusammenfassung](validation-trio-summary.csv) ·
[Einzelprofile](validation-trio-profiles.csv) ·
[Kriterien](validation-trio-conditions.csv) ·
[Verteilung](validation-trio-distributions.csv)

## Zweites Modell · Einfluss von Profil 107

Der Wechselfilter mit Gedächtnis erfüllt elf von 14 Bedingungen.
Wird nur Profil 107 mit beiden Startwerten entfernt, sind es
14 von 14. Es bleibt im Vergleich enthalten. Beim ersten Entwurf
liegt die Zahl selbst nach Weglassen eines einzelnen Profils
zwischen vier und acht.

| Verfahren | Alle Profile | Beim Weglassen eines Profils | Geordnete Ziehungen mit 14 / 14 |
|---|---:|---:|---:|
| Erster Entwurf | 4 | 4–8 | 0 |
| Kombination | 10 | 8–12 | 0 |
| Gedächtnis | 11 | 11–13 | 0 |
| Wechselfilter | 7 | 7–13 | 127.456 |
| Wechselfilter mit Gedächtnis | 11 | 10–14 | 1.023.484 |

Pro Verfahren sind es 16.777.216 mögliche Ziehungen mit Zurücklegen.
Bei allen 70 Kriterien ergibt die vollständige Rechnung die gleiche
Intervallentscheidung wie die Stichprobe von 10.000 Ziehungen.
Die Verteilung hängt von diesen acht künstlichen Profilen ab.
[Zusammenfassung](transfer-trio-summary.csv) ·
[Einzelprofile](transfer-trio-profiles.csv) ·
[Kriterien](transfer-trio-conditions.csv) ·
[Verteilung](transfer-trio-distributions.csv)

## Dynamische Empfindlichkeit · Abhängigkeit von den acht Profilen

Die 14 Mittelwertbedingungen des ersten Entwurfs ergeben gegenüber
der logarithmischen Option zwölf Treffer und gegenüber der sigmoidalen
elf. Entfernt man jeweils ein Profil samt seinen vier Startwerten,
liegen beide Vergleiche je nach Profil zwischen zehn und 13 Treffern.
In keinem Fall genügen sieben der acht Profile für alle 14 Bedingungen.

Bei acht Ziehungen mit Zurücklegen gibt es 16.777.216 geordnete
Folgen je Referenz. In 343.308 Folgen gegen die logarithmische
und 403.900 gegen die sigmoidale Option treffen alle 14 Bedingungen
zusammen. Das entspricht 2,0463 % und 2,4074 % **dieser endlichen
Neugewichtungen**. Die acht synthetischen Profile definieren die
gesamte Verteilung. Das sind keine Erfolgswahrscheinlichkeiten
für andere Profile oder Menschen.

Die vollständige Rechnung ändert keine der 28 Entscheidungen
anhand einzelner Intervalle gegenüber den 10.000 vorab definierten
Ziehungen. Acht Intervalle je Vergleich erfüllen die jeweilige
Bedingung.

[Übersicht](primary-dynamic-summary.csv) ·
[Einzelprofile](primary-dynamic-profiles.csv) ·
[Bedingungen](primary-dynamic-conditions.csv) ·
[Verteilungen](primary-dynamic-distributions.csv)
