# TA‑18 ausführen und kontrollieren

[Fragestellung und Herleitung](CERTAINTY.md) ·
[Versuchsgruppen](PAIRED_TIME.md) ·
[Tagesregel](REVIEW_BOUND.md).

## Ohne Rohdateien

Im Stamm des Repositorys mit der Python-Umgebung aus der
[Studienübersicht](README.md) ausführen. Die Auswertung prüft
auch alle Tagesbelege und die früheren TA‑13-Eingaben. Nur
veröffentlichte vollständige Gruppen verwenden. Weder Swift
noch ein Sensor oder ein iPhone werden hierfür benötigt.

```bash
export OPENBLAS_NUM_THREADS=1
python3 -m unittest discover -s Research/Study -p 'test_certainty*.py'
python3 Research/Study/certainty_analysis.py primary transfer validation coordination offset
python3 Research/Study/certainty_analysis.py primary transfer validation coordination offset --stage trio
python3 Research/Study/certainty_analysis.py primary --stage dynamic
```

Der erste Berichtssatz vergleicht intern mit dem Regler ohne
Lernen. Auf 301–308 ist die Kombination der Vergleichsregler.
Der zweite Satz verwendet Trio v1.1.0, der dritte dessen zwei
optionale Varianten. Jede Referenz bleibt eigenständig.

## Mit den komprimierten lokalen Historien

Ein vollständiger Satz von [TA‑13](PAIRED_TIME_RUN.md) muss
zuerst erzeugt und verifiziert sein. Für den gewählten Satz
`certainty_measure.py` mit denselben Gruppen und demselben
`--stage` wie oben aufrufen.

```bash
python3 Research/Study/certainty_measure.py primary --raw
```

Ohne `--raw` erfolgt die unabhängige Prüfung der Zählstände
ausschließlich mit dem Archiv im Repository. Für eine erste
Erstellung bei beiden Programmen zusätzlich `--write`.
Der Messlauf setzt damit die lokalen Rohdateien voraus.
Kein Programm darf anderslautende Veröffentlichungen ersetzen.
Die Protokolldatei und alle in den Manifesten gebundenen
Eingaben unverändert lassen.

## Belege pro Tag

`Measurements/*-days.csv` enthält je fünf Prüftage pro
vollständigem Lauf. Als Kennung dienen Regler, Modellprofil,
Startwert, Bedarfsverlauf und Tag. Eine Prüfsumme identifiziert
den zugehörigen vollständigen Rohverlauf.

- `tape` enthält die 288 Klassen in Messreihenfolge. 0 steht
  für unter 54, 1 für 54–69, 2 für 70–180 und 3 für über 180.
  Je vier Zweibitwerte, frühester Wert an höchster Stelle,
  als ein Byte zusammengefasst. 72 Bytes in Base64. Nur im
  Nachhinein ist bekannt, dass in diesem Zweig kein Wert fehlt.
  Jede Rechnung an einem Zwischenpunkt lässt spätere Ausfälle zu.
- `mask_*` addiert die möglichen Klassen. 1 erlaubt eine Senkung,
  2 eine Erhöhung, 4 unverändert. Eine einzelne Klasse steht
  bereits fest. Die letzten beiden Bits der Richtungsmöglichkeit
  entsprechen den ursprünglichen Masken in TA‑09b. Die Zahl
  im Feldnamen ist der Vorlauf in Minuten.
- `certain` ist der früheste Zeitpunkt in **Minuten vor dem
  Termin**, ab dem die endgültige Handlung sicher ist. Größer
  bedeutet früher. `direction` setzt bei tatsächlichen Änderungen
  nur voraus, dass die Gegenrichtung ausgeschlossen ist.
  Der erste Wert kann den zweiten nicht übersteigen.
  Ein leeres Richtungsfeld steht für eine ausgebliebene Änderung.
- `event` stammt aus der Prüfung der vollständigen Tagesregel,
  `locked` ist die Sperre aufgrund einer vorherigen Änderung.
  Ein Termin ohne Änderung bei offener Sperre ist bei diesen
  vollständigen Messreihen frühestens zehn Minuten vorher sicher.
- Der Vorwärtslauf liest ausschließlich das bekannte Präfix.
  Der Gegenlauf entfernt die Werte rückwärts und prüft je
  erreichbarer Gesamtzahl gültiger Messungen, welche Quoten
  noch erfüllt werden können. Eine nachträgliche Richtungsangabe
  dient niemals als Eingabe für den Vorwärtslauf.

## Ergebnisse lesen

- `Analysis/*-deadlines.csv` zählt notwendige Angebote und
  Änderungen je Vorlauf. `empty` sind Angebote ohne Änderung.
  `certain` zählt die zum jeweiligen Vorlauf bereits
  unumgänglichen Änderungen. `conditional` zählt tatsächliche
  Änderungen mit schon ausgeschlossener Gegenrichtung.
- `*-times.csv` gibt die Häufigkeit jeder beobachteten
  Kombination aus Zeitpunkt, Richtung und Bedingung an. Für
  unveränderte Profile unterscheiden wir Sperre und offene
  Entscheidung. `all` umfasst die fünf Szenarien einschließlich
  der teilweise identischen ersten Tage.
- `*-pairs.csv` gibt bei zehn Minuten je Fall den
  [vorab vereinbarten](CERTAINTY.md) Vergleich wieder.
  `*-comparisons.csv` summiert dieselben Größen für alle neun
  Vorläufe. `totalDelta = timingDelta + sameRuleDelta` gilt pro
  Fall und Gruppe. Ein negativer Wert bedeutet weniger Angebote.
  `reference` zählt die Angebote unter der gleichen Auswahl auf
  der Referenz. `fewer` zählt Fälle mit weniger Angeboten,
  `fewerEdits` jene mit weniger Profiländerungen,
  `both` die Schnittmenge. `withCGM` und `withGuard` ergänzen
  aufeinander aufbauend die Glukose- und Rettungskriterien.
  Nur die täglichen Zweige werden verglichen. Das ist enger
  als der Vergleich beider Profilregeln in TA‑15.
