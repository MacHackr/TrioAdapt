# TrioAdapt · Projektwebsite

Die Website erklärt die [Hauptstudie](../Research/Results/Analysis/README.md)
und macht die bereits simulierten Vergleiche zugänglich. Sie ist eine
statische Veröffentlichung ohne Benutzerkonto, externe Schriftabrufe oder
Analysedienst. Es gibt keine Eingabe persönlicher Glukosewerte. Die
[experimentelle iPhone-Version](../Research/IPHONE.md) bleibt Teil des
vorhandenen Trio-Projekts.

## Öffnen und mitnehmen

`Website/index.html` im aktuellen Desktopbrowser öffnen. Die mitgelieferten
Skripte benötigen JavaScript und `DecompressionStream` für GZIP. Die
Kopierversion als einzelne Datei lässt sich auf dem Entwicklungsrechner
ohne Paketinstallation erzeugen. Das Ergebnis enthält den Projektbericht,
die interaktiven Vergleiche, Kurven, Schriftarten und beide Schriftlizenzen.

```bash
python3 -B Website/tools/standalone.py
python3 -B Website/tools/standalone.py --verify
```

Die Ausgabe liegt unter `Research/.build/website/TrioAdapt.html`. Ein
eigener Zielpfad außerhalb von `Website` ist über `--output` möglich.
Die [öffnungsfähige Ausgabe](../TrioAdapt.html) im Stamm des
Entwicklungszweigs wird mit `--output TrioAdapt.html` erzeugt und
mit `--output TrioAdapt.html --verify` geprüft. Der
[Generator](tools/standalone.py) kontrolliert, dass die Seite alle
lokalen Skripte und Schriften einbettet. Internet wird erst beim
bewussten Öffnen einer verlinkten GitHub-Quelle benötigt. Eine bei
lokaler Nutzung kopierte Adresse bezieht sich auf den lokalen Dateipfad.
In einem eingebetteten Dokument ohne eigene Adresse bleibt die Auswahl
nur für die laufende Sitzung gespeichert. Seine Abschnittslinks und
sein CSV-Export funktionieren auch dann.

## Verbindliche Zuordnung

Der Ausgangsvergleich ist immer der vorab festgelegte erste Entwurf
gegen Trio 1.1.0 mit Autosens. Spätere Varianten und weitere Gruppen
werden gesondert bezeichnet. Alle Kurven stammen aus den
[Zeitvergleichen TA‑24](../Research/Results/TA24/README.md) und den
iPhone-Paketen des Originals. Für jeden Tag stehen 288 Zeitpunkte zur
Verfügung. Fehlende Messungen bleiben Lücken. Die Modellbereiche
verwenden den ungerundeten Wert zum jeweiligen Zeitpunkt. Die
Sensorlinie und die Modellbereiche dürfen deshalb voneinander abweichen.

Jede Kombination aus Profil und Startwert zählt bei den
Einzelfallansichten einmal. Die Unsicherheitsintervalle der Hauptgruppe
verwenden acht vollständige Profile als Einheiten. 32 Paare mit vier
Startwerten je Profil sind keine 32 unabhängigen Personen. Die
Tagesregel misst Eingriffe in einer Simulation und keine menschliche
Arbeitsbelastung. Kein Ergebnis belegt Eignung für eine Therapie.

## Schriftlizenzen

Die unveränderten variablen WOFF2-Dateien liegen lokal unter
`assets/fonts`. Die Lizenztexte liegen jeweils daneben.

