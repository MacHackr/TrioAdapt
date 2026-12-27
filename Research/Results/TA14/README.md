# TA‑14 · Eine einzige mögliche Änderung auslassen

[Versuchsplan](../../Study/DEFERRAL.md) ·
[Programme und Prüfschritte](../../Study/DEFERRAL_RUN.md)

Die simulierte Tagesprüfung kann auch dann eine Erhöhung
erwägen, wenn zwei Messungen vor der Tagesgrenze noch fehlen.
Bei der **ersten geeigneten Gelegenheit** prüfen wir, was ein
einmaliger Aufschub verändert. Beide Modellwelten erhalten ab
dann ihre eigenen Messwerte. Spätere Änderungen, niedrige
Glukosezeiten und die modellierte Rettungsregel zählen mit.

Ein ausgelassener Termin ist keine eingesparte Profiländerung.
Auch eine zunächst vermiedene Erhöhung kann an einem späteren
Tag erfolgen. Der Versuch bildet keine persönlichen Entscheidungen
oder tatsächlichen Arbeitszeiten ab. Es wird keine Therapie
verändert und keine Erinnerung für reale Nutzer unterdrückt.

## Programmprüfung

[48 Modellaufgaben](Measurements/pilot.json) mit je drei
Verfahren und zwei bisher nicht gewichteten Entscheidungen,
insgesamt [288 vollständige Verläufe](Measurements/pilot.csv).
Die [Eingangs- und Ausgabeprüfsummen](Measurements/pilot-links.csv)
verknüpfen die 144 Paare mit der unabhängigen Kontrolle. Die
Programmprobe gehört zu keiner der späteren Ergebnisgruppen.

## Trainingsmessung

[768 Aufgaben](Measurements/fit.json) aus sechs Entwicklungsprofilen
mit je 128 Startwerten. Je Aufgabe drei Regler und zwei Abläufe
ergeben [4.608 Verläufe](Measurements/fit.csv) und
[2.304 geprüfte Paare](Measurements/fit-links.csv). Ein Paar teilt
sich den äußeren Verlauf. Es ist kein zusätzliches unabhängiges Profil.

Die erste geeignete Gelegenheit trat in **373 von 2.304 Paaren** auf.
An den vier möglichen Tagesgrenzen waren es 246, 41, 53 und 33.
Von den 373 Gelegenheiten hätten 338 bei vollständiger Tagesmessung
tatsächlich eine Erhöhung ausgelöst. Diese Eigenschaft wird erst
nach der Terminentscheidung ausgewertet. Für die anderen 1.931
Paare ohne Gelegenheit wird kein Lernziel ergänzt.

| Modellfamilie | Paare | Geeignet | Davon mit tatsächlichem Anlass |
|---|---:|---:|---:|
| simglucose | 768 | 43 | 37 |
| Hovorka | 1.536 | 330 | 301 |

Die zweite Modellfamilie stellt 330 von 373 für das Lernen
verwertbaren Paaren. Modellfamilien und Regler werden nicht
nachträglich umgewichtet. Diese Asymmetrie und die geringe Zahl
künstlicher Profile begrenzen die Aussagekraft hinsichtlich neuer
Systeme. Für die Wirksamkeitsfrage zählt diese Reihe nicht.

## Reihe zur Wahl der Schwelle

Weitere [384 Aufgaben](Measurements/select.json) mit neuen
Startwerten 11128–11191. Die [2.304 Verläufe](Measurements/select.csv)
bilden [1.152 Paare](Measurements/select-links.csv) aus derselben
Programmversion. Sie gehen nicht in die Berechnung der Gewichte ein.

| Modellfamilie | Paare | Geeignet | Davon mit tatsächlichem Anlass |
|---|---:|---:|---:|
| simglucose | 384 | 21 | 15 |
| Hovorka | 768 | 157 | 135 |

In 178 von 1.152 Paaren gibt es die zulässige Gelegenheit.
113, 27, 25 und 13 davon entfallen auf die vier möglichen Tage.
In 28 der 178 Fälle entfiele auch bei einem Verzicht auf die
Prüfung keine tatsächlich anstehende Änderung. Die Auswahl der
Schwelle stützt sich auf die im Voraus festgelegten Folgen für
die Messungen und Änderungen.
