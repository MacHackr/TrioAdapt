# Prognosefehler nachträglich zuordnen

Der [Baustein für TA‑04](../../Trio/Sources/APS/TrioAdapt/Control/ForecastCalibration.swift)
lernt eine Korrektur des reduzierten internen Modells. Das
[Versuchsprotokoll](../Study/FORECAST.md) beschreibt den Anlass. Eine
korrekte interne Prognose ist weder eine klinische Zielgröße noch eine
Garantie für eine gute Entscheidung.

## Welche Abweichung soll gelernt werden?

Eine Prognose von 12 Uhr kennt spätere Eingriffe nicht. Um 14 Uhr kann
eine inzwischen ausgeführte Änderung den Messwert deutlich verschoben
haben. Ein bloßer Vergleich mit der Annahme von 12 Uhr würde auch die
Folgen dieser Änderung dem Modell als Fehler zurechnen. Hier wird bei
der späteren Auswertung der damalige interne Zustand festgehalten und
die realisierte Wirkung der Eingaben aus dem Verzögerungsmodell ergänzt.
Die Absichten der späteren Regleraufrufe und die wahren Werte der
simulierten Strecke benötigt die Rechnung nicht.

Bezeichne mit r den alle fünf Minuten verbleibenden Anteil des
Glukoseabstands zum internen Ruhewert R, mit p den verbleibenden
Anteil der kurzfristigen Störung. A und I sind die mit r diskontierten
Summen der modellierten Zuflüsse und Insulinwirkungen. Pro Schritt gilt
A(t) = r A(t−1) + a(t), entsprechend für I(t). Beide Summen sind bereits
in der internen Einheit der Glukosewirkung ausgedrückt. Der aktuelle
Bedarfsfaktor wird erst anschließend auf die Insulinwirkung angewandt.

Beim Ursprung s werden unter anderem die extrapolierte Glukose G*, der
Faktor D, die Störung b und die beiden Summen gespeichert. Nach h
tatsächlich abgeschlossenen Schritten wird mit t = s+h gerechnet.

```text
V(s,t) = R + rʰ (G*(s) − R)
       + b(s) Σⱼ₌₀…ₕ₋₁ r^(h−1−j) p^j
       + A(t) − rʰ A(s)
       − [I(t) − rʰ I(s)] / D(s)
e(s,t) = gefilterte Glukose(t) − V(s,t)
```

Der Fehler bezieht sich auf die Erklärung der eingetretenen Folge
durch das Modell. Die nachträgliche Verwendung der Quittungen bei der
**Bewertung** wäre bei einer Prognose zum Zeitpunkt s unzulässig.
Deshalb werden die Korrekturen bei s vorab gespeichert und die
beobachteten Fehler erst bei t zum Lernen freigegeben. Die später
tatsächlich abgerufenen Glukosewerte fließen nie rückwirkend in die
Entscheidung ein.

## Sieben getrennte Schätzungen

Die Horizonte sind 30, 60, 90, 120, 150, 180 und 210 Minuten.
Erfasst wird alle 30 Minuten. Eine Meldung über eine neue Mahlzeit
oder Rettung kann noch den gerade fälligen Wert liefern, danach werden
alle älteren offenen Zuordnungen verworfen. Ein Messausfall entfernt die
offenen Prognosen ebenfalls. Das verhindert eine Vermischung bekannter
Ereignisse. Unbemerkte Mahlzeiten oder Fehler in den Meldungen bleiben
eine Störquelle. Weniger auswertbare lange Intervalle, insbesondere nach
Rettungen, können die gemessene Prognosegüte verzerren.

Für jeden Horizont gibt es eine eigene rekursive lineare Regression
mit acht Merkmalen, positiver Anfangsregularisierung, exponentiellem
Vergessen und gekappter Abweichung beim Aktualisieren der Koeffizienten.
Eine begrenzte Schätzung wird zur Mitte der Vorhersage addiert. Daneben
wird für jeden Horizont das obere 85%-Quantil der zuletzt höchstens
64 vorab korrigierten Überschätzungen ermittelt. Es soll vor einer
wiederkehrend zu hohen Prognose warnen. Benachbarte Horizonte werden
linear interpoliert. Die Daten sind zeitlich abhängig und ausgewählt.
Das Verfahren verspricht keine feste statistische Abdeckung.

Erfasst werden der absolute Fehler mit und ohne Korrektur sowie die
Anzahl der Überschätzungen um mehr als 20 mg/dl. Die Fehler sind ein
interner Mechanismustest auf derselben realisierten Folge. Für Aussagen
über die Glukoseverläufe müssen beide Regler jeweils eine eigene
geschlossene Simulation steuern.

## Unabhängige Fehlerinjektion

[Tests](../../TrioTests/TrioAdaptTests/ForecastCalibrationTests.swift)
verwenden unter anderem ein exakt passendes lineares Modell über 600
Schritte mit wechselnden, bei Prognose unbekannten Folgeaktionen.
Sämtliche Horizonte müssen dann praktisch null Restfehler ergeben.
Weitere Tests prüfen den frühestmöglichen Lernzeitpunkt, Sperren bei
zusätzlichen Ereignissen, unterschiedliche Vorzeichen je Kontext,
isolierte Ausreißer und den Austausch des ältesten Quantilwertes.

```bash
Research/swift.sh test --filter ForecastCalibrationTests
```

## Eingänge der Regression

Die [Merkmale](../../Trio/Sources/APS/TrioAdapt/Control/ForecastLearning.swift)
umfassen eine Konstante, Abstand zum Ziel, aktuelle Steigung, noch erwartete
Wirkmenge über dem basalen Gleichgewicht, verbleibende gemeldete
Kohlenhydrate, gegenwärtigen Durchsatz der Insulin- und Nahrungspfade
sowie die geschätzte Bedarfsverschiebung. Bis auf die Konstante werden
sie skaliert und auf −2 bis +2 begrenzt. Es gibt keine Profilnummer,
Störungsart, Tagesuhr, künftige Wirkung oder Glukose des Simulators als
Eingabe.

Der gelernte Fehler gilt für einen einzelnen Horizont. Eine Korrektur
für 60 Minuten wird daher nicht in die Fortschreibung für 90 Minuten
übernommen. Die zusätzliche Reserve berücksichtigt nur den Anteil
des Fehlerquantils, der die bestehende modellbasierte Reserve übersteigt.
Nach einer Änderung des eingegebenen Profils bleiben verzögerte Mengen
erhalten. Die Zuordnung alter Fehler zur neuen Situation wird verworfen.
