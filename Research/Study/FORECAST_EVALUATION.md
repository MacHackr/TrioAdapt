# TA‑04 · Was bewirken die beiden Lernverfahren?

Ergänzende Messung zum [Plan](FORECAST.md), festgelegt während der
zweiten Auswahlstufe. Ziel ist zu erklären, welche Teile der Kombination
wirken und ob sich die verzögert ausgewerteten Prognosefehler reduzieren.
Diese Diagnose beeinflusst weder die Auswahl noch den Hauptvergleich mit
Trio. Neue Profile und wiederverwendete Fallgruppen bleiben getrennt.

## Faktorielle Auswertung

Für jede Kombination aus Profil, Startwert, Szenario und Prüfregel
bezeichne A den gesperrten Regler von TA‑01, B die zusätzliche
Schätzung der Rückkehr, C ausschließlich die Prognoseanpassung und D
beide Verfahren zusammen. Das vollständig abgeschaltete Lernen ist eine
weitergehende Ablation, außerhalb dieser vier Gruppen. Die Ergänzungen
wirken in einem geschlossenen System. Eine Änderung beeinflusst sowohl
die spätere Beobachtung als auch das weitere Lernen.

Für jede Zielgröße folgende Kontraste **innerhalb** desselben Vierers
bilden. Erst danach die Profilmittel und gepaarten Bootstrap-Intervalle
berechnen, mit denselben Ziehungen wie in TA‑01.

| Kontrast | Rechnung | Bedeutung |
|---|---|---|
| Rückkehr | ((B − A) + (D − C)) / 2 | Durchschnitt über beide Prognosevarianten |
| Prognose | ((C − A) + (D − B)) / 2 | Durchschnitt über beide Bedarfsschätzungen |
| Zusammenspiel | D − B − C + A | Abweichung von additiven Effekten |
| Summe | D − A | tatsächlicher Unterschied beider vollständigen Varianten |

Die Summe der beiden gemittelten Effekte muss vor Rundung exakt D − A
entsprechen. Für Zeitanteile werden die ganzzahligen Zähler rekonstruiert.
Analysiert werden Zielzeit, Zeit unter 70 und 54 am Sensor und im Modell,
Änderungszahl, Rettungen und Zielzeit sowie tiefe Werte am zweiten Tag.
Zeit bis zur Erkennung bzw. Rückkehr nur bei festem Profil unter
Einbeziehung der Fälle ohne Treffer. Kein Zusammenfassen von Mehr- und
Minderbedarf in der Hauptaussage. Das Vorzeichen des Zusammenspiels ist
nur mit Kenntnis der jeweiligen Messgröße interpretierbar.

## Vorab ausgegebene Korrektur gegen das eigene Grundmodell

Auf den 40 Verläufen mit festem Profil der neuen Gruppe 201–208 für C
und D jeweils sieben Horizonte von 30 bis 210 Minuten untersuchen.
Maßgeblich für den Einschluss ist der **Zeitpunkt der Rückmeldung** in
den sechs Auswertungstagen. Bereits vor dem Wechsel abgegebene Prognosen
können daher Teil der ersten Stunden sein. Ein nachträglicher Ausschluss
schlechter Anfangsprognosen ist nicht vorgesehen.

Die [Zuordnung der realisierten Wirkung](../Model/CALIBRATION.md)
vergleicht den Modellwert und die zum Prognosezeitpunkt bereits geschätzte
Korrektur jeweils mit derselben später beobachteten, gefilterten Glukose.
Das ist eine gepaarte Restfehlerprüfung entlang der eingetretenen Folge.
Sie ist kein Nachweis einer freien Vorhersage des späteren Sensorwerts.
Die erst im Verlauf bekannten virtuellen Folgeeingaben werden beim Bewerten
als realisierte Größen berücksichtigt. Das separate Quantil der
Überschätzung ist Teil der Planung und keine Verschiebung des geschätzten
Mittelwerts.

- Mittlerer absoluter Fehler vor und nach Korrektur in mg/dl.
- Anteil der Überschätzungen um mehr als 20 mg/dl in beiden Fassungen.
- Zahl auswertbarer Prognosen und Anteil an maximal 288 möglichen
  Halbstundenrückmeldungen. Meldungen und Rettungen verkürzen zusammenhängende
  Abschnitte. Der Verlust auswertbarer Fälle kann selbst vom Regler abhängen.
- Pro Fall und Horizont zunächst den Mittelwert ermitteln. Innerhalb
  einer Gruppe von acht anschließend alle Profile gleich gewichten.
  Fehlende auswertbare Rückmeldungen oder zurückgesetzte Zähler im
  lückenlosen Versuchsplan sind ein Prüfgrund. Keine stille Auslassung.
- Die Messung läuft im Paketwerkzeug ohne Zugriff des Reglers auf das
  virtuelle Stoffwechselmodell. Der beobachtete Verlauf muss denselben
  Rohdaten-Hash wie die zugehörige reguläre Simulation besitzen.

Eine Korrektur kann Prognosefehler verkleinern und trotzdem ungünstige
Eingriffe hervorrufen. Die Wirkung auf Glukose und Tiefrisiko wird daher
ausschließlich an den vollständigen, getrennt simulierten Welten beurteilt.
