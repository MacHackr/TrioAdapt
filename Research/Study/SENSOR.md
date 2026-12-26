# TA‑06b · Bleibt das Lernen bei Sensorfehlern zuverlässig?

Plan vor dem ersten Lauf. [TA‑04](../Results/TA04/README.md) zeigte
wiederholt mehr simulierte Rettungen unter Druck. Dort sehen zwei
Teile des Versuchsaufbaus denselben Messfehler. Der Regler reagiert
darauf. Unabhängig davon kann das Modell eine virtuelle Rettung auslösen.
Diese beeinflusst den Stoffwechsel, wird dem Regler gemeldet und kann die
weitere Anpassung ändern. Wir trennen diese Pfade in einem faktoriellen
Rechenexperiment. **Keine Änderung an der Reaktion auf einen Messwert
an einem Gerät.** Kein Versuchsarm wird zur Nutzung empfohlen.

## Zwei virtuelle Messkanäle

In jedem Organismus werden zum gleichen Zeitpunkt zwei Messwerte aus
seinem eigenen aktuellen interstitiellen Zustand erzeugt. Beide enthalten
dieselbe gewöhnliche Messunsicherheit und Rundung. Der zweite Kanal hat
zusätzlich die deklarierte Störung. Keiner liefert die Modellglukose und
keiner ist eine verlässliche Referenzmessung. Die tatsächliche
Modellglukose wird ausschließlich nachträglich bewertet.

| Kurzname | Kanal des Reglers | Kanal der Rettungsregel |
|---|---|---|
| 00 | gewöhnlich | gewöhnlich |
| 10 | zusätzlich gestört | gewöhnlich |
| 01 | gewöhnlich | zusätzlich gestört |
| 11 | zusätzlich gestört | zusätzlich gestört |

Die realitätsnähere gemeinsame Messquelle wird mit 11 nachgebildet. 10
und 01 sind künstliche diagnostische Interventionen. Alle vier Läufe
entwickeln sich eigenständig. Identische Ausgangslage, Reglerfassung,
Mahlzeiten, Meldungen, äußere Bedarfsänderung und reguläre Messfehler.
Profileingriffe sind ausgeschaltet. Die Rettungsregel aus TA‑01 bleibt
in allen Fällen aktiv, mit jeweils ihrem festgelegten Kanal. Es gibt
keinen Zugriff auf den Messwert der anderen Regel. Der Regler kennt eine
bereits ausgelöste Rettung in allen vier Fällen. Wirkungspfad und
Information über eine Rettung lassen sich mit diesem Aufbau nicht weiter
auftrennen.

## Festgelegte Matrix

- Die bekannten 32 Profil-Serien-Paare aus TA‑01, 16 aus TA‑03 und acht
  aus TA‑04. Jede Gruppe für sich. Je `adapt` und `combined` mit stabilem
  Bedarf, dauerhaftem Mehr- und Minderbedarf und beiden 24-Stunden-Impulsen.
  Zwei Tage Einlauf, sechs Tage Nachbeobachtung. Nachträgliche
  Mechanismusanalyse derselben Profile, keine weitere Validierung.
- 560 reguläre Verläufe müssen mit ihren bisher archivierten Rohdaten
  übereinstimmen. Sie werden als 00 für alle sieben Störungen desselben
  Falls verwendet. 11.760 neue Simulationen mit den drei übrigen
  Kombinationen. Insgesamt 12.320 Läufe und 3.920 vollständige Vierer.
- Die Parameter des Reglers sind die von TA‑01 und die Auswahl 477
  aus TA‑04. Die Ergebnisse dienen nicht der nachträglichen Auswahl
  der Gewinner. Keine Wiederholung von Trio mit getrennten Kanälen.
  Die direkte Belastungsprüfung gegen das offizielle Trio bleibt TA‑01.

## Sieben Störmuster

Zeit t ist ein Fünf-Minuten-Schritt seit Ende des Einlaufs. Jede
Zeitangabe am Tag bezieht sich auf die lokale künstliche Tagesuhr,
auch bei verschobenem Start in der jeweiligen Hovorka-Gruppe.

