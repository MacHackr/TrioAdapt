# TA‑25c · Zusätzliche Rückkopplungen nachrechnen

[Festlegung](RULE_COMPLETION.md) ·
[Ursprüngliche Messreihen und historische Programmfassung](../Results/TA01/README.md)

## Kontrollierte Variante bauen

Im Stamm des Entwicklungszweigs mit lokal verfügbaren Git-Objekten
für TA‑01 und die unveränderte Referenz. Swift 6.2.3 im Suchpfad.
Die Hinweise zu den [Python-Abhängigkeiten](README.md) gelten
auch hier. Linux nutzt dieselben Hilfsdateien wie TA‑01.

```bash
export OPENBLAS_NUM_THREADS=1
SWIFT_JOBS=2 python3 Research/Study/rule_build.py
python3 Research/Study/rule_controls.py --run
python3 Research/Study/rule_controls.py
```

Der [Bauablauf](rule_build.py) legt
`Research/.build/rule-completion` neu an. Zum Wiederholen in einem
anderen, noch nicht vorhandenen Verzeichnis dient `--folder`.
Die archivierten Quellstände werden getrennt ausgepackt. Nur im
zusätzlichen Studienarchiv wird exakt ein Block des simulierten
Beobachters ausgetauscht. Ein abweichender Quelltext wird
zurückgewiesen. Die gültigen Versuchseingänge sind vollständige
288er-Tage der täglichen Prüfung und die vier ganzzahligen
Anzahlgrenzen. Die übrigen Reglerquellen bleiben unangetastet.

Die [Kontrollprüfung](rule_controls.py) erwartet die ursprünglichen
komprimierten Exportdateien in
`Research/.build/confirm/traces` oder unter `--original`.
Bei einem neuen Nachbau genügt hier zunächst je eine Datei für
010/4101 mit dem lernenden Verfahren und 009/4102 mit Trio, beide
`up` und `standard`. Zur Erzeugung den unveränderten historischen
Aufbau von TA‑01 verwenden. Der Kontrolllauf prüft jede der
2.304 Zeilen und die komplette Zusammenfassung gegen die
veröffentlichte Originalzeile. Die neue Kopie muss im entpackten
Zustand bytegenau passen. Eine Wiederaufnahme verwendet nur zum
selben Programm und denselben Eingangsdaten passende Belege.

## Vollständige ursprüngliche Zeitreihen prüfen

```bash
python3 Research/Study/rule_originals.py --write
python3 Research/Study/rule_originals.py
```

Dieser Schritt benötigt alle 640 ursprünglichen Exportdateien
der Hauptgruppe für die Arme `adapt` und `trio` in den beiden
Prüfregeln. Er erzeugt zunächst je Verlauf eine wiederaufnehmbare
Zwischendatei und abschließend `days.json.gz`. Für eine erneute
vollständige Prüfung aus den Originalen einen neuen Ordner mit
`--folder` wählen. Der gesamte Rohdatenexport muss zur
veröffentlichten Zusammenfassung und Prüfsumme passen.

Der [Nachweis je Abschnitt](rule_evidence.py) kontrolliert jede
Prüfmarkierung und den jeweils geltenden Profilstand. Er berechnet
sieben Prüfsummen vom Einlauf bis zum Ende von Tag sechs. Alle
Exportspalten außer der bereits separat geprüften Prüfmarkierung
gehen ein. Für dieselben Änderungen bis Tag j müssen die Daten
bis zum Ende des Folgetags übereinstimmen. Sobald eine Änderung
abweicht, lässt sich die alte Kurve nicht weiterverwenden. Bei
einer vollständigen Übereinstimmung der Änderungen zählen für die
jeweilige Regel ihre eigenen neu berechneten Prüfmarkierungen.
Die ursprünglichen Gesamtzahlen der alternativen Regel werden
dadurch nicht an einen später abweichenden Verlauf angehängt.

## Zusätzliche Verläufe erzeugen

```bash
python3 Research/Study/rule_replay.py spots
python3 Research/Study/rule_replay.py fill
python3 Research/Study/rule_replay.py check
```

Die [Simulation](rule_replay.py) prüft vorab erneut beide
Originalkontrollen und den Quellstand. Die zwei Kontrollläufe
unter der abweichenden Regel erhalten andere Dateinamen und
sind nie Eingabe der Auswahl. Die Reihenfolge zwischen diesen
beiden Läufen und der Hauptrechnung ist deshalb ohne Bedeutung.
Für `fill` können disjunkte Startwerte getrennt verarbeitet
werden, beispielsweise mit `--seeds 4101 4103` und
`--seeds 4102 4104`. Der Kontrollschritt verlangt den
vollständigen Satz. Jede zusätzliche Simulation erzeugt eine
eigene komprimierte Datei im Unterverzeichnis `exports`.
Ein Wiederanlauf akzeptiert keine abweichende Vorgeschichte.

Die Zahl 25.920 beschreibt den Umfang des täglichen Vergleichs
mit 81 Regeln, zwei Verfahren, 32 Startkombinationen und fünf
Szenarien. Sie ist weder die Zahl verschiedener Trajektorien noch
die Zahl unabhängiger Beobachtungen.

## Bericht erzeugen und offline prüfen

```bash
python3 Research/Study/rule_report.py --work --write
python3 Research/Study/rule_report.py --work
python3 Research/Study/rule_report.py
```

Der [Bericht](rule_report.py) braucht zum erstmaligen Schreiben
`--work` mit dem genannten Arbeitsordner, optional gefolgt von dessen
abweichendem Pfad. Die letzte Variante liest ausschließlich die
veröffentlichten Daten. Sie führt keine Swift-Simulation aus.
Die [Auswertung](rule_outcomes.py) verlangt die unveränderte
Fallmenge und Regelreihenfolge und sämtliche bislang bekannten
Entscheidungen. Fehlende, nicht zugeordnete oder abweichende
neue Messreihen führen zum Abbruch.

Ein kompletter unabhängiger Neubau kann andere Programmprüfsummen
erzeugen. Die lokale Belegdatei wird an das jeweilige Programm
gebunden. Eine bereits veröffentlichte abweichende Datei wird
niemals überschrieben. In diesem Fall die Ergebnisse aus einem
getrennten Verzeichnis numerisch und anhand der unkomprimierten
Kurven vergleichen. Die Prüfungen der ursprünglich 640 externen
Rohdateien setzen ihre lokale Reproduktion voraus. Im Repository
sind ihre Zusammenfassungen und Abschnittsprüfsummen enthalten.
