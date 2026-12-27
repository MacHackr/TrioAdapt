# TA‑08 · Lernen trotz lückenhafter Beobachtung

Vorabplan nach dem Befund aus [TA‑06b](../Results/TA06/README.md).
Die bereits untersuchten Profile bleiben sichtbar als **explorative
Nachuntersuchung**. Dies ist ein Test des Zeitgedächtnisses unter
synthetischen Messausfällen. Es werden weder klinische Grenzwerte
festgelegt noch menschliche Verhaltensweisen gemessen.

## Fehlerbild und Frage

Zwei 15-minütige Lücken pro Tag lassen 97,92 % der Takte messbar.
Bei der Kombination aus TA‑04 blieb in den 280 untersuchten Verläufen
mit festem Profil die globale Schätzung ab der ersten solchen Lücke
unverändert. Der Grund liegt in der Verknüpfung zweier Entscheidungen.
Jede Unterbrechung verwirft alle Stundenwerte. Zum Aktualisieren sind
zwölf volle Stunden erforderlich. Die nächste Unterbrechung kommt
einschließlich Wiederaufbau des Sensorsignals früher.

Wie verändert sich die Erkennung über mehrere Tage, wenn ein neuer
Wert die zeitliche Position bereits beobachteter Stunden respektiert?
Wir prüfen auch eine einfache Alternative, die verfügbare Stunden
lückenlos aneinanderreiht. Zwei Fehler können sich in Mittelwerten
verbergen. Bei fester alter Schätzung kann das Tagesprofil weiterhin
genügen. Und ein Faktor kann sich ändern, obwohl für die neue
Richtung keine ausreichende Evidenz vorliegt. Deshalb separat
aufzeichnen, wann eine Aktualisierung möglich war, wann sie tatsächlich
erfolgte und wann der Faktor sich änderte.

## Vier Varianten mit identischer Prognose und Planung

Alle verwenden TA‑04, Kombination 477, mit der bisherigen gemeinsamen
Mahlzeiteneingabe. Keine Waldentscheidung aus TA‑07. Die virtuelle
Pumpe hat dieselbe Zeitbasis. Es gibt weder Interpolation noch das
Nachreichen vergangener Eingaben. Vertagte Prognosen über eine
Messlücke werden wie zuvor verworfen. Ein fehlender Takt liefert
keinen neuen Glukosewert. Eine unplausible vorhandene Messung bleibt
ein gesonderter Qualitätsfehler und bewirkt den bisherigen Neustart.

1. **restart** ist die ursprüngliche TA‑04-Behandlung jeder Unterbrechung.
2. **join** verwirft bei einer kurzen Lücke nur den begonnenen
   Stundenblock, hält vollständig gemessene frühere Stunden fest und
   zählt neue vollständige Stunden weiter. Im 24-Stunden-Vergleich
   können so unterschiedliche Tageszeiten aufeinandertreffen.
3. **whole** setzt die Stundengrenzen ab dem ersten nutzbaren
   Intervall im Fünf-Minuten-Raster fort und hält leere Positionen
   frei. Nur Stunden mit zwölf gültigen Intervallen tragen bei.
4. **partial** ist der vorab festgelegte Hauptkandidat. Wie whole,
   aber auch Blöcke mit mindestens acht der zwölf Intervalle und
   nutzbarem letzten Intervall zählen. Es werden ausschließlich die
   Summen tatsächlich beobachteter Intervalle und deren Mittelwert
   verwendet. Der Druckterm des bisherigen Stundenmodells erhält
   den Faktor Anzahl / 12 vor der bisherigen Begrenzung.
   Das Verhältnis von unsicheren zu nutzbaren Intervallen bezieht
   sich nur auf die nutzbaren. Weniger Information geht mit weniger
   gemessener Referenzmasse und geringerer Konfidenz ein.

Bei allen neuen Varianten zählen die drei frischen Messpunkte nach
einer Lücke zum Wiederaufbau des Sensorsignals. Erst das vierte
Intervall ist wieder nutzbar. Es gibt keine Differenzbildung über
eine Lücke hinweg. Der Trendpuffer wird beim Ausfall verworfen.
Eine Serie von 24 fehlenden Werten setzt wie bisher sowohl die
Bedarfsschätzung als auch die Prognoseanpassung zurück. Sensor- und
Aktionshistorie der virtuellen Umgebung laufen zeitlich weiter.
Bei sechs Stunden ohne verwendbaren Stundenblock nach einer kurzen
Lücke verwerfen alle drei neuen Verfahren auch eine eventuell
stehen gebliebene Bedarfsschätzung samt Bezugswert. Damit kann eine
Folge kurzer Ausfälle keine alte Abweichung unbegrenzt festhalten.
Ein Wechsel des zugrunde liegenden Profils bleibt ein vollständiger
Neustart. Die Regeln gelten nur für das isolierte numerische Experiment.

Bei whole und partial bleiben immer die letzten 24 plus drei
**verstrichenen** Stunden für den Phasenvergleich verfügbar. Frühere
Beobachtungen werden damit automatisch abgelöst. Nach einer Lücke
gilt für eine Aktualisierung

- mindestens 144 gültige Intervalle in verwendbaren Stunden des
  vergangenen Tages und mindestens 24 in den letzten drei Stunden,
- Übernahme des ersten Tagesbezugs frühestens nach 24 Stunden
  bei mindestens 18 nutzbaren Stundenäquivalenten,
