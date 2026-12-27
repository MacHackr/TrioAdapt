# TA‑26 nachrechnen

[Festlegung](PROFILE_ASSIGNMENT.md) · [Tabellen](../Results/TA26/README.md)

Python 3.12 mit [Analyseumgebung](../requirements-audit.txt).
Projektstamm als Arbeitsverzeichnis. Ohne `--write` prüft das
Programm das Archiv bytegenau, ohne einen Versuch neu zu steuern.

```bash
OPENBLAS_NUM_THREADS=1 python3 -m unittest discover -s Research/Study -p 'test_assignment*.py'
OPENBLAS_NUM_THREADS=1 python3 Research/Study/assignment_report.py primary
OPENBLAS_NUM_THREADS=1 python3 Research/Study/assignment_report.py transfer
```

Der zweite Datenaufruf setzt alle Messungen der Übertragungsgruppe
voraus. In einer Arbeitskopie lassen sich die vier Ausgabedateien einer
Gruppe und ihre Prüfsummen mit `--write` neu erzeugen. `all`
verlangt beide vollständigen Gruppen.

- [Eingabe](assignment_records.py) prüft 45 Größen je Startwert,
  Profil und Verfahren. Der Anteil ist vor der Zählung ein Vielfaches
  eines einzelnen Messpunkts. Doppelte Kontrollen aus verschiedenen
  Untersuchungen müssen dieselbe Prüfsumme, identische äußere Vorgaben
  und dieselben Ergebnisse haben. Alle 315 Differenzen der sieben
  einheitlichen Verfahren werden gegen die unabhängig erzeugten
  Vergleichstabellen geprüft, 98 davon zusätzlich gegen die
  Hauptbedingungen samt Richtung.
- [Aufzählung](assignment_space.py) bildet die 4.096 vollständigen
  Zuordnungen je Profilhälfte einschließlich der Ausgangsoption. Jede
  Paarung der Hälften wird einmal ausgewertet. Für die Zählung sind
  Zielzeitverluste positiv orientiert. Pro Hälfte bleibt zusätzlich
  erhalten, ob jedes Profil die zwölf Zeitbedingungen erfüllt. Das
  Verfahren prüft schärfere Kriterien nur für die Kandidaten, die alle
  Hauptbedingungen erfüllen. Die Tabellen variieren nicht mit der
  internen Blockgröße. Die kleineren Gegenproben zählen vollständig
  mit Python-Ganzzahlen.
- [Ausgabe](assignment_report.py) dreht die Orientierung für die
  Veröffentlichung zurück. Die 45 Felder ab `up_fixed_tir` sind
  immer **gewähltes Verfahren minus Trio** in ganzen Schritten bzw.
  Ereignissen. Für Minuten die Schrittzahl mit fünf multiplizieren.
  Für die mittlere Minutendifferenz zusätzlich durch `pairs` teilen.
  Die 45 Größen bestehen aus zwölf Sensor- und zwölf Modellzeiten,
  vier Rettungszahlen, zwei Änderungszahlen, einer Änderungszahl bei
  konstanter Vorgabe, zwölf Sensorzeiten am Folgetag kurzer Wechsel
  und deren zwei Änderungszahlen über die sechs Tage.

## Spalten

- `*-counts.csv` zählt pro k neu zugeordneten Profilen alle
  Möglichkeiten, die zwölf Zeitbedingungen allein (`sensor`), die
  beiden Änderungseinsparungen allein (`fewer`), beides gemeinsam
  (`main`) und jeweils `main` plus die einzelne Zusatzprüfung.
  `main_all` verlangt alle zugleich. Die letzten zwei Spalten zeigen
  die besten erreichbaren Zahlen unter der jeweiligen Bedingung.
  Ein leeres Feld bedeutet, dass es keine solche Zuordnung gibt.
- `*-held.csv` enthält pro Auswahlregel, zurückgehaltenem Startwert
  und Profil eine Wahl und deren **Prüfwerte**. `profile` entscheidet
  je Profil, `uniform` für die Gruppe. Der Zusatz `_or_trio` erlaubt
  das Original als achte Möglichkeit. Die Zuordnung gilt für alle
  Szenarien und Profilweisen eines Prüfstarts.
- `*-folds.csv` summiert die acht Profile, `held=all` alle einzeln
  zurückgehaltenen Starts. Die Anzahl erfüllter Zeit- und
  Änderungskriterien steht vor den Gesamturteilen. Die vier
  Zusatzprüfungen stehen hier unabhängig von der Hauptbedingung,
  `strict` verlangt die Hauptbedingung und alle vier Zusatzprüfungen.
  Für `all` kann die Wahl zwischen den Startwerten wechseln.
- `*-variation.csv` gibt je Regel und Profil an, wie viele verschiedene
  Verfahren über die Aufteilungen gewählt wurden und wie viele
  Rückgriffe auf das Original vorkamen. `changed` erfasst mindestens
  einen Wechsel.
- `*.json` nennt die Eingaben, die 14er-Ergebnisse der sieben
  Einzelverfahren, die Größe der Aufzählung und die Ausgabeprüfsummen.
