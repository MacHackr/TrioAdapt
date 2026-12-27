# TA‑14 · Kann ein erkennbarer Anlass bis zur nächsten Modellprüfung warten?

Festlegung **vor** den neuen Entwicklungs- und Prüfläufen.
Die früheren Ergebnisse sind bekannt und bleiben unverändert.
Nur Simulation. Es wird keine Prüfung für eine Person unterdrückt,
keine Therapieempfehlung abgeleitet und keine Benachrichtigung
ausgelöst. Die gesamte Entscheidung sitzt im virtuellen Versuch.

## Motivation und Fragestellung

Bei TA‑09b lässt sich beweisen, dass bestimmte ausgelassene
Termine keine Änderung auslösen können. Dieses Verfahren kann
keinen tatsächlich vorgenommenen Eingriff einsparen. TA‑12
kennt rückblickend alle 32 Terminpläne der lernenden Regler.
TA‑13 zeigt, dass am Pulsende ein kurzer und ein dauerhafter
Wechsel für dieselbe Messgeschichte nicht unterscheidbar sind.

Hier lernen wir aus Paaren von vollständigen Gegenläufen, ob es
bei einer einzelnen, noch möglichen Änderung im Modell
vorteilhaft war, diese Gelegenheit auszulassen. Es ist möglich,
dass dieselbe Entscheidung in einer der beiden Welten hilft
und in der anderen schadet. Wann und wie oft ist der Verzicht
rückblickend nachteilig? Bleiben die mittleren Glukosezeiten
und Rettungen erhalten? Fallen am Ende tatsächlich weniger
Änderungen an oder werden sie nur verschoben?

Das Verfahren ergänzt drei vorher festgelegte Regler. TA‑01
mit Lernen, TA‑04 und TA‑07. Die jeweiligen Verfahren behalten
ihre eigenen Rückkopplungen, Schätzwerte und Mahlzeitenpfade.
Die Tagesregel bleibt die ursprüngliche TA‑01-Regel. Abweichend
von einer erneuten Prüfung des ersten Reglers verändern wir hier
gezielt den Zeitpunkt, **zu dem eine Profilprüfung angeboten
wird**. Das ist eine eigene Systemfrage.

## Kausale Entscheidung

- Fünf Tagesgrenzen. Zehn Minuten **vor** jeder Grenze werden die
  ersten 286 Messfelder des letzten Tages eingefroren. Die Werte
  an den beiden verbleibenden Zeitpunkten sind unbekannt. Die
  exakte Erreichbarkeit aus [TA‑09b](REVIEW_BOUND.md) entscheidet
  zunächst, ob überhaupt eine Änderung durch die simulierte
  Tagesprüfung möglich ist. Keine Auslassung bei einer möglichen
  Absenkung durch das neue Verfahren.
- Nur die **erste** Gelegenheit an den Tagen 1 bis 4, bei der
  eine Erhöhung noch möglich ist, eine Absenkung ausgeschlossen
  ist, die früheren 286 Werte vollständig sind und kein Wert
  davon unter 70 liegt. Die bisherige Sperre ist Teil der
  Erreichbarkeitsprüfung. Wird der Termin beibehalten, gibt es
  ebenfalls keinen zweiten Versuch. Der fünfte Tag bleibt
  außerhalb der erlernten Entscheidung, damit noch eine reguläre
  Folgeprüfung innerhalb der Beobachtung möglich ist.
- Bei einer ausgelassenen Gelegenheit findet keine nachträgliche
  Anpassung statt. Danach gilt wieder allein die ursprüngliche
  Erreichbarkeitsregel, mit dem Zustand des **eigenen**
  Regelkreises. Insbesondere läuft nach einer ausgelassenen
  Änderung keine neue Sperrzeit.
- Der Schätzer sieht nur die 286 schon gemessenen Sensorwerte.
  Kein Profil, keine Uhrzeit, kein Verfahren, keine spätere Messung,
  kein ungestörter Verlauf und keine Ursachen- oder Bedarfsdaten
  als Merkmale. Die Entscheidung informiert weder den prädiktiven
  Regler noch die Mahlzeitenregel über einen künftigen Wechsel.
- Wandelt sich die noch mögliche Erhöhung durch die letzten zwei
  Messungen in eine unveränderte Prüfung, müssen beide Verläufe
  abgesehen vom Terminvermerk gleich bleiben. Die Gegenprobe
  mit einer täglichen Prüfung und die Regel mit zehn Minuten
  Vorlauf müssen alle numerischen Entscheidungen und Änderungen
  gemeinsam haben.

