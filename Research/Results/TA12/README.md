# TA‑12 · Wie viele Eingriffe wären überhaupt nötig gewesen?

[Versuchsplan](../../Study/NECESSITY.md) ·
[Rechenweg und Dateiformate](../../Study/NECESSITY_RUN.md) ·
[Ergänzende Softwareprüfung](../../Study/NECESSITY_AUDIT.md)

Fünf mögliche Prüfzeitpunkte ergeben 32 Terminpläne. Für jeden
prüfen wir, wie sich die virtuelle Folge der Profiländerungen
und der Glukoseverlauf entwickelt. Ein geänderter früher Termin
kann auch alle späteren Entscheidungen verändern. Deshalb
berechnet jeder geänderte Verlauf die nächsten Entscheidungen
wieder aus seiner eigenen Vergangenheit.

**Die günstigste Terminfolge kennt man erst nach dem Versuch.**
Sie ist eine rückblickende Untergrenze innerhalb der simulierten
Regel. Sie misst keinen Zeitaufwand und gibt weder der App noch
den Anwendern eine Empfehlung, einen Termin zu überspringen.

## Vollständigkeit der Terminpläne

Die kleinste Einheit ist ein Verfahren mit einem Profil, einer
Reizfolge und einem Szenario. Bei identischen Änderungen lassen
sich mehrere Terminpläne durch eine Rechnung abdecken. Jede
Terminmenge ist genau einmal enthalten. Eine einzige Klasse
bedeutet, dass auch eine Prüfung an allen fünf Tagen zu keiner
Profiländerung führt. Das belegt allein weder ausreichende
Glukosekontrolle noch eine Entlastung im Vergleich mit Trio.

| Versuchsgruppe | Aufgaben | Terminpläne | Unterschiedliche Verläufe | Aufgaben mit einer Klasse | Größte Klassenzahl je Aufgabe | Frühere Endpunkte geprüft |
|---|---:|---:|---:|---:|---:|---:|
| [Hauptgruppe](Schedules/primary.json) | 960 | 30.720 | 1.199 | 856 | 11 | [2.400](Schedules/primary-links.csv) |
| [101–108](Schedules/transfer.json) | 480 | 15.360 | 1.376 | 248 | 13 | [1.200](Schedules/transfer-links.csv) |
| [201–208](Schedules/validation.json) | 240 | 7.680 | 538 | 148 | 13 | [600](Schedules/validation-links.csv) |
| [301–308](Schedules/coordination.json) | 160 | 5.120 | 464 | 79 | 13 | [320](Schedules/coordination-links.csv) |
| [401–404](Schedules/offset.json) | 240 | 7.680 | 764 | 124 | 13 | [480](Schedules/offset-links.csv) |
| **Gesamt** | **2.080** | **66.560** | **4.341** | **1.455** | **13** | **5.000** |

Bei 104 der 960 Aufgaben der Hauptgruppe entstehen unterschiedliche
Profilverläufe je nach Terminplan. Das umfasst auch die beiden
Aufgaben mit elf Klassen. Die [vollständigen Zähler](Schedules/primary.csv)
enthalten neben den Messungen alle sechs einzelnen Auswertungstage.
Sie werden im Abgleich der früheren Kurven sowohl gegen die
feste als auch die tägliche Modellregel geprüft. In den bereits
zuvor untersuchten Fällen kommt der Zwei-Termin-Plan hinzu.

Die [ersten 384 direkten Vergleichsläufe](Schedules/controls.json)
stimmen bytegenau mit der Rekonstruktion überein. Alle zwölf
Kontrollaufgaben gehören zu den Fällen mit nur einer Klasse.
Die [896 zusätzlichen Einzelläufe](Schedules/branches.json)
prüfen deshalb je Verfahren und Gruppe die stärker verzweigten
Verläufe. Alle 28 ausgewählten Aufgaben hatten mehrere Klassen,
zwischen vier und dreizehn je Aufgabe, insgesamt 308. Alle 32
Pläne jeder Aufgabe stimmten Schritt für Schritt mit der
Rekonstruktion überein, insgesamt 353.493.598 verglichene Bytes.
Die Auswahl beruhte ausschließlich auf der Verzweigung und dem
vorher festgelegten Verfahren zur Auflösung von Gleichständen.

