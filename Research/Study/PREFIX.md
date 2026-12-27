# Gemeinsame Vorgeschichten im unveränderten Referenzcode

Technische Erweiterung vor dem Start der sigmoidalen TA‑02-Serie und
der Referenz von TA‑07. Keine Änderung der Fragestellung, Gewichte,
Fallauswahl, exogenen Daten oder des Algorithmus von Trio. Die
laufenden Vergleiche TA‑01, logarithmisches TA‑02, TA‑04 und TA‑05
sowie die bisher festgelegte zweite Modellstudie TA‑03 behalten ihre
ursprünglichen Binärdateien und den bisherigen Einzellauf.

## Warum es Doppelarbeit gibt

Fünf Szenarien und zwei Prüfregeln ergeben je Kombination von
Profil und Startwert zehn mehrtägige Versuche. Im Einlauf sind
die Eingaben des Reglers identisch. Auch später können sich etwa
ein unverändertes Profil und ein täglich geprüftes Profil bis zur
ersten tatsächlichen Änderung entsprechen. Die unveränderten
Trio-Funktionen belegen den größten Teil der Rechenzeit. Bei gleichem
Informationsstand und identischer Konfiguration ist eine wiederholte
Berechnung desselben Schritts vermeidbar.

## Vorkehrungen

- Es gibt weiterhin zehn eigenständige Welten mit jeweils eigenem
  Stoffwechsel, Takt, Sensor, Rettungsregel, Profilprüfer, Pumpenzustand
  und vollständigem Ausgabeverlauf. Auch ein unauffälliger Prüfzeitpunkt
  wird regulär durchlaufen. Alle Rohdateien und Zusammenfassungen werden
  wie bisher für jeden einzelnen Fall erstellt.
- Jeder Stapel beginnt mit der identischen leeren Reglerhistorie für
  genau eine Konfiguration, ein Profil und einen Startwert. Bei jedem
  Schritt ist das Paar aus vorherigem **Historienknoten** und kompletter
  aktueller `Observation` maßgeblich. Enthalten sind Zeit, optionale
  Messung, Meldung, Rettung, einmalige Eingabe, komplettes Profil,
  vorherige Quittung und noch aktive temporäre Rate. Kein Runden oder
  Vergleich mit Toleranz. Keine Zusammenführung numerisch ähnlicher
  Werte. Eingaben aus der Abbildung der virtuellen Pumpe sind endlich,
  und Null hat im Modell nur eine Bedeutung.
- Der erste Aufruf je solchem Paar kopiert den ausschließlichen
  Wertzustand seines Vorgängers und ruft die unveränderte
  Referenzberechnung auf. Alle weiteren Aufrufe mit identischem Paar
  erhalten genau dieselbe Ausgabe und denselben neuen Historienknoten.
  Verschiedene Vorgänger bleiben getrennt, auch wenn ihre aktuellen
  Beobachtungen wieder übereinstimmen. Kein Blick auf das Szenario oder
  auf künftige Daten. Es wird keine Entscheidung interpoliert.
- Induktionsargument. Die Wurzel hat denselben Anfangszustand wie der
  Einzelaufruf. Stimmen alle Vorgängereingaben und die aktuelle Eingabe
  überein, erzeugt die deterministische Zustandsübergangsfunktion dieselbe
  Entscheidung und denselben inhaltlichen Folgezustand. Bei der ersten
  unterschiedlichen Eingabe entstehen getrennte Zustände. Damit lässt
  sich nur ein **vollständig identischer Anfang** wiederverwenden.
  Die Voraussetzung bezüglich der Wertzustände und aller impliziten
  Einflüsse muss empirisch geprüft werden.
- Ausschließlich im Studienprogramm. Keine gemeinsame Historie
  zwischen Personen, gespeicherten Profilen, Geräten oder Aufrufen.
  Die iPhone-Ausführung bleibt beim Einzelverfahren. Ein Fehler beendet
  den Stapel. Keine unvollständig verifizierten Kombinationen speichern.

## Nachweise vor dem Einsatz

1. Unveränderte 73 Upstream-Dateien, Quellgleichheit des Adaptercodes
   für die jeweilige Variante, Tests mit Aufspaltung, erneut gleichen
   Eingaben, Reihenfolgewechsel und fehlerhaften Aufrufen.
2. Zehn vollständige Original-Trio-Verläufe für 003/4101, zehn für
   201/9101 und zehn mit der sigmoidalen Option für 003/4101 durch den
   Stapel laufen lassen. Die ersten beiden Gruppen liegen bereits
   aus Einzelläufen vor. Für die dritte wird vor dem Stapeltest die
   historische Binärdatei von TA‑02 in einem eigenen Ordner für zehn
   direkte Kontrollläufe verwendet. Alle 30 CSV-Ausgaben müssen über
   alle 2.304 Takte pro Verlauf einschließlich aller Dezimalzeichen
   bytegenau mit den Einzelaufrufen übereinstimmen. Die Vorabprüfung
   ist kein zusätzlicher Ergebnisarm. Sie darf nichts an der Auswahl
   des Verfahrens von TA‑07 ändern.
3. Pro vollständigem Stapel die Geschichte erneut aus den Rohdaten
   prüfen. Unabhängige Gruppierung anhand der beobachtbaren Eingaben,
   der eigenen Quittungen und der Profile. Gleiche Historien verlangen
   dieselbe Ausgabe. Zahl der Klassen und tatsächlichen Aufrufe
   pro Schritt, Vollständigkeit, Fallreihenfolge und übereinstimmende
   Reizfolgen prüfen. Den Gewinn durch Wiederverwendung gesondert
   ausweisen. Zeitvergleiche zwischen verschiedenen Maschinen oder
   parallel belasteten Zeitfenstern wären irreführend.
4. Eine neue vollständige Serie verwendet genau **eine** Binärdatei
   und ein eigenes Manifest. Bestehende Ordner und die ursprünglichen
   Prüfungen von `checkpoint.py` bleiben unberührt. Keine Mischung
   früherer und neuer Ergebnisse. Nur bei bestandener Prüfung werden
   die gemeinsamen Anfänge in der zusätzlichen sigmoidalen Variante
   oder der TA‑07-Referenz eingesetzt. Bei Abweichungen Ursache prüfen
   und die ursprüngliche Einzelausführung als Maßstab beibehalten.
   Nach der Freigabe weitere unabhängige Stichproben vorsehen.

Der Zweck ist ein überprüfbarer Weg, mehr Rechenzeit für unabhängige
Gegenversuche und die Untersuchung von Fehlermodi freizuhalten.
Die abweichende organisatorische Ausführung muss auch bei der
Ergebnisdarstellung kenntlich bleiben.
