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
