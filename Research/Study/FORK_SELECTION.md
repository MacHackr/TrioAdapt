# TA‑07 · Von den Fortsetzungen zur rückgekoppelten Auswahl

Festlegung vor dem ersten Fit. Die technische Erzeugung der
[Fortsetzungen](FORKS.md) läuft. Vier Implementierungsproben gingen dem
Start voraus, die künftigen Testprofile bleiben gesperrt. Die Ziele
dieses Experiments sind ausschließlich synthetische Kosten im Prüfstand.
Die folgenden Zahlen sind keine klinisch abgeleiteten Gewichte,
Risikogrenzen oder Empfehlungen.

## 1. Zwei Vorhersageaufgaben

Die Bedingung für die Aufnahme einer Meldung ist ein vollständiges
Fenster von 60 folgenden Takten in allen vier Kopien. Geplante
Sensorausfälle sind zulässig, dann haben alle vier Kopien an denselben
Takten fehlende Messungen. Aus der einzelnen Fortsetzung mit Stufe a
werden zwei ausschließlich nachträglich feststellbare Belastungen
berechnet.

- **O(a)** zählt alle beobachteten Sensortakte außerhalb 70–180 und
  alle Modelltakte außerhalb dieses Bereichs. Dazu kommen die Sensor-
  und Modellzeitpunkte über 250. Es handelt sich jeweils um Summen
  von Taktzahlen im Fenster. Die Modellzeit bleibt bei Ausfällen
  vollständig. Ein fehlender Sensortakt trägt zu keiner Summe bei.
- **L(a)** zählt Sensor- und Modelltakte unter 70, dazu dreifach die
  Sensor- und Modelltakte unter 54 und sechsmal die Anzahl der
  simulierten Rettungen. Ein Takt unter 54 zählt also auch unter 70.

Für jede Stufe 1, 2 und 3 sind die Zielwerte **O(a) − O(0)** und
**3 · (L(a) − L(0))**. Die Multiplikation mit drei ist bereits für
den Fit vorgesehen, damit die zweite Komponente bei der Aufteilung
eines Baums stärker ins Gewicht fällt. Ein Datensatz entspricht
einer Meldung mit sechs gemeinsam vorherzusagenden ganzen Zahlen in
der Reihenfolge O1, 3L1, O2, 3L2, O3, 3L3, jeweils als Differenz.
Gleiche Gewichte pro Meldung, keine Filterung nach Richtung oder
Ereignis. Gleiche Vorgeschichten in verschiedenen Störungsszenarien
werden nicht entfernt. Sie markieren mögliche verschiedene Zukünfte.
Die Zeilen sind abhängig. Es gibt keinen zufälligen Zeilensplit und
keine Aussage über die Sicherheit einer Einzelentscheidung aus
einem Fehler im Trainingsmaterial.

## 2. Zwei eingefrorene Wälder, veränderlicher Zustand

Je ein gemeinsamer Regressionswald für die sechs Zielgrößen.
[Alle 41 Merkmale](../Model/MEAL_MEMORY.md) für den vollständigen
Zustand und ausschließlich Positionen 0–2 für die Kontrolle ohne
Gedächtnis. In beiden Fällen bleibt der globale TA‑04-Regler aktiv.
Die Kontrolle entfernt **nur** den Zugriff des zusätzlichen
Mahlzeitenpfads auf frühere Informationen.

- Python mit scikit-learn 1.8.0, `RandomForestRegressor`, 48 Bäume,
  maximale Tiefe 7, mindestens 64 Trainingszeilen je Blatt,
  `max_features=0.75`, `criterion="squared_error"`,
  `bootstrap=True`, `random_state=20261227`, `n_jobs=1`.
  Alle übrigen Optionen auf Standardwerten. Keine Hyperparametersuche
  über Baumzahl oder Tiefe.
- Stabile Reihenfolge nach Profil, Startwert, Szenarioindex gemäß
  `meal_forks.SCENARIOS` und aufsteigendem Takt. Ganzzahlige Eingaben.
  Bei Verzweigungen wird die Schwelle abgerundet und links bei
  kleiner oder gleich fortgesetzt. Die Blattwerte werden in
  Tausendsteln der angepassten Ziele gespeichert, Rundung zum nächsten
  ganzzahligen Wert und bei Gleichstand zur geraden Zahl.
- Export in eine reine Zahlentabelle, kein Laden ausführbarer
  Fremdmodelle. Vor der Übernahme die Blattzuordnung jeder Zeile und
  jedes Baums gegen scikit-learn und die mittleren Zielwerte gegen
  die ungerundete Vorhersage prüfen. Die Rundung darf je Komponente
  höchstens 0,0005001 Fehler erzeugen. Zusätzlich Vorhersagen des
  Swift-Codes gegen die exportierte Rechenvorschrift prüfen.
- Der Wald wird während der Simulation nicht neu trainiert. Der
  Zustand vor jeder Meldung wird online neu gebildet. Hier lernt das
  System aus dem Verlauf über das Gedächtnis und die beiden bestehenden
  lernenden TA‑04-Komponenten. Ein vorgeschalteter Fit in Simulation
  ist keine individuelle Kalibrierung an einem realen Menschen.

