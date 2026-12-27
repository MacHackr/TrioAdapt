# TA‑12 · Wann war eine ausgelöste Änderung nötig?

Explorative Ergänzung vom 27. Dezember. Die ursprüngliche
[Entscheidungsregel](../PROTOCOL.md) bleibt bestehen. Für etliche
prädiktive Verfahren sind die Ergebnisse der festen und täglichen
Prüfung schon bekannt. Die vollständigen Referenzen, die Auswahl
von TA‑10b, die späteren Verläufe und die hier beschriebenen
Terminvarianten liegen zum Zeitpunkt dieser Festlegung noch nicht vor.
Es werden keine Schwellen oder Regler anhand dieser Auswertung gewählt.

## Eine enger prüfbare Frage

Wenn eine Modellregel auf die Messungen der letzten 24 Stunden
reagiert, kann sie einen vorübergehenden Effekt noch lange nach
dessen Ende beantworten. Sie kann auch einen nützlichen Eingriff
auslösen. Die **Häufigkeit** der Modellentscheidungen allein
unterscheidet beide Möglichkeiten nicht.

Daher in jeder künstlichen Welt bei unveränderten äußeren Reizen
und unverändertem automatischem Regler die Zahl der **tatsächlich
vollzogenen** manuellen Änderungen minimieren. Zugelassen ist
ausschließlich, eine Teilmenge der fünf bereits vorhandenen Termine
anzubieten. Keine Änderung der Beobachtungsfenster, der 48-Stunden-
Sperre, der Mess- und Rettungsregeln, der Betragsstufen oder der
Richtung einer ausgelösten Änderung. Jeder Lauf bleibt rückgekoppelt.
Kein Editieren bereits entstandener Glukoseverläufe.

Dazu vorher zwei verschiedene Zielvorgaben festlegen.

1. **Eigenes Tagesergebnis**. Erreicht der Regler mit weniger
   Eingriffen mindestens seine eigenen Glukoseergebnisse unter
   täglicher Prüfung? Das beantwortet eine Frage zur vermeidbaren
   Last innerhalb dieses Reglers. Ein schlechtes Tagesergebnis
   kann leicht zu erreichen sein. Diese Zahl allein ist deshalb
   kein Vergleich zwischen Reglern.
2. **Gemeinsames Trio-Ergebnis**. Erreicht er mindestens das
   Ergebnis des ursprünglichen Trio v1.1.0 mit fünf Prüfterminen
   auf genau dieser Reizfolge? Gleiche Zielvorgabe auch für die
   ursprüngliche Referenz selbst. So bleibt sichtbar, wo ein
   anderer Algorithmus trotz zusätzlicher Termine das Ziel verfehlt.

Es gibt kein klinisches Mindestziel in dieser Rechnung. Sie vergleicht
ausschließlich bereits definierte Simulationen. Wer die beste
Terminmenge nachträglich auswählt, kennt den gesamten Verlauf. Diese
Schranke lässt sich nicht als kausale Empfehlung in der App verwenden.
Die separate [TA‑09](NOTICE.md) prüft zeitlich verfügbare Informationen.

## Vergleich ohne Rundung

Für jede Paarung muss der linke Verlauf alle Bedingungen der
jeweiligen Auswertung gleichzeitig erfüllen. Kein Ausgleich zwischen
Personen, Richtungen, Stufen oder Zielbereichen.

| Kürzel | Zu erhaltende Eigenschaften des Zielverlaufs |
|---|---|
| `sensor` | über sechs Tage mindestens so viele CGM-Werte von 70 bis 180 mg/dl, höchstens so viele unter 70 und höchstens so viele unter 54 |
| `guarded` | zusätzlich dieselben drei Bedingungen für die unverrauschte Modellglukose und höchstens so viele Rettungen |
| `daily` | alle Bedingungen von `guarded` und zusätzlich jede der drei CGM-Bedingungen an jedem der sechs einzelnen Tage |

Die erste Reihe beantwortet die Frage zu den drei CGM-Bereichen.
Die beiden strengeren Gegenproben dienen der Einordnung. Kein
Verfahren darf fehlende Messungen als Entlastung werten. Alle hier
verwendeten Fälle haben täglich genau 288 erfasste Zeitpunkte.
Die primäre Messgröße der Modellglukose ist die bereits verwendete
Fünf-Minuten-Reihe. Ihre Taktminima werden nicht als zusätzliche
unabhängige Messungen gewertet.

