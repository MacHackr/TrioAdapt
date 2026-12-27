# Wie robust ist die geringere Zahl von Änderungen?

Die [Hauptauswertung](../Analysis/README.md) zählt Änderungen
durch eine synthetische Tagesregel. Hier geht es um die Frage,
wie weit die vorhandenen Daten auch für eine leicht veränderte
Regel tragen. Alle 81 Varianten gelten immer für beide Regler.
Auf die bekannte Glukose darf nur zurückgegriffen werden, solange
die tatsächlich ausgeführten Änderungen zusammenpassen.

**Was die Grenzen bedeuten.** Eine Differenz von −3 bis −1
garantiert mindestens eine eingesparte Änderung unter den
Modellannahmen. Bei −3 bis 0 bleibt der Vorteil offen. Bei 0 bis
+1 lässt sich eine Einsparung ausschließen. Diese Grenzen betreffen
nur die Zahl der Änderungen. Sie liefern keine Ziel- oder
Niedrigzeiten für unbekannte weitere Verläufe und keine Prognose
für die Arbeitslast von Menschen.

[Fragestellung und Regeln](../../Study/REVIEW_SENSITIVITY.md) ·
[Nachrechnen](../../Study/REVIEW_SENSITIVITY_RUN.md) ·
[Kalenderstudie](../TA12/README.md)

## Kontrolle an vollständigen Versuchen

**Alternative Termine.** Jeder der 66.560 Fälle aus TA‑12
lag innerhalb der aus zwei Ausgangsverläufen abgeleiteten Grenzen.
Die Nachrechnung bestätigte zudem 322.530 Entscheidungen und
382.231 Tagesbilanzen bis zum jeweiligen Ende der bekannten
Vorgeschichte. In 59.701 Fällen war die gesamte Folge belegt,
in 63.768 die endgültige Anzahl der Änderungen. Die Summe lag
zwischen 16.859 und 19.651 bei 18.337 tatsächlich ausgeführten
Änderungen. Eingeschlossen sind auch die beiden Ausgangskalender.

**Andere Tagesregel.** Hier dient jeweils ein einziger kompletter
Lauf als Ausgangsverlauf. Ziel der Vorhersage ist die jeweils
andere tatsächlich simulierte Regel. Die strenge und die großzügige
Regel liegen weiter auseinander als die anschließend untersuchten
kleinen Verschiebungen.

| Regler und Ziel | Fälle | Verlauf vollständig | Anzahl exakt | Untergrenze | Beobachtet | Obergrenze |
|---|---:|---:|---:|---:|---:|---:|
| Erster Entwurf, streng | 32 | 26 | 27 | 6 | 10 | 15 |
| Erster Entwurf, großzügig | 32 | 26 | 26 | 0 | 0 | 11 |
| Ohne Lernen, streng | 32 | 18 | 21 | 14 | 19 | 32 |
| Ohne Lernen, großzügig | 32 | 18 | 19 | 0 | 6 | 24 |

Auch hier bestanden alle 128 Einzelkontrollen. Die 88 vollständigen
Folgen und die 93 exakten Anzahlen zeigen den Unterschied zwischen
beiden Fragen. Eine abweichende letzte Entscheidung kann weitere
Glukosewerte ändern, obwohl die Zahl der Änderungen feststeht.

[Kalender](check-calendars-groups.csv) ·
[Nachweis](check-calendars.json) ·
[Streng und großzügig](check-settings-internal-groups.csv) ·
[Nachweis](check-settings-internal.json)
