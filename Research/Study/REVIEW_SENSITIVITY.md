# TA‑23 · Wie sehr hängt die Einsparung an der Tagesregel?

Ergänzende, rückblickende Untersuchung nach Öffnung der
Hauptauswertung. Vor Berechnung der Varianten festgelegt.
Die ursprünglichen 14 Bedingungen, die Wahl der Verfahren und
alle historischen Vergleiche bleiben bestehen. Die Ergebnisse von
TA‑01, TA‑04, TA‑07 und den internen Vergleichen sind bekannt.
Bei den noch laufenden Referenzen werden ausschließlich vollständig
veröffentlichte Gruppen ausgewertet.

## Warum diese Frage?

Bei 003–010 führen die beobachteten Tagesentscheidungen zu drei
Änderungen weniger pro Richtung über jeweils 32 Versuche. Diese
Zahl kann schon von der Programmierung eines einzelnen Grenzfalls
abhängen. Die [synthetische Regel](../PROTOCOL.md) ist eine
Annahme über ein manuelles Eingreifen. Die neue Frage lautet, bei
welchen kleinen Änderungen dieser Regel die **Einsparung** aus den
vorhandenen Versuchen weiterhin gesichert ist. Eine Aussage über
die komplette Glukosewirkung einer anderen Regel ist damit nicht
verbunden.

## Dieselbe kleine Veränderung auf beiden Seiten

Ein vollständiger Tag hat 288 Messungen. V zählt Werte unter 54,
L die unter 70 einschließlich V und H die über 180 mg/dl.
Für die tägliche Prüfung entsprechen die strikten Prozentgrenzen
aus [Reviewer](../../Trio/Sources/APS/TrioAdapt/Scenario.swift)
genau vier ganzzahligen Grenzen.

1. Abwärts, wenn L mindestens 12 oder V mindestens 3 beträgt.
2. Andernfalls aufwärts, wenn H mindestens 73 und L höchstens 2
   beträgt.
3. Sonst bleibt der Faktor unverändert. Zwischen zwei Änderungen
   müssen mindestens zwei Tagesgrenzen liegen. Der im Modell
   erlaubte Bereich bleibt unverändert.

Wir verschieben jede der vier **Anzahlgrenzen** in der Reihenfolge
L, V, H, zulässiges L jeweils um −1, 0 oder +1. Unveränderte
Glukosegrenzen, Abdeckung, Tageslänge, Vorrang, Schrittgröße,
Sperre und exogene Signale. Eine Einheit entspricht einer
Fünf-Minuten-Messung oder rund 0,347 Prozentpunkten eines vollen
Tages. Das ist keine angenommene Größe eines Sensorfehlers.

Alle 81 Kombinationen schließen die Ausgangsregel ein. Die acht
Änderungen mit jeweils nur einer verschobenen Grenze werden
gesondert gezeigt. Eine Regel gilt über **alle sechs Tage, alle
Profile, Szenarien und beide Seiten eines Vergleichs**. Es gibt
keine Anpassung der Regel an das einzelne Ergebnis. Die Anzahl
der Varianten ist keine Häufigkeit denkbarer Verhaltensweisen.

## Wann dürfen bekannte Messungen weiterverwendet werden?

Den beiden virtuellen Organismen eines Paares stehen jeweils ihre
eigenen zwei archivierten Abläufe zur Verfügung, einmal mit festem
Profil, einmal mit der unveränderten täglichen Prüfung. Bei jeder
der fünf Prüfungen wird nur auf Verläufe zurückgegriffen, die alle
bisherigen **tatsächlich ausgeführten** Änderungen mit identischer
Richtung am identischen Tag teilen. Ohne Änderung ist die bloße
Prüfung für den virtuellen Organismus und Regler unsichtbar.
Gleiche vorangegangene Änderungen und gleiche externe Signale
bedingen beim hier verwendeten deterministischen Modell gleiche
Tageswerte bis einschließlich der nächsten Entscheidung. Dies
wird für jedes gemeinsame Stück überprüft.

Für die erste Änderung, nach der keiner der beiden Verläufe
mehr passt, ist die Entscheidung bekannt. **Ab diesem Zeitpunkt
ist die Fortsetzung unbekannt.** Eine abweichende Entscheidung
kann auch das Auslassen eines früheren Eingriffs sein. Auf
einen späteren Wiedereinstieg in eine alte Kurve wird verzichtet.
Das einfache Abzählen anderer Entscheidungen auf der unveränderten
Glukosefolge über den ersten Unterschied hinaus wäre unzulässig.

