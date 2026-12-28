# TA‑02 · Dynamische Verfahren des unveränderten Trio

Dieser [zusätzliche Vergleich](../../Study/DYNAMIC.md) verwendet
je 320 Fälle aus TA‑01. Beide dynamischen Formeln stammen aus
Trio 1.1.0. Die Historie beginnt mit zehn synthetischen
Tagesmengen und wird fortlaufend durch die eigenen virtuellen
Abgaben ersetzt. Das ist eine Versuchsannahme. Die iOS-Datenbank
und unvollständige Pumpenprotokolle sind hier nicht nachgebildet.

## Überprüfung der Berechnung

Die logarithmische Variante wird mit eigenständigen Einzelläufen
gerechnet. Für die sigmoidale Serie sind [identische
Vorgeschichten](../../Study/PREFIX.md) zusammengefasst. Die Welten
bleiben separat. Eine gemeinsame Entscheidung ist nur bei exakt
gleichen bisherigen Eingaben einschließlich aller Zeitpunkte,
Beobachtungen und Quittungen zulässig. Keine Zusammenführung nach
einer Abweichung.

Die [30 Kontrollen](prefix-controls.json) umfassen je zehn direkte
Einzelläufe von Trio für 003/4101 und 201/9101 sowie zehn mit der
sigmoidalen Formel für 003/4101. Sämtliche 69.120 Takte einschließlich
aller Dezimalstellen entsprechen den früheren Programmen bytegenau.
Die tatsächlich benötigten 25.873 Aufrufe und 43.247 Wiederholungen
wurden unabhängig aus jeder einzelnen Eingabegeschichte rekonstruiert.
Diese Zahlen gelten für die Kontrollfälle. Aus ihnen ergibt sich
keine allgemeine Geschwindigkeitsaussage und kein Glukoseergebnis.

- Binärdatei der Einzellaufserie und der zehn direkten sigmoidalen
  Kontrollen aus `4b94387c0` mit SHA-256 `55880fd0…`.
- Binärdatei für gemeinsame Vorgeschichten aus `83dc60fd4` mit
  SHA-256 `43b7b4ed…`. Nach vollständiger Prüfung der Kontrollen
  begann die Erhebung der 32 Gruppen zu je zehn Fällen.
- Eine Datei mit der Endung `.partial.csv` dient der Sicherung.
  Sie bleibt aus allen endgültigen Vergleichen ausgeschlossen.

## TA‑02 · Vollständige sigmoidale Originalrechnung

Die [320 Verläufe](primary-sigmoid.csv) verteilen sich auf
32 getrennte Gruppen zu je zehn Fällen. Der
[Nachweis der Vorgeschichten](primary-sigmoid-history.json) zählt
299.399 Aufrufe und 437.881 identische vorangegangene Entscheidungen,
zusammen 737.280 Schritte. Alle zuvor gesicherten Profilblöcke
stimmen mit dem Endergebnis überein.

Die [zwei zusätzlichen Einzelproben](prefix-spots.json) wiederholen
Anstieg bei 008/4103 ohne Nachstellen und Rückgang bei 010/4104
mit täglicher Prüfung. Alle 377.719 bzw. 366.370 Vergleichsbytes
stimmen. Die beiden direkten Kontrollläufe werden in den
Vergleichen nicht ein zweites Mal gezählt.

SHA‑256 der Tabelle
`bd396ca7959eb090cec88dc3c67b369146a0fa76346fa52e52dadb084c5e8258`.

## TA‑02 · Vollständige logarithmische Originalrechnung

Die [320 einzeln berechneten Fälle](primary-logarithmic.csv)
entsprechen derselben Matrix von acht virtuellen Profilen, vier
Startwerten und zehn Kombinationen aus Bedarfswechsel und
Prüfregel. Die Einzelläufe verwenden die historische Binärdatei
aus `4b94387c0`. Nach Abschluss der Kampagne wurden sämtliche
Kennzahlen aus den gespeicherten Schritten neu berechnet und
mit ihrem Export und den lückenlos gesicherten Profilblöcken
verglichen.

SHA‑256 der Tabelle
`0ad1b7681bfd2b03ab03acdb7c954069f1a35880e50a677026e518a01867ac7c`.

Die [beiden Auswertungen](../Analysis/README.md)
betreffen die alternativen Konfigurationen von Trio 1.1.0.
Für die Hauptaussage bleibt der ursprüngliche Vergleich mit
Autosens maßgeblich.
