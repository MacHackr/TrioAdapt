# TA‑06a · Wie lange können zwei verschiedene Verläufe gleich aussehen?

Festlegung vor der Berechnung. Die Ergebnisse von TA‑04 zu Druck und
positiver Messabweichung motivieren eine grundsätzlichere Frage. Gibt
es bei einem realen Wechsel **im Modell** eine begrenzte Abweichung
des Sensors, die genau dieselben Eingaben wie in einer anderen Welt
erzeugt? Ein kausaler Regler kann auf zwei identische Vorgeschichten
mit gleichem Anfangszustand nicht unterschiedlich reagieren.

Das ist eine konstruktive Untergrenze der Mehrdeutigkeit für die
untersuchten Modellpaare. Sie ist weder eine Behauptung über die
Häufigkeit eines Sensorfehlers noch eine Grenze für die mittlere
Erkennungszeit eines statistischen Klassifikators. Die Zusatzstörung
wird gezielt konstruiert. Ein frühzeitiger Verdacht ist möglich, eine
eindeutige Zuordnung auf beiden Seiten eines solchen Paars jedoch nicht.
Es wird keine Regel für die Behandlung eines niedrigen Messwerts geändert.

## Literatur und Abgrenzung

Einordnung anhand der in Europe PMC hinterlegten Zusammenfassungen.