## Zwei vollständige Folgen pro Lernbeispiel

Am unveränderten Anfang vergleichen wir die normale Prüfung und
das einmalige Auslassen dieser ersten Gelegenheit. Jeder Zweig
entwickelt nach der Entscheidung seine eigenen künftigen
Messungen und Termine. Ohne Gelegenheit sind beide identisch.
Es sind zwei Verläufe je Modellaufgabe, keine zwei unabhängigen
Beobachtungen. Ein Zukunftsvergleich wird ausschließlich für
das Lernen und die nachträgliche Auswertung verwendet.

Das Ziel y einer geeigneten Aufgabe ist

- **−100**, wenn im Zweig mit Aufschub mehr Profiländerungen,
  mehr simulierte Rettungen oder schlechtere Glukosezeiten
  auftreten. Schon ein zusätzlicher Takt außerhalb des Zielbereichs,
  unter 70 oder unter 54 genügt. Jede Größe für CGM und Plasma
  getrennt prüfen. Diese Grenzen gelten über alle sechs
  Auswertungstage **und** für den ersten vollen Tag nach
  dem betreffenden Termin. Die Eingriffszahl zählt über sechs Tage.
- **+100**, falls ohne einen solchen Nachteil die Zahl tatsächlicher
  Profiländerungen über sechs Tage sinkt.
- **0** sonst. Ein nun unnötiger Termin allein erhält keine
  Prämie. Der Score ist keine Wahrscheinlichkeit und die Zahlen
  sind eine technische Verlustfunktion ohne klinische Kalibrierung.

## Entwicklung und Überprüfung

Ausschließlich die bekannten Entwicklungsprofile 001, 002 und
901–904, hier mit eigenen Reizfolgen. Die Signalquellen und
Modellgleichungen bleiben dieselben. Jede Kombination wird mit
allen drei vorausgewählten Verfahren gerechnet.

| Bereich einschließlich | Verwendung | Modellaufgaben vor Multiplikation mit drei |
|---|---|---:|
| 10992–10999 | nur Programmprüfung | höchstens 48 |
| 11000–11127 | Anpassung der Regressionsgewichte | 768 |
| 11128–11191 | Auswahl der Grenze | 384 |
| 11192–11287 | Ungeöffnete Prüfung nach Fixierung | 576 |

Je 16 aufeinanderfolgende Startwerte genau einmal in dieser
Reihenfolge Anstieg, Abfall, Tagesanstieg, Tagesabfall, konstant,
Umkehr, langsamer Anstieg, langsamer Abfall, starker Anstieg,
starker Abfall, kleiner Anstieg, Sechsstundenanstieg, Sensorfehler
nach oben, Druckartefakt, fehlende Meldung und tägliche Messlücke.
Bei den Programmtests mit 10992 als Anfang beginnen. Sonst Index
j = Startwert − 11000. Profilposition i von 0 bis 5 in der oben
angegebenen Reihenfolge. Mahlzeiten um (43 i + 103 j) modulo
288 Takte wie bei der früheren Übertragung rotieren. Die
Sensorstörung liegt auf der unveränderten Versuchsuhr.
Faktor der Anfangseinstellung 0,85, 0,93, 1, 1,08 oder 1,15
gemäß (i + j) modulo 5 zusätzlich zur jeweiligen Modellvorgabe.
Keine Auslese nach Glukosewerten, Meldungen oder Ereigniszahl.

## Eingänge der gemeinsamen Regression

Ganze Zahlen, nach der Berechnung auf −100 bis 100 begrenzt.
Mittelwerte werden **vor** Differenzen für sich abgerundet.
Bezeichnungen der Messfelder von alt nach neu. Die letzten
72, 24 oder sechs Werte gehen jeweils bis zum Ende des
286-Werte-Ausschnitts. Der davorliegende Block mit 72 Werten
endet beim Beginn des letzten 72er-Blocks.

1. Konstante 100
2. Zahl über 180 im ganzen Ausschnitt minus 72
3. Zahl über 250 im ganzen Ausschnitt
4. Zahl unter 95 im ganzen Ausschnitt
5. Mittel aller Werte minus 140
6. Letzter Wert minus 140
7. Mittel der letzten 72 minus 140
8. Mittel der letzten 24 minus 140
9. Mittel der letzten sechs minus 140
10. Mittel der letzten 72 minus Mittel der davorliegenden 72
11. Zahl über 180 in den letzten 72
12. Zahl unter 110 in den letzten 72
13. Minimum der letzten 72 minus 110
14. Maximum der letzten 72 minus 180
15. Länge der ununterbrochenen Schlussfolge über 180

