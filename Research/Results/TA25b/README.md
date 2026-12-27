# TA‑25b · Bleibt der zusätzliche Vorteil bei anderen Tagesregeln?

[Vorab festgelegte Rückfrage](../../Study/STABLE_BOUNDS.md) ·
[Tagesregeln und offene Fortsetzungen](../TA23/README.md) ·
[Dreiervergleich mit und ohne Nachlernen](../TA25/README.md)

Eine Gruppe kann bei verändertem Bedarf weniger Profiländerungen
als Trio aufweisen und diesen Vorsprung schon bei konstantem Bedarf
haben. Wir prüfen, wie sich diese Unterscheidung bei 81 nah
benachbarten Tagesregeln verhält. Gezählt werden modellierte
Änderungen über sechs Tage. Die Zahl der Prüftermine ist fest.
Die Wirkung veränderter Regeln auf die Glukose wird hier nicht
geschätzt.

## Leseschlüssel

| Bedingung | Wann ist sie für eine Regel gesichert? |
|---|---|
| Direkt | Der experimentelle Regler benötigt bei Mehr- **und** Minderbedarf weniger Änderungen als die Referenz. |
| Zusätzlich | In beiden Richtungen ist der Abstand zur Referenz günstiger als bei konstantem Bedarf. |
| Gemeinsam | Beide Bedingungen gelten für dieselbe Regel. |

Die ungünstigere Richtung zählt erst **nach** dem Summieren der
zugehörigen Einzelfälle. Bei den vorübergehenden Verläufen ändert
sich der Bedarf für einen Tag. Betrachtet werden weiterhin sechs
Tage. Mögliche Folgen einer abweichenden Entscheidung begrenzen
wir wie in TA‑23. Ein offener Fall ist weder Nachweis noch
Ausschluss eines Vorteils. Eine gesicherte Null erfüllt keine
der strikten Einsparbedingungen. Die 81 Regeln sind voneinander
abhängig.

## Reproduktion

```bash
export OPENBLAS_NUM_THREADS=1
python3 Research/Study/stable_report.py primary
python3 Research/Study/stable_report.py primary --reference logarithmic
python3 Research/Study/stable_report.py all
```

Der letzte Befehl setzt alle sieben Quelldatensätze mit acht
Gruppenvergleichen voraus. Alternativen für `primary` sind
`transfer`, `validation`, `coordination` und `offset`. Nur bei
`primary` dürfen zusätzlich `logarithmic` und `sigmoid` anstelle
von `trio` gewählt werden. Zum erstmaligen Schreiben eines
vollständigen Vergleichs `--write` anhängen. Vorhandene abweichende
Ergebnisse werden zurückgewiesen.

Der [Prüflauf](../../Study/stable_report.py) reproduziert TA‑23
aus den Messreihen und prüft die TA‑13-Eingänge unabhängig davon.
In jeder Version müssen die Einlaufgeschichte und die vorgesehenen
gemeinsamen Einflussgrößen stimmen. Zwischen den Verfahren sind
verschiedene Einlaufgeschichten erlaubt. Die Mengen der
Profil- und Startwertpaare sowie die äußeren Einflüsse müssen
übereinstimmen. Änderungen der Entscheidungen und Glukose sind
ausdrücklich zulässig.

- `groups` enthält beide Zeitfenster je Gruppe und Regel.
  `stable`, `up` und `down` beziehen sich jeweils auf den direkten
  Abstand zur Referenz. `up_extra` und `down_extra` ziehen den
  konstanten Abstand ab. `direct`, `extra` und `joint` sind die
  drei Bedingungen aus der Tabelle.
- `profiles` wiederholt diese Rechnung je Profil. Ein Startwert
  in TA‑11 steht jeweils für eine der beiden getrennten Startlagen.
- `summary` zählt gesicherte, offene und ausgeschlossene Erfolge.
  `exact_zero` ist Teil der Ausschlüsse. `unresolved_zero` zählt
  nicht entartete Intervalle, die null berühren oder enthalten.
  Die acht einzelnen Regelabweichungen und die Originalregel sind
  Teil des vollständigen Gitters.
- Die JSON-Datei dokumentiert Zuordnung, Umfang und Prüfsummen.
  Alle Zählungen der Regelvarianten betreffen dieselben
  ursprünglichen Modellversuche.
