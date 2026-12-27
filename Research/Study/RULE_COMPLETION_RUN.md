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
