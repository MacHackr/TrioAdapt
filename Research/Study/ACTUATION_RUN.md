# TA‑17 reproduzieren

Zuerst [Messplan](ACTUATION.md) und [TA‑13](PAIRED_TIME_RUN.md)
lesen. Die Quellkurven liegen im lokalen, nicht eingecheckten
Messordner. Die Auswertung ab den relativen Tageswerten benötigt
nur die gesicherten Tabellen im Repository. Ohne `--write`
findet kein Anlegen oder Ersetzen eines Ergebnisdokuments statt.

## Aus dem Repository

Im Stammverzeichnis mit der Umgebung der übrigen Studien.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -m unittest discover -s Research/Study -p 'test_actuation*.py'
plans="primary transfer validation coordination offset"
python3 Research/Study/actuation_analysis.py $plans
python3 Research/Study/actuation_verify.py $plans
```

Eine Stufe wird erst nach Vollständigkeit des entsprechenden
TA‑13-Archivs geprüft. Für die spätere Originalreferenz bei
den letzten zwei Befehlen `--stage trio` ergänzen. Für die
dynamischen Alternativen nur `primary --stage dynamic`
übergeben. Die Stufen `trio` und `dynamic` setzen auch die
fertigen Tageswerte der eigenen Verfahren voraus.

## Aus den vollständigen Quellarchiven

Für jede Stufe gelten die ursprünglichen Archivorte aus
[TA‑13](PAIRED_TIME_RUN.md). Für eine neue Rechnung gelten diese drei Schritte.

```bash
python3 Research/Study/actuation_measure.py $plans --write
python3 Research/Study/actuation_analysis.py $plans --write
python3 Research/Study/actuation_verify.py $plans --raw
```

Die erste Methode prüft je Fünfminutentakt und summiert auf
ganzzahligem Raster. Die zweite Methode liest die durch SHA‑256
belegten Originalbytes unabhängig davon nochmals und rundet erst
die Tageswerte. Die Primärprüfung lehnt nicht unterstützte Raten,
Mikroabgaben, Mahlzeitenanteile, fehlende Tage und unplausible
Summen ab. Die gesonderte Kontrolle berechnet zusätzlich die
Häufigkeiten, Quoten und Fallpaare von den gesicherten relativen
Werten an nochmals. Sie liest dafür kein anderes `actuation_*.py`
als Python-Modul ein. Die bereits geprüften Eingänge und die
Vergleichsliste kommen in beiden Fällen aus TA‑13.

## Dateien unter Results/TA17

- `Measurements/` enthält je Plan und Stufe die drei gekürzten
  ganzzahligen Differenzen `rate`, `micro`, `meal` und
  `denominator`. Durch diesen positiven gemeinsamen Nenner
  teilen, um relative Beiträge zu erhalten. Nur die Summe
  entspricht der Änderung des gesamten Tages. Die zugehörige
  JSON-Datei bindet Quellversionen, Archiv und Inhalt.
- `Analysis/*-daily.csv` enthält pro Kalendertag die mittleren
  Prozentwerte, die Fallzahlen mit Treffer, entgegengesetztem
  Vorzeichen oder gegenläufigen Komponenten und die summierten
  CGM-Zählwerte aus der Störung und der Kontrolle. Für Anteile
  den jeweiligen CGM-Zähler durch `288 × n` teilen. Rettungen
  sind Ereignisse. Eine leere Zelle ist nicht definiert.
- `*-summary.csv` und `*-profiles.csv` enthalten Zählungen je
  Gruppe und Profil. `initial_` bezeichnet Tag 1. Die Spalten
  `f…a…g…` sind gemeinsame Fälle für Faktor, Tagesmenge und
  CGM. 1 bezeichnet den erfüllten Test, 0 den verfehlten.
  Bei Pulsen betreffen diese drei Merkmale die ersten 24 Stunden
  **nach** dem Puls. Der Name `after_hit_` beschränkt bei Pulsen
  auf die Fälle mit Mengenausschlag am ersten Tag. Der Nenner
  dieses Teilkollektivs ist `initial_amount`. Die Zeitpunkte
  `*_median_complete` gelten nur für die entsprechende Anzahl
  mit beobachtetem Treffer. Offene Fälle separat ausweisen.
- In `*-effects.csv` und `*-contributions.csv` stehen die
  Differenzen **Verfahren minus Vergleich** jeweils in
  Prozentpunkten. Bei den Komponenten bedeutet das die
  Differenz der relativen Anteile bezogen auf die jeweils
  eigene ungestörte Kontrolle. Bei den Zählungen ist es die
  Differenz der Häufigkeiten pro Fall. Keine Gewichtung
  nach Tagesmenge, keine klinische Deutung dieser Differenzen.
- `Analysis/*.json` enthält die Zuordnung der Verfahren, den
  Fingerabdruck der verwendeten Programme und die
  Prüfsummen aller zugehörigen Tabellen.
