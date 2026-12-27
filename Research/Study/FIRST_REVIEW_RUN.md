# TA‑20 · Ausführung und Nachvollzug

[Festlegung](FIRST_REVIEW.md) · [Berechnung](first_review.py) ·
[Zusammenführung](first_review_report.py)

Aus einem vollständigen Checkout mit Python und NumPy wie bei TA‑12.
Es werden weder ein Swift-Build noch unveröffentlichte Rohdaten
benötigt. Der Aufruf ohne `--write` prüft alle Ergebnisbytes.
Nur vollständige Originalgruppen mit nachgerechneten Zählern
verwenden. Vor Abschluss einzelner Gruppen deren Namen beim
zweiten Berichtsaufruf weglassen.

```bash
export OPENBLAS_NUM_THREADS=1
(cd Research/Study && python3 -m unittest test_first_review test_first_review_report)
python3 Research/Study/first_review_report.py primary transfer validation coordination offset --target own
python3 Research/Study/first_review_report.py primary transfer validation coordination offset --target trio
```

Der erste Aufruf je Gruppe und Ziel in einer leeren Ausgabe
benötigt `--write`. Eine abweichende vorhandene Datei wird nicht
überschrieben. Archivierte Swift-Quellen und die Auswahl von
TA‑10b werden bei der Prüfung der Termine benötigt.

## Rechenschritte

1. Die Eingangslisten, Prüfsummen, Zähler und Endpunkte anhand
   von [TA‑12](schedule_analysis.py) kontrollieren. Für jedes
   Verfahren und jeden Versuch alle 32 Pläne aus den gespeicherten
   Klassen rekonstruieren.
2. Getrennt davon die [Zeitnachweise](paired_evidence.py) aus
   TA‑13 prüfen. Die Ausgangswerte für das feste und das täglich
   geprüfte Profil müssen jeweils denselben beiden Reizfolgen und
   vollständigen Verlaufsdateien zugeordnet sein. Die beiden
   Verläufe eines Paares teilen die drei Tage bis zum Ende der
   kurzen Störung. Zwei davon sind Einlauftage.
3. Je Welt und Zielfrage einen Kostenvektor bilden. An Position
   m steht die Zahl der **tatsächlich ausgeführten** Änderungen
   dieses Plans. Positionen 0–31, links mit 0 beginnend. Ein
   Bindestrich bedeutet, dass mindestens ein Glukose- oder
   Rettungskriterium dieser Sicht verletzt ist. In einer
   Tabellenkalkulation `longCosts` und `shortCosts` als Text öffnen.
4. Über gerade und ungerade Masken getrennt minimieren. Die
   gemeinsame Erstentscheidung ergibt sich aus der besseren
   zulässigen Kombination. Der gemeinsame Gesamtplan verwendet
   nur die Diagonale. Ein zweiter Algorithmus zählt für jede
   Ergebniszeile alle 1.024 Paare unmittelbar durch. Er muss die
   Anzahl zulässiger Kombinationen, die beidseits strikten
   Verringerungen, die minimale Summe sowie beide Zeugen
   reproduzieren. Auch ein leerer Lösungsraum muss übereinstimmen.

## Spalten

Die Dateien enden auf `-pairs.csv` für Eingänge und Zeugen,
`-groups.csv` für Gruppen und `.json` für das jeweilige Protokoll.
Die Rohzeilen richten sich nach dem Profil, der Reizfolge und
Richtung, zusätzlich nach Regler, Ziel und Umfang der Prüfung.
Die Ausgangszustände 9301 und 9302 in TA‑11 werden einzeln und
einmal gemeinsam ausgewertet.

| Feld oder Präfix | Bedeutung |
|---|---|
| `goal`, `lens` | Zielsystem (`own`, `trio`) und Umfang (`sensor`, `guarded`, `daily`) |
| `common`, `fixed`, `standard` | Prüfsumme der gemeinsamen Geschichte und der jeweiligen Entscheidung an der Rückkehrgrenze |
| `firstAction` | Potenzielles Ereignis an der ersten Grenze aus TA‑12, `+` und `d` für Änderungsanlässe, `s` für keinen Eingriff |
| `long`, `short` | Dauerhafter und eintägiger Wechsel, jeweils mit eigenem Ziel und eigenen Mindestkosten |
| `known` | Keine Bindung zwischen den Plänen |
| `skip`, `offer` | Die erste Prüfung in beiden Welten auslassen bzw. anbieten |
| `first` | Beliebige, aber in beiden Welten gleiche erste Wahl |
| `calendar` | An allen fünf Terminen derselbe Plan |
| `Plans`, `FewerPlans` | Zulässige Paare von Plänen und solche mit strikt weniger Änderungen in beiden Welten |
| `Min`, `Long`, `Short` | Minimale Summe, zwei Zeugen als ganze Masken. Leere Felder bei fehlender Lösung |
| `Reach`, `Fewer` | Zahl der Störungspaare mit mindestens einer zulässigen bzw. beidseits entlastenden Lösung |
| `zeroTarget` | Mindestens eine Zielwelt hat bereits null Änderungen |
| `Unreachable`, `Incompatible` | Mindestens eine Einzelwelt unerreichbar bzw. erst durch die gemeinsame Festlegung ausgeschlossen |
| `Extra`, `Attained` | Mehr Änderungen nötig bzw. beide Einzelminima zusammen möglich |
| `Additional` | Summe zusätzlicher Änderungen nur bei erreichbaren gemeinsamen Lösungen, leer bei keinem solchen Paar |

Die Tabelle dient dem Nachvollzug einer Schranke. Weder die
Bitmuster noch die retrospektiven Kosten gehen in einen Regler
ein. Die Belastung realer Menschen wurde nicht gemessen.
