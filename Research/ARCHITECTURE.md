# Wie TrioAdapt eine Änderung des Bedarfs erkennt

Ein hoher Sensorwert kann zu einer Mahlzeit, einer verzögerten
Wirkung, einem Messfehler oder zu länger verändertem Bedarf passen.
Ein Verfahren, das jede Abweichung sofort als dauerhafte
Profiländerung interpretiert, würde dieselbe Reaktion auch bei
kurzen Störungen lernen. TrioAdapt trennt deshalb drei Fragen.

1. Welche Wirkung früherer Entscheidungen ist noch zu erwarten?
2. Weicht der letzte Tagesverlauf vom bisherigen Muster ab?
3. Welche Entscheidung bleibt in der nächsten Modellphase vertretbar,
   wenn die Schätzung ungenau ist?

Das sind Fragen für ein **virtuelles Experiment**. Der Regler kennt
keine realen Therapieparameter. Die Verfahren und die Zahlen in
diesem Text sind keine Handlungsanleitung für Menschen.

## Zwei Regelkreise für denselben Versuch

```mermaid
flowchart TB
    S["Gleicher Start, Mahlzeiten, Messstörungen und Bedarfswechsel"]
    S --> A["Virtueller Organismus A"]
    S --> B["Virtueller Organismus B"]
    A -->|Beobachtung| T["Trio 1.1.0"]
    B -->|Beobachtung| L["TrioAdapt"]
    T --> P["Virtuelle Pumpe A"]
    L --> Q["Virtuelle Pumpe B"]
    P -->|Bestätigte Wirkungseingabe| A
    Q -->|Bestätigte Wirkungseingabe| B
    A -.-> V["Nachträglicher Vergleich beider Verläufe"]
    B -.-> V
```

[Trial.swift](../Trio/Sources/APS/TrioAdapt/Trial.swift) hält
Messfolge, Störung und Modellzustand außerhalb des Reglers.
Beide Seiten beginnen mit derselben äußeren Versuchsvorgabe.
Bereits während der zwei Einlauftage können sie sich durch ihre
eigenen Entscheidungen auseinanderentwickeln. Ein Aufzeichnen
einer einzigen Sensorkurve und anschließendes Abspielen vor
beiden Reglern würde diesen Unterschied beseitigen.

Alle fünf Minuten erhält jeder Regler genau eine
[Observation](../Trio/Sources/APS/TrioAdapt/BenchSignals.swift).
Sie enthält die Zeit, den eventuell fehlenden Sensorwert,
gemeldete Mahlzeit und simulierte Rettung, die Information zum
Mahlzeitenanteil, das virtuelle Profil und die bisherige
Pumpenrückmeldung. Die verborgene Störung, das Modellplasma und
die zukünftigen Beobachtungen gehören nicht dazu. Die virtuelle
Pumpe quittiert, was tatsächlich im Modell ankommt. Damit
entwickelt der Simulator den Organismus fünf Einzelschritte
von je einer Minute weiter.

## Was gegenüber Trio geändert wurde

| Entscheidung | Trio v1.1.0 im Vergleich | TrioAdapt, erster festgelegter Entwurf |
|---|---|---|
| Verlauf auswerten | Originale Swift-Verarbeitung von Glukose, Insulin- und Mahlzeitengeschichte | Zwei vereinfachte Verzögerungsmodelle für die tatsächliche und die unter dem Profil erwartete Wirkung |
| Anpassung | Autosens im Originalablauf, mit einem 30-Minuten-Zwischenspeicher im Versuchsadapter | Stündliche Aktualisierung aus einem gleitenden Verlauf über bis zu 32 Stunden |
| Zukunft bewerten | Originale Prognosen und Verzweigungen des Trio-Rechenkerns | Gemeinsame Bewertung möglicher virtueller Aktionen über 42 Fünf-Minuten-Schritte |
| Veränderte Einstellung | Neuer virtueller Profilstand bei der nächsten Berechnung | Bisherige Wirkung bleibt im Modell. Die zusätzliche Bedarfsschätzung beginnt nach einer Profiländerung neu. |
| Ausgabe | Der Adapter übersetzt die ursprüngliche Bestimmung für die virtuelle Pumpe | Der Regler erzeugt direkt eine ausschließlich virtuelle Entscheidung. |