## Teil A · Was bereits zwei Verläufe beweisen

Betrachte einen konkreten automatischen Regler und eine feste
äußere Reizfolge. Solange keine Profiländerung ausgeführt wurde,
sind alle beobachteten Größen die des festen Profils. Ein Termin
ohne Änderung hat keinen Einfluss auf die Zustandsübergänge.
Somit erzeugt **jeder** Plan mit null Änderungen dasselbe
Glukoseergebnis wie das feste Profil.

- Erreicht das feste Profil die Vorgabe, ist die minimale Zahl
  **exakt null**. Das gilt auch, wenn die Tagesregel häufiger
  eingegriffen hat.
- Verfehlt es die Vorgabe, ist mindestens eine Änderung nötig,
  sofern die Vorgabe überhaupt erreichbar ist. Erreicht die
  tägliche Variante die Vorgabe mit `k` Änderungen, liegt das
  Minimum zwischen 1 und `k`. Bei `k = 1` ist es eindeutig.
- Hat die tägliche Variante selbst keine Änderung ausgelöst,
  kann auch kein ausgelassener Termin einen ersten Eingriff
  ermöglichen. Verfehlen beide die gemeinsame Vorgabe, ist sie
  für diesen Regler mit den zugelassenen Plänen unerreichbar.
- Verfehlen beide Verläufe das Ziel und hat die Tagesregel
  etwas geändert, bleibt die Frage mit diesen beiden Verläufen
  **offen**. Das gilt auch, wenn der alternative Plan in
  anderen Fällen hilft.

Beim eigenen Tagesergebnis ist mindestens ein Plan immer zulässig.
Die Gesamtzahl erforderlicher Änderungen liegt zwischen den Summen
der Einzelgrenzen. Unter Berücksichtigung der festen Reizfolge
bezeichnet `k − Obergrenze` die sicher vermeidbare und
`k − Untergrenze` die maximal vermeidbare Zahl ausgelöster
Änderungen. Erreichbarkeit und Unklarheit bei der gemeinsamen
Vorgabe separat zählen. Für unvollständig begrenzte Gruppen keine
scheinbar vollständigen Summen oder Mittel angeben.

Bei beiden Vergleichen die absoluten Häufigkeiten sowie die
Glukoseunterschiede ohne Änderung gegenüber täglicher Prüfung
je Richtung und Aufgabe darstellen. Auch Fälle mit gleichem
Ergebnis, ausschließlich besseren Werten der festen oder der
täglichen Variante und gegenläufigen Änderungen zählen.

## Teil B · Alle 32 Terminpläne in den prädiktiven Modellen

Die fünf Entscheidungen, ob ein Termin überhaupt angeboten wird,
entsprechen fünf Bits. Bit 0 steht für Stunde 24, Bit 4 für
Stunde 120. `0` ist das feste Profil, `31` der tägliche Plan.
`10` hat genau die Termine der TA‑05-Prüfung bei 48 und 96 Stunden.
Die Eingriffsregel ist in allen Fällen die Standardregel.

Für die **prädiktiven** Verfahren alle 32 Pläne abdecken. Dies ist
eine nachträgliche Bestimmung des kleinsten Aufwands bei bekannter
Zukunft, keine neue lernbare Vorschrift. Sie ist absichtlich
großzügiger als jede Auswahl, die nur vergangene Daten sieht.
Alle Pläne werden durch den vollständigen Regler und die zugehörige
physiologische Simulation oder durch die folgende exakte
Gleichheit von Verläufen ausgewertet.

Nach einem Lauf für eine Maske `m` an jedem der fünf Termine
prüfen, ob ein Angebot auf diesem Verlauf tatsächlich zu einer
Änderung geführt hätte. Diese fünf möglichen Änderungen bilden
die Maske `p`. Die tatsächlich ausgeführten Änderungen haben
Maske `e = m & p`. Jede andere Terminmenge `n` mit
`n & p = e` erzeugt dieselben Ausgaben bis auf das Protokoll
wirkungsloser Termine.

**Begründung.** Beide Welten beginnen identisch. Bei gemeinsamem
bisherigem Zustand gilt für beide die gleiche hypothetische
Prüfentscheidung. Kann die Prüfung das Profil ändern, stimmen
die aktuellen Angebotsbits nach Voraussetzung überein. Sonst
bleiben die Profilstufe und der Sperrzeitpunkt bei beiden gleich.
Der Regler und das Modell erhalten somit dieselben Eingaben,
und die Induktion setzt sich zum nächsten Termin fort. Diese
Aussage gilt nur, solange der Regler das reine Terminangebot
und die spätere Auswahl nicht beobachtet. Ein eigenes Gedächtnis
für die Anzahl von Meldungen würde den Beweis ungültig machen.

