# Orientierung in TrioAdapt

**Nur isolierte Technikversuche.** Kein Einsatz an Menschen oder
mit Insulin. Die Modelle beschreiben künstliche Organismen. Ein
synthetischer Sensorwert, ein Zustand des Modells und eine technische
Treiberantwort haben unterschiedliche Bedeutungen.

## Drei Wege durch das Projekt

1. **Die Forschungsfrage beantworten.** Mit den
   [festgelegten Kriterien](PROTOCOL.md) beginnen. Dann die
   [gepaarten Ergebnisse](Results/Analysis/README.md) mit den
   [Einzelfällen](Results/TA01/README.md) abgleichen. Die Übertragung
   auf die zweite Modellfamilie steht unter [TA‑03](Results/TA03/README.md).
   Die Tabellen tragen Namen der Versuchsteile, keine Rangfolge.
2. **Einen Verlauf auf dem iPhone untersuchen.** In Trios mittlerem
   Tab *Prüfstand* ein [Beispiel](BENCH.md) öffnen. Bei einem Vergleich
   zu Trio Quelle, Profil, Startwert, Szenario und Prüfregel beachten.
   Die Messungen kommen aus getrennten simulierten Rückkopplungen.
   [Gerätemenüs](DEVICE_MATRIX.md) braucht man dafür nicht.
