# TA‑07 · Lernen aus mehreren möglichen Fortsetzungen

Versuchsplan vor der Implementierung. Nur Simulation im abgeschlossenen
numerischen Modell. Weder Dosierungsanweisung noch Auswahl einer
Therapie oder Nutzung von Patientendaten. Die frühere Referenz und die
Pläne TA‑01 bis TA‑06 bleiben unverändert.

## Warum einen weiteren Versuch?

Die [Verteilung der Tiefs](../Results/TA06/README.md) nach früheren
Meldungen unterscheidet sich zwischen den zwei verwendeten
Stoffwechselmodellen deutlich. Bisher bekam der Regler einen
unveränderlichen Teil der Stellgröße für jede virtuelle Mahlzeit
vorgegeben. Auf manchen Strecken kann eine spätere Korrektur des
zeitlich verteilten Anteils zu spät kommen. Auf anderen kann mehr
Zurückhaltung gerade die Zielzeit verschlechtern.

Ein unmittelbarer Vergleich von großen und kleinen Mahlzeiteneingaben
in den beobachteten Daten wäre schwer zu interpretieren. Unter
anderem beeinflusst die gemeldete Menge sowohl die Eingabe als auch
den späteren Verlauf. Wir nutzen eine Besonderheit der Simulation.
Vor einem Ereignis lassen sich der bereits entstandene Organismus,
der Regler und alle laufenden Zustände **exakt kopieren**. Für dieselbe
Vorgeschichte können wir mehrere mögliche Fortsetzungen mit identischen
äußeren Einflüssen ausrechnen.

Die Hypothese ist, dass diese paarweisen Unterschiede zusammen mit
einer fortlaufend aktualisierten Erinnerung an frühere Reaktionen die
Koordination zweier Zeitskalen verbessern. Bringt die Erinnerung etwas
über den aktuellen Messpunkt und eine konstante Zurückhaltung hinaus?
Hält das über eine ganze Woche in Rückkopplung, auch bei erneutem
Wechsel und Fehlmeldungen? Die beste kurzfristige Wahl in einem
künstlichen Organismus hat keine garantierte Entsprechung außerhalb
dieses Modells.

## Abgegrenzte Änderung der Architektur

Nur beim numerischen Versuch mit angekündigten Mahlzeiten. Vor der
gewöhnlichen einmaligen Eingabe darf die neue Komponente in vier
diskreten Stufen einen Teil davon weglassen. Stufe 0 belässt die
Profilvorgabe unverändert. Die weiteren Stufen halten jeweils 1/8,
2/8 oder 3/8 der Profilvorgabe zurück. Rundung auf das bisherige
virtuelle Raster. Die Vorgabe kann niemals überschritten werden.
Diese Abstufung ist eine willkürliche Begrenzung des synthetischen
Suchraums. Es gibt keine nachträgliche Warteschlange.

Die unveränderte **Kombination aus TA‑04** kennt die tatsächlich
festgelegte Eingabe vor ihrer Prognose. Sie erhält weiterhin die
ursprüngliche Meldung und später die ausgeführte virtuelle Quittung.
Sie reagiert über ihren üblichen zeitlich verteilten Anteil. Derselbe
festgeschriebene globale Bedarfsschätzer und dieselbe Prognosekorrektur
sind in allen Vergleichsarmen dieser Komponente aktiv. Es wird kein
Profil geschrieben. Der eigenständige Original-Trio-Arm erhält immer
die volle Profilvorgabe. Seine Berechnung ändert sich nicht.

Damit beantwortet TA‑07 eine **Systemfrage** mit verändertem
Mahlzeitenpfad. TA‑01, TA‑03 und TA‑04 bleiben die Vergleiche bei
gemeinsam vorgegebener Mahlzeitenbehandlung. Eine Differenz zu Trio
in TA‑07 kann nicht allein dem Lernen zugeschrieben werden.

