# Den Rückweg eigens schätzen

Die [neue Bedarfsschätzung](../../Trio/Sources/APS/TrioAdapt/Control/ReversibleEstimate.swift)
in TA‑04 prüft, wann Informationen des vorangegangenen Tages durch
eine Richtungsänderung veraltet sein könnten. Das Verfahren kann
eine vorübergehende Störung nicht voraussehen. Es kann erst nach
einer gegenläufigen Beobachtung reagieren.

## Zwei unterschiedliche Hinweise

1. **Niveau.** Für eine Stunde werden zwei verzögerte Wirkungen
   verglichen. Eine ergibt sich aus den zurückgemeldeten virtuellen
   Eingaben. Die andere beschreibt die hypothetische Wirkung des
   hinterlegten Modellprofils bei den gemeldeten Mahlzeiten. Beide
   durchlaufen denselben Verzögerungsfilter. Ein begrenzter Beitrag
   der beobachteten Glukose kommt zur ersten Größe hinzu. Das Verhältnis
   wird begrenzt. Sein Abstand zu 1 geht mit einem Gewicht proportional
   zur erwarteten Wirkung in den Tageswert ein.
2. **Änderung.** Verglichen werden die jüngsten Stunden mit denselben
   Zeitabschnitten des Vortags. Je Stundenpaar zählt höchstens die
   kleinere der beiden erwarteten Wirkungen. Ein großer Einzelunterschied
   wird gekappt. Als Maß der Übereinstimmung dient das Verhältnis
   zwischen dem Betrag der gewichteten Summe und der gewichteten Summe
   aller Beträge. Ein weiterer Faktor berücksichtigt, wie viele Stunden
   die beobachtete Richtung stützen. Ein einzelner starker Ausschlag
   hat damit weniger Einfluss als ein wiederholtes gleichgerichtetes
   Signal.

Zeigen die Änderung und die Abweichung des kurzen vom langen Fenster
in dieselbe Richtung, zählt höchstens die kleinere der beiden Größen.
Bei gleicher Richtung wie der Tageswert darf sie die Verschiebung
verstärken. Bei entgegengesetztem Vorzeichen darf der Zusatz den
Tageswert höchstens auf neutral zurückführen. Erst das Tagesniveau
selbst kann einen Vorzeichenwechsel bestätigen. Das kann im Fall
eines echten Wechsels von Mehr- zu Minderbedarf auch zu langsam sein.

Ein rascher Anstieg ohne jüngere Mahlzeitenmeldung kann auf einen
anderen Einfluss hinweisen. Für einige Stunden sinkt dann das Gewicht
positiver Abweichungen. Die Kennzeichnung wirkt ausschließlich auf die
globale Schätzung. Sie meldet keine Mahlzeit und erzeugt keine eigene
Aktion. Die Fehlermöglichkeiten sind asymmetrisch. Ein echter Anstieg
kann ebenfalls abgeschwächt werden. Ein Sensordefekt kann unerkannt
bleiben.

## Tests und Grenzen

[Die isolierten Versuche](../../TrioTests/TrioAdaptTests/ReversibleEstimateTests.swift)
verwenden synthetische Verhältnisse, wiederkehrende Tagesphasen und eine
kontrollierte einzelne Störung. Sie prüfen auch einen Ausfall, einen niedrigen
Messwert und den Unterschied zwischen einem raschen Anstieg mit und ohne
vorangegangene Meldung. Das Ergebnis solcher Tests lässt noch keinen
Schluss auf die Glukose im geschlossenen Regelkreis zu.

```bash
Research/swift.sh test --filter ReversibleEstimateTests
```