3. **Die Arbeit fortsetzen.** [Arbeitsregeln](../AGENTS.md) und die
   jüngsten [Entwicklungsschritte](../DEVELOPMENT_LOG.md) lesen.
   Zuerst [versionierte Ergebnisse nachrechnen](Study/README.md#veröffentlichte-ergebnisse-ohne-simulation-reproduzieren),
   [vollständige CSV-Verläufe öffnen](Results/Originals/README.md),
   dann bei Bedarf [einzelne Originalrechnungen wiederholen](Study/README.md#originalrechnungen-einzeln-nachprüfen).
   Ein Ergebnis aus einer `*.partial.csv` bleibt bis zum Abschluss
   der vorgesehenen Gruppe von jeder Schlussfolgerung ausgeschlossen.

## Was wird verglichen?

Der [Weg durch die Architektur](ARCHITECTURE.md) erklärt, wie
sich der erste Regler vom Original unterscheidet. Zur
[Inbetriebnahme im isolierten Labor](IPHONE.md) gibt es einen
eigenen Einstieg.

Ein *Fall* ist eine Kombination aus virtuellem Profil, Startwert,
Störung, Modelloption und Prüfregel. Für einen Vergleich laufen zwei
eigene virtuelle Organismen mit denselben äußeren Reizen. Alle
nachfolgenden Rückwirkungen bleiben im jeweiligen Arm. Daher dürfen
auch die Glukoseverläufe auseinanderlaufen. Für die meisten Versuche
folgen auf 48 Stunden Einlauf sechs Tage Auswertung in Fünf-Minuten-Schritten.
Die kleinen Zahlen unabhängiger Profile bestimmen die Aussagekraft,
auch wenn sehr viele Einzelmessungen vorliegen.

| In den Dateien | Welche Frage beantwortet der Vergleich? |
|---|---|
| `trio` | Wie reagiert der [originale Algorithmus](README.md) von Trio 1.1.0 mit Autosens unter der beschriebenen Konfiguration? |
| `logarithmic`, `sigmoid` | Wie abhängig ist das Ergebnis von zwei alternativen Funktionen des Originals? |
| `adapt` gegen `trio` | Was ändert die **gesamte** erste neue Architektur gegenüber Trio? Das ist der Ausgangsvergleich in TA‑01. |
| `adapt` gegen `ablation` | Welchen zusätzlichen Unterschied macht das Lernen innerhalb dieser neuen Architektur? |
| `combined` | Was leisten die reversible Bedarfsschätzung und die online angepasste Prognose zusammen? TA‑04 prüft beide auch einzeln. |
| `memory` | Was ändert eine zusätzliche Entscheidung bei gemeldeten Mahlzeiten? Das verändert auch die Aufgabenverteilung im Vergleich zu Trio. |
| `regime`, `regimeMemory` | Was bewirkt eine Verteilung über Ausgangslage und Dauer einer Störung anstelle einer einzelnen Bedarfsschätzung? Das zweite Verfahren bezieht die Mahlzeitenkomponente ein. |
| `pool` gegen `equal` | Verbessern zeitabhängige Gewichte für fünf Schätzer ihren gemeinsamen Verlauf? |
| `onlineBand` gegen `staticBand` | Verbessern aus späteren Messungen gelernte Prognosegrenzen eine sonst identische virtuelle Zusatzsuche? |

Die Varianten entwickeln sich in mehreren Schritten. Eine spätere
Auswertung mit bereits gesehenen Profilen bleibt explorativ. Ergebnisse
über unterschiedliche Kohorten, Regelvarianten oder teilweise
wiederverwendete Verläufe werden nicht zusammengezählt.

## Von der Frage zu Protokoll und Messdaten

| Teil | Gegenstand und Plan | Auswertung |
|---|---|---|
| TA‑01 | [Dauerhafte und eintägige Änderungen](PROTOCOL.md) mit [vorheriger Auswahl](Study/SEARCH.md) | [Pilot](Results/Pilot/README.md) · [Auswahl](Results/Search/README.md) · [Hauptfälle und Zusatzpläne](Results/TA01/README.md) |
| TA‑02 | [Zwei dynamische Optionen von Trio](Study/DYNAMIC.md) | [Abhängigkeit von der Referenz](Results/TA02/README.md) |
| TA‑03 | [Übertragung auf eine andere Modellfamilie](Study/TRANSFER.md) | [Hovorka](Results/TA03/README.md) |
| TA‑04 | [Rückkehr und Prognose](Study/FORECAST.md) mit [eigener Auswahl](Study/FORECAST_SEARCH.md) | [Neue virtuelle Profile](Results/TA04/README.md) |
| TA‑05 | [Seltenere feste Prüftermine](Study/CADENCE.md) | [Änderungen und Folgekosten](Results/TA05/README.md) |
| TA‑06 | [Mehrdeutige Signale](Study/AMBIGUITY.md), [Messfehler](Study/SENSOR.md) und [Mahlzeitenabstand](Study/MEAL_TIMING.md) | [Drei Beobachtungsprobleme](Results/TA06/README.md) |
| TA‑07 | [Parallele Verläufe ab einer Mahlzeit](Study/FORKS.md) und [Auswahl](Study/FORK_SELECTION.md) | [Gedächtnis und Vergleichsarme](Results/TA07/README.md) |
| TA‑08 | [Position und Länge von Messlücken](Study/GAPS.md) | [Verlust des Lernzustands](Results/TA08/README.md) |
| TA‑09 | [Gelernte Ankündigung](Study/NOTICE.md) und [erreichbare Entscheidungen](Study/REVIEW_BOUND.md) | [Vorhersage](Results/TA09/README.md) · [Garantierte Auslassungen](Results/TA09/Timing/README.md) |
| TA‑10 | [Unbekannte Ausgangslage und Dauer](Study/REGIMES.md), [Beobachtung](Study/REGIME_TRACKING.md), [Rückkopplung](Study/REGIME_FEEDBACK.md), [Wiederholung](Study/REGIME_REFERENCE.md) | [Zustandsschätzung](Results/TA10/README.md) · [Eigene Wirkung](Results/TA10/Feedback/README.md) · [Frühere Aufgaben](Results/TA10/Reference/README.md) |
| TA‑11 | [Gegenläufige Startabweichungen](Study/OFFSET.md) | [Gemeinsame Reizfolge](Results/TA11/README.md) |
| TA‑12 | [Alle 32 Teilmengen von fünf Terminen](Study/NECESSITY.md) | [Rückblickende Untergrenze](Results/TA12/README.md) |
| TA‑13 | [Parallelverlauf ohne Störung](Study/PAIRED_TIME.md) | [Anhaltende Abweichungen und Rückkehr](Results/TA13/README.md) |
| TA‑14 | [Vorausschauendes Auslassen eines Eingriffs](Study/DEFERRAL.md) | [Prüfung der Folgen](Results/TA14/README.md) |
| TA‑15 | [Kriterien im selben Einzelfall](Study/JOINT_CASES.md) | [Schnittmenge und Tagesverläufe](Results/TA15/README.md) |
| TA‑16 | [Erreichbarkeit der Faktorschwelle](Study/FACTOR_BOUNDS.md) | [Strukturelle Grenzen](Results/TA16/README.md) |
| TA‑17 | [Gegenüberstellung der virtuellen Rückmeldungen](Study/ACTUATION.md) | [Relative Tagesbilanz](Results/TA17/README.md) |
| TA‑18 | [Gleicher Vorlauf für beide Verfahren](Study/CERTAINTY.md) | [Termine und ausgeführte Änderungen](Results/TA18/README.md) |
| TA‑19 | [Ganze Profile neu gewichten](Study/PROFILE_WEIGHTS.md) | [Einfluss einzelner Profile](Results/TA19/README.md) |
| TA‑20 | [Gemeinsamer erster Prüftermin](Study/FIRST_REVIEW.md) | [Folgen der anfangs unbekannten Dauer](Results/TA20/README.md) |
| TA‑21 | [Gewichte für fünf Modelle lernen](Study/POOLING.md) | [Stundenprognose und Glukoseverlauf](Results/TA21/README.md) |
| TA‑22 | [Zwei Horizonte und getrennte Prognosegrenzen](Study/BANDS.md) | [Fehler, Entscheidungen und Glukosezeiten](Results/TA22/README.md) |
| TA‑23 | [Kleine Verschiebungen der Tagesregel](Study/REVIEW_SENSITIVITY.md) | [Grenzen der eingesparten Änderungen](Results/TA23/README.md) |
| TA‑24 | [Dieselbe Modellminute in beiden Läufen](Study/CLOCK_OVERLAP.md) | [Was eine kleine Zeitdifferenz verdeckt](Results/TA24/README.md) |
| TA‑25 | [Lernen bei konstantem und verändertem Bedarf](Study/LEARNING_CONTRAST.md) | [Was der Wechsel zusätzlich verändert](Results/TA25/README.md) |
| TA‑25b | [Derselbe konstante Vergleich bei allen Tagesregeln](Study/STABLE_BOUNDS.md) | [Grenzen des zusätzlichen Abstands](Results/TA25b/README.md) |
| TA‑25c | [Abweichende Rückkopplung neu simulieren](Study/RULE_COMPLETION.md) | [Vollständige Tagesregeln in der Hauptgruppe](Results/TA25c/README.md) |
| TA‑26 | [Eine Wahl je Profil](Study/PROFILE_ASSIGNMENT.md) | [Vollständige Aufzählung und Wahl ohne den Prüfstart](Results/TA26/README.md) |
| TA‑27 | [Erster Treffer und späterer Rückfall](Study/SIGNAL_PERSISTENCE.md) | [Halten in beiden Richtungen und Rückkehr nach Impulsen](Results/TA27/README.md) |
| TA‑28 | [Schätzer am bekannten Ende zurücksetzen](Study/RETURN_STATE.md) | [Welcher Verlust trotz Kenntnis des Endes bleibt](Results/TA28/README.md) |

## Wie schnell ist die Anpassung?

Dafür gibt es drei verschiedene Uhren. Am Beispiel einer Störung
über 24 Stunden werden sie besonders gut sichtbar.

- **Interner Faktor, TA‑01 und TA‑16.** Hat sich die Schätzung
  während der Störung in die passende Richtung bewegt? Liegt sie
  anschließend wieder nahe am eigenen Ausgangswert? Die Schwelle
  bezieht sich bei Trio auf Autosens und bei TrioAdapt auf einen
  anderen Schätzer. Beide Faktoren haben unterschiedliche Grenzen.
  Ein erster Treffer kann wieder verloren gehen. [TA‑27](Results/TA27/README.md)
  prüft deshalb auch alle folgenden Fenster. Wer die Reaktion nach
  48 Stunden beurteilen will, kann auf der [Website](../Website/index.html#ueberblick)
  die Uhr auf 48 stellen und von „Erster Treffer“ zu „Bis Ende gehalten“
  wechseln. Die zweite Messung braucht den gesamten Sechstageverlauf.
- **Virtuelle Rückmeldung, TA‑17.** Wie stark weicht die Summe
  eines ganzen Tages vom gleichen Tag eines ungestörten Vergleichslaufs
  desselben Verfahrens ab? Die drei Komponenten können einander
  aufheben. Das Ergebnis ist ein relatives Maß aus der Simulation.
- **Glukose, TA‑13.** Wann bleibt der Abstand zum ungestörten
  Vergleichslauf bis zum Beobachtungsende klein? Dafür müssen in jedem
  späteren Sechsstundenfenster mindestens 58 von 72 Wertepaaren höchstens
  10 mg/dl auseinanderliegen. Bei einem zu großen Abstand im letzten
  Fenster bleibt die Rückkehr offen.
  Der Rückblick bis zum Versuchsende ist dem Regler nicht zugänglich.

Die Zeit von 70 bis 180 mg/dl einschließlich und die Zeiten unter
70 sowie unter 54 mg/dl bleiben eigene Endpunkte. Zwei Verläufe
können nahe beieinander und zugleich außerhalb des Zielbereichs liegen.
Eine Differenz von einem Prozentpunkt entspricht bei vollständiger
Beobachtung 14,4 Minuten am Tag. Die beiden niedrigen Bereiche
überlappen. Ihre Zeiten werden nie addiert.

Für den direkten Vergleich am selben Zeitpunkt beantwortet
[TA‑24](Results/TA24/README.md) eine andere Frage als TA‑13.
Ein Beispiel aus den Profilen 301 bis 308 bei dauerhaft sinkendem
Bedarf mit täglicher Prüfung zeigt das. In sechs Tagen ist im
Mittel nur das Mahlzeitengedächtnis während 273,75 Minuten im
Sensorziel und nur Trio während 270 Minuten. Die Nettodifferenz
von 3,75 Minuten verrät den Umfang der zeitlichen Unterschiede
nicht. Die [Aufteilung](Study/CLOCK_OVERLAP_RUN.md) lässt sich bis
zum Tag und dem einzelnen Modellpaar verfolgen.

## Was bedeutet weniger Aufwand?

Fünf tägliche Gelegenheiten können zu null, einer oder mehreren
Änderungen führen. In der Simulation verhindert eine Sperrfrist
weitere Änderungen direkt nach einem Eingriff. Unter diesem Modell
kann ein Verfahren mit weniger Eingriffen sogar mehr offene Termine
haben. Deshalb werden verschiedene Fragen getrennt geprüft.

| Fragestellung | Wo nachsehen? |
|---|---|
| Wie viele Änderungen führt dieselbe Regel wirklich aus? | TA‑01 mit täglicher Prüfung sowie die strengere und die weniger strenge Regel in `settings` |
| Welche Folge hat ein vorab ausgedünnter Kalender? | TA‑05 |
| Welche Termine kann man rechtzeitig streichen, ohne die Entscheidung zu verändern? | TA‑09b und TA‑18, beide Verfahren mit demselben Vorlauf |
| Welcher Plan hätte im Nachhinein ausgereicht? | TA‑12, mit vollständiger Kenntnis der simulierten Folgen |
| Was passiert, wenn eine Entscheidung bewusst verändert wird? | TA‑14, mit erneuter Simulation ab dem Eingriff |
| Profitieren dieselben Fälle bei beiden Richtungen und allen Zielgrößen? | TA‑15 und TA‑19 |
| Wann erzwingt die anfangs unbekannte Dauer einen Kompromiss? | TA‑20, mit TA‑12 und TA‑13 |
| Hilft die laufende Umgewichtung des Schätzers? | TA‑21, Steuerung aus TA‑01 |
| Was lernt ein Regler aus dem späteren Fehler seiner vorhergesagten Grenzen? | TA‑22, gesonderte Prüfung von Vorhersage und Zusatzsuche |
| Ändert schon ein Messpunkt mehr oder weniger an der Tagesgrenze die Aussage? | TA‑23, alle 81 gemeinsamen Regeln und derselbe Glukoseverlauf nur bis zur abweichenden Änderung |
| Entsteht der Vorteil erst beim Wechsel? | TA‑25 bis TA‑25c, gleiches Profil mit konstantem Bedarf als zusätzlicher Bezug |
| Könnte für verschiedene Profile ein anderer Entwurf genügen? | TA‑26, alle Zuordnungen und davon getrennt vier Regeln für ausgeblendete Startwerte |
| Wie oft geht eine schnelle Reaktion später verloren? | TA‑27, erster und letzter Übergang für dasselbe Profil unter allen fünf Bedingungen |

Keine dieser Größen beobachtet Menschen, Bildschirmzeit oder die
subjektive Belastung. Auch eine unveränderte TIR schließt zusätzliche
Tiefs oder zusätzliche simulierte Rettungen nicht aus.

## Welche Annahme lohnt sich als Nächstes?

**Vom Vorschlag zur Gegenprobe.** Der wichtigste
offene Fall ist die Zeit unmittelbar nach dem Ende eines kurzen
Minderbedarfs. Schon in der Hauptgruppe fehlen am Folgetag bei festem
Profil im Mittel [3,722 Prozentpunkte Zielzeit](Results/Analysis/README.md).
Das sind rund 54 Minuten an diesem Tag. Ein Verfahren kann die
Änderung zutreffend erkennen und trotzdem zu lange mit ihrer Fortdauer
rechnen. Die folgenden Fragen sind Hypothesen für künstliche Modelle.
Sie begründen keine Änderung an einer Therapie.

| Was wäre zu trennen? | Befund | Entscheidende Gegenprobe |
|---|---|---|
| Informationsmangel und Fehler des Schätzers | Bei entgegengesetzten Änderungen erzeugt ein konstruierter Sensorfehler in der Hauptgruppe im Median 130 Minuten lang identische Beobachtungen. Die Grenzen für dieses Beispiel sind 20 mg/dl Abweichung und 2 mg/dl Änderung je fünf Minuten. [TA‑06](Results/TA06/README.md) | Bei identischer Vorgeschichte müssen beide Welten bis zum ersten unterscheidbaren Eingang dieselbe Entscheidung erhalten. Den Fehler erst danach getrennt ausweisen. |
| Änderung des Bedarfs und Nachwirkung früherer Entscheidungen | Gleiche Faktoren können mit verschiedener virtueller Abgabe und anderen Glukoseverläufen einhergehen. [TA‑13](Results/TA13/README.md), [TA‑17](Results/TA17/README.md), [TA‑27](Results/TA27/README.md) | Am bekannten Ende einer künstlichen Störung den vollständigen Simulationszustand kopieren. Nur im diagnostischen Zweig die Annahme über die Fortdauer zurücksetzen. Beide Zweige behalten ihre gesamte bisherige Wirkung. Diese Kenntnis der Zukunft disqualifiziert den Zweig als regulären Vergleichsarm. |
| Prognosegüte und Regelwirkung | Bei 42 von 86 verbesserten Prognosen verschlechterte sich im getrennten Regelkreis mindestens eine der drei Sensorzeiten gegenüber den festen Prognosegrenzen. [TA‑22](Results/TA22/README.md) | Den neuen Schätzer zuerst auf identischen Beobachtungen mit festen Grenzen vergleichen. Danach dieselben Varianten mit eigener Rückkopplung, auch ohne Nachlernen, über alle Tage prüfen. |
| Vermiedener Termin und vermiedene Arbeit | Bei 277 simulierten Auslassungen blieben nach Prüfung des Folgetags 46 günstige, 56 neutrale und 175 ungünstige Verläufe. [TA‑14](Results/TA14/README.md) | Für beide Regler dieselbe Terminregel anwenden. Termine, Änderungen, spätere Ersatztermine und Auswirkungen auf Glukose und Rettungen getrennt zählen. |

Den zweiten Test haben wir in [TA‑28](Results/TA28/README.md)
durchgeführt. In der Hauptgruppe sinkt der mittlere Verlust nach
Minderbedarf von 53,59 auf 20 Zielminuten. Im Beispiel 009/4104
bleiben 210 von 235 Minuten Verlust. Zudem nimmt in beiden Familien
die niedrige Zeit gegenüber dem unveränderten Lernverfahren zu.
Für weitere Versuche ist damit auch der Verlauf vor Störungsende
relevant. Die Gegenprobe selbst liefert keine umsetzbare Regel.

Für eine spätere Bestätigung neue Profile, Startwerte und bisher
unbekannte Störungsdauern reservieren. Hypothese, Auswertung und
Kriterien vor der ersten Einsicht festschreiben. Die bekannten
Gruppen dienen dann der Entwicklung und Gegenprüfung. Selbst
[alle Profilzuordnungen](Results/TA26/README.md) mit Zugriff auf
die Ergebnisse sagen nichts darüber aus, welches Verfahren für ein
bisher ungesehenes Profil angemessen wäre.

## Welche Datei gehört zu welchem Experiment?

Die Plannamen sind Teil der Prüfschlüssel. Die Zahl bezeichnet
vollständige Modellverläufe **je vorgesehenem Originalarm**. Sie
beschreibt die Planung, keinen Fortschrittsstand.

| Plan | Gruppe | Verläufe | Rolle |
|---|---|---:|---|
| `pilot` | 001–002 | 40 | Entwicklung und Fehlersuche |
| `primary` | 003–010 | 320 | Hauptvergleich, vier Startwerte pro Profil, außerdem je 320 für zwei dynamische Optionen |
| `stress` | 003–010 | 256 | 16 Störungen bei festem Profil |
| `settings` | 003–010 | 64 | alternative Schwellen der täglichen Prüfung |
| `model` | 003–010 | 96 | andere Anfangsannahmen oder keine simulierte Rettung |
| `transfer` | 101–108 | 160 | zweite Modellfamilie |
| `validation` | 201–208 | 80 | neue Profile für die Rückkehrschätzung und die Prognose |
| `cadence` | 201–208 | 40 | Kalendervergleich zum täglichen Arm aus `validation` |
| `coordination` | 301–308 | 80 | neue Profile für den Mahlzeitenvergleich |
| `offset` | 401–404 | 80 | zwei Startabweichungen je Profil, gemeinsame äußere Reize |

**1.856 vorgesehene Originalverläufe** in zwölf Gruppen einschließlich
Pilot und beider dynamischer Optionen. Der [Bestandsprüfer](Study/reference_index.py)
kontrolliert Gruppen, Stimuli und die in der App hinterlegten
[Referenzpakete](../Trio/Resources/TrioAdapt/). In der App gibt es
eine Teilmenge dieser Versuche. Die Studie enthält zusätzliche
Belastungstests und Auswertungsvarianten.

### Weniger niedrige Minuten und trotzdem mehr Tiefphasen

Das [Beispiel 202 / 9101](BENCH.md#zeitlich-versetzte-niedrige-werte-im-einzelfall)
zeigt die Unterschiede direkt in der App. Die Kombination kommt
im Sensor auf 25 Minuten weniger unter 70 mg/dl als Trio und
auf sieben statt vier Abschnitte ab 15 Minuten. Im simulierten
Modellplasma steigt die niedrige Zeit um 130 Minuten. Der
[Vergleich nach Zeit und Häufigkeit](Results/Exposure/README.md)
beschreibt die komplette Gruppe. Die
[Messregeln](Study/EXPOSURE.md) trennen Lücken und Überschneidungen.

## Den Code entlang eines Falls lesen

1. [Virtuelle Reize](../Trio/Sources/APS/TrioAdapt/Scenario.swift),
   [erstes Modell](Model/README.md), [zweites Modell](Model/HOVORKA.md).
2. [Versuchsablauf](../Trio/Sources/APS/TrioAdapt/Trial.swift),
   [Trio-Adapter](../Trio/Sources/APS/TrioAdapt/Reference.swift) und
   [prädiktiver Regler](../Trio/Sources/APS/TrioAdapt/Control/PredictiveController.swift).
3. [Tagesbeobachtung](../Trio/Sources/APS/TrioAdapt/Control/DailyEstimate.swift),
   [Rückkehr](Model/RETURN.md), [Prognosefehler](Model/CALIBRATION.md),
   [Mahlzeit](Model/MEAL_MEMORY.md), [Zustandsfilter](Model/REGIME_INPUT.md).
4. [Auswertung eines Laufs](Study/metrics.py),
   [gepaarte Schätzung](Study/inference.py) und
   [Datenprüfung](Study/verify_results.py).
5. [Bestehende App](../Trio/Sources/Modules/TrioAdapt/TrioAdaptDashboard.swift),
   [technische Geräteprüfung](../Trio/Sources/APS/TrioAdapt/Bench/BenchLink.swift)
   und [Prüfung der App-Grenzen](Support/check_isolation.py).

Die Algorithmen sind Modellversuche. Ein bestandener Swift-Test zeigt
eine geprüfte Eigenschaft der Software. Ein erfolgreicher iOS-Build,
eine Messung an physisch getrennter Hardware und eine klinische
Untersuchung wären jeweils eigenständige Nachweise.
