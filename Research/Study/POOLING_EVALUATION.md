# TA‑21 · Festgelegter Vergleich der lernenden Gewichtung

[Metaverfahren und mathematische Grenze](POOLING.md).
Die Entwurfsentscheidung, die Berechnung und die Zielwerte sind
vor der ersten Mischungssimulation festgelegt. Die Varianten
werden ohne Auswahl gemeinsam berichtet. Es entstehen keine
neuen Originalmessungen mit geänderter Konfiguration.

## Versuchsreihen

1. **Technische Gegenprobe** vor dem neuen Ergebnisvergleich.
   Fünf Modelle auf künstlichen Zahlenfolgen. Grenzen,
   Symmetrie, Unterbrechung und fehlerhafte Eingangsdaten
   prüfen. Unabhängige Nachrechnung der Mischung und der
   logarithmischen Grenze für die während der Messung
   gespeicherten Hilfswerte. Ganze Stunden zählen, auch
   solche mit einer schlechten Vorhersage.
2. **Neue Reizfolgen** für die bisherigen Entwicklungsprofile
   001, 002 und 901–904. Acht bisher hier nicht verwendete
   Startwerte 13101–13108. Je Startwert die täglichen
   Mahlzeiten um 0, 3, 6, 9, 12, 15, 18 bzw. 21 Stunden
   zyklisch wie in TA‑03 versetzen. Chronologisches
   Sensorrauschen erhalten. Wie in TA‑01 beide dauerhaften
   Wechsel, beide eintägigen Wechsel, stabiler Verlauf und
   je festes oder täglich geprüftes Profil. Je Arm 160
   simglucose- und 320 Hovorka-Verläufe. Keine zusätzlichen
   unabhängigen Profile. Als eigenständige Modellgruppen
   berichten. Hauptkontrast dieser Entwicklung ist `pool`
   gegen `equal`. Zusätzlich `pool` gegen TA‑01 mit Lernen.
3. **Explorative Wiederholung** auf der Hauptgruppe TA‑01
   (320) und der zweiten Modellfamilie TA‑03 (160). Gleiche
   Kontraste wie oben. Den ersten Entwurf in allen Fällen
   neu ausführen und seine gesamte exportierte Messdatei
   bytegenau mit der veröffentlichten Prüfsumme abgleichen.
   Gleicher Stimulus und gleicher Auswertungsumfang für
   sämtliche Vergleiche. Pro Arm ein geschlossener Lauf,
   keine Übernahme aus einer anderen Welt. Bei vollständiger
   Originalgruppe zusätzlich `pool` und `equal` jeweils
   gegenüber unverändertem Trio 1.1.0.
4. Eine kleine Kontrollgruppe außerhalb der genannten Fälle
   mit den früheren Pilotprofilen 001 und 002, Startwert 101,
   dient der Prüfung der vollständigen Rechenkette. Ihre
   Ergebnisse gehen nicht in die Versuchsreihen ein.

## Entscheidungsregel

Vierzehn Punktbedingungen wie in [TA‑01](../PROTOCOL.md).
Für Anstieg und Abfall bei festem sowie täglich geprüftem
Profil mindestens gleiche CGM-Zielzeit und keine längeren
Zeiten unter 70 bzw. 54. Bei täglicher Prüfung in beiden
Richtungen **strikt weniger** Änderungen. Kein Ausgleich
zwischen den Richtungen. Modellintervalle durch 10.000
gemeinsame Ziehungen ganzer Profile mit dem bisherigen
Zufallsstart. Die kleinen Entwicklungsgruppen mit nur zwei
bzw. vier Profilen erlauben keine zuverlässige Verallgemeinerung.

Auch die eintägigen Störungen und den stabilen Verlauf,
Modellplasma und Rettungen getrennt ausweisen. Reaktion in
24 und 48 Stunden, Rückkehr und falsche Signale bei festem
Profil mit den vorhandenen Uhren. Beim kurzen Wechsel die
ersten 24 Stunden nach dem Ende zusätzlich getrennt erfassen.
Das Überschreiten einer internen Schwelle ist kein Nachweis
eines verbesserten Glukoseverlaufs.

## Gegenrechnung der Mischregel

- Für jede ausgewertete Stunde die **vorher** geltenden fünf
  Einzelwerte, den aus der Stunde gewonnenen Hilfswert und
  dessen Gewicht, das Mischergebnis und die logarithmische
  Schranke prüfen. Abschnitte nach Unterbrechungen trennen.
- Eine zweite Implementierung in Python aktualisiert die
  Massen der 20 Zustände. Für den Pfadvergleich zusätzlich
  die günstigste Folge unter allen vier Wechselraten mit
  dynamischer Programmierung bestimmen. Dabei auch den
  Preis der anfänglichen Masse und jedes Übergangs einbeziehen.
- Weitere Kontrollgröße ist der Verlust einer gleichmäßigen
  Mischung auf genau denselben Stunden des aktiven Systems.
  Ein eigener geschlossener Lauf mit gleicher Gewichtung kann
  zu anderen Stunden, Eingaben und Hilfswerten führen. Seine
  Glukosezeiten sind daher gesondert zu vergleichen.
- Test der einzelnen Ungleichung mit numerischer Toleranz
  10⁻¹⁰ und der Summen mit 10⁻⁸. Keine Toleranz bei den
  ganzzahligen Glukose- und Änderungszählern oder bei den
  Quelldateien des ursprünglichen Vergleichsarms.
- Die theoretische Aussage ist ein Vergleich der Verluste
  auf einer gegebenen Eingabefolge. Ein kleineres Hilfsziel
  garantiert weder weniger Bedienaufwand noch bessere
  Glukosewerte. Für den Wirksamkeitsvergleich zählt allein
  das tatsächliche Verhalten innerhalb des jeweiligen Modells.