Kleinste Quadrate mit Ridge-Strafe 40.000 auf die Summe der
Quadrate der Gewichte außer der Konstanten. Alle geeigneten
Lernbeispiele zählen gleich. Exakte Bruchrechnung der
Normalgleichungen, jedes Gewicht anschließend mit 1.000.000
multiplizieren und auf die nächste ganze Zahl runden, bei
exaktem Gleichstand zur geraden Zahl. Der Entscheidungswert ist
das ganzzahlige Skalarprodukt. Keine weiteren Anpassungen.

## Festlegung einer Auslöseschwelle

Aus den absteigend geordneten Lernwerten die Einträge an den
Positionen aufgerundet n × p / 100 bei p = 10, 20, 35, 50, 75
und 100 verwenden, Positionen ab 1. Bei Gleichstand gleiche
Werte gleich behandeln. Aufschub bei Erreichen oder Überschreiten
der Grenze. Die Vergleichsregeln **nie** und **immer bei der
ersten Gelegenheit** bleiben unabhängig von dieser Wahl.

Die sechs Grenzen ausschließlich mit 11128–11191 vergleichen.
Eine nichttriviale Regel soll in jeder Modellfamilie über die
drei Verfahren zusammen mindestens vier tatsächlich bevorstehende
Erhöhungen auslassen. Das ist keine Bedingung für ein positives
Ergebnis. Wenn keine Grenze dies erreicht, die Grenze für 100 %
als nicht ausreichend gestützte Exploration prüfen und den
Mangel hervorheben. Kein Aufweichen der Grenzen.

Unter den ausreichend gestützten Kandidaten aufsteigend
lexikografisch nach folgenden Größen je Kombination von
Modellfamilie und Regler, sechs Gruppen, immer einschließlich
aller Fälle ohne Gelegenheit.

1. Größter mittlerer Nachteil P über alle Gruppen und alle
   sechs Glukosemaße über sechs Tage, mindestens null.
   Verlust an TIR, dreifacher Anstieg unter 70 oder zehnfacher
   Anstieg unter 54, jeweils in Prozentpunkten. Pro Fall nur
   tatsächlich beobachtete Messungen in den Nenner nehmen.
2. Größte durchschnittliche Zunahme von Rettungen, mindestens null.
3. Größte durchschnittliche Zunahme von Profileingriffen, mindestens null.
4. Über die sechs Gruppen gleich gewichtete mittlere Differenz
   der Eingriffszahlen, Aufschub minus gewöhnliche Regel.
5. Über die sechs Gruppen gleich gewichteter Anteil mit einem
   Verlust laut Definition von y.
6. Kleinere Position in der Liste der Grenzen.

## Auswertung nach der Festlegung

Die Rückkopplung mit eingefrorener Regel auf 11192–11287
**neu** ausführen. Die tatsächliche Auswahl, die vollständigen
Ausgaben des gewählten Zweigs und alle Termine müssen sich aus
den beiden unabhängigen Verläufen und den vorher verfügbaren
Eingängen wiederherstellen lassen. Die Entscheidung auf der
App-Seite verwendet ausschließlich die ganzzahligen Gewichte
und die eine gewählte Grenze. Alle Varianten simulieren nur.

Je Modell und Verfahren die Zahl der möglichen und tatsächlich
aufgeschobenen Änderungen, unveränderte Prüfungen, angebotene
Termine, endgültige und neu ausgelöste Änderungen, Glukosezeiten,
Rettungen und die drei Ausgänge von y berichten. Gesondert nach
Richtung, Dauer und konstantem Bedarf sowie bei Sensorfehlern.
Die Einzelergebnisse bleiben sichtbar. Kein positiver Befund
bei einem Anstieg der mittleren niedrigen Bereiche, einem
Verlust an mittlerer Zielzeit oder einer Zunahme der Rettungen.
Beide Bedarfsrichtungen müssen getrennt betrachtet werden.
Die Zahl der Profile ist zu klein für einen Nachweis von Sicherheit.

Danach explorative Wiederholung auf den fünf vollständigen
[TA‑12-Gruppen](NECESSITY.md) unter gleicher Regel, ohne TA‑01
auf 301–308. Das sind 1.040 Aufgaben. Numerische Ergebnisse
jedes Terminplans mit dem früheren Beleg prüfen. Die
Originalreferenz bleibt die tägliche Ausführung von Trio v1.1.0.
Hier unterscheiden sich gegebenenfalls Regler und Terminwahl
zugleich. Die früheren direkten Vergleiche behalten Vorrang.