1. `pressure10`, `pressure24`, `pressure48`. Erste lokale 02:10 Uhr
   ab Einschluss und drei Tage später. Negative Abweichung mit
   Spitzenbetrag A von 10, 24 oder 48 mg/dl, Dauer 30, 45 bzw. 70 Minuten.
   Für k von 1 bis n, n = Dauer / 5, h = floor(n/2) verwenden wir
   `−A (1−exp(−k/2)) / (1−exp(−h/2))` bis einschließlich h und danach
   `−A exp(−(k−h)/2)`. Am nächsten Takt endet das Signal. Die erste
   Probe zu 02:10 hat k = 1. Größenordnungen nach
   [Facchinetti et al.](https://doi.org/10.1089/dia.2015.0250).
   Vereinfachte selbst gewählte Form einer Reaktion erster Ordnung.
   Paarung von Betrag und Dauer, Zeitkonstante, Beginn, Häufigkeit und
   Abschneiden sind Modellannahmen. Keine Nachbildung eines Geräts.
2. `repeated55`. Starker wiederholter Druck aus TA‑01, täglich von
   02:30 bis 03:10 Uhr einschließlich der beiden Messpunkte,
   `−55 sin(kπ/10)`, k = 1 bis 9. Die Startwerte dieser Serie sind die
   der Kernfälle, nicht die der früheren Belastungsserie.
3. `driftHigh`, `driftLow`. Positive oder negative Abweichung von
   höchstens 25 mg/dl, Faktor `max(0,min(1,(t+1)/6,(576−t)/6))`.
   Rückkehr auf null nach 48 Stunden. Diese zusätzlichen Muster sind
   unabhängig vom natürlichen Verlauf. Sie sind keine Verschleierung
   eines bestimmten Zustands wie in [TA‑06a](AMBIGUITY.md).
4. `gap15`. Je drei fehlende Werte ab 02:05 und 14:05 Uhr an jedem
   Tag. Ein fehlender Wert zählt nicht als niedrig. Die Lücke unterbricht
   die Zählung auf dem betroffenen Messkanal. Fehlende Zeit wird niemals
   der Zeit im Zielbereich zugeschlagen.

## Vorab definierte Messgrößen

Hauptdiagnose ist der Unterschied 11 minus 00 bei **unverändertem**
Bedarf. Anhaltende Änderungen und Impulse werden separat dargestellt.
Berichtet werden Sensor- und Modellzeit im Ziel, unter 70 und unter
54 mg/dl, Zahl der Rettungen und Anteil mit erkennbarer Faktorreaktion
bzw. mit Ausschlag bei stabilem Bedarf. Bei vorübergehenden Änderungen
zusätzlich die Zielzeit am Folgetag. Keine Zusammenfassung über Richtungen.
Ein Anstieg der Modelltiefs oder der Rettungszahl bleibt auch bei mehr
Zielzeit sichtbar. Sensoranteile haben bei Lücken unterschiedliche
Nenner. Die Modellzeit bleibt vollständig. Es werden getrennt gezählt

- Rettungen in einem Takt mit Modellglukose ab 70 mg/dl,
- Takte mit Sensor unter 54 und Modellglukose ab 70 mg/dl,
- Takte mit Modellglukose unter 54 und beobachtetem Sensor ab 70 mg/dl,
- Takte mit Modellglukose unter 54 und fehlendem Sensor.

Diese Gleichzeitigkeit liefert **keine** Aussage darüber, ob eine
Rettung sinnvoll oder erforderlich wäre. Der Sensor ist verzögert.
Spätere Werte und weitere Störungen können den Verlauf verändern.

Für jedes vollständige Viererpaket die mittleren Effekte und das
Zusammenspiel wie in [TA‑04](FORECAST_EVALUATION.md) berechnen. A = 00,
B = 10, C = 01, D = 11. Der erste mittlere Effekt gehört zum Reglerkanal,
der zweite zum Rettungskanal. Nur die beiden gemittelten Effekte ergeben
in Summe die tatsächliche Veränderung 11 minus 00. Außerdem die
**Differenz dieser Veränderungen** für Kombination minus ersten Entwurf
prüfen. Ein größerer Effekt muss nicht den schlechteren absoluten
Ausgang bedeuten. Exakte Taktzahlen und gepaarte 95-%-Profilintervalle
wie in TA‑01. Keine stillen Auslassungen, keine klinische
Nichtunterlegenheitsprüfung.

## Kriterien für die technische Prüfung

Alle vier Verläufe müssen bis zum ersten betroffenen Takt übereinstimmen.
Für die Rettungsregel werden Kanalwerte, Mindestabstand, Unterbrechungen
und sämtliche Ereignisse unabhängig nachgerechnet. 00 und 11 müssen
jeweils mit **nur einem** Kanal dieselben Ergebnisse liefern wie beim
expliziten Routen. Der Katalog der Störmuster und die Zeitzuordnung werden
in Swift und Python geprüft. Gelingt eine Prüfung nicht, wird der Grund
vor Veröffentlichung untersucht. Die separate Auswertung darf den
Entscheidungsweg des iPhone-Prüfstands nicht verändern.