| Schnitt | Herkunft | Lizenz |
|---|---|---|
| DM Sans, Latin, aufrecht | [@fontsource-variable/dm-sans 6.0.0](https://www.npmjs.com/package/@fontsource-variable/dm-sans/v/6.0.0) | [SIL OFL 1.1](assets/fonts/dm-sans-OFL.txt) |
| Source Serif 4, Latin, kursiv | [@fontsource-variable/source-serif-4 6.0.1](https://www.npmjs.com/package/@fontsource-variable/source-serif-4/v/6.0.1) | [SIL OFL 1.1](assets/fonts/source-serif-4-OFL.txt) |

## Gesamte Website lokal prüfen

Die [Gesamtprüfung](tools/verify_site.py) liest die eingebundenen
Versuchsgruppen aus der Seite, berechnet alle Projektionen neu und
vergleicht sie im Speicher. Sie prüft beide JavaScript-Rechenwege
gegen die veröffentlichten Tabellen, führt die Python-Tests aus und
gleicht die Einzeldatei im Stamm Byte für Byte ab. Vor und nach
dem Lauf müssen alle Dateien der Seite dieselben Prüfsummen haben.
Benötigt werden Python 3.12 und Node ab Version 20.

```bash
python3 -B Website/tools/verify_site.py
```

`--complete` verlangt zusätzlich alle sieben Kurvengruppen,
sechs Verfahrensgruppen, drei Zusatzreihen und zwei Gruppen der
Profilwahl. Ohne diesen Schalter werden noch ausstehende Gruppen
einzeln benannt. Für die optische und funktionale Prüfung beider
Ausgabeformen mit Playwright und Chromium `--render` ergänzen.
`--axe` und `--browser` reichen lokale Dateipfade an beide
Browserprüfungen weiter. Die Gesamtprüfung startet keine
Simulation und schreibt keine Website-Datei.

## Wie lassen sich die Kurven prüfen?

Alle Befehle beginnen im Repository-Stamm. Die Generatoren benötigen
Python 3.12 mit Standardbibliothek. Sie lesen nur Daten des
Arbeitsstands. Ohne `--write` wird jeder ausgegebene Wert einschließlich
der komprimierten Kurven mit den versionierten Dateien verglichen.

```bash
python3 -B Website/tools/study.py
python3 -B Website/tools/assignments.py
python3 -B Website/tools/challenges.py
python3 -B Website/tools/rule_grid.py
python3 -B Website/tools/recovery.py
python3 -B Website/tools/alternatives.py
python3 -B Website/tools/outcomes.py
python3 -B Website/tools/curves.py all
python3 -B -m unittest discover -s Website/tools -p 'test_*.py'
```

Der [Datenabgleich](tools/curves.py) prüft Eingangstabellen,
Sensorpakete, Modellbereiche und Ausgaben gegen das
zugehörige TA‑24-Verzeichnis der Prüfsummen. Für jeden Tag und für
sechs Tage zusammen werden alle 16 Kombinationen aus vier
Glukosebereichen und die fehlenden Minuten mit der Falltabelle
abgeglichen. Die Abschnitte einer unveränderten Schätzung werden
verlustfrei zusammengefasst. Die Zeit bezieht sich auf den
Störungsbeginn, die lokale Uhr folgt der Rotation der App.

Die [Vergleichsübersicht](../Research/Results/README.md) entsteht mit
[demselben Verfahren](tools/outcomes.py) aus den vollständig geprüften
Gruppen der interaktiven Ansicht. Nach der Ergänzung einer Gruppe
auch `python3 -B Website/tools/outcomes.py --write` ausführen. Die
Gesamtprüfung überwacht den Inhalt dieser Lesefassung zusammen mit
den Dateien der Website.

Der [direkte Modellvergleich](index.html#modellvergleich) benutzt
denselben ersten Regler in TA‑01 und TA‑03. Die Intervalle aus den
beiden ursprünglichen Vergleichen werden zusammen mit den Punktschätzungen
von Prozentpunkten in Minuten über sechs Tage umgerechnet. Jede Gruppe
behält ihren eigenen Nenner. Der Browsertest liest beide Quellen
unabhängig ein und prüft bei allen 20 Einstellungen die 120 gezeigten
Schätzungen mit Intervallgrenzen und die 80 Ereignisfelder.

Im [Einstieg](index.html#ueberblick) schaltet „Bis Ende gehalten“ von
der ersten Erkennung zur letzten bis Stunde 144 ununterbrochen passenden
Folge um. Für beide Modellfamilien und beide dauerhaften Richtungen sind
die Messgrenze und alle Endpunkte durch [TA‑16](../Research/Results/TA16/README.md)
und [TA‑27](../Research/Results/TA27/README.md) belegt. Der Regler kennt
die Zukunft nicht. Die zweite Messung entsteht erst nach Abschluss
des Modellverlaufs. Die Parameter `zeitmodell` und `zeitmass` erhalten
die gewählte Ansicht beim Weitergeben des Links.

Unter [Einzelverläufe](index.html#verlauf) öffnet „Was erklärt das
Gedächtnis des Schätzers?“ die [Gegenprobe von TA‑28](../Research/Results/TA28/README.md).
Sie steht für 144 Fälle mit festem Profil aus den ersten beiden Familien
bei einem Tag Mehr- oder Minderbedarf und konstantem Bedarf zur Verfügung.
Sie vergleicht den vorausgesetzten Zeitpunkt einer Rückkehr im Modell mit
dem unveränderten Lernverfahren und mit Trio. Der Zeitraum der Gegenprobe
ist unabhängig vom Diagramm wählbar. Die Modellansicht verwendet die
Modellzeiten, die Sensor- und Faktoransicht die Sensorzeiten. Die Website
erzeugt die drei Balken aus 864 archivierten Zeilen und prüft beim Aufbau
216 Gruppenvergleiche einschließlich der Vorzeichen je Fall. Der
Zeitverlauf und sein CSV-Export zeigen weiterhin die regulären beiden
Verfahren.

Im [Kalendervergleich](index.html#kalender) werden zwei oder fünf
Termine für jedes der beiden Verfahren unabhängig gewählt. Die vier
Referenzspalten beruhen auf den gleichen acht virtuellen Profilen
201–208 und dem Startwert 9101. Die Erzeugung rechnet die Mittelwerte
in die genauen Summen der fünfminütigen Beobachtungen, Änderungen und
Rettungen zurück. Sie vergleicht jeden Eintrag in mindestens zwei der
veröffentlichten Auswertungen. Der Browsertest prüft alle 20 möglichen
Kombinationen einschließlich der fünf Szenarien direkt gegen
[TA‑05](../Research/Results/TA05/README.md).

Die [kleinen Tabellen](tools/study.py) verwenden den Hauptvergleich,
die Messung der Faktoren aus TA‑16, mögliche Prüftermine aus TA‑18,
die gemeinsame Zeitaufteilung aus TA‑24 und die drei direkten
Vergleiche aus TA‑25. Der [Profilvergleich](tools/assignments.py) prüft
die ursprünglichen Prüfsummen aus TA‑26, die Größen der neun
Teilgruppen, alle 14 Einzelgrenzen und die Summen der vier
Auswahlregeln über zurückgehaltene Startwerte. Im Abschnitt
[Profilwahl](index.html#auswahl) lassen sich alle 14 Grenzen je Gruppe
einzeln prüfen. Für die Zielzeit gilt das erreichbare Maximum, für
die niedrigen Minuten und die Änderungen das Minimum. Die acht
Profilwerte sind über Startwerte summiert. Ein negativer Balken ist
bei niedrigen Minuten und Änderungen günstig. Der Browsertest prüft
alle 224 Profilwerte, die Einheiten und das Vorzeichen des Urteils
gegen beide ursprünglichen Tabellen. Beim Wechsel der Gruppe startet
die Ansicht jeweils an einer nicht erfüllbaren Bedingung.
Die [Zusatzversuche](tools/challenges.py) prüfen alle Reizpaare und
beide Messkanäle der jeweiligen Gruppe. Für jedes Ereignis werden
die arithmetischen Mittel, Differenzen und Richtungshäufigkeiten aus
16 Paaren mit der veröffentlichten Analyse abgeglichen. Die Seite
rechnet mit ungerundeten Daten.

Die [Annäherungszeiten](tools/recovery.py) benötigen die vorher erstellte
Hauptreihe der Website. Für beide Verfahren werden sämtliche 768
Zeitmessungen der TA‑13-Sensoranalyse mit festem Profil aus den
Einzeldaten erneut berechnet und gegen die veröffentlichten Zeiten,
Mittelwerte und Paarrichtungen geprüft. Der [Fenstertest](tools/test_windows.cjs)
liest die eingebetteten Verläufe mit derselben Funktion wie die Seite.
Für jedes der 1.161.984 Fenster zählt er separat alle 72 Messungen
durch und prüft das Ergebnis gegen die laufende Summe im Browser.
Er vergleicht auch die Zahl der Verletzungen und alle 768 Zeitmessungen
mit den Originaltabellen.

Die [81 Tagesregeln](tools/rule_grid.py) verwenden nur die später
vollständig aufgelösten Verläufe aus TA‑25c. Vor dem Export werden
die drei Ausgabetabellen gegen die Originalprüfsummen gelesen,
sämtliche Minuten- und Ereignisdifferenzen geprüft und alle
14 Bedingungen sowie die Vergleiche mit konstantem Bedarf erneut
aus den Summen bestimmt.
`Website/data/*.js` sind erzeugte Dateien. Bei absichtlich
aktualisierten Ausgangsdaten den jeweiligen Generator mit
`--write` aufrufen und die Kontrolle ohne diesen Schalter wiederholen.

## Darstellung und Bedienung prüfen

Der [zweite Rechner](tools/test_pair.cjs) verwendet die tatsächlichen
JavaScript-Funktionen des Browsers unter Node.js ab Version 20 und
vergleicht alle Zeitfenster direkt mit den CSV-Dateien aus TA‑24.
Die [Browserprüfung](tools/browser_checks.py) braucht Chromium und das
Python-Paket Playwright. Sie beschränkt den Zugriff auf einen
kurzlebigen Server auf `127.0.0.1`. In der Prüfung der Einzeldatei
sind alle Netzwerkanfragen gesperrt. Es werden weder Daten hochgeladen
noch Seiten ins Internet gestellt.

Die 16 Störungen verknüpfen die Gruppenwerte über einen eigenen Knopf
mit dem ersten Fall der jeweiligen Reihe, 003/5101. Die Auswahl
zwischen Sensor und Modell bleibt erhalten. Der Fall ist unabhängig
von seinem Ergebnis gewählt.

Für alle sieben Kurvengruppen stellt der Test über die sichtbaren
Auswahlfelder einen der [vorab benannten App-Fälle](../Research/PHONE_REPLAY.md)
ein. Er liest den tatsächlichen CSV-Download und vergleicht für Trio
alle 1.728 Zeilen mit der unabhängigen Neuberechnung aus dem gemeinsamen
Swift-Code. Dazu gehören die Zeitachse der Simulation, fehlende
Sensorwerte, Modellbereich, Faktor, Median des Vortags und die
Zeitpunkte der Profiländerungen. Die Zahl der Modellrettungen wird
aus der erläuternden Anzeige geprüft. Damit ist der Weg bis in den
Export überprüfbar. Die Neuberechnung fand unter Linux statt.

```bash
node Website/tools/test_pair.cjs
node Website/tools/test_windows.cjs
python3 -m pip install playwright==1.62.0
python3 -B Website/tools/browser_checks.py
python3 -B Website/tools/browser_checks.py --offline Research/.build/website/TrioAdapt.html
```

Mit `--browser` lässt sich ein lokaler Chromium-Pfad angeben.
`--axe /pfad/zu/axe.min.js` ergänzt eine automatisierte Prüfung,
hier mit axe-core 4.14.1. Die optionale Bibliothek ist kein
Bestandteil der Website. Geprüft werden auch Tastatur, simulierte
Berührung, reduzierte Bewegung, geöffnete Tabellen, CSV, Direktlinks
und ein rascher Wechsel der Kurven während des Ladens. Die
Browserprüfung schließt weder eine Prüfung mit Hilfstechniken noch
eine iOS-Abnahme ein.
