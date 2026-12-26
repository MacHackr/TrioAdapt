# TA‑02 · Vergleich mit den dynamischen Optionen von Trio

Festgelegt nach der Reglerwahl und vor der Ausführung der zusätzlichen
Trio-Konfigurationen. Der Pilot und die beiden prädiktiven Arme von TA‑01
waren bereits bekannt. Die Hauptreferenz läuft noch. Dieser Versuch ist
ein explorativer Robustheitstest, kein Ersatz für [TA‑01](../PROTOCOL.md).

## Motivation

Autosens beantwortet die Frage, wie das Original seine Empfindlichkeit aus
vergangenen Abweichungen schätzt. Trio 1.1.0 bietet zusätzlich zwei
dynamische Verfahren. Ein Vergleich allein mit einer Einstellung könnte den
Beitrag eines neuen Verfahrens überschätzen. Deshalb werden **beide**
Optionen unter der identischen primären Fallauswahl geprüft. Keine Auswahl
des günstigeren Referenzarms im Nachhinein.

## Festgelegte Durchführung

- Dieselben 320 Fälle aus `primary` je neuer Konfiguration, mit dokumentierter
  Kontrolle der Reizfolgen. Die Fälle gelten nicht als neue unabhängige
  Stichprobe. `adapt` stammt aus der eingefrorenen Hauptserie.
- Arme `logarithmic` und `sigmoid`. Derselbe Originalquelltext von
  Profilgenerator, Autosens, Mahlzeit, IOB und Entscheidung einschließlich
  [DynamicISF](../../Trio/Sources/APS/OpenAPSSwift/DetermineBasal/DynamicISF.swift).
  `useNewFormula`, `useWeightedAverage` und `tddAdjBasal` aktiviert.
  `sigmoid` nur im zweiten Arm aktiviert. Die übrigen Parameter von TA‑01
  und die ursprünglichen Formelfaktoren bleiben bestehen.
- Bei beiden Konfigurationen eine vorhandene synthetische Historie von
  zehn Tagen voraussetzen. Das vermeidet einen Start mit deaktivierter
  Dynamik mangels Daten. Im Original erfordert die Historienprüfung
  mindestens 1 512 positive Einträge in sieben Tagen. Die Prüfung der
  iOS-Datenbank wird nicht simuliert.
- Startwert der historischen Tagesmengen aus 1 800 geteilt durch den
  **eingegebenen** virtuellen Empfindlichkeitswert. Keine Kenntnis der
  Modellparameter, Änderungen oder späteren Mahlzeiten. Vor Beginn nur
  konstante Tagesmittel. Die 288 künstlichen Teilbeträge des ersten
  gleitenden Tages werden gleichmäßig verteilt und bei jedem 5-Minuten-Takt
  durch die eigene, vollständig bekannte virtuelle Abgabe ersetzt.
  Nach 24 Stunden bestehen alle 288 Einträge aus tatsächlichen
  Modellquittungen dieses Arms.
- Für einen virtuellen Zeitpunkt t zählen die abgeschlossenen Intervalle
  der vergangenen 24 Stunden einschließlich der bereits gemeldeten
  Mahlzeitenabgabe am rechten Rand. Die 24 Stunden zurückliegende
  Mahlzeitenabgabe am linken Rand wird nicht doppelt gezählt. Frühere
  Mikrogaben und Basalzufuhr gehören zum jeweiligen 5-Minuten-Intervall.
  Die Gesamtmenge ist aus exakten Quittungen verfügbar. Die Rekonstruktion
  fehlender Gerätehistorie durch Core Data ist kein Teil der Simulation.
- Analog zu [OpenAPS.swift](../../Trio/Sources/APS/OpenAPS/OpenAPS.swift)
  stehen ein rollendes 10-Tage-Mittel (2 880 Einträge, linke Grenze offen)
  und die letzten zwei Stunden (25 Einträge einschließlich beider Grenzen)
  zur Verfügung. 35 % Gewicht für das kurze und 65 % für das lange Fenster.
  Es handelt sich um die für diesen Test verwendete Historienannahme.
  Die anfängliche Glättung kann die Geschwindigkeit der Anpassung beeinflussen.
- Berichtet wird der in der Originalentscheidung zurückgegebene
  `sensitivityRatio`, bei fehlendem Wert der zwischengespeicherte Autosens-
  Faktor. Die dynamischen Verhältnisse reagieren unmittelbar auf Glukose
  und enthalten keine direkte Schätzung des verborgenen Bedarfs. Sie sind
  zur Erklärung des Mechanismus getrennt zu betrachten.

## Auswertung

Für beide Konfigurationen dieselben gepaarten Differenzen, Zahl der
Eingriffe, längere Tiefs, Rettungen und Zeitkriterien wie im Hauptplan.
Primär für diesen Zusatzvergleich sind die beiden dauerhaften Änderungen.
Die Impulse und die Kontrolle bleiben sichtbar. Die strenge Entscheidungsregel
wird pro Vergleich separat angewandt. Ergebnisse werden nicht gepoolt.
Bei einem negativen Verlauf weder Startwerte noch Parameter austauschen.
Die zusätzliche Bewertungsfrage ist, ob der Befund richtungsstabil bleibt.

## Reproduktion

Mit dem Swift-Release-Build aus [der Studienanleitung](README.md) und
einem eigenen Ausgabeordner je Konfiguration ausführen. Die Ergebnisse sind
nach Abschluss der Serie in `primary-<arm>.csv` enthalten.

```bash
for arm in logarithmic sigmoid; do
  python3 Research/Study/campaign.py primary --arms "$arm" --jobs 1 \
    --binary "$PWD/AlgorithmPackage/.build/release/trio-study" \
    --output "Research/.build/$arm"
done
```

Die Tests in `AlgorithmPackage/ReferenceChecks/DynamicReferenceTests.swift`
prüfen die Bilanz auch unabhängig von der Oref-Entscheidung über mehr als
zehn Tage. Für die verwendete Linux-Version ist die reale Binärdatei
ausschlaggebend. Den mit `--binary` übergebenen Pfad gegebenenfalls an
das Verzeichnis des verwendeten Werkzeugs anpassen.