Bei 625 von 2.080 Aufgaben verändert die Terminfolge den
Profilverlauf. Die übrigen 1.455 mit einer einzigen Klasse
dürfen nicht als eingesparte Eingriffe gezählt werden. Im
simulierten Alltag mit täglicher Prüfung hätte es dort bereits
keinen Eingriff gegeben. Die Zahl der Aufgaben ist keine Zahl
unabhängiger Personen. Ein Profil kommt mehrfach vor.

## Wie viele Änderungen hätten in TA‑01 genügt?

Die [Hauptgruppe](Comparisons/primary-groups.csv) liefert zwei
unterschiedliche Antworten, weil sich der Maßstab ändern kann.
Für jedes der 32 Paare je Szenario erhält der erste Entwurf
alle 32 im Voraus festgelegten Terminpläne. Für Trio stehen die
beiden tatsächlichen Ausführungen mit festem und täglich geprüftem
Profil zur Verfügung. Daraus folgen für Trio teils nur Schranken.

### Eigenes Ergebnis wieder erreichen

Ziel ist mindestens die eigene Zielzeit und höchstens die eigenen
beiden Tiefzeiten bei täglicher Prüfung. Die strengere Spalte
verlangt zusätzlich die drei Kriterien im Modellplasma, keine
zusätzlichen Rettungen und den Erhalt der drei Sensorwerte für
jeden der sechs Tage. Die Zahlen sind Summen der je Fall
ermittelten Mindestzahlen bzw. Grenzen.

| Situation | Änderungen täglich TrioAdapt / Trio | Minimum TrioAdapt Sensor | Minimum TrioAdapt strenger | Grenzen für Trio strenger |
|---|---:|---:|---:|---:|
| Dauerhafter Anstieg | 5 / 8 | 5 | 5 | 7–8 |
| Dauerhafter Abfall | 6 / 9 | 4 | 5 | 4–9 |
| Anstieg für 24 h | 7 / 4 | 5 | 6 | 4 |
| Abfall für 24 h | 2 / 4 | 2 | 2 | 4 |

Beim Anstieg wäre keine der fünf Änderungen des ersten Entwurfs
vermeidbar gewesen, wenn sein eigenes Tagesergebnis erhalten
bleiben soll. Beim Abfall wäre unter strenger Prüfung eine der
sechs Änderungen vermeidbar gewesen. **Dabei kann das eigene
Ergebnis schlechter als bei Trio sein.** Die beiden Spalten
dürfen daher keinen Vorteil bei gleicher Leistung begründen.

### Dasselbe Ergebnis wie das täglich geprüfte Trio erreichen

Für diese Frage ist die Vorgabe in jedem Paar das Ergebnis
von Trio mit täglicher Prüfung. Die folgende Tabelle betrachtet
zunächst die drei Sensorzeitanteile über sechs Tage. Ein Vorteil
setzt voraus, dass das Minimum von TrioAdapt sogar unter der
unteren Grenze von Trio liegt. Ein nicht erreichbares Ziel
wird getrennt gezählt und nie als eingesparte Änderung gewertet.

| Situation | Weniger nötig | Gleich viele | Mehr nötig | Trotz aller 32 Pläne unerreichbar |
|---|---:|---:|---:|---:|
| Dauerhafter Anstieg | 4 | 18 | 0 | 10 |
| Dauerhafter Abfall | 3 | 16 | 0 | 13 |
| Anstieg für 24 h | 2 | 6 | 1 | 23 |
| Abfall für 24 h | 3 | 6 | 0 | 23 |
| Stabil | 3 | 10 | 0 | 19 |

Unter den zusätzlichen Anforderungen an Modellplasma und
Rettungen bleiben beim dauerhaften Anstieg vier und beim
Abfall zwei Vorteile. Mit den drei Sensorbedingungen **an
jedem einzelnen Tag** bleibt beim Anstieg einer und beim
Abfall keiner. Dann sind 24 bzw. 18 Vorgaben unerreichbar,
beim Abfall überschneiden sich die Grenzen in einem weiteren
Fall. Dies ist ein rückblickender Vergleich. Die günstigen
Pläne lassen sich daraus nicht im Voraus wählen.

[Ergebnisse je Fall](Comparisons/primary-cases.csv) ·
[Nachweis der Eingaben](Comparisons/primary.json)

