# TA‑10 · Lernen bei unbekannter Ausgangslage und Dauer

[Plan](../../Study/REGIMES.md) · [Klassifikation](../../Study/REGIME_FIT.md) ·
[Zeitliche Entwicklung](../../Study/REGIME_TRACKING.md) ·
[Rückkopplung](../../Study/REGIME_FEEDBACK.md)

Diese Untersuchung unterscheidet drei Fragen. Was verraten die
Ereignisse innerhalb einer einzigen Stunde? Wie verändert sich die
Schätzung durch die Erinnerung an frühere Stunden? Welche Wirkung
hat sie, wenn der virtuelle Regler tatsächlich von ihr abhängt?
Nur der letzte Schritt kann in der Simulation Auskunft über geänderte
Glukoseverläufe geben. Ein besser geschätzter Zustand muss die
Steuerung nicht verbessern.

## Erzeugung der Lerndaten

Die [2.304 Ausgangsverläufe](Training/fit-sources.csv) stammen
von den sechs künstlichen Entwicklungsprofilen mit den Startwerten
10000–10383. Das [Manifest](Training/fit-manifest.json) verzeichnet
die Hashwerte der Programme und Tabellen. Der isolierte Erzeuger
zu `68046dfe74cbfd69cd7b18d8c9803f33813b4df6` hat unter Swift 6.2.3
auf Linux die Prüfsumme
`a0675fddac951bf1989f476bbbb101559b093f06c022d3eecbb70dae09d698f9`.
Die [komprimierte Stundentabelle](Training/fit-hours.csv.gz)
enthält Messmerkmale und synthetische Lernziele, keine
personenbezogenen Daten.

Alle 440.064 abgeschlossenen Stunden wurden unabhängig aus den
Quittungen, Signalen und Meldeverläufen rekonstruiert. Die 25
gerundeten [Merkmale](../../Model/REGIME_INPUT.md) stimmen bei
allen **439.778 verwertbaren Stunden** überein. Kein Wert für
eine der übrigen 286 Stunden wurde ergänzt.

| Signalmuster | Geschichten | Unverwertbare Stunden |
| --- | ---: | ---: |
| Grundmuster | 384 | 2 |
| Häufigere fehlende Essensmeldungen | 384 | 40 |
| Zeitlich begrenzte Messabweichung | 384 | 10 |
| Druckartefakt | 384 | 14 |
| Verstreute Messausfälle | 384 | 220 |
| Regelmäßig zwei fehlende Messungen pro Stunde | 384 | 0 |

„Verwertbar“ setzt mindestens acht akzeptierte Messungen je
Stunde voraus. Auch in einer verwertbaren Stunde können Messungen
fehlen. Eine Stunde mit Messfehler kann alle Kriterien erfüllen.
Umgekehrt können wiederholt identische oder sprunghaft geänderte
Werte auch ohne Ausfall zur Ablehnung führen. In den Häufigkeiten
steckt daher keine Aussage über die Korrektheit einer Schätzung.
Für die beiden Modellfamilien gelten getrennte Gewichte. Die
vielen Stunden desselben Verlaufs sind zeitlich abhängig.

## Getrennte Gruppe für den Trainingsstopp

Die [384 weiteren Geschichten](Training/stopping-sources.csv)
verwenden ausschließlich 10384–10447. Von ihren 73.344
[Stunden](Training/stopping-hours.csv.gz) waren 73.293 nutzbar.
Der vollständige Abgleich entspricht dem der Lerngruppe.
[Manifest](Training/stopping-manifest.json). Diese Daten bestimmen
den Zeitpunkt, an dem die gespeicherten Gewichte entnommen werden.
Sie dürfen die Gewichte weder unmittelbar mitlernen noch eine
unabhängige Prüfung ersetzen. Seltene Randwerte können in
einzelnen Gruppen nahezu fehlen. Die sehr geringe Lernmasse
dort begrenzt die Aussagekraft einer Randschätzung.
