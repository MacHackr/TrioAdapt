# TA‑27 · Bleibt der erste Ausschlag bestehen?

**Ergänzende Beschreibung nach Einsicht in die bisherigen Ergebnisse.**
Dieser Plan wird vor Berechnung der neuen Zahlen festgeschrieben.
Die [ursprünglichen Kriterien](../PROTOCOL.md) bleiben unverändert.
Keine weitere Wahl von Regler, Schwelle oder Profil. Keine neuen
Simulationen. Untersucht wird ausschließlich ein internes Signal.
Auch ein dauerhaftes Signal kann falsch oder für die Glukose ungünstig sein.

## Warum noch eine Uhr?

Die erste Reaktion aus TA‑01 liegt nach dem ersten passenden
Sechsstundenfenster vor. Ein anschließendes Unterschreiten der
Schwelle ändert diesen Zeitpunkt nicht. Die [Annäherung in TA‑13](PAIRED_TIME.md)
verwendet dagegen die Glukose des ungestörten Vergleichsverlaufs.
Hier bleibt die Messgröße der interne Faktor relativ zu seinem
eigenen Ausgangswert. Wir fragen, ob nach einem Tag auch spätere
Fenster durchgehend dasselbe Kriterium erfüllen. Das ist strenger
als eine schnelle erste Reaktion und keine notwendige Eigenschaft
einer guten Regelung.

## Daten und feste Definitionen

Ausschließlich die ersten Verfahren `adapt` und `trio` in den
Modellfamilien der Hauptgruppe und des Übertragungsversuchs mit
festem Profil. Beide Gruppen enthalten acht synthetische Profile,
mit vier bzw. zwei Startwerten. Je Paar alle fünf Szenarien,
einschließlich der unveränderten Kontrolle. Immer getrennte
Gruppenergebnisse. Die Fünfminutenwerte stammen aus den
[beiden geprüften Zeitreihen von TA‑24](CLOCK_OVERLAP_RUN.md).
Jede Teilreihe muss ihren ursprünglichen Zeitmesser reproduzieren.
Stimmt die gemeinsame Vorgeschichte über die Subtypen einer Richtung
nicht, ist die fragliche Gegenprobe zu verwerfen und der Grund zu klären.

Ausgangswert ist der Median der letzten 24 Stunden vor der Störung.
Genau wie in TA‑01 ist der Mindestanteil 58 von 72 Abtastungen in
einem vollständig abgeschlossenen Sechsstundenfenster. Eine Uhrzeit
bezeichnet dessen rechtes Ende. Das erste Ende ist Stunde sechs,
danach folgt alle fünf Minuten ein neues. Die Bedingungen lauten

- Anstieg mindestens 1,125 des Ausgangswerts,
- Rückgang höchstens 0,875 des Ausgangswerts,
- Rückkehr nach Impulsende höchstens 0,10 Abstand zum Verhältnis eins
  mit derselben numerischen Toleranz wie in `metrics.timing`.

Die feste Störung umfasst 144 Stunden. Die kurzen Störungen dauern
24 Stunden, danach folgt eine eigene Uhr für 120 Stunden. Diese
beginnt ohne übergreifendes Fenster. Die konstante Kontrolle zählt
wie in TA‑01 als Fehlreaktion, sobald ein Fenster in einer der
beiden Richtungen die Schwelle trifft.

## Auswertungen je Profil und Startwert

1. **Erster Treffer**. Bis 24 bzw. 48 Stunden mindestens ein gültiges
   Fenster. Ersten Treffer und Zeitpunkt des letzten Übergangs in
   dauerhafte Erfüllung sichern. Ist das Schlussfenster ungültig,
   bleibt der zweite Zeitpunkt offen. Bei fehlendem Treffer keine
   ergänzte Zeit.
2. **Halten**. Alle Fenster mit Enden von Stunde 24 bis einschließlich
   48 erfüllen die Schwelle. Zusätzlich alle Enden von 24 bis zum
   Ende sowie von 48 bis zum Ende. Die Fenster überlappen sich.
   Sie sind keine unabhängigen Versuche. Ein früher Rückfall vor
   der jeweiligen Frist schließt eine spätere stabile Phase nicht aus.
3. **Rückfall**. Mindestens ein ungültiges Fenster nach dem allerersten
   Treffer, auch wenn am Ende eine erneute Annäherung gelingt. Die
   Anzahl der Übergänge und der erste Verlust werden separat gesichert.
4. **Rückkehr**. Die Erholung nach Impulsende für alle Fälle berichten.
   Zusätzlich den Erfolg bei vorangegangenem Treffer während des
   Impulses und durchgehender Rückkehr ab Stunde 24 nach dem Ende
   zählen. Nenner bleibt die gesamte Gruppe. Eine fehlende erste
   Reaktion darf dabei nicht als erfolgreiche Umkehr erscheinen.
5. **Verlässlichkeit über dieselben Störungsfälle**. Je Verfahren
   die Schnittmengen beider anhaltender Richtungen, beider kurzen
   Richtungen sowie der unauffälligen Kontrolle ausweisen. Als
   zusätzliche Perspektive die Schnittmenge der durchgehend
   erfüllten Signale bei langen Störungen mit den sechs gemeinsamen
   Glukosekriterien und der Änderungseinsparung aus [TA‑15](JOINT_CASES.md)
   für den ersten Entwurf angeben. Keine nachträgliche Umdeutung
   der primären 14 Bedingungen.

Bei den anhaltenden Störungen auch die Teilgruppe mit für beide
Verfahren erreichbarer Skala aus [TA‑16](FACTOR_BOUNDS.md) getrennt
je Richtung zeigen. Keine Auswahl nach dem tatsächlichen Treffer.
Die Paare teilen sich Stimuli. Die zusammengehörenden vier bzw. zwei
Startwerte eines Profils liefern keine unabhängigen Replikate.
