# TA‑18 · Wann steht die Entscheidung schon fest?

Ergänzende, explorative Auswertung auf den fünf vollständigen
Gruppen von [TA‑13](PAIRED_TIME.md). Vor ihrer Berechnung
festgelegt. Die älteren Vergleiche, einzelne Gegenbeispiele und
die Ergebnisse der [Vorlaufregel](REVIEW_BOUND.md) sind bereits
bekannt. Keine Optimierung an diesen Daten und kein neuer
primärer Test.

## Dieselbe Auswahl für beide Seiten

Wenn für ein lernendes Verfahren nur bei Bedarf geprüft wird,
für Trio aber jeden Tag, kann die Terminregel allein den
Unterschied der Prüfungen erklären. Wir wenden dieselbe
**verlustfreie** Auswahl auf beide Seiten an. Jeder ursprünglich
mögliche Termin bleibt an seiner Tagesgrenze. In der Simulation
wird die Änderung weiterhin nur nach Abschluss des Tages ausgeführt.
Über die Zulässigkeit der Auswahl entscheidet allein die künstliche
Tagesregel. Für den Menschen gibt es keine solche Zusage.

Drei Fragen sind zu trennen.

1. Ab wann erfordern alle zulässigen Tagesenden dieselbe Handlung?
2. Wie viele Termine sind mindestens nötig, um mit einem
   vorgegebenen Vorlauf keine mögliche Änderung zu verpassen?
3. Wie oft verbessert der lernende Regler die Zahl der **Termine**
   und der **tatsächlichen Änderungen** gleichzeitig, wenn auch
   für die Referenz dieselbe Auswahl gilt? Welche Fälle erfüllen
   dazu die Glukosekriterien?

## Möglichkeiten und Gewissheit

Ein noch offener Tag der Regel `standard` hat n bekannte gültige
Werte und r offene Stellen. Die übrigen bekannten Stellen sind
Ausfälle. N = n + r. L und V bezeichnen die bekannten Werte unter
70 und unter 54, H die Werte über 180. Jede offene Stelle darf ein
Ausfall oder eine ganze Zahl von 39 bis 400 sein. Es gilt keine
Geschwindigkeitsannahme. Die Entscheidung findet **vor** der
nächsten Messung statt. Das Ergebnis ist die Menge der möglichen
Handlungen Senken, Erhöhen und unverändert. Unverändert schließt
fehlende Deckung oder eine Sperre ein. Der Grund einer fehlenden
Änderung kann bis zuletzt offen bleiben.

Bei einer Sperre oder N < 260 bleibt nur unverändert. Andernfalls
sind die möglichen Richtungen wie in TA‑09b exakt bekannt.

- Senken ist möglich, wenn 100(L + r) > 4N oder 100(V + r) > N.
- Erhöhen ist möglich, wenn 100(H + r) > 25N und 100L < N.

Zusätzlich ist eine **bestimmte Änderung unumgänglich**, wenn die
Sperre offen ist, n ≥ 260 und eine dieser Bedingungen gilt.

- Senken, wenn 100L > 4N oder 100V > N.
- Erhöhen, wenn 100H > 25N und L + r ≤ 2.

Bei zu wenigen bisher gültigen Messungen bleiben Ausfälle für
alle restlichen Stellen ein möglicher Abschluss ohne Änderung.
Sonst sind die Bedingungen notwendig und hinreichend. Wenn keine
Änderung unumgänglich ist, ergänze alle Stellen mit Werten im Ziel.
Ein unvermeidbares Abwärtskriterium wäre schon an diesem Ende
sichtbar. Folgt noch eine Erhöhung, so ist H bereits groß und L
höchstens zwei. Da die Erhöhung nicht unumgänglich ist, können
genügend der ergänzten Werte stattdessen zwischen 54 und 69
liegen, bis L genau drei erreicht. Das verhindert die Erhöhung,
ohne ein Abwärtskriterium zu erfüllen. Ein Tagesende ohne Änderung
existiert also genau dann, wenn keine Richtung erzwungen ist.
Vor jeder der fünf Gelegenheiten sind trotz 48-Stunden-Sperre
höchstens zwei frühere Änderungen erfolgt. Beide benachbarten
Profilstufen sind erreichbar. Andere Zeiträume oder andere
Prüfregeln sind von dieser Herleitung ausgenommen.

**Folgen.** Der Zeitpunkt einer unumgänglichen Änderung hängt
vom Verlauf ab. Vor dem 260. gültigen Wert kann keine Richtung
feststehen, also frühestens 140 Minuten vor dem Termin. Eine
Erhöhung kann wegen der drei möglichen sehr niedrigen Werte erst
ab zehn Minuten vorher sicher sein. Eine frühe Sperre ist für den
ganzen Prüftag bekannt. Die Menge möglicher Handlungen kann im
Verlauf nur kleiner werden.

## Messplan

