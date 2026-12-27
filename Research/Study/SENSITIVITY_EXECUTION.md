# TA‑01 · Technischer Zusatz für zwei weitere Referenzserien

Festgelegt am 27. Dezember 2026 vor Beginn der Originalmessungen
für die 256 Störfälle (`stress`) und die 64 abweichenden
Prüfschwellen (`settings`). Im bisherigen Originalordner befinden
sich dazu noch keine Verläufe. Die vorherigen Studienergebnisse
der anderen Verfahren sind bekannt. Die Auswahl der Fälle, die
Ereignisse und Auswertungskriterien bleiben unverändert.

## Was sich am Rechenweg ändert

Der [bisherige Plan](PREFIX.md) sah für TA‑01 vollständige
Einzelläufe vor. Die laufende Hauptstudie mit 320 Einzelläufen
und die spätere Prüfung der Modellannahmen mit 96 Einzelläufen
bleiben bei der ursprünglichen Methode und Binärdatei. Dasselbe
gilt für alle anderen begonnenen Reihen.

Die beiden noch nicht begonnenen Zusatzserien verwenden nach
erfolgreicher Gegenprobe denselben mechanischen Schritt wie
[TA‑03](TRANSFER_EXECUTION.md). Pro Profil und Startwert laufen
alle Versuche auf einer gemeinsamen virtuellen Uhr, aber mit je
eigenem physiologischem Zustand, Messsignal, Pumpenmodell,
Ereignissen und vollständiger Ausgabe. Ein allein innerhalb
dieser Gruppe verwendbarer Knoten wird nur bei gleicher
Vorgeschichte und **allen** gleichen aktuellen Eingaben erneut
genutzt. Jeder neue Knoten ruft dieselbe originale
Trio-Berechnung auf. Frühere Unterschiede bleiben erhalten,
auch bei später gleichen Messwerten. Kein Clustering, keine
Interpolation und kein Rückgriff auf Glukoseergebnisse zur
Wahl von Fällen oder Toleranzen.

Die bisherige Hauptstudie benötigt im Mittel über drei
CPU-Minuten je Versuch. Im dokumentierten [ersten Test](../Results/TA02/prefix-controls.json)
stimmten 30 von 30 vollständigen Einzelreihen bytegenau mit der
gemeinsamen Rechnung überein. Das Verfahren soll weitere
Gegenprüfungen innerhalb des verfügbaren Zeitbudgets ermöglichen.
Es gibt keine neuen physiologischen Modellannahmen.

## Prüfplan vor Nutzung als Vergleich

1. Gesonderte Kontrollrechnungen mit der historischen Binärdatei
   von TA‑01, Stand `40664087d1d816cb9a429cbafd20d9551df3af57`,
   unveränderter SHA-256 `8653b1136eb6d8e9b0a83db2b29af9f2c62b1903c94e3502f82aba2dc50664ad`.
   Genau die 16 Störungen von 003/5101 in der Reihenfolge von
   `campaign.py` und die vier Kombinationen von 003/6101 mit
   Anstieg und Abfall sowie strenger und großzügiger Prüfung.
   Die Originale separat sichern und für keine Auswahl verwenden.
2. Ursprüngliche 73 Swift-Eingaben, Regelübergang und
   CSV-Ausgabe überprüfen. Den im neuen Programm enthaltenen
   bisherigen Zehnerlauf für 003/4101 vollständig mit den
   zehn früheren Hauptstudienverläufen vergleichen.
3. Je Zusatzserie **vor** ihrer Verwendung alle Einzelfälle aus
   Punkt 1 mit dem zugehörigen gemeinsamen Lauf vergleichen.
   Erforderlich ist Gleichheit aller 2.304 Zeilen je Verlauf
   einschließlich Dezimalzeichen, Zeitpunkten, Korrekturen und
   Prüfmarkierungen. Auch die früheren exogenen Eingaben von
   TA‑01 mit und ohne Lernen müssen vollständig übereinstimmen.
   Die geprüfte Gruppe zählt nur einmal zur Serie.
4. Bei allen 16 Gruppen jeder Serie die vollständige Aufteilung
   der Eingabegeschichten unabhängig aus den exportierten
   Zuständen nachvollziehen. Es gibt je Gruppe nur eine Uhr,
   ein Grundprofil und eine Algorithmuskonfiguration. Damit legt
   der protokollierte Profilfaktor die übrigen Profilmessgrößen
   fest. Beide Prüfschwellen wirken ausschließlich durch
   Profiländerungen auf den Algorithmus. Bei Störungen ist das
   Profil stets fest. Fehlende Messungen gehen als fehlend ein.
   Gleiche Geschichte muss zu derselben Entscheidung führen.
   Der Prüfer berechnet die Fortdauer jeder temporären Rate und
   die vorige Quittung selbst.
5. Nach Beginn der jeweiligen Serie zusätzliche direkte
   Gegenproben auf 010/5102 mit täglicher Lücke und Druckartefakt
   sowie 010/6102 mit Abfall und großzügiger Prüfung. Dieselben
   strikten Bedingungen vor dem Abschluss der jeweiligen Serie.
   Eine fehlende oder abweichende Prüfung verhindert den
   Abschluss. Im Fehlerfall Ursache dokumentieren und keine
   ungeprüften oder vermischten Daten verwenden.

Die neuen Verzeichnisse enthalten eigene Manifeste, Rohdaten und
Klassennachweise. Teilergebnisse sind ausschließlich
Zwischenstände. Abschlussdateien benötigen sämtliche geplanten
Aufgaben und direkten Prüfungen. Die zusätzlichen Kontrollläufe
sind keine unabhängigen Beobachtungen. Die unveränderten
Trio-Entscheidungen erhalten keine Information aus dem
lernenden Verfahren und keinen zukünftigen Messwert.
