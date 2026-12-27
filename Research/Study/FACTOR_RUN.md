# TA‑16 nachrechnen

[Auswertungsplan](FACTOR_BOUNDS.md) · [Tabellen](../Results/TA16)

Die Berechnung benötigt nur das Repository mit vollständigen
Falltabellen und [TA‑13](PAIRED_TIME.md) für die entsprechende Stufe
der regulären Gruppen. Für `stress` gibt es keine TA‑13-Zwillinge.
Ein fixer Einlaufmedian wird bei den Belastungsversuchen nicht
über verschiedene Szenarien vorausgesetzt.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -m unittest discover -s Research/Study -p 'test_factor_bounds.py'
groups=(primary transfer validation coordination offset stress)
python3 Research/Study/factor_analysis.py "${groups[@]}"
python3 Research/Study/factor_verify.py "${groups[@]}"
```

Der Zusatz `--write` am ersten der beiden Programme ist nur zum
erstmaligen Erzeugen fehlender Ergebnisse nötig. Bestehende
Ergebnisse werden auf Übereinstimmung geprüft. Für die spätere
Stufe je vollständiger Originalgruppe beide Programme mit
`--trio` ausführen, beispielsweise für die Hauptgruppe.

```bash
python3 Research/Study/factor_analysis.py primary --trio
python3 Research/Study/factor_verify.py primary --trio
```

Ein `*-signals.csv` enthält die einzelne Reaktion, den erreichbaren
Extremquotienten und den Zielquotienten der Auswertung. Der Takt
der Reaktion zählt ab Beginn der Auswertung in Fünfminutenschritten.
In `*-groups.csv` summieren sich `excluded`, `hits`, `later` und
`open_without_hit` zum vollständigen Nenner. `later` sind Treffer,
die erst nach der betreffenden Zeitgrenze, aber noch während der
aktiven Störung auftreten. Beide Zeilen behalten die vorgegebenen
Bezeichnungen `by24` und `by_end`. Für einen Puls von sechs Stunden
beschreiben sie denselben Zeitpunkt.

Die statischen Grenzen stehen in `factor_bounds.py`. Der zweite
Prüfer verwendet zusätzlich einen konstanten Verlauf auf dem
jeweils günstigsten Extremwert. Diesen wertet die unveränderte
ursprüngliche Zeitmessung aus. Ein möglicher Treffer muss mit
diesem künstlichen Testverlauf exakt nach dem ersten vollständigen
Fenster auftreten. Die Probe ändert weder Simulationsverläufe noch
Messwerttabellen. Für die regulären Gruppen werden die unveränderten
Ereignisse und Einlaufzeilen gegen TA‑13 und die Takte für festes
Profil gegen `prior_response` abgeglichen.

Die `*-contrasts.csv` enthält die Zahl der Paare, bei denen beide
Skalen den verlangten Ausschlag zulassen (`both`). Die
`*_part_pp`-Spalten verwenden den Gesamtnenner und bilden zusammen
`difference_pp` bis auf etwaige Darstellungseffekte. Die ganzzahlige
Identität wird vor jeder Division geprüft. Die letzten beiden
Spalten enthalten Anteile unter der Bedingung zweier offener
Grenzen. Leere bedingte Anteile sind keine Nulltreffer.
