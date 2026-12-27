# TA‑09 · Wie früh lässt sich ein künstlicher Prüftermin planen?

**Die erste Regel hat zu wenig Evidenz für eine Auswahl.** Die
[Vorabfestlegung](../../Study/NOTICE.md) verlangt auch in der
seltener vertretenen Modellfamilie hinreichend viele Gruppen mit
einer tatsächlichen Änderung. Trotz 25.200 möglichen Prüfterminen
ist diese Bedingung für keine der beiden Richtungen erfüllt.
Damit entspricht die erlernte Regel in ihrer Wirkung exakt der
einfachen Sperrfrist. Die kurzfristige Ergänzung kann ebenfalls
keinen weiteren Termin auslösen.

## Vom Tagesfenster zur Entscheidung

Zwei getrennte logistische Regressionen ordnen die Prüftage nach
Hinweisen auf eine Erhöhung oder Senkung des simulierten Profils.
Sie sehen 44 Merkmale aus höchstens 18 Stunden mit künstlichen
Sensorwerten. Die Modellprüfung selbst erfolgt erst sechs Stunden
später. Die Modelle erhalten weder die künftigen Messwerte noch
den Reglerzustand. Alle Zeitfenster und Labels stammen aus den
beiden täglich überprüften Reglerwelten der Entwicklung.
Die Grenzwerte nutzen andere Startwerte als die Regressionsgewichte.

| Kalibrierung | Richtung | Gruppen mit Änderung | Rang | Eigene Grenze in Ganzzahleinheiten |
| --- | --- | ---: | ---: | ---: |
| simglucose | Erhöhung | 2 | 0 | immer einladen |
| simglucose | Senkung | 11 | 0 | immer einladen |
| Hovorka | Erhöhung | 183 | 9 | −402.398.903 |
| Hovorka | Senkung | 193 | 9 | −700.791.074 |

Eine Gruppe umfasst alle fünf Tage und beide Regler eines Profils
bei gleichem Startwert und Szenario. Wiederholte Änderungen einer
Richtung innerhalb dieser Gruppe zählen bei der Grenzwahl nur
einmal. Die Gruppen teilen Modellparameter und sind keine
unabhängigen Menschen. Der aufsteigende Rang ist der abgerundete
Wert von (Gruppenzahl + 1) / 20. Ab 19 Gruppen gibt es überhaupt
einen endlichen Rang. Für die Kombination beider Modellfamilien
entscheidet je Richtung die weniger einschränkende Grenze.
Die beiden Zahlen aus Hovorka werden daher **nicht** allein verwendet.

| Bei unverändert täglichem Verlauf | Möglichkeiten | gesperrt | eingeladen | davon ohne Änderung |
| --- | ---: | ---: | ---: | ---: |
| Lernen (9070–9087) | 15.120 | 1.066 | 14.054 | 12.789 |
| Grenzwahl (9088–9099) | 10.080 | 709 | 9.371 | 8.546 |

Die Tabelle legt die Einladungslogik nachträglich auf die täglichen
Entwicklungsverläufe. Sie beschreibt weder eine unabhängige Prüfung
noch menschliches Verhalten. Die getrennte geschlossene Untersuchung
vergleicht fünf Terminpläne und lässt ausgelassene Eingriffe wirklich
ausfallen. Ihr Hauptvergleich auf den bereits aus TA‑07 bekannten
Profilen 301–308 bleibt explorativ.

## Reproduktion

- [Zeitfenster und Prüfprotokoll](Training/capture.json) mit dem
  Studienprogramm zu `5b645024c`, Binärdatei `0cd3d165…`.
  [Komprimierte Rohdaten](Training/daily.jsonl.gz) enthalten nur
  synthetische Messwerte, Merkmale und Tagesereignisse.
- [Gruppierte Rangwerte](Training/groups.csv) und [beide Modelle](Training/ranking.json)
  mit Versionen, Rechenschranken und Diagnostik. Die größten
  absoluten rechnerischen Schranken bleiben unter 68 Milliarden
  und damit innerhalb des Bereichs von Int64.
- [Prüfvermerk](Training/parity.json) und [Swift-Tabelle](../../../Trio/Sources/APS/TrioAdapt/Generated/NoticeRanks.swift).
  Aus je 216 Eingangswerten wurden in Swift alle 1.108.800 Merkmale,
  50.400 Ränge und 25.200 Einladungsentscheidungen exakt bestätigt.
  Befehle in der [Studienanleitung](../../Study/README.md).
