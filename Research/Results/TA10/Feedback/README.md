# TA‑10b · Reagiert der Filter auch im geschlossenen Kreis besser?

[Festlegung](../../../Study/REGIME_FEEDBACK.md) ·
[Auswertungsplan](../../../Study/REGIME_OUTCOMES.md) ·
[Suche und Auswahl](../README.md) · [Prüfung der 6.144 Kurven](test-audit.json)

**In den neuen Verläufen erkennt der Filter mehr Wechsel, aber
die Folgen für die Glukosezeiten hängen von der Modellfamilie ab.**
Auf den beiden simglucose-Profilen verlieren alle vier Gruppen
im Mittel Zielzeit. Bei den vier Hovorka-Profilen steigt sie.
Mit täglicher Prüfung kommen bei simglucose mehr Eingriffe
hinzu, bei Hovorka entfallen einzelne Eingriffe.

Die Profile wurden bereits zur Entwicklung benutzt. Die
384 Störungsfolgen mit den Startwerten 10640–10703 blieben
von der Auswahl ausgeschlossen. Pro Folge gibt es vier
Schätzer, zwei Mahlzeitenregeln und zwei Prüfregeln. In allen
16 Welten wirkt die jeweilige Entscheidung auf das modellierte
System zurück. Vergleichsregler sind TA‑04 bei gemeinsamer
Mahlzeitenregel und TA‑07 bei Mahlzeitengedächtnis. Der
[Vergleich mit der Originalreferenz](../Reference/README.md)
verwendet andere, vollständig getrennte Versuche.

## Gepaarte Mittelwerte über die acht Störungsformen

Alle Glukosedifferenzen in Prozentpunkten, Wechselfilter
minus bisheriges Verfahren. Eingriffe und Rettungen sind Summen,
erst der Filter, dann der Vorgänger. Bei festem Profil gibt es
keine Eingriffe. Die tägliche Prüfung hat fünf Gelegenheiten
zur Änderung. Verlust zählt eine Geschichte genau einmal,
wenn ihre CGM-Zielzeit fällt oder einer der beiden Anteile
unter 70 bzw. 54 zunimmt. In dieser Spalte können Verbesserungen
in einem anderen Bereich desselben Falls gleichzeitig vorkommen.

| Modell | Mahlzeiten | Profil | Δ TIR | Δ unter 70 | Δ unter 54 | Eingriffe | Rettungen | Verlust |
|---|---|---|---:|---:|---:|---:|---:|---:|
| simglucose | gemeinsam | fest | −0,201 | −0,036 | +0,009 | – | 159 / 170 | 74 / 128 |
| simglucose | gemeinsam | täglich | −0,046 | −0,016 | +0,023 | 57 / 47 | 159 / 161 | 75 / 128 |
| simglucose | Gedächtnis | fest | −0,217 | −0,042 | +0,011 | – | 160 / 170 | 74 / 128 |
| simglucose | Gedächtnis | täglich | −0,053 | −0,021 | +0,024 | 57 / 48 | 160 / 160 | 75 / 128 |
| Hovorka | gemeinsam | fest | +0,526 | −0,156 | −0,077 | – | 1.188 / 1.308 | 152 / 256 |
| Hovorka | gemeinsam | täglich | +0,554 | −0,102 | −0,080 | 227 / 228 | 1.213 / 1.307 | 141 / 256 |
| Hovorka | Gedächtnis | fest | +0,576 | −0,145 | −0,051 | – | 892 / 1.014 | 151 / 256 |
| Hovorka | Gedächtnis | täglich | +0,518 | −0,082 | −0,046 | 199 / 206 | 987 / 1.063 | 150 / 256 |

Die unverrauschte Modellglukose zeigt ebenfalls den
Richtungsunterschied der Zielzeit. Bei simglucose beträgt die
Differenz −0,259 bis −0,120 Punkte, bei Hovorka +0,457 bis
+0,555. Im Modellplasma sinkt der Anteil unter 70 in allen
acht Gruppen. Der Anteil unter 54 bleibt in den vier
simglucose-Gruppen unverändert und sinkt bei Hovorka.

Das günstige Hovorka-Mittel schließt Einzelfallverluste nicht
aus. Zählt man beide Glukosegrößen, sind in der Gruppe mit
gewöhnlicher Mahlzeitenregel und täglicher Profilprüfung
169 von 256 Geschichten in mindestens einem der sechs Maße
schlechter. Die [600 Gruppenvergleiche](effects.csv)
enthalten die vollständigen Mittelwerte, Verschlechterungen,
Sperrzeiten und Handlungszahlen. Jede Geschichte hat innerhalb
der jeweiligen Gruppe dasselbe Gewicht.

## Erkennung, Gegenrichtung und Rückkehr

Nur festes Profil. Variable Wechselzeit, zufällige Stärke und
Richtung, acht Störungsformen. Die [hier geltende Zeitregel](../../../Study/REGIME_TRACKING.md)
bezieht den Faktor auf die letzten zwölf stündlichen Werte.
Die Hälfte des logarithmischen Sprungs muss in fünf von sechs
vollständigen Stunden erreicht sein. Die feste Tagesgrenze
und der Bezugswert von TA‑01 gelten hier nicht.

