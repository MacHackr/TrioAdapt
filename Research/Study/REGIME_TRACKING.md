# TA‑10a · Gleichzeitige Schätzung von Ausgangslage und Wechsel

Technischer Auswertungsplan vor Öffnung von 10448–10511.
[Übergeordneter Plan](REGIMES.md) und [Stundenmodell](REGIME_FIT.md)
bleiben unverändert. Alle Verläufe in diesem Schritt stammen von
früheren, eingefrorenen Reglern. Die neue Schätzung beobachtet
diese Verläufe. Sie hat hier noch keinen Einfluss auf sie.

## 65 Möglichkeiten in einer gemeinsamen Verteilung

- b ist eine anfängliche Abweichung auf den fünf logarithmischen
  Stufen −0,18, −0,09, 0, +0,09, +0,18. Sie verändert sich in einer
  intakten Folge nicht. Die Zuordnung zu den fünf Alternativen wird
  trotzdem mit jeder Beobachtung mitgelernt.
- z ist der logarithmische Wechsel. Ein neutraler Zustand und je
  sechs kurze bzw. anhaltende Zustände tragen die Werte 0 bzw.
  −0,36, −0,24, −0,12, +0,12, +0,24 und +0,36. Jede Zelle enthält
  eine Masse für eine gemeinsame Erklärung (b,z,Dauer). Die beiden
  Dauern erklären bei gleichem b und z dieselbe einzelne Stunde.
  Nur die zeitliche Fortsetzung unterscheidet sie.
- Zu Beginn sind b und der Zustand unabhängig. 96 % der
  Zustandsmasse sind neutral. Bei einer neuen Verschiebung
  sind kurze und anhaltende Veränderungen gleich gewichtet.
  Die Gewichte der sechs Werte sind je Dauer (1,2,1,1,2,1)/8.
- Die erste Stunde benutzt diese Anfangsmasse. Je folgende
  Stunde verlässt ein Anteil h der neutralen Masse den
  Ausgangszustand und erhält eine neue Verschiebung. Von jedem
  anderen Zustand geht ein Anteil q zurück nach neutral. Zusätzlich
  erhalten 1/120 eine neue, vom bisherigen Zustand unabhängige
  Verschiebung. Die übrige Masse bleibt bestehen. q unterscheidet
  die beiden Dauern. Die b-Zuordnung bleibt dabei erhalten.
- Eine neue gültige Beobachtung liefert elf Logits aus der
  ganzzahligen Rechnung. Zuerst den Logarithmus der gelernten
  Klassenhäufigkeit je Gitterpunkt abziehen, dann den Höchstwert
  der elf Ergebnisse abziehen. Von unten auf −6 begrenzen. Für
  jede Alternative die beiden nächsten Ergebnisse beim Wert
  b + z − e linear interpolieren, außerhalb auf den nächsten Rand
  setzen. e ist die bekannte logarithmische Veränderung des aktuellen
  Profils seit Beginn. e = 0 in diesem passiven Experiment. Keine
  Kenntnis des ursprünglichen Erzeugungsfehlers.
- Die Masse mit dem Exponentialwert der interpolierten Größe
  multiplizieren, die zuvor mit γ und dem beobachteten Stundenanteil
  gewichtet wurde. Über alle 65 Zellen gemeinsam normieren. Eine
  nicht verwertbare Stunde bewirkt nur den Zeitübergang. Nach sechs
  solchen Stunden in Folge wird die anfängliche Verteilung
  wiederhergestellt. Fehlende Quittung oder Zeitbruch erzwingen
  einen vollständigen Neubeginn. Keine Uhrzeit oder Anzahl Stunden
  seit einer wahren Änderung geht in die Schätzung ein.

Der Quotient aus Klassenzuordnung und Häufigkeit folgt der Idee
des Satzes von Bayes. Hier sind die überlappenden Wirkungen,
die Regelung und die virtuellen Modellunterschiede nur näherungsweise
beschrieben. Weder die Interpolation noch die zeitliche Entwicklung
sind ein exaktes statistisches Modell der Glukose. Das Vertrauen in
eine Richtung ist selbst ein zu überprüfendes Ergebnis.

## Abstimmung nur auf 10448–10511

Kartesisches Produkt in dieser Reihenfolge, die letzte Dimension
wechselt am schnellsten, Index ab null. 120 Varianten.

| Größe | Werte |
|---|---|
| γ | 0,12 / 0,25 / 0,45 / 0,8 / 1 |
| h | 1/48, 1/120, 1/240 |
| q kurz | 1/6, 1/15 |
| q anhaltend | 1/80, 1/192 |
| Anfang für b | (1,4,6,4,1)/16 und (1,1,1,1,1)/5 |

Ziel ist die marginale Verteilung des tatsächlichen **Wechsels z**,
unabhängig vom Profilfehler. Für jeden der 191 Zeitpunkte die
zuletzt wirksame Änderung des vorangegangenen Intervalls auf
die sieben z-Gitterpunkte verteilen. Zwischen den Nachbarn linear,
am Rand begrenzen. Je Zeitpunkt den Mittelwert der sechs quadrierten
Differenzen der kumulierten Massen unter den sechs inneren
Grenzen bilden (normierter Ranked Probability Score). Alle Zeitpunkte
zählen, auch ohne Messindiz. Je Modellfamilie über ganze Verläufe
mitteln. Auswahl mittels aufsteigender lexikografischer Ordnung.

