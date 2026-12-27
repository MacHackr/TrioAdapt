# TA‑23 wiederholen

Der [Plan](REVIEW_SENSITIVITY.md) trennt die Nachrechnung der
Tagesregel von den bereits geöffneten Vergleichsreihen. Alle
folgenden Befehle arbeiten mit eingecheckten Ergebnissen ab
Repositorywurzel. Sie benötigen dieselbe Python-Umgebung wie
[die anderen Auswertungen](README.md). Es wird keine neue
Insulinsimulation ausgeführt und kein Gerät angesprochen.

## Gegenproben

```bash
export OPENBLAS_NUM_THREADS=1
python3 Research/Study/review_checks.py calendars
python3 Research/Study/review_checks.py internal
python3 Research/Study/review_checks.py trio
```

Die letzte Zeile benötigt die vollständige Reihe
`TA01/settings-trio.csv`. Wenn alle Prüfberichte vorliegen,
fasst `review_checks.py all` die drei Befehle zusammen.
Einzelne Berichte lassen sich mit `--write` erstmals anlegen.
Jeder Befehl erzeugt seinen Bericht im Speicher erneut, einschließlich
der aus den Eingabedateien bestimmten Prüfsummen. Eine abweichende
Datei wird nie überschrieben.

[review_bounds.py](review_bounds.py) überprüft die sechs
Tagesbilanzen, die Zahl der abgegebenen Richtungen und die übrigen
Entscheidungen. Nur für diese historischen Prüfungen wird die
vollständige Messreihe unter ihrer **tatsächlich ausgeführten**
Regel betrachtet. Die Funktion `identify` erhält die verfügbaren
Ausgangsverläufe und prüft andere Regeln schrittweise.

[review_checks.py](review_checks.py) vergleicht das Ergebnis mit
vollständig berechneten Alternativen. Beim Kalendervergleich kommen
die Referenzmessungen für `identify` aus dem festen und dem täglichen
Versuch des jeweiligen Reglers. Nur für die anschließende Kontrolle
wird die zum Kalender gehörende [TA‑12-Klasse](NECESSITY.md)
ausgewertet. Sowohl die Richtungszeichen der fünf Termine als
auch die jeweils angebotenen, möglichen und tatsächlich genutzten
Änderungen werden anhand der Messzahlen überprüft. Beim Vergleich
der großzügigen und der strengen Tagesregel erhält `identify`
jeweils nur den **anderen** Verlauf. Als `target` steht die
zu überprüfende Regel oder der Kalender als ganze Zahl 0 bis 31.
Das niederwertigste Bit bezeichnet die erste Tagesgrenze.

Die Tabellen der Gegenproben enthalten für jede Gruppe die Anzahl
`n`, die Zahl lückenlos bekannter Verläufe `complete` und die Zahl
exakt bestimmbarer Eingriffszahlen `count_exact`. `identified_days`
und `identified_decisions` summieren die mit dem tatsächlichen Lauf
abgeglichenen Tage und Entscheidungen. Ein vollständiger Verlauf
enthält sechs Tage, aber nur fünf Entscheidungen. Bei einem Abbruch
sind beide Zahlen gleich. Die letzten drei Spalten geben die Summe
der Untergrenzen, die tatsächlich beobachtete Summe und die Summe
der Obergrenzen an. Auch **jeder einzelne** Vergleich muss seine
Grenzen einhalten. Bei einem Fehler bricht das Programm ab.

## Paarweiser Vergleich

```bash
export OPENBLAS_NUM_THREADS=1
python3 Research/Study/review_sensitivity.py primary
python3 Research/Study/review_sensitivity.py validation
python3 Research/Study/review_sensitivity.py coordination
python3 Research/Study/review_sensitivity.py transfer
python3 Research/Study/review_sensitivity.py offset
python3 Research/Study/review_sensitivity.py primary --reference logarithmic
python3 Research/Study/review_sensitivity.py primary --reference sigmoid
```

Der Befehl [review_sensitivity.py](review_sensitivity.py) prüft
jeweils eine vollständige Paarung. Alle gemeinsam lassen sich mit
`review_sensitivity.py all` abgleichen. Auch hier ist `--write`
nur für die erstmalige Ausgabe einzelner Vergleiche vorgesehen.
Es werden ausschließlich vollständige Eingabereihen gelesen.
Die vier Quellen pro Einzelvergleich sind im jeweiligen Eingabepaar
über Profil, Startwert, Szenario, Prüfregel und Verfahren eindeutig
bestimmt. Gleiche äußere Einflüsse sind Pflicht.

- `rule` enthält die vier Anzahlen L, V, H, maximal zulässiges L in
  dieser Reihenfolge. `12_3_73_2` ist die unveränderte Tagesregel.
  `shifts` ist die Anzahl verschobener Grenzen. Der Wert 1 kennzeichnet
  genau die acht einzeln veränderten Grenzen.
- `cases` enthält die nachgewiesenen Präfixe der Entscheidungen.
  `U` und `D` bezeichnen eine ausgeführte Auf- und Abwärtsänderung.
  Ein Punkt steht für keine Änderung. Ein kürzerer Eintrag hat
  eine unbekannte Fortsetzung. `first_change` ist die Nummer der
  ersten gegenüber der täglichen Ausgangsregel abweichenden
  Entscheidung oder 0 bei identischer Folge. `complete` erfordert
  auch die beobachtete letzte Tagesbilanz nach dieser Entscheidung.
- `groups` summiert für jedes Szenario die beiden Seiten und die
  Differenzen. `changed` zählt abweichende Aktionsfolgen,
  `count_exact` die exakten Änderungszahlen und `both_complete`
  die vollständig belegten Verlaufspaare. Der feste Verlauf kann
  auch nach einer Abweichung noch alle Beobachtungen liefern.
- `joint` verbindet beide dauerhaften Richtungen für genau dieselbe
  Regel. Der Vorteil ist entweder garantiert (`guaranteed`), für
  mindestens eine Richtung ausgeschlossen (`excluded`) oder
  mit diesen Beobachtungen unbestimmt (`undetermined`). Beide
  versetzten Startprofile bleiben immer getrennt.

Die sieben Vergleiche umfassen zusammen 680 Paarungen bei fünf
Szenarien und je 81 Regeln. Die 160 Paarungen für den ersten Entwurf
in der Hauptgruppe erscheinen mit drei verschiedenen Gegenarmen.
Daraus entstehen keine zusätzlichen unabhängigen Profile.