Der [Vergleichsadapter](../Trio/Sources/APS/TrioAdapt/Reference.swift)
kapselt den [ursprünglichen Rechenweg](README.md#pfad-im-original).
Die Simulation ersetzt die Außenwelt der App und definiert ihre
Konfiguration. Die 73 ursprünglichen Rechenquellen bleiben gleich.
Weder die realen Gerätetreiber noch die gesamte unveränderte
iPhone-App laufen in jedem Simulationsschritt mit.

## Ein Schritt durch den ersten Entwurf

**1 · Vergangene Wirkungen rekonstruieren.**
[DelayModel](../Trio/Sources/APS/TrioAdapt/Control/DelayModel.swift)
führt drei aufeinanderfolgende Zustände für die verzögerte
Insulinwirkung sowie einen schnellen und einen langsamen
Mahlzeitenpfad. Seine Zustände und Zeitkonstanten sind unabhängig
vom virtuellen Organismus. Bei fehlender Quittung oder zeitlich
inkonsistenter Messfolge kann der Regler die frühere Aktion
nicht als lückenlos bestätigt fortschreiben.

**2 · Eine Stunde abschließen.**
[NeedEstimator](../Trio/Sources/APS/TrioAdapt/Control/NeedEstimator.swift)
sammelt zwölf gültige Übergänge. Eine Stunde enthält die
geschätzte Wirkung, den nominellen Verlauf und Kennzahlen der
Sensorwerte. Die tägliche Schätzung berücksichtigt zusätzlich,
ob die Glukose trotz der beobachteten Wirkung höher oder tiefer
liegt als für diese Belastung erwartet. Die Korrektur ist
begrenzt. Der Tagesverlauf ist ein indirekter Hinweis auf
Bedarf, keine Messung der Insulinempfindlichkeit.

**3 · Dieselbe Phase des Vortags vergleichen.**
[DailyEstimate](../Trio/Sources/APS/TrioAdapt/Control/DailyEstimate.swift)
bildet das Verhältnis der **Summen** aus rekonstruierter und
erwarteter Wirkung. Es bleibt zunächst neutral. Nach zwölf
vollständigen Stunden kann eine Abweichung einfließen, nach
24 Stunden gibt es einen schwach gewichteten Ausgangswert.
Nach 32 zusammenhängenden Stunden lassen sich die letzten acht
Stunden mit denselben acht Stunden am Vortag vergleichen.

Eine Abweichung beschleunigt die Schätzung nur dann, wenn
sowohl der Abstand zum Tageswert als auch die Veränderung zum
Vortag in dieselbe Richtung zeigen. Ein wiederkehrendes
Frühstück kann vom Tagesmittel abweichen und dennoch dem
gestrigen Frühstück ähneln. Ein erstmals verändertes Frühstück
kann dagegen trotz des Vergleichs fälschlich als Bedarfswechsel
erscheinen. Eine Messlücke unterbricht das zeitliche Paar.

**4 · Eine Entscheidung unter Unsicherheit treffen.**
[PredictiveController](../Trio/Sources/APS/TrioAdapt/Control/PredictiveController.swift)
projiziert 210 Minuten. Er vergleicht mögliche Aktionen an 14
Zeitpunkten anhand von Zielabweichung, ungünstigem unterem
Verlauf und Stärke der Änderung. Niedrige Projektionen wiegen
stärker. Die Unsicherheit hängt unter anderem von der verfügbaren
Geschichte und dem Abstand zwischen kurzem und langem Verlauf ab.
Die untere Kurve ist eine Modellannahme ohne Garantie für den
tatsächlichen Verlauf. Im nächsten Zeitschritt beginnt die Suche
mit aktualisierten Daten erneut.

**5 · Die Wirkung des Lernens isolieren.** Die Kontrollfassung
`ablation` behält die Glukoserückmeldung, die Verzögerungen und
die Entscheidungssuche. Bedarfsschätzung und deren Unsicherheit
bleiben beim Anfangswert. Der Unterschied zu `adapt` umfasst
damit auch die Veränderung dieser Unsicherheit. Ein Vergleich
zwischen `adapt` und dem bereits selbst anpassenden Trio erfasst
zusätzlich die übrigen Architekturunterschiede. Der
[Vergleich mit konstantem Bedarf](Results/TA25/README.md)
zeigt, warum diese Trennung für die Deutung nötig ist.

## Welche Annahmen die Nachfolger prüfen

| Beobachtung | Geänderte Modellannahme | Gegenprobe |
|---|---|---|
| Ein schneller Schätzer kann nach einem kurzen Wechsel zu lange nachwirken. | Eine vorläufige Abweichung und die Prognosefehler werden getrennt aktualisiert. | [TA‑04](Results/TA04/README.md) prüft beide Teile einzeln und zusammen. |
| Ein einzelner Bedarfsfaktor kann zeitlich versetzte Mahlzeitenwirkungen verdecken. | Eine eigene Entscheidung bei gemeldeten Mahlzeiten nutzt die bisherige Mahlzeitengeschichte. | [TA‑07](Results/TA07/README.md) vergleicht das Gedächtnis mit Entscheidungen ohne diesen Verlauf. |
| Dasselbe Signal passt zu einer anfänglichen Fehlanpassung oder einer neuen Störung. | Eine Verteilung über Ausgangslage und Dauer ersetzt die eindeutige Zuschreibung. | [TA‑10](Results/TA10/README.md) und [TA‑11](Results/TA11/README.md) trennen Erkennung und Regelwirkung. |
| Ein Modell kann außerhalb seiner Entwicklungsbedingungen scheitern. | Fünf Modelle teilen sich die Prognose mit zeitabhängigen Gewichten. | [TA‑21](Results/TA21/README.md) hält eine gleichgewichtete Mischung dagegen. |
| Mittlerer Prognosefehler und ungünstige Verläufe können sich unterschiedlich entwickeln. | Zwei Prognosehorizonte erhalten getrennte, verzögert gelernte Grenzen. | [TA‑22](Results/TA22/README.md) prüft auch unveränderliche Grenzen mit identischer Suche. |

## Die Grenze zur bestehenden iPhone-App

Trios [Prüfstand](../Trio/Sources/Modules/TrioAdapt/TrioAdaptDashboard.swift)
und das Swift-Paket verwenden denselben Modellcode. Im
Einzelvergleich kann die App die archivierte Referenz laden
oder lokal neu rechnen. Im Gruppenvergleich rechnet sie die
experimentelle Seite neu. Die nachträglichen Kennzahlen und
Modellbereiche werden ausschließlich für die Auswertung verwendet.

Bei der [Geräteprüfung](BENCH.md) gibt es genau eine externe
Messfolge. Sie kann die zeitliche Verarbeitung bis zum APS-Takt
prüfen. Die virtuelle Entscheidung wirkt **nicht** auf das
physische Gerät zurück. Daraus kann kein zweiter Glukoseverlauf
und damit kein Wirksamkeitsvergleich entstehen. Ein Algorithmus
mit besserem Ergebnis in der Simulation ist weiterhin ein
Experiment.