## Erzeugung der Entwicklungsdaten

Ausschließlich sechs Entwicklungsprofile 001, 002 und 901–904 mit
den künstlichen Parameter- und Phasenvariationen von
[TA‑04](FORECAST.md). Für den neuen Schritt bislang unbenutzte
Zufallsfolgen. Keine Daten aus 003–010, 101–108 oder 201–208 zum
Fitten oder zur Auswahl.

1. Alle 24 Startwerte von 9031 bis einschließlich 9054, die 14 Szenarien
   von `ForecastTraining` und jeweils festes Profil. Damit 2.016
   vollständige acht Tage lange Ausgangsläufe. Äußere Eingaben und
   Regel für Rettungen wie bei TA‑04. Jede Meldung kann eine virtuelle
   Entscheidung auslösen, auch in den beiden Einlauftagen.
2. Vier vorbestimmte Vorgeschichten nach `(seed − 9031) mod 4`. Bei
   0 immer die volle Vorgabe, bei 1 durchgehend Stufe 1, bei 2 und 3
   eine vom jeweiligen Regler und seinen Beobachtungen unabhängige
   Mischung der Stufen. Die Zuordnung wird vor dem Lauf erzeugt.
   Mit derselben Folge je Profil und Startwert in allen Szenarien.
3. Jede Meldung mit fünf vollständigen Folgestunden erhält vier
   Fortsetzungen, eine je Stufe. Die vier Auswertungsfenster sind
   jeweils die 60 Sensortakte **nach** der Meldung. Die gerade
   vorliegende Messung zählt nicht zur Wirkung. Weitere Mahlzeiten im
   Fenster erhalten in allen Kopien die vorgegebene Folge. Messfehler
   und Mahlzeiten sind gepaart. Regler, Modell und simulierte
   Rettungen laufen in jeder Kopie unabhängig weiter.
4. Eine Kopie muss in allen 60 Takten identisch zur tatsächlich
   durchlaufenen Vorgeschichte fortgesetzt werden. Abweichungen,
   fehlende Kombinationen, Verwechslungen von Takt und Zeit oder
   ungleiche gemeinsame Ausgangswerte führen zum Abbruch. Meldungen
   am Ende ohne vollständige Folgestunden werden dokumentiert.
5. Die vier Fortsetzungen liefern synthetische Lernziele, keine
   Eingaben des später laufenden Reglers. Getrennte ganzzahlige
   Zählwerte für Messabdeckung, Zeit außerhalb des Ziels, unter 70,
   unter 54 und über 250 mg/dl, Modellwerte für dieselben Grenzen,
   sowie Rettungen. Bei Lücken bleibt die Modellzeit vollständig,
   die Sensortakte fehlen bei allen Fortsetzungen in gleicher Zahl.
   Zur Auswahl des Verfahrens werden ganze geschlossene Verläufe
   mit anderen Startwerten neu simuliert.

## Informationsgrenze und Kontrolle

Die laufende Variante sieht nur die aktuelle virtuelle
Mahlzeitenmeldung, den Sensor, das simulierte Profil, die eigene
bisherige Entscheidungsgeschichte, bereits erhaltene Quittungen,
bekannt gewordene Rettungen und den vorigen Reglerzustand. Die
Erinnerung an eine Mahlzeit darf erst nach messbarer Rückmeldung
wirksam werden. Die Merkmale erhalten weder die Modellfamilie noch
eine Profilnummer, einen Startwert, eine Szenariobezeichnung, die
tatsächliche Mahlzeitengröße, die Modellglukose oder eine Uhr für
den verborgenen Wechsel. Ein Fünf-Stunden-Ziel ist nicht gleichzeitig
mit der vorausgehenden Meldung verfügbar. Bei einer gleichzeitigen
neuen Meldung muss die Zuordnung zur vorherigen geprüft werden.