- Konfidenz aus Stundenäquivalenten im letzten Tag nach derselben
  Anstiegsfunktion wie bisher. Die Anzahl ist die Summe gültiger
  Intervalle geteilt durch zwölf,
- ein Phasenvergleich erst bei mindestens zwei belegten Paaren
  aus den letzten drei Stunden und ihren Positionen genau 24 Stunden
  zuvor. Das Gewicht bleibt durch die kleinere der beiden beobachteten
  Referenzmassen begrenzt. Fehlende Paare haben keine Stimme.

Ohne explizit fehlende Messungen müssen die vier Verfahren die
ursprüngliche Berechnung **bytegenau** reproduzieren. Auch ein
geplanter, mindestens zweistündiger Einzelausfall soll nach dem
Neustart dieselben Verläufe ergeben. Jede Abweichung untersuchen.
Es werden keine Parameter anhand der späteren Testreihe gewählt.

## Matrix und Ausfälle

Die bekannten Kernreihen mit festem Profil aus TA‑01, TA‑03 und
TA‑04 umfassen 160, 80 und 40 Verläufe. Hinzu kommen 40 mit täglicher
Prüfung aus TA‑04, getrennt ausgewertet. Wiederum zwei Tage Einlauf,
sechs Tage Auswertung, fünf Standardverläufe und unveränderte
Störungen des Bedarfs. Die Zeit für synthetische Rettungen und der
Regler sehen immer dasselbe lückenhafte Signal. Messausfälle beginnen
erst nach dem Einlauf. Vollständige äußere Anregung pro Fall und
Ausfallplan prüfen. 320 Ausgangsfälle × 13 Zeitmuster × 4 Varianten
ergeben **16.640 vollständige Versuche**.

| Kürzel | Exakt entfernte Beobachtungen |
|---|---|
| clean | keine |
| pair | täglich die lokalen Takte 25–27 und 169–171 wie TA‑06b |
| block | täglich lokal 25–30 |
| split | sechs einzelne Takte täglich, lokal 25 modulo 48 |
| random | sechs verschiedene gleichverteilt gezogene Takte je Simulationstag, vorab fest und szenariounabhängig |
| shifted | wie pair, um sechs Takte verschoben |
| hourly | ein Takt je Stunde, lokal 1 modulo 12 |
| dense | ein Takt alle 30 Minuten, lokal 1 modulo 6 |
| once5 | einmal ein Takt ab Minute 180 nach Beginn des Prüfzeitraums |
| once90 | einmal 18 Takte ab derselben Minute |
| once115 | einmal 23 Takte ab derselben Minute |
| once120 | einmal 24 Takte ab derselben Minute |
| once240 | einmal 48 Takte ab derselben Minute |

Lokal meint die verschobene künstliche Modelluhr. Takte sind
nullbasiert. Für random SplitMix64 mit Anfangszustand
`seed XOR (subject * 0xD1B54A32D192ED03) XOR 0x8CB92BA72F3D8DD7`,
alle Operationen modulo 2⁶⁴. Über alle Tage durchlaufen lassen.
Jeweils den Rest eines neuen Worts modulo 288 aufnehmen, Wiederholungen
am selben Tag überspringen, bis sechs verschiedene Positionen
vorliegen. Keine Abhängigkeit von aktuellen oder künftigen Messungen.

## Vorab festgelegte Auswertung

Hauptvergleich **partial gegen restart bei pair und festem Profil**.
Die drei Profilgruppen bleiben getrennt. Für jede dauerhafte Richtung
sind folgende gemeinsame Punktbedingungen vorgesehen.

- Mehr Verläufe mit einer bestätigten Reaktion bis 72 Stunden.
- Kürzere mittlere Zeit bis zur Bestätigung, bei Nichterkennung 144 h.
- Mindestens gleiche beobachtete Zielzeit, höchstens gleich viel
  Zeit unter 70 und 54. Dieselben Grenzbedingungen für modellinterne
  Zeit unter 70 und 54 und die Zahl der Rettungen.

Die acht Bedingungen gelten pro Richtung. Keine nachträgliche
Toleranz. Ergebnisse über die virtuellen Profile mit gepaartem
Bootstrap wie bisher. Eine Nichterkennung kann in der Gruppe
mit geringerem Bedarf anders zu bewerten sein als bei höherem
Bedarf. Deshalb auch einzelne Fälle und das Vorzeichen der
Endabweichung prüfen. Zusätzlich sichtbare und im Modell auftretende
Tiefs während der Messausfälle getrennt erfassen.

Für die eintägigen Änderungen sowohl den Anteil mit Reaktion vor
Rückkehr als auch die Erholung insgesamt und unter den Reagierenden
ausweisen. Niedrige Glukose am Folgetag, Fehlreaktionen bei stabilem
Bedarf, Aktualisierungen nach der ersten Unterbrechung und
Profiländerungen bei täglicher Prüfung separat. Die übrigen
Varianten und Zeitmuster dienen der Erklärung und Belastungsprüfung.
Kein Ersatz des Hauptvergleichs mit unverändertem Trio und kein
Vergleich klinischer Versorgungsstrategien.

Für die ursprüngliche Variante pair müssen Sensor, Modell,
Rettungen und Bedarfsfaktor der 280 früheren Fälle zu TA‑06b
passen. Die ungestörte Variante muss die bereits archivierten
TA‑04-Hashwerte erreichen. Archiviert werden je Fall Zählwerte,
Zeitmaße, Kennzeichen des Aktualisierungsvorgangs und Prüfsummen.
Die vollständigen Rohkurven bleiben lokal wiederholbar.
