# Wenn ein Faktor die Messgrenze nicht erreichen kann

[Auswertungsplan](../../Study/FACTOR_BOUNDS.md) ·
[Nachrechnung und Spalten](../../Study/FACTOR_RUN.md) ·
[Andere Zeitmessung mit stabiler Gegenwelt](../TA13/README.md)

**Bei einem Teil der fehlenden Signale liegt die Messgrenze
außerhalb der Skala des Reglers.** Ob der Regler die Glukose
stabilisiert, ist davon unabhängig zu prüfen. Die Grenze ist keine
Vorgabe für eine Einstellung oder für eine Abgabe.

## Lernende Verfahren

Die beiden Prüfer bestätigen alle 3.536 gerichteten Einzelfälle
der sechs Auswertungsgruppen. Acht rechnerische Ausschlüsse betreffen
**ein einziges Modell**, 305 mit Startwert 9201. Es handelt sich
um zwei Verfahren, zwei Arten von Abfall
(dauerhaft oder 24 Stunden) und je zwei Eingriffsregeln. In allen
übrigen untersuchten Fällen lässt die jeweilige Skala den Ausschlag
zu. Das bedeutet nicht, dass er eintritt.

### Warum das Ergebnis für 305 offen bleibt

Der Zeitmesser verlangt für den Abfall einen relativen Faktor von
höchstens 0,875 in mindestens 58 von 72 aufeinanderfolgenden Takten.
Beide Verfahren können als kleinsten Faktor 0,65 ausgeben.

| Modell 305 mit fallendem Bedarf | Ausgangsmedian | Kleinster möglicher Quotient | Treffer möglich |
|---|---:|---:|---|
| Kombination | 0,74159 | 0,87649 | nein |
| Mahlzeitengedächtnis | 0,70244 | 0,92535 | nein |

Die Skala der Kombination verfehlt die Grenze nur knapp. Die
Berechnung rundet vor der Entscheidung nicht. Bei dauerhaftem
Abfall und festem Profil liegen die beiden Verfahren dennoch bei
87,96 und 92,30 % Zielzeit. Die Zeit unter 54 mg/dl beträgt
2,14 und 0,00 %. Dieselbe fehlende Erkennung kann also mit
deutlich unterschiedlichen Glukoseergebnissen verbunden sein.
In der App öffnet **Beispiel auswählen → Gedächtnis für Mahlzeiten**
diesen [Einzelfall](../TA07/coordination-combined-constant-current-memory.csv).

### Eine offene Grenze kann auch mit vielen verpassten Reaktionen einhergehen

In der Hauptgruppe ist der verlangte Ausschlag bei festem Profil
für alle 32 Fälle je Richtung und Verfahren auf der jeweiligen
Skala möglich. Ein Beispiel für einen 24-stündigen Anstieg
zeigt [die Einzeltabelle](primary-controllers-signals.csv).
Der erste Entwurf erreicht die Grenze innerhalb des Pulses
28-mal, die Kombination 19-mal und der Wechselfilter 2-mal.
Bei dauerhaftem Anstieg liegen die Zahlen bis zum sechsten Tag
bei 32, 31 und 32. Die Skala erklärt die ausbleibenden frühen
Signale des Wechselfilters hier nicht.

Die Auswertung verändert keinen Messwert und schließt keine
fehlende Reaktion aus dem Hauptvergleich aus. Die Tabellen mit
`controllers` belegen ausschließlich die Eigenschaften der
lernenden Verfahren. Kontraste mit Trio erfordern die vollständige
jeweilige Originalserie.
