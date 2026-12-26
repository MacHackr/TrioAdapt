# TA‑04 · Auswahl der beiden Erweiterungen

Festlegung **vor** der systematischen Suche. Ausgangspunkt sind
[Plan](FORECAST.md), [erster Entwicklungstest](../Results/Forecast/README.md)
und dessen Quellstand `736b934e3`. Die Regel gilt nur für die Auswahl
einer Variante des kombinierten Verfahrens. Die Ergebnisprüfung folgt
weiter den 14 unveränderten Bedingungen in [TA‑01](../PROTOCOL.md).
Alle Eingaben, Profile und Aktionen sind synthetisch.

## Getrennte Daten

In beiden Stufen werden nur die Entwicklungsprofile 001, 002 und 901–904
benutzt. Die benötigten echten Modellgrößen sind der Auswertung vorbehalten.
Jeder Lauf beginnt mit leerem Lernzustand. Zwei Tage Einlauf, sechs Tage
Bewertung. Die drei Testserien TA‑01, TA‑03 und TA‑04 sind für diese Suche
ausgeschlossen. Aus den Pilotresultaten der Entwicklungsgruppe wird
kein weiterer Testfall ausgewählt.

| Stufe | Startwerte | Fälle pro Verfahren | Weitergabe |
|---|---|---:|---|
| 1 | 9011 | 6 Profile × 7 Szenarien × festes Profil = 42 | Erste 24 und der Startpunkt, ohne Duplikate |
| 2 | 9021, 9022, 9023 | 6 Profile × 3 Startwerte × 14 Szenarien × 2 Prüfregeln = 504 | Erster Platz nach neu berechneter Rangfolge |

Stufe 1 umfasst `up`, `down`, `pulseUp`, `pulseDown`, `stable`, `reverse`
und `unannounced`. Stufe 2 umfasst alle 14 Szenarien aus
`ForecastTraining.scenarios`, `fixed` und `standard`. Zu beiden Stufen
läuft der gesperrte Algorithmus `adapt` aus TA‑01 als Bezugsgröße mit
Index −1 mit. Er nimmt an der Rangfolge nicht teil. Es handelt sich
hier noch nicht um den Vergleich gegen Trio 1.1.0.

## Varianten

Index 0 verwendet die Anfangswerte aus dem ersten Entwicklungstest.
Für Index 1 bis 512 werden die inversen Stellenwerte der Indexziffern
in den folgenden Basen als Halton-Punkte ohne Zufallsverschiebung
verwendet. Der Wert u entspricht der Spiegelung des Index um das
Stellenkomma, also z. B. 5 in Basis 2 gleich 101 und damit u = 0,625.
Der jeweilige Parameter ist a + u · (b − a). Nur die Fensterlänge wird
mit 3 + floor(8u) als ganze Zahl umgesetzt. Die 15 gewählten Parameter
des alten Reglers bleiben für alle Kandidaten identisch.

| Komponente | Parameter | Basis | a | b |
|---|---|---:|---:|---:|
| Änderung | pressure | 2 | 0,10 | 0,42 |
| | span | 3 | 3 | 11 |
| | anchorWeight | 5 | 0,20 | 0,95 |
| | forward | 7 | 0,04 | 0,75 |
| | reversal | 11 | 0,35 | 2,10 |
| | ambiguity | 13 | 0,30 | 1,00 |
| | deadband | 17 | 0 | 0,05 |
| | riseWeight | 19 | 0,60 | 1,15 |
| | fallWeight | 23 | 0,72 | 1,25 |
| Prognose | gain | 29 | 0,08 | 0,95 |
| | tailWeight | 31 | 0,02 | 1,00 |
| | halfLife | 37 | 12 | 90 |
| | ridge | 41 | 1,5 | 18 |
| | clip | 43 | 20 | 70 |

## Bewertung pro Lauf

Beide Modellfamilien haben später dasselbe Gesamtgewicht, trotz
unterschiedlicher Zahl an Profilen. Für jeden Lauf werden ausschließlich
außerhalb des Reglers folgende Werte ermittelt.

- O ist der Anteil außerhalb 70–180 mg/dl, L und V die Anteile unter
  70 bzw. 54 mg/dl. Alle Anteile in Prozentpunkten über vorhandene
  Sensorwerte. M und N sind die beiden tiefen Anteile des verborgenen
  Modells in Prozentpunkten über alle 1.728 Zeitschritte. Werte unter
  54 zählen bewusst auch in den Anteilen unter 70.
- R zählt virtuelle Rettungen. E zählt durchgeführte Profiländerungen
  und B die wegen Sperrfrist oder Profilgrenze verhinderten Änderungen.
  Unzureichende Abdeckung ist kein verhinderter Änderungsvorschlag.
- Die zeitlichen Beiträge beziehen sich nur auf `fixed` und dieselbe
  Definition einer sechs Stunden anhaltenden Reaktion wie in TA‑01.
  A ist die Reaktionszeit in Stunden für dauerhafte Sprünge, Rampen,
  die erste Phase des Richtungswechsels und 24-Stunden-Impulse. Bei
  fehlender Reaktion gilt die Dauer der jeweiligen Phase. Bei den
  sechsstündigen Impulsen wird kein schneller Sprung belohnt.