- Dieselben Verfahren und vollständigen Gruppen wie TA‑13.
  Nur die fünf Tage mit Prüfung im täglichen Zweig. Alle
  2.080 internen Verläufe, zusätzlich 360 mit Trio v1.1.0,
  dann 320 mit den beiden dynamischen Referenzen zusammen.
  Nominaler Sensor, über alle 288 Positionen jedes Tages belegt.
  Dennoch müssen **alle** zulässigen Fortsetzungen einschließlich
  Ausfällen berücksichtigt werden. Abdeckung und Sperre gesondert
  ausweisen. Keine Anwendung auf reale Geräte.
- Für jeden Prüftag alle 289 Präfixe untersuchen. Frühesten
  Vorlauf mit genau einer möglichen Handlung speichern, getrennt
  nach Richtung, offener Entscheidung ohne Änderung und Sperre.
  Bei einer endgültigen Änderung zusätzlich die früheste
  Festlegung ihrer Richtung unter der Bedingung, dass es zu
  einer Änderung kommt. Diese schwächere Aussage verlangt keine
  Gewissheit über das Eintreten der Änderung.
- Eine Einladungsfrist mit 360, 140, 120, 60, 30, 15, 10, 5 oder
  0 Minuten Vorlauf erfordert genau dann einen Termin, wenn
  mindestens eine Richtung möglich ist. Keine Einladung vor
  diesem Zeitpunkt erzwingen, keine im Nachhinein zurückziehen.
  Für jede solche Frist gibt es bei offener Richtung wenigstens
  eine zulässige Zukunft, in der der Termin notwendig ist. Das
  begründet die Minimalität unter der Forderung, niemals eine
  Änderung auszulassen. Bei 0 Minuten müssen die Einladungen genau
  den ausgelösten Änderungen entsprechen.
- Hauptdarstellung mit zehn Minuten wie in TA‑09b. Für jede
  Gruppe und jedes Verfahren absolute Termine, leere Termine,
  Änderungen, schon zum Vorlauf unumgängliche Änderungen sowie
  vollständige Verteilung der Zeitpunkte. Getrennt nach beiden
  Richtungen, beiden 24-Stunden-Wechseln und stabilem Bedarf.
  TA‑11 zusätzlich nach Startbedingung. Wiederholungen und
  identische Anfangstage bleiben abhängig.
- Auf derselben Aufgabe mit demselben Startwert und Reizverlauf
  den Unterschied zu Trio v1.1.0 ermitteln. Die beiden optionalen
  Referenzen in einer getrennten Auswertung. Für die interne
  Kontrolle einen Vergleich mit abgeschaltetem Lernen, soweit
  vorhanden, sonst mit der Kombination. Ein Fall zählt als
  **gleichzeitig entlastet**, wenn er strikt weniger Angebote und
  strikt weniger Änderungen aufweist. Zusätzlich die Fälle mit
  mindestens gleicher Zielzeit und höchstens gleichen Zeiten unter
  70 und 54 ausweisen. Ein weiterer Zähler verlangt dieselben
  Bedingungen im Modellplasma und höchstens gleich viele simulierte
  Rettungen. Die Endpunkte beziehen sich auf alle sechs Tage.
  Keine Verschlechterung durch Rundung verdecken. Taggleiche
  Bedingungen und gemeinsame Richtungen bleiben im separaten TA‑15.
- Der Unterschied gegenüber täglichem Trio wird in die alleinige
  Auswirkung der Terminregel auf Trio und den verbleibenden
  Unterschied bei gleicher Regel zerlegt. Arithmetische Identität,
  keine kausale Zerlegung menschlichen Verhaltens.

## Kontrollen

Aus vollständigen unveränderten Kurven die Rohprüfsummen,
Eingriffszeitpunkte, Tagesanteile und Änderungen mit der früheren
Auswertung abgleichen. Nur die vier Messwertklassen pro Takt
als kompakte Tagesbelege archivieren. Das erlaubt eine zweite
Prüfung ohne die lokalen Rohdateien. Kein Rechnen mit nachträglich
erkannten Ereignissen zur Auswahl eines Termins. Für alle
Präfixe eine unabhängige Gegenrechnung über erreichbare
Endzählstände, für kurze Fenster zusätzlich alle möglichen
Eingabearten einschließlich Ausfällen aufzählen. Bei den
überlappenden Gruppen alle Richtungsbits und Termine mit TA‑09b
vergleichen. Fehler stoppen die Ergebnisübernahme.

Alle Entscheidungen über die Patientenmodelle blieben in den
ursprünglichen Versuchen. Hier wird ausschließlich der Zeitpunkt
der Information ausgerechnet. Es entsteht weder eine frühere
Profiländerung noch ein neuer geschlossener Regelversuch. Die
Aussage einer unveränderten Handlung bezieht sich auf den exakt
beschriebenen Beobachter. Seine Terminwahl ist keine Eigenschaft
der Upstream-App.