Ein späterer Auswahlschritt legt vor dem ersten Fit Definition der
Kosten, Algorithmus, Kandidaten und Rangfolge fest. Die Startwerte
9061–9066 dienen der Bewertung auf den sechs Entwicklungsprofilen.
Der Test bleibt gesperrt, bis Programm und Auswahl dokumentiert sind.
Die Technik zum Kopieren der Modelle und zum Lernen aus mehreren
Zukunftsverläufen bleibt auf das Swift-Studienprogramm beschränkt.
Im iPhone kann nur ein eingefrorener Schätzer mit aktualisierbarem
Gedächtnis auf den rein synthetischen Verlauf zugreifen. Er hat keinen
Zugang zum Gerätepfad und löst keine Aktionen außerhalb der Simulation aus.

## Neue Prüfgruppe

Acht vorab reservierte Hovorka-Profile 301–308. Dieselben acht
Parameterbereiche, Rundung und Startzustände wie bei TA‑04,
`scipy.stats.qmc.LatinHypercube(d=8, seed=20261228)`, acht Punkte in
Ausgabereihenfolge. Startzeit je Profil in lokalen Minuten ab
Mitternacht der künstlichen Modelluhr 35, 205, 385, 585, 760, 935,
1120, 1315. Startwert 9201. Keine Auswahl nach Ergebnissen.
Gleiche Modellfamilie, neue künstliche Kombinationen. Keine neue
Population realer Menschen und keine Prüfung der Modellgültigkeit.

Je 80 vollständige Verläufe für

- unverändertes Trio v1.1.0,
- Kombination aus TA‑04 mit gewöhnlicher Mahlzeitenvorgabe,
- feste Stufe 1 als einfache Kontrolle,
- Auswahl nur aus der aktuellen Situation ohne Erinnerung,
- vollständiges Modell mit fortlaufend aktualisierter Erinnerung.

Jeweils die fünf Kernfälle und je zwei Regelungen für die
Profilprüfung wie in TA‑01. Keine automatische Änderung der für die
Hauptauswertung angesetzten fünf Prüftermine. Im festen Arm gibt
es keine Prüfung. Zeitanteile, Ereignisse, Antwort- und Rückkehrzeit
sowie die 14 vorab festgelegten Bedingungen werden unverändert
berechnet. **Hauptvergleich ist der vollständige Ansatz gegen das
unveränderte Trio.** Zum Nachweis des Beitrags des neuen Bausteins
werden dieselben 14 Bedingungen auch gegen die Kombination aus TA‑04
und beide einfacheren Kontrollen separat berichtet. Die strikte
Forderung nach weniger Änderungen kann auch dann scheitern, wenn die
Kontrolle bereits null Änderungen benötigt.

Zusätzlich für beide dauerhaften Richtungen bei beiden Prüfregeln
prüfen, ob die modellinterne Zeit unter 70 oder 54 oder die
Rettungszahl steigt. Jedes dieser Ereignisse ist ein Warnsignal.
Die zwei eintägigen Impulse und stabiler Bedarf werden gesondert
einschließlich der nächsten Tage untersucht. Alle Intervalle bleiben
deskriptiv. Kein Nachweis klinischer Gleichwertigkeit.

## Übertragung und Störungen

Nur nach Festschreibung des Verfahrens auch die bereits bekannten
Kernfälle aus TA‑01, TA‑03 und TA‑04 als explorative Übertragung
rechnen. Die drei Gruppen bleiben getrennt. Dieselben virtuellen
Referenzen sind bei unveränderter äußerer Folge zulässig. Auf den
16 Störungen aus TA‑01 insbesondere Lücken, Druck, falsche
Mahlzeitenmeldungen, sehr kurze Änderungen und Richtungswechsel
einzeln berichten. Bedarfsfaktor, Zahl der Eingriffe und Anteil
zurückgehaltener Entscheidungen sind verschiedene Größen.
Ein seltenerer Prüfplan gehört in eine eigene nachfolgende
Untersuchung.
