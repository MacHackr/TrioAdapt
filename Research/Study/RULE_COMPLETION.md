# TA‑25c · Fehlende Verläufe der Hauptgruppe tatsächlich simulieren

Exploratorischer Zusatz nach TA‑23 und TA‑25b. Das Hauptergebnis,
die ursprünglichen konservativen Grenzen und die Verteilung der
offenen Fälle sind bekannt. Von 81 Tagesregeln waren bei dauerhaft
verändertem Bedarf 18 gemeinsame Vergleiche unentschieden. Bei
diesen betreffen die unbekannten Anzahlen fünf verschiedene
Kombinationen aus Verfahren, Profil, Startwert und Wechsel.
Wir kennen die ersten abweichenden Entscheidungen. Die späteren
Verläufe sind zum Zeitpunkt dieser Festlegung noch nicht berechnet.

## Umfang

Wir ergänzen **alle** fehlenden Geschichten, auch für die
Fälle mit bereits gesicherter Anzahl und für die vorübergehenden
Wechsel. Ausschließlich TA‑01, 003–010, Startwerte 4101–4104,
fünf Bedarfsverläufe, beide Verfahren `adapt` und `trio`.
Pro täglicher Regel 320 Verläufe. 81 Regeln wie in
[TA‑23](REVIEW_SENSITIVITY.md) einschließlich der ursprünglichen.
Keine Optimierung oder nachträgliche Auswahl günstiger Regeln.
Das feste Profil ändert sich durch eine andere Tagesregel nicht.

## Technische Trennung

Wir bauen den unveränderten Versuch von
`40664087d1d816cb9a429cbafd20d9551df3af57` in einem separaten Archiv
mit **einer** gezielten Abwandlung des synthetischen Beobachters in
`Scenario.swift`. Die vier Anzahlen aus TA‑23 ersetzen dort für
vollständige Tage die Prozentvergleiche. Regler, Aktoren, physikalisches
Modell, Stimuli, Zeitfenster, Vorrang, Schrittweite, Sperre und
Grenzen bleiben gleich. Die 73 Quellen der Trio-Referenz bleiben
unverändert. Kein Eingriff in die iOS-App und keine neue
Behandlungsoption. Unvollständige Tage sind hier ausgeschlossen.

Vor neuen Alternativen müssen zunächst die ursprünglichen
Standardläufe mit `adapt` 010/4101 und `trio` 009/4102, jeweils
dauerhafter Anstieg, aus diesem neuen Build bis auf das letzte
Byte mit ihrem Hauptgruppenoriginal übereinstimmen. Danach werden
zwei zusätzliche Kontrollläufe für dieselben Kombinationen mit
den Anzahlen (13, 4, 72, 3) unabhängig von der gemeinsamen
Wiederverwendung ausgeführt. Diese Kontrollen müssen dieselben
Entscheidungen und Messgrößen ergeben wie die Herleitung mit der
entsprechenden Regel. Kein Austausch misslungener Kontrollen.
Andere Werkzeuge und Plattformen können Binärdateien mit
abweichenden Prüfsummen erzeugen.

## Gleiche Änderungen bedeuten gleiche Rückkopplung

Am Anfang stehen die gespeicherten Varianten mit festem und täglich
geprüftem Profil. Zwei Regeln, die bis zum Tag j dieselben
Profiländerungen ausgeführt haben, erhalten bis zur nächsten
Entscheidung dieselben Werte. Eine Prüfung ohne Änderung hat
keinen Einfluss auf den Zustand des Reglers oder Modells.
Diese Eigenschaft gilt für den verwendeten deterministischen
Simulator und wird für gemeinsame Abschnitte überprüft.

Wir durchlaufen die 81 Regeln in der festen Reihenfolge von
`review_bounds.GRID`. Wenn für eine Kombination am Ende einer
Entscheidung kein archivierter Verlauf mit den gleichen tatsächlich
ausgeführten Änderungen mehr passt, simulieren wir **alle 2.304
Schritte ab dem ursprünglichen Anfang** unter der betreffenden
Regel. Die Antwort muss bis zum ersten Unterschied zum bekannten
Abschnitt passen. Sie erweitert die Menge der belegten Wege für
spätere Regeln. Es werden keine Enden an fremde Anfangsabschnitte
angefügt. Eine vollständige Belegung verlangt alle fünf
Entscheidungen in der richtigen Richtung und am richtigen Tag.
Die Markierungen für Prüfungen ohne Änderung können sich unterscheiden
und werden je Regel aus den eigenen Tageswerten neu erzeugt.

Eine zweite Herleitung in umgekehrter Regelreihenfolge aus allen
belegten Verläufen muss dieselben Zuordnungen zu tatsächlich
ausgeführten Änderungen und Messergebnissen liefern. Jeder Zählwert
muss in den zuvor veröffentlichten Grenzen liegen. Die unveränderte
Regel muss die ursprünglichen Summen und Entscheidungen reproduzieren.
Jede zusätzliche Simulation braucht den gleichen nachgewiesenen
äußeren Antrieb wie ihr zugehöriger Originalfall.

## Ergebnisgrößen

1. Direkte, zusätzliche und gemeinsame Einsparbedingung nach
   [TA‑25b](STABLE_BOUNDS.md), jeweils für dauerhafte und
   vorübergehende Änderungen. Jede der 18 offenen Regeln wird
   einzeln nachgewiesen.
2. Direktvergleich mit Trio über die sechs Tage. Die beiden
   täglichen Kontraste der Änderungszahl müssen strikt negativ
   sein, die Zielzeit darf in keiner dauerhaften Richtung
   abnehmen und die Zeiten unter 70 und unter 54 mg/dl dürfen
   nicht zunehmen. Alle Zeiten nach den ursprünglichen
   Sensorkriterien und in ganzen Fünf-Minuten-Einheiten vor
   Rundung. Das sind acht der ursprünglichen vierzehn Kriterien.
   Die sechs übrigen mit festem Profil sind für alle 81 Regeln
   gleich. Ein vollständiger Erfolg erfordert weiterhin alle
   vierzehn. Die Ausgangsregel scheitert bereits bei festem Profil.
3. Pro Regel die absoluten Größen und Abstände für beide
   dauerhaften, beide vorübergehenden und den konstanten Verlauf.
   Zusätzlich modellierte Rettungen und Ziel- sowie niedrige Zeiten
   im Modellplasma als Beschreibung. Keine Veränderung der
   Glukosegrenzen, kein Test an Menschen. Häufigkeiten unter den
   eng verwandten Regeln sind keine unabhängigen Versuche.

Die konservativen Daten von TA‑23 und TA‑25b bleiben erhalten.
Diese neue exakte Rechnung betrifft allein die synthetische
Hauptgruppe und den dortigen ersten Auswahlstand.
