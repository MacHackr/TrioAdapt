# TA‑10 · Wie viel sagt eine beobachtete Stunde aus?

Festlegung nach den 48 technischen Vorversuchen und vor Nutzung
einer Lerngeschichte. Ergänzt den [Versuchsplan](REGIMES.md).
Die Daten sind rein synthetisch. Geprüft wird in diesem Schritt
allein die Verteilung der künstlichen Bedarfsgrößen, keine
Glukosewirkung eines Reglers.

## Lernen

- Nur die [25 festen Eingangsspalten](../Model/REGIME_INPUT.md)
  der verwertbaren vollständigen Stunden. Der spätere Filter
  sieht auch fehlende Stunden als Zeitfortschritt.
- Die beiden Modellfamilien erhalten in jeder Gruppe genau je
  die Hälfte der Gesamtmasse. Innerhalb einer Familie hat jede
  zulässige Stunde das gleiche Gewicht. Zielverteilung wie in
  TA‑10. Aus den Trainingszielen die gewichtete Häufigkeit auf
  den elf Gitterpunkten lernen. Untergrenze je Punkt 10⁻⁸ vor
  erneuter Normierung. Das ist der konstante Vergleich.
- Die gewichteten Mittelwerte und Populationsstreuungen der
  Merkmale ausschließlich aus der Lerngruppe bestimmen. Standardabweichungen nach unten auf 0,03 begrenzen. Den standardisierten
  Wert auf ±5 begrenzen.
- Zwei weitere Verfahren vergleichen. Lineare gemeinsame
  Klassifikation mit elf Ausgängen sowie das festgelegte
  nichtlineare Modell mit 24 tanh-Einheiten. Beide erhalten
  einen Offset je Ausgang, initial den Logarithmus der gelernten
  Häufigkeit. Beim linearen Modell Anfangsmatrix null. Beim
  nichtlinearen Modell je Schicht unabhängige gleichverteilte
  Werte zwischen ±√(6 / (Eingänge + Ausgänge)), Offset der
  verdeckten Schicht null.
- 36 vollständige Durchgänge je Modell. Gewichtete
  Kreuzentropie, dazu 0,00005 mal die halbe Summe der quadrierten
  Matrixeinträge ohne die Offsets. Adam mit Faktoren 0,9 und
  0,999, Korrektur der Anfangsverzerrung, 10⁻⁸ außerhalb der
  Wurzel. Schrittweite 0,004 für Durchgänge 1–20, 0,002 für
  21–30, 0,001 für 31–36. 2.048 Zeilen pro Schritt mit Rest.
  Gewichte vor dem Aufteilen auf Mittelwert eins setzen. Für die
  Initialisierung PCG64 mit 20261227, pro Verfahren eine frische
  und gleich beginnende Permutationsfolge mit 20261228. Nur
  CPU und ein BLAS-Thread. NumPy 2.3.5, Python 3.12.
- Die geringste gewichtete Kreuzentropie der Gruppe 10384–10447
  nach einem vollständigen Durchgang entscheidet, bei Gleichstand
  der frühere Durchgang. Kein Nachlernen auf dieser Gruppe. Kein
  Wechsel des vorab bestimmten nichtlinearen Kandidaten anhand
  von Ergebnissen. Konstantes und lineares Verfahren bleiben
  eigenständige Kontrollen. Mittlerer absoluter Fehler der
  erwarteten logarithmischen Größe, mittlere gerichtete Abweichung
  und quadratischer Fehler der kumulierten Verteilung zusätzlich
  berichten, auch nach Modell und Störung.

## Portabler Rechenweg

Die nichtlineare Funktion wird nach der Auswahl einmalig mit
ganzzahligen Zwischenschritten übertragen. Eingaben in
Zehntausendsteln, affine Standardisierung mit sechs zusätzlichen
Dezimalstellen. Beide Matrizen in Millionsteln. Das Argument der
tanh-Funktion in Zehntausendsteln auf ±8 begrenzen, eine
Wertetabelle je 0,01 linear interpolieren. Tabellenwerte und
verdeckte Ausgaben in Millionsteln. Die elf Endwerte in
Zehntausendsteln. Runden zur nächsten ganzen Zahl, im exakten
Halbfall vom Nullpunkt weg. Alle Skalen und Grenzen sind Teil
des Nachweises. Keine automatische Ableitung einer Behandlung.

Die ganzzahligen Swift- und Python-Ergebnisse jeder Klasse auf
**allen** verwertbaren Stunden beider Gruppen müssen identisch
sein. Zusätzlich die Abweichung von der ungerundeten Funktion
ausweisen. Bei einem Unterschied in der ganzzahligen Rechnung
oder einer mittleren Zunahme der gewichteten Kreuzentropie
über 0,001 auf einer der beiden Gruppen keine Freigabe zur
sequentiellen Schätzung. Technischen Grund klären. Der spätere
Filter arbeitet mit den übertragenen, der konstanten Häufigkeit
gegenübergestellten Logits. Die Umrechnung gibt ihnen keine
garantierte statistische Kalibrierung.