- [Mensh et al. 2013](https://doi.org/10.1177/193229681300700408)
  beschrieben bei parallelen Sensoren im Schlaf vor allem einzelne
  starke Abfälle, selten auch zu hohe Messwerte. Die kleine Untersuchung
  an Freiwilligen ohne Diabetes erlaubt keine Verallgemeinerung auf
  die heutigen Geräte oder eine Häufigkeit im Alltag.
- [Facchinetti et al. 2016](https://doi.org/10.1089/dia.2015.0250)
  modellierten Unterbrechungen und Druckartefakte anhand eines älteren
  CGM. Für Druck berichten sie einen Median von 45 Minuten und 24 mg/dl
  (5.–95. Perzentil 30–70 Minuten und 10–48 mg/dl). Das motiviert die
  getrennte Belastungsserie TA‑06b. Die unten konstruierten Abweichungen
  folgen keiner geschätzten Druckverteilung.
- [Baysal et al. 2014](https://doi.org/10.1177/1932296814553267) untersuchten
  die Echtzeiterkennung aus der Messfolge und
  [Turksoy et al. 2017](https://doi.org/10.1109/TBME.2016.2535412)
  die modellgestützte Fehlererkennung. Gute empirische Erkennungsraten
  widersprechen der hier betrachteten Mehrdeutigkeit in einzelnen Paaren
  nicht. Die jeweiligen Geräte, Datensätze und Kriterien unterscheiden sich.

## Konstruktion

Ausgangspunkt ist eine der bereits archivierten Simulationen mit
festem Profil und gewöhnlichem Sensorrauschen. Es gibt keinen Zugriff auf
Daten aus einer persönlichen Therapie. Von der ersten Minute an erhalten
beide Modellorganismen dieselben ausgeführten virtuellen Eingaben, dieselbe
Nahrung und dieselben eventuellen Rettungen. Die Bedarfsfaktoren können
sich unterscheiden. Bezeichne die erwarteten interstitiellen Werte vor
der Messung mit I₁ und I₂ und das bereits simulierte Rauschen mit N.

```text
e(k)  = I₁(k) − I₂(k)
Y₁(k) = Q(I₁(k) + N(k))
Y₂(k) = Q(I₂(k) + N(k) + e(k))
```

Q bezeichnet die gesamte Rundung und Begrenzung auf 39 bis 400 mg/dl
wie im bisherigen Simulator. e wird nur im zweiten Messkanal eingefügt.
Es verwendet die beiden gerade erreichten Modellzustände, niemals einen
zukünftigen Zustand. Alle dem Regler vorliegenden Messungen sind dadurch
gleich. Die Prüfung kontrolliert die Gleichheit auch nach Gleitkomma-
rechnung und Rundung. Das Auslesen der beiden verborgenen Zustände ist dem
Versuchsaufbau vorbehalten. Weder der Regler noch die App erhalten diese
Zusatzinformation.

Vor der ersten Abweichung des Bedarfs gilt e = 0. Es werden vier
**frei gewählte mathematische Grenzen** für die zusätzliche Störung
untersucht. Alle Bedingungen schließen die Grenze ein.

| Betrag höchstens (mg/dl) | Änderung je fünf Minuten höchstens (mg/dl) |
|---:|---:|
| 5 | 0,5 |
| 10 | 1 |
| **20** | **2** |
| 30 | 3 |

Die Zeit beginnt an der Grenze, an der der Bedarf beider Organismen
erstmals unterschiedlich geregelt wird. Die Messung unmittelbar davor
liegt im Zeitpunkt null. Endpunkt ist der erste Messtakt, an dem
mindestens eine Grenze überschritten wird. Bei durchgehender Einhaltung
wird bei 72 Stunden rechtszensiert. Bis zum ersten ausgeschlossenen Takt
müssen die Eingaben, Entscheidungen, Empfangsbestätigungen und Rettungen
des geschlossenen zweiten Laufs mit dem ersten vollständig identisch
sein. Bei Überschreitung der größten Grenze endet das Experiment für das
Paar. Ein nachträglicher Ausgleich oder Neustart ist nicht zulässig.

Bei der Grenze 20 / 2 wird zusätzlich gezählt, wie häufig der Sensor
mindestens 70 meldet, während die zweite Modellglukose am Messtakt unter
70 bzw. 54 mg/dl liegt und die erste Modellglukose mindestens 70 beträgt.
Die Zahl gilt nur für den gleich gehaltenen Zeitraum. Separat die
Intervalle nach einer und nach sechs Stunden sowie das erstmögliche
Auseinanderlaufen der gerundeten Signale ohne die gezielte Störung
angeben. Falls vor dem Abbruch keine natürliche Differenz eintritt,
ist auch diese Beobachtung zensiert.

## Fallmatrix und Prüfung

Die älteren Profilgruppen sind bekannt. Es handelt sich um eine
nachträgliche Mechanismusanalyse, keine neue unabhängige Bestätigung.
Alle 32 Kombinationen aus Profil und Serie aus TA‑01, 16 aus TA‑03 und
acht aus TA‑04. Festes Profil, `adapt` und `combined` einzeln. Für jede
dieser 112 Kombinationen werden neun Paare berechnet.

| Erster Verlauf | Zweiter Verlauf | Beginn der Messung |
|---|---|---|
| stabil | Anstieg, Abfall, Rampe aufwärts, Rampe abwärts, sechs Stunden Anstieg, sechs Stunden Abfall | Ende des Einlaufs |
| dauerhaft +25 % | dauerhaft −25 % | Ende des Einlaufs |
| dauerhaft +25 % | 24 Stunden +25 %, dann Rückkehr | Ende des ersten Auswertungstages |
| dauerhaft −25 % | 24 Stunden −25 %, dann Rückkehr | Ende des ersten Auswertungstages |

- 336 archivierte Verläufe der beiden Entwürfe müssen den bekannten
  Rohdaten-Hashes entsprechen. Der Name „erster Verlauf“
  bezeichnet hier den Ausgang des Modellpaars, **keinen** Trio-Arm.
  Die Argumentation setzt nur einen deterministischen kausalen Regler
  mit denselben Beobachtungskanälen voraus. Die konkreten Zeitspannen
  hängen aber von seinen bisherigen Eingaben ab.
- Die zweite Simulation wird mit dem konstruierten Messkanal nochmals
  **geschlossen** über alle zulässigen Takte der größten Grenze ausgeführt.
  Alle kleineren Zeiträume sind Präfixe davon. Bei jedem Widerspruch
  stoppt die gesamte Auswertung. Keine Falllöschung.
- 1.008 Paare, je vier Grenzen. Alle 4.032 Ergebnisse mit Erstverletzung,
  Zensierung und Mindestdauer berichten. Mediane, kürzeste und längste
  Zeit sowie Anteile mit wenigstens einer bzw. sechs vollen Stunden pro
  Arm, Profilgruppe und Szenariopaar. Keine Zusammenlegung der Gruppen.
  Drei vollständige Beispiele bis zur Grenze 30 / 3 für stabil gegen
  Abfall mit der Kombination bei 003/4101, 106/8102 und 208/9101.
- Das Ende der Konstruktion ist **kein Beweis für Erkennbarkeit**.
  Andere Rauschfolgen, alternative Modellparameter, unbekannte Mahlzeiten
  und die Spielräume der Rundung können die Mehrdeutigkeit verlängern.
  Zusätzliche unabhängige Messungen könnten sie verkürzen.

## Nachrechnen

```bash
Research/swift.sh test --filter AmbiguityTests
Research/swift.sh build -c release --product trio-study
python3 Research/Study/ambiguity.py
# Aus den Einzelzeilen des Archivs ohne neue Modellrechnung
python3 Research/Study/ambiguity.py --tables-only
```

Der [Swift-Aufbau](../../Trio/Sources/APS/TrioAdapt/AmbiguityTrial.swift)
ist nur Teil des Studienprogramms. `trio-study ambiguity combined 208
9101 stable` gibt den gewöhnlichen Lauf als CSV aus und auf dem getrennten
Diagnosekanal die Punkte der sechs alternativen Verläufe als JSON.
Das Programm akzeptiert weder fremde Messwerte noch vorgegebene Aktionen.
Je Alternative wird zunächst der zweite Modellzustand unter der
Vorgeschichte des ersten berechnet. Die so bestimmte Zusatzstörung
geht in den Messkanal eines weiteren, eigenständig geschlossenen Laufs.
Beide Regler haben dieselben Anfangswerte und unabhängige Zustände.

Die [Auswertung](ambiguity.py) rechnet die Messwerte und alle Stoppregeln
anhand der Zustände nach. Der erste ausgeschlossene Takt ist Teil des
Nachweises, zählt aber nicht zur Dauer. Ein leerer Eintrag in
`natural_min` bedeutet, dass es innerhalb der bestätigten Zeit keine
Abweichung allein durch die natürliche Messfolge gibt. Die Zahl der
vollständigen Stunden schließt den Zeitraum bis exakt an die Grenze ein.
Ein Modellwert am Ende einer Stunde wird nur berichtet, wenn der
entsprechende Messzeitpunkt selbst noch eingeschlossen ist. Die Werte
`plasma_delta_60` und `plasma_delta_360` sind zweite minus erste Welt in
mg/dl. Die Daten in der Spalte `evidence_sha256` beziehen sich jeweils
auf die komplette JSON-Ausgabe eines Startfalls.