## Mahlzeitengedächtnis auf den acht Profilen 301–308

[Gruppen](Comparisons/coordination-groups.csv) ·
[Fälle](Comparisons/coordination-cases.csv) ·
[Nachweis](Comparisons/coordination.json)

Die tägliche Prüfung des Reglers mit Gedächtnis führt beim
Anstieg zu sechs, beim Abfall zu acht Profiländerungen. Die
jeweils **eigenen** drei Sensorziele über sechs Tage wären
mit rückblickend ausgewählten Terminen in beiden Richtungen
schon mit je drei Änderungen erreichbar. Mit der Forderung
für jeden einzelnen Tag werden daraus sechs bzw. sieben.
Aus täglich tatsächlich beobachteten Änderungen allein lässt
sich deshalb nicht auf die Mindestzahl schließen.

Für die **gemeinsamen** sechs Tage mit den drei Sensoranteilen
des täglich geprüften Trio als Ziel ergibt sich je Situation
folgende Verteilung. Jedes Profil zählt je Zeile einmal.

| Situation | Strikt weniger nötig | Gleich viele | Mehr nötig | Trotz 32 Plänen unerreichbar |
|---|---:|---:|---:|---:|
| Dauerhafter Anstieg | 3 | 2 | 0 | 3 |
| Dauerhafter Abfall | 5 | 0 | 0 | 3 |
| Eintägiger Anstieg | 2 | 3 | 0 | 3 |
| Eintägiger Abfall | 2 | 2 | 0 | 4 |
| Stabil | 3 | 2 | 0 | 3 |

Beim dauerhaften Abfall sind fünf Erfolge ohne Änderung
möglich. Die übrigen drei scheitern unter jedem geprüften
Plan. Sollen die Sensorbedingungen **an jedem Tag** erfüllt
sein, bleibt beim Abfall kein erreichbarer Fall. Beim Anstieg
sind dann fünf unerreichbar, in zwei überschneiden sich die
Grenzen und einer braucht gleich viele Änderungen. Kein
hier rückblickend ermittelter Plan wird dem Regler mitgegeben.

## Wie viele Änderungen sind für die Kombination auf 201–208 nötig?

Bei der Kombination bleiben gegenüber den **eigenen** täglichen
Sechstagesergebnissen beim Anstieg beide Änderungen erforderlich.
Beim Abfall reichen rückblickend sechs von sieben. Nach einem
kurzen Abfall reichen drei von fünf, wenn alle sechs Tage
zusammen zählen. Fordert man dieselben Sensorbedingungen
für jeden einzelnen Tag, sind wieder alle fünf nötig.

Gegenüber den drei gemeinsamen Sensoranteilen des **täglich
geprüften Trio** ergibt sich kein sicherer Vorteil bei der
Mindestzahl. Beim dauerhaften Anstieg erreichen fünf von acht
Fällen das Ziel mit genauso vielen Änderungen, drei verfehlen
es bei allen 32 Terminplänen. Beim dauerhaften Abfall sind es
zwei mit gleichem Minimum, einer mit sich überschneidenden
Schranken und fünf unerreichbare Ziele. In der tagesweisen
Betrachtung sind fünf bzw. sieben Ziele unerreichbar. Die
tatsächlich ausgeführten sieben statt neun Änderungen beim
Abfall genügen daher nicht als Beleg für einen geringeren
Bedarf an manueller Nachjustierung.

[Gruppen](Comparisons/validation-groups.csv) ·
[Fälle](Comparisons/validation-cases.csv) ·
[Nachweis](Comparisons/validation.json)

## TA‑11 · Eine günstige Sechstagebilanz kann einzelne Tage verdecken

Beim Wechselfilter auf 401–404 reichen für seinen **eigenen**
täglich geprüften Sensorvergleich nachträglich vier der fünf
Änderungen beim Anstieg. Beim Rückgang reichen fünf von zehn.
Wenn alle drei Bedingungen an jedem Tag einzeln erfüllt sein
müssen, werden wieder alle fünf bzw. zehn Änderungen benötigt.