1. Der größere der beiden mittleren Verteilungsfehler
2. Arithmetisches Mittel der beiden Verteilungsfehler
3. Mittel der beiden mittleren absoluten Abweichungen zwischen
   Erwartungswert von z und vergangener tatsächlicher Änderung
   auf der logarithmischen Skala
4. Index

Keine Auswahl über den späteren Verlauf der Glukose oder die Zahl
der Eingriffe. Die gewählte Fassung mit allen 120 Ergebnissen sichern,
bevor 10512–10575 erzeugt werden. Der Swift-Code muss die
Stundenfolge und die Verteilungen der gewählten Fassung unabhängig
von der vektorisierten Python-Berechnung reproduzieren. Alle
Zeitpunkte und alle 65 Zellen prüfen. Die Grenze für absolute
Gleitkommaabweichungen liegt bei 10⁻⁹. Die Prüfung umfasst auch
die übergebenen Effektschätzungen nach gedanklichen Profilwechseln.

## Festgelegte Kontrollen

- Vollständige Schätzung, dieselbe Schätzung mit ausschließlich
  anhaltenden Zuständen und dieselbe Schätzung mit festem b = 0.
  Bei der ersten Kontrolle entfällt jede kurze Masse, einschließlich
  beim Anfang und bei der Neuziehung. Keine erneute Optimierung.
- Nur die aktuelle Stunde. Klassenverteilung der elf übertragenen
  Ausgänge ohne Zeitübergang, äußere Stufen auf die sieben z-Punkte
  zusammenlegen. Das ist die explizite Annahme b = 0. Bei fehlender
  Stunde die gelernte Häufigkeit verwenden.
- Konstanter neutraler Zustand sowie der vom jeweiligen früheren
  Regler tatsächlich berichtete Faktor. Für den Verteilungsfehler
  den Logarithmus des berichteten Faktors auf zwei benachbarte
  z-Stufen verteilen. Diese konstruierten Massen der Punktverfahren
  liefern keine Unsicherheitsaussage. Das Ergebnis des Vorgängers
  gesondert für `combined` und `memory` zeigen, wo die Schätzung von
  TA‑04 tatsächlich läuft. Verlangsamte oder begrenzte Steuersignale
  haben ein anderes Ziel als ein passiver Zustandsschätzer.

## Prüfung auf 10512–10575

Die 384 neuen Verläufe bilden die Überprüfung der Auswahl auf
weiteren **Startwerten derselben Entwicklungsprofile**. Die beiden
Modellfamilien getrennt zeigen. Verteilungsfehler, gerichteter und
absoluter Fehler des Wechsels, Fehler der wirksamen Gesamtverschiebung,
Anteil mit richtiger Richtung bei mindestens 80 % zugeordneter
Masse und tatsächliche Abdeckung des zentralen 90%-Bereichs
auf den gerundeten sieben Klassen. Eine als sicher bezeichnete
Richtung bei konstantem Bedarf ist falsch. Bei den Verfahren ohne
gelernte Ausgangsabweichung b = 0 annehmen. Zur Trennung von
Sättigung und Fehlanpassung die Häufigkeit falscher Richtungen,
fehlender Stunden und Ergebnisse nach Sensorstörung ausweisen.

Eine **eigene** Reaktionsmessung für die variablen Startzeitpunkte
benutzt nur vollständig nach dem tatsächlichen Wechsel liegende
Stunden. Die Referenz ist der Median der zwölf letzten Schätzwerte
vor oder am Beginn des Wechsels. Fünf von sechs abgeschlossenen
Stunden müssen mindestens die halbe logarithmische Sprunghöhe
in richtiger Richtung erreichen. Für einen allmählichen Wechsel
zählt die volle Endhöhe. Bei Umkehr und einem zweiten Wechsel
endet das erste Fenster dort. Für den zweiten Abschnitt die
tatsächliche logarithmische Differenz beider Niveaus und
die zwölf letzten Stunden vor dem zweiten Wechsel benutzen.
Bei zwei getrennten Störungen den ersten Abschnitt und den ersten
Rückweg bis zur zweiten Störung bewerten. Eine Rückkehr bedeutet
fünf von sechs Stunden innerhalb ±0,10 logarithmischer Einheiten
des ursprünglichen Ausgangsniveaus. Auch Rückkehr ohne vorherigen
Treffer und Rückkehr nach vorherigem Treffer gesondert zeigen.
Bei unverändertem Bedarf statt der halben Sprunghöhe eine
feste Schwelle von ±0,12 verwenden. Für die laufende Schwingung
nur kontinuierliche Fehler. Verpasste Reaktionen bleiben im
Nenner. Die Hauptmessung im geschlossenen Kreis gemäß TA‑01
bleibt ein eigenes Kriterium. Zu keinem Zeitpunkt werden
Fünf-Minuten-Punkte als unabhängige Personen gezählt.