Die Untergrenze der Gesamtzahl ist die Zahl der bereits feststehenden
Änderungen. Die Obergrenze ist das Maximum über alle weiteren
zulässigen Folgen von Abwärts-, Aufwärts- und Nullentscheidungen,
unter derselben Sperre, Schrittweite, Faktorspanne und Restlaufzeit.
Die Obergrenze darf physiologisch unerreichbare Folgen umfassen.
Der letzte Tag hat keinen nachfolgenden Eingriff. Selbst bei
bekannter endgültiger Anzahl kann die spätere Glukose unbekannt
bleiben. Wir berichten daher gesondert, wann eine komplette
Aktionsfolge durch eine der beiden Ausgangskurven belegt ist.

## Vergleich und Auswertung

Je Bedarfsrichtung und Regel bilden wir die Summe der unteren
Grenzen von TrioAdapt abzüglich der Summe der oberen Grenzen
von Trio. Umgekehrt entsteht die obere Differenz. Dies sind
äußere Grenzen aus bekannten Verläufen und logischen Bedingungen,
keine statistischen Konfidenzintervalle.

- Obere Differenz kleiner null bedeutet unter jeder noch
  zulässigen Fortsetzung weniger Änderungen.
- Untere Differenz mindestens null schließt eine Einsparung aus.
- Andernfalls reichen diese Daten für die Entscheidung nicht aus.
  Aus einem breiten Bereich folgt nicht, dass die Einsparung
  tatsächlich verschwinden würde.

Die gemeinsame Zählung verlangt eine Einsparung bei dauerhaftem
Anstieg **und** dauerhaftem Rückgang unter derselben Regel. Zusätzlich
zeigen wir die Ergebnisse bei einem eintägigen Anstieg, einem
eintägigen Rückgang und konstantem Bedarf getrennt. Keine Auswahl
einer besonders günstigen Regel oder Zusammenlegung von Gruppen.

| Fälle | Links | Rechts |
|---|---|---|
| 003–010 | Erster Entwurf | Trio, zusätzlich getrennt logarithmisch und sigmoidal |
| 101–108 | Erster Entwurf | Trio |
| 201–208 | Kombination | Trio |
| 301–308 | Mahlzeitengedächtnis | Trio |
| 401–404 | Wechselfilter | Trio, getrennt nach Start −15 % und +15 % |

## Vorgesehene Gegenprüfungen

- Alle ganzzahligen Bereiche anhand der Tageszeiten und sechs
  Tagessummen rekonstruieren. Volle Abdeckung, vollständige
  Fallmatrizen, identische Reize, Ausgangsentscheidungen,
  Richtungen sowie blockierte und unveränderte Termine prüfen.
- Unabhängig vom Zustandsübergang alle 3⁵ denkbaren Richtungsfolgen
  auf Sperre und Profilgrenzen prüfen. Die Extremzahlen auf
  beliebigen Restkalendern müssen mit der Direktrechnung
  übereinstimmen.
- Die beiden Ausgangsverläufe auf die 32 unterschiedlichen Kalender
  aus [TA‑12](NECESSITY.md) anwenden. Alle bekannten Entscheidungen
  und Tageswerte müssen mit den zugehörigen vollständigen
  Simulationen übereinstimmen. Deren Eingriffszahl muss im
  angegebenen Bereich liegen. Kein solcher zusätzlicher Kalender
  darf bei der Auswertung der 81 Varianten als Datenquelle dienen.
- Als weitere Gegenprobe in TA‑01 `settings` aus dem beobachteten
  strengen Verlauf auf die großzügige Tagesregel schließen und
  umgekehrt. Jeweils **nur eine** Vorgeschichte zulassen. Auch
  hier die bekannten Entscheidungen und Tageswerte sowie die
  Schranken mit dem vollständig ausgeführten Gegenarm prüfen.
- Zusatzanalyse ausschließlich für abgeschlossene synthetische
  Versuche. Keine Änderung der laufenden Auswertung, der
  Geräteanbindung, einer klinischen Regel oder eines Pumpenprofils.