- Alle Klassen müssen disjunkt sein und zusammen alle 32 Pläne
  enthalten. Die 48-Stunden-Sperre lässt höchstens 13 verschiedene
  Änderungsmuster ohne benachbarte Änderungen zu, einschließlich
  null. Einen Vertreter je Klasse unverkürzt berechnen.
- Die unabhängige Auswertung rekonstruiert jedes Mitglied anhand
  der fünf Vergangenheitsfenster und der unveränderten Regel.
  Die vollständigen Referenzbytes der Pläne 0 und 31 müssen mit
  den archivierten Versuchen übereinstimmen, für TA‑05 auch
  diejenigen des Plans 10, wo vorhanden.
- Vor der Auswertung mindestens für 003/4101/Abfall und
  101/8101/Anstieg die 32 Pläne in unabhängigen Läufen für
  alle sechs prädiktiven Verfahren der jeweiligen Gruppe prüfen.
  Keine Übernahme bei ungeklärter Abweichung. Stehen nicht alle
  Klassen zur Verfügung, bleibt Teil A eigenständig auswertbar.
- Für jede einzelne Zielvorgabe das Minimum unter allen geeigneten
  Plänen bestimmen. Gleichstände zuerst über die Zahl angebotener
  Termine und dann über die aufsteigende Maskenzahl auflösen.
  Die Zahl aller passenden Terminmengen und der verschiedenen
  Änderungsmuster separat nennen. Wenn kein Ablauf passt, wird
  kein fiktiver Ersatzwert für die Eingriffszahl eingesetzt.
- Die unveränderten Trio-Läufe verbleiben bei den nachweisbaren
  Grenzen aus Teil A. Keinen Zahlenvorteil durch Vergleich eines
  optimierten Minimums mit der bloßen Anzahl der Tagesänderungen
  einer Referenz behaupten. Gegen die **gemeinsame** Zielvorgabe
  darf ein geringerer Eingriffsbedarf in einem Paar nur bei
  Unterschreiten der unteren Grenze, ein größerer nur bei
  Überschreiten der oberen Grenze ausgewiesen werden. Genau
  erfüllte Gleichstände, offene Fälle und unerreichbare
  Zielvorgaben bleiben eigene Kategorien.

## Daten und Grenzen

Nur vollständige, gepaarte Daten für die fünf ursprünglichen
Szenarien verwenden. Keine Auswahl nach Auftreten eines Eingriffs.
Je nach Gruppe gibt es 4 oder 8 unabhängige Modelle. Mehrere
Startwerte, Aufgaben oder Terminmengen vergrößern diese Zahl nicht.

| Gruppe | Verläufe je Regler und Plan | Prädiktive Verfahren |
|---|---:|---|
| Hauptgruppe 003–010 | 160 | TA‑01 mit und ohne Lernen, TA‑04, TA‑07, TA‑10 mit und ohne Mahlzeitengedächtnis |
| Übertragung 101–108 | 80 | dieselben sechs |
| Prognoseprüfung 201–208 | 40 | dieselben sechs |
| Mahlzeitenprüfung 301–308 | 40 | TA‑04, TA‑07, beide TA‑10-Verfahren |
| Startabweichung 401–404 | 40 | alle sechs, zusammen und getrennt nach 9301 und 9302 |

Die unveränderte Trio-Referenz der jeweiligen Gruppe dient in
beiden Teilen als gemeinsames Ziel. Logarithmische und sigmoidale
Variante auf 003–010 zusätzlich in Teil A, jeweils auch gegen
das ursprüngliche Tagesergebnis. Keine neutrale Trio-Gruppe und
keine Hochrechnung von Teilsicherungen.

Primäre Darstellung dieses Zusatzversuchs sind absolute Zahlen
je Aufgabe und Anteil von Fällen, in denen null Änderungen genügen.
Die Bedingungen für die sechs Tage sind **pro Verlauf** strenger
als eine Bedingung für Gruppenmittel. Günstigere Intervalle dieses
Zusatzversuchs verändern keine frühere Entscheidung. Ein Versuch
über sechs Tage prüft weder längerfristige Belastung noch die
Notwendigkeit einer realen Therapieänderung.
