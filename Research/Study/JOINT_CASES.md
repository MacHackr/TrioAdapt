# TA‑15 · Wie oft treten alle Vorteile im selben Fall auf?

**Explorative Ergänzung vom 27.12.2026.** Die Mittelwertentscheidung
aus [TA‑01](../PROTOCOL.md) bleibt unverändert. Die früheren
Reglervergleiche und Teile der Originalmessungen sind bereits
bekannt. Das Verfahren hier wird vor der ersten gemeinsamen
Fallauswertung und vor dem Abschluss der Originalgruppen festgehalten.
Keine neue Auswahl oder Kalibrierung eines Reglers.

## Anlass

Sieben gute Mittelwerte in einer Richtung sind mit völlig
verschiedenen Verteilungen vereinbar. Der Gewinn an Zielzeit kann
in anderen Modellprofilen auftreten als die Verringerung der
Profiländerungen. Ein weiterer Grund für einen fehlenden Vorteil
ist, dass der Vergleichsregler schon gar keine Änderung benötigt.
Diese Möglichkeiten müssen unterscheidbar bleiben.

## Material und Paarung

Wie in [TA‑13](PAIRED_TIME.md) gelten fünf getrennte Gruppen,
deren vollständige nominelle Falllisten und dieselben
Vergleichspaare aus `paired_contrasts.comparisons`. Das schließt
den Arm ohne Lernen als technischen Kontrollarm ein. Jeweils
gesondert ausweisen

- die bekannten Vergleiche der eigenen Regler,
- jeden dieser Regler gegen das ursprüngliche Trio mit Autosens,
- den ersten lernenden Regler gegen beide dynamischen Varianten
  von Trio, nur in der Hauptgruppe und erst bei Vollständigkeit
  beider dynamischer Referenzen.

Ein Fall ist **Profil × Startwert × Szenario**. Pro Fall gehören
die vier eigenen Rückkopplungen beider Regler mit festem und täglich
geprüftem Profil zusammen. Verlange überall dieselben äußeren Reize,
vollständige Glukosezeiten und dieselbe Sollzahl der Auswertungsschritte.
Jede Originalreihe muss vollständig vorliegen. Keine Zusammenführung
zwischen Modellgruppen, kein Ersatz fehlender Glukosewerte. Die zwei
Starteinstellungen eines TA‑11-Profils bleiben getrennte Fälle eines
einzigen Profils. Zusätzlich beide Einstellungen einzeln stratifizieren.

## Zählung je Fall

Aus den nicht vor der Entscheidung gerundeten Zählerständen der
1.728 Fünf-Minuten-Schritte die Differenzen in Minuten bilden.
Vorzeichen stets erster Regler minus Vergleich. Eine Gleichheit
an einer Glukosegrenze gilt als eingehalten.

1. Alle sechs Glukosebedingungen aus TA‑01. Mit festem und mit
   geprüftem Profil jeweils mindestens dieselbe Zielzeit, höchstens
   dieselbe Zeit unter 70 und höchstens dieselbe Zeit unter 54 mg/dl.
2. Strikt weniger ausgeführte Änderungen bei täglicher Prüfmöglichkeit.
   Ziel bedeutet Erfüllung von 1 und 2 im selben Fall. Die Zahl der
   angebotenen Termine ist hier konstant. Ein ausgelassener Termin
   oder eine niedrigere Zahl geplanter Meldungen ist kein Endpunkt.
3. Zusätzliche Prüfung des Modellplasmas und der Rettungen. Unter
   beiden Regeln dieselben drei Glukosebedingungen im Modellplasma
   sowie jeweils keine Zunahme von simulierten Rettungen.
4. Noch engerer Blick. Zusätzlich an jedem der sechs einzelnen Tage
   unter beiden Regeln dieselben drei CGM-Bedingungen. Der Aufwand
   wird weiterhin über den gesamten Zeitraum verglichen.

Die letzten beiden Prüfungen sind verschachtelte Zusatzanforderungen,
keine Ersatzkriterien. Für alle Vergleiche den spiegelbildlichen
Vorteil des Vergleichsreglers unter den ersten beiden Bedingungen
ebenfalls ausweisen.

Eine vollständige, disjunkte Aufteilung trennt weniger Änderungen mit
allen sechs Bedingungen, weniger mit mindestens einer Verletzung,
beide null, gleiche positive Anzahl und mehr Änderungen. Auch die
Zahl der Fälle mit einer Änderung im Vergleichsarm und die jeweils
erfüllte Zahl darunter berichten. Der Nenner null bleibt als solcher
erkennbar. Diese bedingte Beobachtung ist kein eigenständiger
Wirksamkeitsvergleich.

## Richtung, Wiederholung und Zeit

- Daueranstieg und Dauerabfall einzeln, die beiden 24-Stunden-Pulse
  einzeln sowie unveränderten Bedarf ausweisen. Keine Kompensation
  einer Verschlechterung durch eine andere Richtung.
- Pro Profil und Szenario die sieben Differenzen über die vorgegebenen
  Startwerte mitteln. Alle Startwerte haben gleiches Gewicht. Für die
  Entscheidung die ganzzahligen Summen vor jeder Rundung verwenden.
  Daneben zählen, wie viele Profile unter **jedem** Startwert das
  gemeinsame Ziel erreichen.
- Für die beiden dauerhaften Änderungen sowie getrennt für die beiden
  Pulse ausweisen, wie oft **derselbe** Fallindex (Profil, Startwert)
  das Ziel unter beiden Richtungen erreicht. Analog auf Profilebene
  mit Profilmittel und unter allen Startwerten. Dasselbe für den
  Kohortenmittelwert als Abgleich mit den 14 Hauptbedingungen.
- Als Orientierung neben dem Fallziel die Reaktion des modellinternen
  Faktors unter festem Profil bis 24 Stunden betrachten. Bei Pulsen
  zusätzlich die Rückkehr bis 24 Stunden nach Pulsende verlangen.
  Eine Rückkehr ohne vorherigen Treffer genügt nicht. Bei konstantem
  Bedarf gilt allein das Ausbleiben des definierten Fehlsignals.
  Diese Begleitgröße ändert das Ziel nicht. Die Reglerfaktoren haben
  unterschiedliche interne Bedeutungen. Zeit bis zur tatsächlichen
  Annäherung der Glukose an die jeweilige ungestörte Kurve wird
  getrennt in TA‑13 betrachtet.

## Prüfbarkeit und Grenzen

Maschinenlesbare Fall-, Profil- und Gruppentabellen, zweiseitige
Richtungspaare sowie Eingangs- und Ausgabeprüfsummen sichern.
Gegenprüfen mit unabhängig aus den vier Messzeilen gebildeten
Bitmasken und einer Aufsummierung über alle Ebenen. Ein Zahlenbeispiel
mit günstigen Mittelwerten und **keinem** gemeinsam günstigen Fall,
ein einzelner Fünf-Minuten-Nachteil und eine Ersparnis bei null
Änderungen als Negativkontrollen.

Die Auswertung ist beschreibend. Keine p-Werte, keine Rangfolge nach
Feinabstimmung, keine Mischung von Profil- und Startwertanzahlen.
Die Modellprofile sind wenige konstruierte Systeme. Ihre Anteile
sind keine Schätzungen persönlicher Erfolgschancen. Eingriffe sind
simulierte Ereignisse der Tagesregel, keine Beobachtungen von Menschen.
