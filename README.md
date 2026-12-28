# TrioAdapt

**Experimenteller Forschungszweig der iPhone-App Trio. Nur für einen
isolierten technischen Prüfstand ohne Menschen, Infusionsverbindung und
Insulin. Keine klinische Validierung. Die App ist für eine Therapie
unbrauchbar.** Auch die Gerätemenüs der übernommenen Treiber dürfen nur
mit eigens dafür bereitgestellter, physisch getrennter Hardware benutzt werden.

Wie schnell kann ein Regler erkennen, dass ein virtueller Organismus seit
gestern mehr oder weniger Insulin benötigt? Wie reagiert er, wenn sich
der Bedarf schon heute wieder normalisiert? TrioAdapt untersucht, ob ein
lernendes Verfahren unter diesen Bedingungen weniger Änderungen am Profil
auslöst und zugleich die Zeit im Zielbereich erhält, ohne die Zeit in
niedrigen Bereichen zu erhöhen.

[**Projektwebsite als einzelne HTML-Datei laden**](https://github.com/MacHackr/TrioAdapt/raw/refs/heads/experimental/development/TrioAdapt.html) · [Quelltext und Offline-Nachbau](Website/README.md) · [iPhone-Prüfplan](Research/IPHONE.md)

Zum Erkunden der Simulationen die HTML-Datei speichern und im aktuellen Browser öffnen.
Die Auswahl der Versuche, beide Glukoseansichten und der CSV-Export funktionieren lokal.

**Stand der Entwicklung** · Die bestehende Trio-App enthält einen
virtuellen Prüfstand mit eigener Lern- und Entscheidungslogik.
Die [Architektur](Research/ARCHITECTURE.md) zeigt den Weg von der
Beobachtung bis zur quittierten virtuellen Abgabe. Die App verwendet
für den Gerätestest die vorhandenen Anbindungen. Das experimentelle
Verfahren hat keinen Ausgang für eine physische Abgabe. Die gemeinsame
Software wurde unter Linux geprüft. **Ein erfolgreicher Xcode-Build,
die Installation auf einem iPhone und reale Funkstrecken sind offen.**

## Antwort der Hauptstudie

**Weniger modellierte Änderungen bei dauerhaftem Mehr- und Minderbedarf,
aber das gemeinsame Ziel wurde verfehlt.** In der
[Hauptgruppe](Research/Results/Analysis/README.md) mit acht virtuellen
Profilen erfüllte der erste festgelegte Regler 12 von 14 Kriterien.
Bei Minderbedarf ging die Zeit im Zielbereich etwas zurück. Zugleich
sank die Zeit unter 70 mg/dl. Die Unterschiede betreffen simulierte
Sensorwerte und eine definierte Konfiguration von Trio 1.1.0.

| Dauerhafte Änderung | Profiländerungen TrioAdapt / Trio | Δ Zielzeit fest / täglich | Δ Zeit unter 70 fest / täglich |
|---|---:|---:|---:|
| +25 % | 5 / 8 | +1,226 / +1,204 | −0,052 / −0,040 |
| −25 % | 6 / 9 | −0,275 / −0,148 | −0,411 / −0,288 |

Je Zeile 32 Paare mit sechs Auswertungstagen pro Prüfregel. Differenzen
in Prozentpunkten, TrioAdapt minus Trio. Die Änderungen sind Summen bei
täglicher Modellprüfung. Die Zeit unter 54 mg/dl blieb im Mittel gleich
oder sank. Für die eingesparten Änderungen schließen beide
95%-Modellintervalle Gleichstand ein. Eine Entlastung realer Nutzer
lässt sich daraus nicht ableiten.

**Wie schnell ist die Reaktion?** Der interne Faktor des ersten
Entwurfs traf nach 24 Stunden bei Anstieg in 28 von 32 Fällen die
festgelegte Schwelle, der von Trio in drei. Allerdings war die Schwelle
für Trio in 15 Fällen [rechnerisch unerreichbar](Research/Results/TA16/README.md).
In den übrigen 17 Fällen lautet der Vergleich 15 zu 3. Bei Rückgang
lag nach zwölf Stunden noch Trio vorn (16 zu 3), nach einem Tag der
erste Entwurf (29 zu 18). Nach 48 Stunden reagierte der erste Entwurf
in allen 32 Fällen je Richtung. Bei 17 von 32 blieb die Schwelle
ab Stunde 48 bis zum Ende in beiden Richtungen durchgehend erreicht.
Im zweiten Modell traf der Entwurf in beiden Richtungen bis Stunde 48
bei 16 von 16, [durchgehend ab Stunde 48](Research/Results/TA27/README.md)
bei sechs von 16. Der Faktor erfasst einen anderen Aspekt als die
[virtuelle Abgabe](Research/Results/TA17/README.md)
und die [Stabilisierung der Glukose](Research/Results/TA13/README.md).

**Für wen fallen die Vorteile zusammen?** In der Hauptgruppe stammen
alle drei eingesparten Änderungen bei Rückgang aus demselben Profil.
Keiner der 32 Fälle spart unter beiden Bedarfsrichtungen Änderungen.
Bei [profilweiser Auswahl unter sieben Lernverfahren](Research/Results/TA26/README.md)
erreicht selbst mit Kenntnis der späteren Ergebnisse keine der
5.764.801 Zuordnungen alle Ziele. Darf die Auswahl für einzelne
Profile beim Original bleiben, gelingen alle 14 Bedingungen im
Rückblick, aber höchstens 13 bei der Prüfung mit ausgeblendeten
Startwerten.

**Hält der Befund in einem zweiten Modell?** Beim
[gleichen ersten Entwurf im Hovorka-Modell](Research/Results/TA03/README.md)
bleiben vier von 14 Kriterien erfüllt. Bei Rückgang und täglicher
Prüfung sind es über 16 Fälle 23 statt 20 Änderungen. Pro Fall
fehlen im Mittel 159 Zielminuten, die Zeit unter 70 steigt um
98 Minuten. Zugleich steigen die simulierten Rettungen von 85
auf 125. Die Profile und Störungsverläufe unterscheiden sich zwischen
den Modellen. Diese Gegenprobe begrenzt die Verallgemeinerung des
Hauptbefunds.

**Wie viel davon hängt am Bedarfswechsel?** Bei konstantem
Bedarf zählt der erste Entwurf null Änderungen und Trio drei.
Der Abstand von drei Änderungen besteht also schon ohne
Bedarfswechsel. Gegenüber demselben Entwurf ohne Nachlernen
spart das Lernen bei konstantem Bedarf eine Änderung, bei
Anstieg sechs und bei Rückgang sieben. Die
[Gegenrechnung mit konstanten Verläufen](Research/Results/TA25/README.md)
trennt diese beiden Vergleiche.

**Wo bleibt die Zielzeit bei sinkendem Bedarf?** Bei täglicher
Prüfgelegenheit liegen die Sensorwerte des ersten Entwurfs pro
Sechstagesverlauf im Mittel 24,8 Minuten weniger unter 70 mg/dl
und 37,7 Minuten länger über 180. Aus den ungerundeten Zahlen
ergeben sich 12,8 Minuten weniger im Ziel. Der
[Vergleich zur selben Modellminute](Research/Results/TA24/README.md)
zeigt auch die Zeiten, die sich in einer Bilanz aufheben.

Eine [Zusatzanalyse mit 81 leicht veränderten Tagesregeln](Research/Results/TA23/README.md)
prüft eine andere Unsicherheit. Bei denselben acht Profilen bleibt
innerhalb jeder dieser Regeln mindestens eine Änderung pro dauerhafter
Richtung eingespart. Beim eintägigen Anstieg bleibt mindestens eine
zusätzliche Änderung. Die [Nachrechnung mit vollständigen Rückmeldungen](Research/Results/TA25c/README.md)
zeigt für alle 81 Varianten dieselben beiden verfehlten Zeitbedingungen.
Bei sinkendem Bedarf und täglicher Prüfung gehen je Sechstageverlauf
im Mittel 8,91 bis 13,91 Minuten im Ziel verloren. Keine Tagesregel
spart in beiden Richtungen mehr Änderungen ein als bei konstantem Bedarf.

**Weniger Änderungen bedeuten nicht automatisch weniger Prüfungen.**
Bei derselben [rechnerischen Vorprüfung](Research/Results/TA18/README.md)
auf beiden Seiten bleiben über alle fünf Szenarien mit 15 Minuten
Vorlauf 782 statt 776 mögliche Prüftermine, mit zehn Minuten 23
statt 36. Dieser starke Unterschied entsteht durch die programmierte
Tagesregel. Er misst keinen Aufwand im Alltag.

**Bei nur einem Tag Mehrbedarf** führte der lernende Regler über
sechs Tage zu sieben statt vier Änderungen. **Am Tag nach einem
eintägigen Minderbedarf** betrug der Verlust an Zielzeit bei festem
Profil 3,722 Prozentpunkte. Eine [diagnostische Rechnung mit Kenntnis
des Störungsendes](Research/Results/TA28/README.md) gab dem Schätzer
einmalig seinen früheren Zustand zurück. Dadurch sank der mittlere
Verlust von 53,6 auf 20 Zielminuten. Gegenüber dem unveränderten
Lernverfahren stieg die niedrige Zeit um 1,6 Minuten, im zweiten Modell
um 7,2 Minuten. Die App hat kein solches Vorwissen.

## Was bleibt bei anderen Konfigurationen von Trio?

Der erste Entwurf bleibt in allen drei Vergleichen unverändert.
Nur die Konfiguration des [Originals](Research/Results/TA02/README.md)
wechselt. Die Tabelle zählt modellierte Profiländerungen bei fünf
Prüfgelegenheiten in sechs Tagen, jeweils für dieselben 32 Verläufe
bei dauerhaftem Anstieg oder Rückgang. Die letzte Spalte berücksichtigt
zusätzlich die Glukosezeiten mit und ohne Nachstellen.

| Trio 1.1.0 im Vergleich | Anstieg · Entwurf / Trio | Rückgang · Entwurf / Trio | Mittelwertbedingungen erfüllt |
|---|---:|---:|---:|
| [Autosens, Hauptvergleich](Research/Results/Analysis/primary-vs-trio.csv) | 5 / 8 | 6 / 9 | 12 / 14 |
| [Dynamisch, logarithmisch](Research/Results/Analysis/primary-vs-logarithmic.csv) | 5 / 6 | 6 / 10 | 12 / 14 |
| [Dynamisch, sigmoidal](Research/Results/Analysis/primary-vs-sigmoid.csv) | 5 / 4 | 6 / 9 | 11 / 14 |

Bei Rückgang verliert der erste Entwurf bei täglicher Prüfung
je nach Referenz im Mittel 12,8 bis 22,5 Minuten im Zielbereich.
Bei Anstieg hängt es von der Referenz ab, ob überhaupt Änderungen
entfallen. Die [16 Störungen](Research/Results/TA01/README.md)
ergänzen das Bild. Bei dauerhaft 40 % höherem oder niedrigerem
Bedarf gewinnt der erste Entwurf bei festem Profil Zielzeit
gegenüber Autosens. Bei 12 % geht in beiden Richtungen Zielzeit
verloren.

**Keiner der [30 direkten Vergleiche](Research/Results/README.md)
erfüllt alle 14 Bedingungen.** Sie verwenden teils dieselben
Profile und Verläufe. Das ist eine Grenze der hier geprüften
Verfahren und Modellannahmen. Offen bleibt, ob sich eine
Verbesserung unter anderen Bedingungen bestätigen lässt.
Die [nächsten Forschungsfragen](Research/ATLAS.md) setzen bei
unbekannter Störungsdauer, Modellwechsel und unterschiedlichen
Ausgangsprofilen an.

## Einstieg

| Ziel | Pfad |
|---|---|
| Die Regler und alle 14 Bedingungen vergleichen | [Tabellen nach Versuch und Bedarfsrichtung](Research/Results/README.md) |
| Alle Schritte eines Originalverlaufs prüfen | [Synthetische Rohdaten und Prüfbefehle](Research/Results/Originals/README.md) |
| Die Untersuchungen einordnen | [Wegweiser zu Methoden, Daten und Code](Research/ATLAS.md) |
| TrioAdapt auf einem leeren Test-iPhone prüfen | [Vom Xcode-Build zu drei Kontrollen ohne Funkgerät](Research/IPHONE.md) |
| Den Versuch in der bestehenden App nachvollziehen | [Prüfstand, Softwaregrenzen und Bedienung](Research/BENCH.md) |
| Die Entscheidungslogik verstehen | [Architektur und ein Rechenschritt](Research/ARCHITECTURE.md) |
| Das Verfahren lesen | [Regler](Trio/Sources/APS/TrioAdapt/Control) · [Vergleichsarm](Trio/Sources/APS/TrioAdapt/Reference.swift) · [Ablauf](Trio/Sources/APS/TrioAdapt/Trial.swift) |
| Die Forschungsfrage und Entscheidungsregel prüfen | [Hauptprotokoll](Research/PROTOCOL.md) · [dynamische Trio-Optionen](Research/Study/DYNAMIC.md) |
| Die Methoden einordnen | [Forschungsstand und Grenzen der Vergleichbarkeit](Research/RELATED_WORK.md) |
| Die Modellannahmen bewerten | [Virtueller Stoffwechsel](Research/Model/README.md) · [Referenzprüfung](Research/README.md) |
| Den Reglervergleich reproduzieren | [Studienwerkzeuge](Research/Study/README.md) · [Auswahl des Reglers](Research/Results/Search/README.md) |
| Die Evidenz prüfen | [Gepaarte Auswertung](Research/Results/Analysis/README.md) · [Einzelfälle](Research/Results/TA01/README.md) · [Pilot](Research/Results/Pilot/README.md) |
| Niedrige Werte nachvollziehen | [Sensor und Modellplasma](Research/Results/Exposure/README.md) · [Zeitpunkte in der App](Research/BENCH.md#zeitlich-versetzte-niedrige-werte-im-einzelfall) |
| Den gesicherten Stand prüfen | [Weiterarbeit und Prüfungen](Research/CONTINUITY.md) · [Referenzindex](Research/Results/ReferenceIndex.json) · [Gesamtindex](Research/Results/ResultsIndex.json) |
| Weiterentwickeln | [Arbeitsregeln](AGENTS.md) · [Entwicklungslog](DEVELOPMENT_LOG.md) |

## Was läuft wo?

Der mittlere Tab **Prüfstand** der vorhandenen Trio-App berechnet
synthetische Verläufe. Das Swift-Paket führt die gleichen Regler für
reproduzierbare Serien aus. Beide Regler erhalten eigene simulierte
Rückmeldungen. Nur die virtuelle Pumpe kann das Ergebnis einer
TrioAdapt-Entscheidung annehmen. Reale Geräte dienen getrennt davon
ausschließlich zur technischen Prüfung der Anbindung und zeitlichen
Abfolge. Die App-Schicht enthält keine automatische oder manuelle
Abgabe an eine reale Pumpe. Treiberinterne Abläufe können weiterhin
mit Geräten kommunizieren.

Trios ursprünglicher Swift-Algorithmus einschließlich Autosens ist die
Vergleichsbasis. Der neue Regler schätzt Verzögerungen und Änderungen
gegenüber dem bisherigen Tagesverlauf und bewertet mögliche Aktionen
anhand von Vorhersagen. Eine Kontrollfassung schaltet das Lernen ab.
Die simulierte Prüfregel zählt Profiländerungen. Sie kann weder
menschliches Verhalten noch den Aufwand realer Nutzer messen.

Die Portierung, die Arbeit unter Linux und ein erfolgreicher iOS-Build
sind getrennte Prüfschritte. [Status und Einschränkungen](DEVELOPMENT_LOG.md)
enthalten auch fehlgeschlagene oder noch ausstehende Prüfungen. Die
Messwerte sind Resultate von Computermodellen. Sie erlauben keine
Therapieentscheidung.

## Schneller lokaler Test

Im Entwicklungsbranch mit Swift 6.2.3 und Python 3.12. Die
[Python-Pakete](Research/Study/README.md#lokale-python-umgebung)
für die Tests in einer lokalen Umgebung installieren.

```bash
git branch --show-current
python3 -m venv Research/.build/python
source Research/.build/python/bin/activate
python -m pip install --only-binary=:all: -r Research/requirements-study.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 Research/Support/check_docs.py
python3 Research/Support/check_isolation.py
Research/swift.sh test --filter TrioAdapt --no-parallel
python3 -m unittest discover -s Research/Study -p 'test_*.py'
python3 -m unittest discover -s Research/Support -p 'test_*.py'
python3 Research/Study/freeze.py
```

Der [unveränderte Vergleichsstand](https://github.com/MacHackr/TrioAdapt/tree/baseline/v1.1.0)
liegt auf `baseline/v1.1.0` bei
`3491b2b12894cabc5701f9b036be00e25c685485`.
Änderungen an TrioAdapt gehören ausschließlich auf
`experimental/development`. Die ursprünglichen Installations- und
Veröffentlichungsabläufe von Trio sind für diesen Laboraufbau ungeeignet.

## Herkunft und Lizenz

TrioAdapt baut auf [Trio 1.1.0](https://github.com/nightscout/Trio/tree/3491b2b12894cabc5701f9b036be00e25c685485)
der Trio-Community, OpenAPS, FreeAPS X und LoopKit auf. Das
[ursprüngliche README](https://github.com/nightscout/Trio/blob/3491b2b12894cabc5701f9b036be00e25c685485/README.md)
dokumentiert die Herkunft. Dieser experimentelle Zweig ist ein eigenständiges
Vorhaben ohne behauptete Unterstützung durch Upstream oder Gerätehersteller.

GNU Affero General Public License v3.0 oder später, ohne Gewähr.
[Lizenz](LICENSE.txt) · [Urheberrechts- und Drittanbieterhinweise](NOTICE.md)
· [Danksagungen](ACKNOWLEDGEMENTS.md) ·
[simglucose MIT-Lizenz](Research/Model/LICENSE-simglucose.txt).
Die eingebundenen Submodule unterliegen ihren jeweiligen Lizenzen.