| Modell | Mahlzeiten | Treffer insgesamt | Bis 24 h | Gegenrichtung | Fehlalarm bei konstantem Bedarf | Zweiter Treffer |
|---|---|---:|---:|---:|---:|---:|
| simglucose | gemeinsam | 69 / 47 von 96 | 41 / 33 | 0 / 6 | 6 / 7 von 16 | 28 / 22 von 32 |
| simglucose | Gedächtnis | 69 / 47 von 96 | 41 / 33 | 0 / 6 | 6 / 7 von 16 | 28 / 22 von 32 |
| Hovorka | gemeinsam | 142 / 103 von 192 | 80 / 78 | 1 / 2 | 2 / 14 von 32 | 61 / 40 von 64 |
| Hovorka | Gedächtnis | 141 / 103 von 192 | 84 / 80 | 1 / 1 | 3 / 14 von 32 | 61 / 39 von 64 |

**Anhaltender Sprung mit gemeinsamer Mahlzeitenregel.** Bei
simglucose erkennen in den ersten 24 Stunden beide Verfahren
keinen der sechs Anstiege. Bis zum Ende sind es drei gegenüber
einem Treffer. Beim Rückgang erreicht der Filter sieben von
zehn in den ersten 24 Stunden, die Kontrolle vier. Bis zum
Ende sind es zehn gegenüber fünf. Bei Hovorka trifft der Filter
bis Stunde 24 fünf von 13 Anstiegen gegenüber acht und 13 von
19 Rückgängen gegenüber neun. Zuletzt sind es zwölf gegenüber
elf und 19 gegenüber zwölf. Der Median der **beobachteten**
Reaktionen beim Hovorka-Anstieg steigt von 18,5 auf 34,5 Stunden.

Die [Zeitentabelle](response.csv) zeigt die Nenner und die
nicht erreichten Ereignisse über die Differenz zwischen
möglichen und beobachteten Treffern. Beim Hovorka-Anstieg
mit täglicher Prüfung fallen unter gemeinsamer Mahlzeitenregel
14 statt 16 Eingriffe an. Die Zeit unter 70 steigt aber um
0,219 Punkte. Beim Rückgang sind es 15 statt 13 Eingriffe
und 1,087 Punkte weniger Zeit unter 70. Ein Vorteil in beiden
Richtungen ist damit nicht belegt.

**Vorübergehender Wechsel.** Unter gemeinsamer Mahlzeitenregel
beobachten wir bei simglucose nach einer tatsächlich erkannten
ersten Störung in sechs von 15 Fällen ein Rückkehrfenster, bei
der früheren Regel in acht von zehn. Bei Hovorka sind es 21
von 27 bzw. 17 von 23. Die unterschiedlichen Nenner entstehen
durch jeweils andere erkannte Störungen. Die [Nachfenster für
alle Fälle](post-pulse.csv) ergänzen die bedingte Betrachtung.
Bei einem einzelnen Abfall verliert der Filter unter festem
Profil auf simglucose in den ersten 24 Stunden nach Rückkehr
1,898 Punkte Zielzeit bei gleichem Anteil unter 70. Auf
Hovorka verliert er 0,618 Punkte Zielzeit bei 0,290 Punkten
weniger unter 70. Bei einem vorübergehenden Anstieg auf Hovorka
stehen +0,570 Punkte Zielzeit und +0,248 Punkte unter 70
nebeneinander. Auch das Weglassen einer der beiden Größen
würde die Deutung verändern.

## Wie viel tragen die einzelnen Annahmen bei?

- **Ohne kurzzeitige Zustände** (`long`) gibt es unter
  Hovorka mit gemeinsamer Mahlzeitenregel 106 statt 80 Treffer
  in den ersten 24 Stunden, aber acht statt zwei Fehlalarme bei
  konstanter Lage. In allen acht Gruppen hat das vollständige
  Modell mehr Zeit unter 70 als diese Vereinfachung. In den
  vier simglucose-Gruppen erhöht es zugleich die Zielzeit um
  0,31 bis 0,33 Punkte.
- **Ohne Modell des Startfehlers** (`zero`) liegt die
  Zielzeit in allen acht Gruppen höher als unter dem vollständigen
  Filter. Die Vereinfachung erhöht bei simglucose aber die
  Anteile unter 70 und 54. Bei Hovorka verringert sie diese
  Anteile. Detaillierte Startbedingungen prüft
  [TA‑11](../../TA11/README.md).

Die vorab definierte ungünstigste gewichtete Glukosedifferenz P
liegt für den Filter bei 0,259281, für `long` bei 0,582909
und für `zero` bei 0,315311. Keine erreicht null. Beim Filter
bestimmt der Verlust an Modellzielzeit auf simglucose mit
Gedächtnis und festem Profil P. Die größte mittlere Zunahme
bei den Eingriffen beträgt 0,078125 pro Geschichte. Die übrigen
[Komponenten der Wertung](effects.json) sind für alle Varianten
ausgewiesen. Die vorherige Auswahl bleibt unverändert.

## Technische Nachweise

Die [6.144 Einzelergebnisse](test.csv), [Ereignisse und
Nachfenster](test-episodes.csv) und [Kurvenbelege](test-audit.csv)
umfassen 14.155.776 Fünf-Minuten-Schritte einschließlich Einlauf.
Die maximale absolute Differenz des unabhängig nachgerechneten
Signals lag unter 3,89 × 10⁻¹⁵. Die Auswertung wurde aus den
gesicherten Dateien mit `python3 Research/Study/regime_followup.py`
wiederholt. Sie ergab dieselben drei Tabellen und denselben
Herkunftsnachweis. Diese Prüfungen betreffen die numerische
Ausführung. Klinische Sicherheit, individuelle Wirksamkeit und
Verhalten von Nutzern werden damit nicht geprüft.