Für das gemeinsame Ziel des täglich geprüften **Trio** erreicht
der Filter beim Anstieg in drei von acht Fällen ein kleineres
Minimum, in drei ein gleiches. Zwei Fälle verfehlen mindestens
eins der drei Sensorziele mit jedem der 32 Terminpläne.
Beim Rückgang ist das in sechs Fällen so. Ein Minimum bleibt
gleich und in einem Fall überschneiden sich die Grenzen. Kein
Fall benötigt nachweisbar weniger Änderungen. Werden die
Sensorziele an jedem einzelnen Tag verlangt, genügen beim
Rückgang in **keinem der acht Fälle** die verfügbaren Terminpläne.
Diese Sensitivitätsanalyse umfasst vier Profile mit zwei
Startabweichungen. Der Regler hatte keinen Zugriff auf die
späteren Beobachtungen.

[Gruppen](Comparisons/offset-groups.csv) ·
[Fälle](Comparisons/offset-cases.csv) ·
[Nachweis](Comparisons/offset.json)

## Zweites Modell · Warum ein anderer Kalender allein nicht genügt

Für jeden Verlauf des ersten Entwurfs stehen rückblickend alle 32
Kombinationen der fünf Prüfzeitpunkte zur Auswahl. Wie oft verfehlt
jede dieser Kombinationen mindestens eines der drei Sensorziele
des täglich geprüften Trio?

| Ziel gilt für | Anstieg | Rückgang | Ein Tag Anstieg | Ein Tag Rückgang |
|---|---:|---:|---:|---:|
| Sechs Tage zusammen | 8 / 16 | 10 / 16 | 16 / 16 | 13 / 16 |
| Jeden Tag einzeln | 15 / 16 | 14 / 16 | 16 / 16 | 15 / 16 |

Schon beim eintägigen Anstieg erreicht kein Fall das gemeinsame Ziel.
Bei anhaltendem Anstieg und Rückgang lässt sich für keinen Fall ein
strikt kleineres Minimum an Änderungen gegenüber den Grenzen des
Originals nachweisen.

Das Ziel **der eigenen täglichen Prüfung** ist leichter erreichbar.
Bei Rückgang würden 15 statt 23 Änderungen für die sechs Tage zusammen
genügen. Mit zusätzlichen Anforderungen an Modellglukose und Rettungen
sind es 20. Für jedes einzelne Tagesziel sind es 22. Diese Grenzen
verwenden die spätere Entwicklung und waren dem Regler nicht bekannt.
[Gruppen](Comparisons/transfer-groups.csv) ·
[Fälle](Comparisons/transfer-cases.csv) · [Prüfsummen](Comparisons/transfer.json)

## Trio mit dynamischer Empfindlichkeit · Grenzen aus zwei Rechnungen

Hier sind die beiden dynamischen Optionen selbst die verglichenen
Verfahren. Das gemeinsame Ziel ist die tägliche **Autosens-Referenz**
aus TA‑01. Von den dynamischen Optionen verwenden wir nur die beiden
belegten Verläufe je Fall, das feste Profil und die tägliche Prüfung.
Für die übrigen Kalender gelten die rechnerischen Grenzen. Es wird
kein nicht beobachteter Verlauf ergänzt.

Wie oft erfüllen die dynamischen Varianten die drei Sensorbedingungen
über sechs Tage gegenüber der täglichen Autosens-Referenz?

| Konfiguration | Wechsel | Fest erfüllt | Täglich erfüllt | Unerreichbar | Offen |
|---|---|---:|---:|---:|---:|
| Logarithmisch | Anstieg | 2 | 3 | 24 | 5 |
| Logarithmisch | Rückgang | 22 | 22 | 6 | 4 |
| Sigmoidal | Anstieg | 5 | 8 | 23 | 1 |
| Sigmoidal | Rückgang | 19 | 20 | 9 | 3 |

Je Zeile 32 Fälle. Die ersten beiden Spalten können sich überschneiden.
Bei Anstieg genügt für das **eigene** tägliche Ergebnis dagegen
in 26 bzw. 28 Fällen das feste Profil. Identische Eingriffszahlen
und eigene Zielerfüllung sind daher schlechte Stellvertreter für
einen gemeinsamen Vergleich mit dem ursprünglichen Ziel.

[Gruppen](Comparisons/primary-dynamic-groups.csv) ·
[Fälle](Comparisons/primary-dynamic-cases.csv) ·
[Prüfsummen](Comparisons/primary-dynamic.json)