## 3. Entscheidungsregel und Kandidaten

Sei B die Baumzahl und seien u und v die beiden exportierten,
über alle Bäume **summierten** Blattwerte je Stufe. Die ganzzahlige
Vergleichsgröße ist

```text
K(0) = 0
K(a) = 3 · u(a) + w · v(a) + 3 · 1000 · B · p · a
```

Gewählt wird das kleinste K. Bei Gleichstand hat die kleinere
Stufe Vorrang. Beim Ausfall der aktuellen Messung wird keine
Baumentscheidung getroffen und die gemeinsame Vorgabe beibehalten.
Auch eine solche Entscheidung wird korrekt für spätere
Zusammenfassungen erfasst. Eine fehlende Meldung löst keinerlei
zusätzliche Aktion aus. Eine Stufe kann nur die bereits vorgesehene
synthetische Einmalaktion verringern.

Neun Kandidaten in kartesischer Reihenfolge, äußere Schleife w in
(1, 3, 7), innere Schleife p in (0, 2, 6), Indizes 0–8. w gewichtet
die zusätzlichen Tiefs und Rettungen, p verlangt einen größeren
erwarteten Vorteil für das Auslassen eines größeren Anteils. Diese
Gewichte sind ausdrücklich Gegenstand der Erprobung.

## 4. Rückgekoppelte Auswahl, getrennt vom Fit

6 Profile × 6 neue Startwerte (9061–9066) × 14 Entwicklungsszenarien
× 2 Prüfregeln (fest, täglich) = **1.008 ganze acht Tage lange
Verläufe je Variante**. Je neun Kandidaten für beide Wälder, die
unveränderte Kombination und die feste Stufe 1 ergeben 20.160 Läufe.
Jede Variante erhält ihre eigene geschlossene Welt und beginnt mit
leerem Gedächtnis. Die vollständige äußere Folge einschließlich der
beiden Einlauftage muss innerhalb eines Falls übereinstimmen.

Auswahl ausschließlich unter den neun Varianten mit Gedächtnis.
Die Variante ohne Gedächtnis wird anschließend mit **denselben
Gewichten** als Kontrolle verglichen. Auch ihre eigene Rangfolge
bleibt sichtbar. Keine Auswahl des besseren von zwei Testarmen.

Die Bewertung verwendet die bisherige [TA‑04-Kostenfunktion](FORECAST_SEARCH.md)
auf den vollständigen Verläufen. Der Zeitmaßstab und die dortige
Behandlung nicht erkannter Änderungen bleiben erhalten. In den
Sechs-Stunden-Fenstern müssen jeweils 58 von 72 Werten die Schwelle
erreichen. Zwei Ergänzungen gelten ausschließlich für die Rangfolge
in diesem Versuch.

1. P wird **gegen die festgeschriebene Kombination** berechnet.
   Innerhalb jeder Modellfamilie über alle 14 Szenarien und beide
   Prüfregeln getrennt nach Kennzahl die mittlere gepaarte Differenz
   bilden. Positive Anteile für Sensor-TBR70, Sensor-TBR54,
   Modell-TBR70 und Modell-TBR54 in Prozentpunkten mit Gewichten
   6, 24, 4 und 16 summieren. Dazu je Familie das 0,8-Fache des
   positiven Anteils der Differenz der mittleren Rettungszahl.
   Exakte Brüche aus ursprünglichen Zählwerten und Nennern. Kein
   Ausgleich zwischen den Familien. Kleine P haben Vorrang. Falls kein
   Kandidat P = 0 erreicht, das offen ausweisen. Auch P = 0 schließt
   nachteilige Einzelszenarien nicht aus.
2. S übernimmt je Familie 65 % mittleren und 35 % mittleren Verlust
   der schlechtesten 20 % der Verläufe (auf ganze Fälle aufrunden).
   Hinzu kommt das Dreifache der positiven mittleren Differenz der
   Sensorzeit außerhalb des Ziels in Prozentpunkten gegenüber der
   Kombination. S ist das gleich gewichtete Mittel beider
   Familienwerte. Kleinere S entscheiden bei gleichem P, dann der
   kleinere Index.

## 5. Freigabekriterien

- Vollständige Aufnahme der 2.016 Basisverläufe mit allen
  verwendbaren und zensierten Meldungen. Vollständige Auswahlmatrix.
  Zuweisung und Zeilenidentität, Messabdeckung, Schwellen, Ereignisse,
  Kopplung der äußeren Einflüsse und Rechenschritte prüfen.
- Auf den Entwicklungsdaten für mindestens eine vollständige
  Startwertserie aller sechs Profile, aller 14 Szenarien und beider
  Prüfregeln **alle vier** später verwendeten prädiktiven Varianten
  über die Einzelverläufe unabhängig nachrechnen. Das ergibt mindestens
  672 weitere Kontrollen.
- Erst nach Festschreibung der Auswahl die Profile 301–308 öffnen,
  einschließlich der Original-Trio-Referenz. Keine erneute Auswahl
  aufgrund der Ergebnisse. Der [Hauptvergleich](FORKS.md) hat keine
  Verbindung zur Rangregel P oder S. Er verwendet weiterhin die 14
  vorgegebenen Bedingungen ohne Toleranz.