- Z ist für kurze und 24-Stunden-Impulse die Zeit bis zur Rückkehr in
  das ±10%-Band nach Ende des Impulses, höchstens bis zum Versuchsende.
  F zählt eine anhaltende Verschiebung in irgendeine Richtung ohne
  tatsächlichen globalen Wechsel. Für nicht zutreffende Fälle sind
  A, Z und F jeweils null.
- D ist O **am zweiten Auswertungstag** nach einem 24-Stunden-Impuls
  für beide Prüfregeln. Sonst null. Dieses Zusatzgewicht folgt dem
  beobachteten Rückkehrproblem und bezieht sich nicht auf den gesamten
  zweiten Tag nach Ende des Impulses, sondern auf die ersten 24 Stunden
  unmittelbar danach.

```text
Verlust = O + 6·L + 24·V + 4·M + 16·N
        + 0,8·R + 1,5·E + 0,35·B
        + (A + Z)/12 + 3·F + 0,25·D
```

Der Verlust ist eine technische Auswahlheuristik. Seine Gewichte haben
keine klinische Interpretation. Es müssen alle Fälle erfolgreich,
vollständig und mit übereinstimmenden äußeren Ereignissen vorliegen.
Bei Fehlern die Ursache beheben und die betroffene Stufe reproduzierbar
erneuern. Keine Streichung einzelner Verläufe oder Kandidaten.

## Rangfolge und Festschreibung

1. **Schutz vor Verdeckung.** Verglichen mit dem gepaarten TA‑01-Regler
   getrennt je Modellfamilie die mittlere Änderung von L, V, M und N
   ermitteln. Die Summe ausschließlich der positiven Änderungen mit
   Gewichten 6, 24, 4 und 16 über beide Familien ist P. Jede Kombination
   mit P = 0 steht vor jeder mit P > 0. Falls keine Kombination P = 0
   erreicht, wird das ausdrücklich ausgewiesen. Kleinere P haben Vorrang.
   Auswertung dieser Differenzen aus ganzzahligen Zählwerten und exakten
   Brüchen, ohne Toleranz oder Rundung.
2. **Risiko und Zielzeit.** Pro Familie 65 % mittlerer Verlust und 35 %
   Mittel der schlechtesten 20 % aller Verläufe dieser Familie, auf ganze
   Fälle aufgerundet. Dazu das Dreifache des positiven Teils der
   Verschlechterung des mittleren O dieser Familie gegenüber `adapt`.
   S ist der Mittelwert der zwei Familienergebnisse.
3. Sortiere aufsteigend nach (P, S, Index). Keine Nutzung von Ergebnissen
   aus Stufe 1 beim erneuten Sortieren der zweiten Stufe. Die Reihenfolge
   bei numerischen Gleichständen hängt allein vom Index ab.
4. Beide vollständigen Rangfolgen, die Eingabeparameter und die Zählwerte
   aller Fälle sichern. Den gewählten Parametersatz gegen die Tabellen
   überprüfen, im Swift-Quellcode festschreiben und **vor** Freigabe der
   unabhängigen Läufe auf dem Entwicklungsbranch sichern. Auch die beiden
   Einzelkomponenten werden mit demselben ausgewählten Parametersatz
   geprüft. Kein Tausch gegen einen anderen Kandidaten nach Kenntnis der
   Testserie.

Die zusätzliche Vorrangregel verhindert nur eine Verschlechterung von
Familienmitteln, sofern passende Varianten gefunden werden. Sie kann weder
Verschlechterungen in einzelnen Profilen oder Richtungen ausschließen noch
beide Modellfamilien als unabhängige Stichprobe realer Menschen validieren.

## Ausführung

Der Swift-Code für die Suche ist nur in der Testumgebung verfügbar.
Die Eingabe `forecast-search` akzeptiert ausschließlich die Nummern
−1 bis 512 und die beiden Stufen. Die Kommandozeile exportiert pro
Kombination alle Zählwerte. Eine rotierende Prüfung aller Datenwörter der
äußeren Einflüsse einschließlich der Messlücken dient der Paarzuordnung.
Diese einfache 64-Bit-Prüfsumme ist kein Integritätsnachweis für die
unabhängige Studie. Dort gelten weiterhin die vollständigen Rohdaten und
deren SHA-256-Werte.

```bash
Research/swift.sh test --filter 'ForecastSearchTests|ForecastDesignTests'
Research/swift.sh build -c release --product trio-study
work=Research/.build/forecast-search
python3 Research/Study/forecast_audit.py --cache "$work/precheck" --all
python3 Research/Study/forecast_runner.py --output "$work" --jobs 1
```

Der erste Python-Aufruf wertet die vollständige Ausgabe für Index −1 und
0 über beide Stufen aus und vergleicht jede Zeile mit der Kurzfassung.
Bei einer neuen Programmversion ein frisches Arbeitsverzeichnis benutzen.
Die Suche bindet die ausführbare Datei, die Festlegung und beide
Auswertungsskripte an eine gemeinsame Prüfsummenliste. Jede Variante wird
erst nach erfolgreicher Validierung gespeichert. Dasselbe Kommando setzt die
Suche im gleichen Ordner mit dem gleichen Programm fort. Bei zwischenzeitlich
verändertem Swift-Build mit `--binary "$work/trio-study"` ausdrücklich die
ursprüngliche Kopie auswählen.
