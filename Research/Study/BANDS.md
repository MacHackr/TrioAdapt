# TA‑22 · Zwei lernende Prognosegrenzen bei zeitversetzter Rückmeldung

**Reiner Modellversuch.** Dieser Baustein bleibt auf die synthetischen
Studienwelten beschränkt. Keine Verarbeitung echter Sensordaten, keine
Übernahme in ein Therapieprofil oder einen Treiber. Die Zahlen in diesem
Versuch definieren einen reproduzierbaren numerischen Test. Sie sind
keine Einstellungen für Menschen.

## Frage und Anlass

Im ersten [Vergleich](../Results/Analysis/README.md) nimmt die Zeit
unter 70 bei abnehmendem Bedarf ab. Gleichzeitig steigt der Anteil
über 180 bei festem Profil um 0,685 Prozentpunkte. Zusammen sinkt die
Zielzeit um 0,275 Punkte. Ein schnellerer Bedarfsschätzer löst diesen
Zielkonflikt nicht von selbst. Die folgende explorative Hypothese
entsteht **nach** diesem Befund.

Was geschieht, wenn derselbe Bedarfsschätzer und dieselbe Grundplanung
fortbestehen, die letzte virtuelle Entscheidung aber beide Ränder der
eigenen, laufend beobachteten Verteilung berücksichtigt? Können
zeitversetzt bewertete Prognosegrenzen im geschlossenen Regelkreis
die Zeitanteile und Änderungen gegenüber festen Grenzen verbessern?

## Was das Modell lernen kann

Der Blick richtet sich auf den tatsächlich eintretenden virtuellen
Sensorwert nach einer und nach zweieinhalb Stunden. Die Vorhersage
wird vor der Entscheidung abgegeben. Sie bezieht sich auf den weiteren
Verlauf **einschließlich** späterer Reaktionen der Regelung. Sie ist
keine Voraussage eines unbehandelten Verlaufs und keine Vorhersage
der Wirkung einer einzelnen Aktion.

Der Ausgangswert ist der Filterstand plus vier Geschwindigkeitsinkremente,
insgesamt auf 39 bis 400 begrenzt.
Verwendet wird der bestehende `SensorTrack`. Jede abgegebene Prognose
gehört zu einem von zwei Kontexten. Gab es im aktuellen oder einem der
23 vorigen Schritte eine Meldung zu einer virtuellen Mahlzeit oder
Rettung, gilt der erste Kontext. Sonst der zweite. Beim späteren
Vergleich gilt immer der bei Ausgabe gespeicherte Kontext. Eine noch
unbekannte Mahlzeit kann die Bewertung nicht rückwirkend verhindern.

Je Kontext und Horizont gibt es drei Verschiebungen für die untere
Grenze, die Mitte und die obere Grenze. Der Anfangswert ist −30, 0,
+30 in der Einheit des synthetischen Sensors. Die Vorhersage ist
jeweils Ausgangswert plus Verschiebung. Für die spätere Buchführung
werden die Verschiebungen in ganzzahligen Fünfteln geführt. Wenn die
passende Messung eintrifft, gelten folgende Änderungen dieser Zähler.

| Zähler | Ereignis E, jeweils 0 oder 1 | Änderung |
|---|---|---:|
| Unterer Rand | Beobachtung strikt unter abgegebener Grenze | 1 − 10 E |
| Mitte | Beobachtung strikt unter abgegebener Mitte | 5 − 10 E |
| Oberer Rand | Beobachtung strikt über abgegebener Grenze | 10 E − 1 |

Das sind direkte Aktualisierungen für die Quantile 0,1, 0,5 und 0,9.
Eine Prognose wird nur einmal gewertet, nie mit später geänderten
Grenzen. Die aktuelle Beobachtung schließt zunächst die fälligen
Prognosen ab. Erst dann entsteht das nächste Tripel.

Fehlende oder unplausible Sensordaten, ein Sprung der Uhr oder ein
Profilwechsel unterbrechen die Reihe. Es gibt keine Übertragung von
Prognosen, Kontext oder Verschiebungen über diese Grenze. Die offenen
Prognosen werden gezählt. Wenn die Sensordaten zurückkehren, sind
wie im bestehenden Filter drei gültige Messungen zur Aufnahme nötig.
Die tatsächlichen verzögerten Quittungen bleiben bei einem bloßen
Profilwechsel oder Messausfall erhalten. Eine fehlende oder ungültige
Quittung oder falsche Zeitfolge im Studienversuch ist ein Fehler.
Die Auswertung erfindet keine Ersatzbeobachtungen.

## Ein überprüfbares Zählgesetz

Nehmen wir einen ununterbrochenen Abschnitt, einen Kontext, einen
Horizont h in Messschritten und n bereits aufgelöste Prognosen.
Für den unteren Rand gilt mit der Zahl M der Unterschreitungen
und den ganzzahligen Zuständen z

```text
z_end − z_start = n − 10 M.
```

Entsprechend erhält man für die Mitte 5n − 10M und für den oberen
Rand 10M − n. Außerdem gilt zu jedem Zeitpunkt

```text
|z| ≤ 5 · (400 − 39) + 9 · (h + 1).
```

Denn oberhalb der ersten Schranke 1.805 kann ein **neu ausgegebener**
Rand nur noch eine spätere Änderung zurück in Richtung des Bereichs
bewirken. Jenseits des entgegengesetzten Endes gilt dasselbe
spiegelbildlich. Beim erstmaligen Verlassen können höchstens neun
Zähleinheiten überstehen. Höchstens h ältere, noch offene Bewertungen
mit je höchstens neun weiteren Einheiten können folgen. Das Argument
gilt auch bei beliebig abhängigen Störungen und in einem rückgekoppelten
System. Es setzt voraus, dass die zugehörigen Beobachtungen eintreffen
und dass stets der ursprünglich ausgegebene Wert gewertet wird.

Damit ist die Abweichung der empirischen Häufigkeit vom jeweiligen
Ziel für n > 0 höchstens

```text
(1805 + 9 · (h + 1) + |z_start|) / (10 n)
```

Bei kleinen n kann die Grenze größer als eins sein. Bei mehreren
Abschnitten addiert man die Schranken für die absoluten Zählfehler
und teilt durch die Gesamtzahl aufgelöster Prognosen. **Keine bedingte Garantie für die
nächste Stunde, für Glukosezeiten oder für eine Änderung der Regelung.**
Insbesondere sind sich überkreuzende Schätzungen möglich. Solche
Tripel werden weiter gewertet, aber nicht zur Zusatzkorrektur
verwendet.

## Festgelegte Rückkopplung

Die Grundentscheidung kommt aus dem unveränderten ersten Entwurf
mit seinem Schätzer und seinen Sperren. Die neue Regel ist nur im
virtuellen Versuch nachgeschaltet. Feste und lernende Grenzen
verwenden dieselbe Entscheidungslogik, dieselbe virtuelle
Mahlzeiteneingabe, denselben Ausgangsregler und dieselbe Tagesregel.

Für beide Horizonte werden je mindestens 24 vollständig aufgelöste
Prognosen im jeweils vorliegenden Kontext verlangt. Die Regel bleibt
bei ungeordneten Grenzen, fehlendem Signal, einer Schutzentscheidung,
fehlender oder bereits ausgesetzter Grundaktion unverändert. Auch
eine unveränderte Entscheidung schließt keine Prognose von der
Bewertung aus.

Die virtuelle Wahl ist eine begrenzte lokale Suche um den Vorschlag
des ersten Entwurfs. Die erste Richtung der Wirkung ist durch den
linearen Verzögerungsspeicher der Studie vorgegeben. Für die Suche
steht d für die modellierte Absenkung gegenüber dem Grundvorschlag,
wenn die virtuelle Differenz sechs Takte fortgeführt würde. Die
Impulsantwort verwendet den Reversionswert, die Verstärkung und
den effektiven Bedarfsfaktor der gesperrten TA‑01-Planung. Die
Prognose selbst stammt aus den beobachteten Daten. Es wird nicht
unterstellt, dass die lineare Verschiebung exakt realisiert wird.

Für geordnete Schätzwerte L, M, U ist die Kostenfunktion je Horizont
mit positivem Teil [x]₊

```text
2 d² + 3 [84 − (L − d)]₊² + [U − d − 172]₊² + (M − d − 125)² / 8.
```

Beide Horizonte zählen gleich. Das vorhandene virtuelle Raster,
dessen Obergrenze und die Grenze des dreifachen nominellen Werts
bleiben bestehen. Es gilt |d| ≤ 6 an beiden Horizonten. Eine
Vergrößerung relativ zum Grundvorschlag ist gesperrt bei einem
aktuellen Sensorwert unter 115, einer unteren Prognose nach
Verschiebung unter 90, einer prognostizierten Mitte nach
Verschiebung unter 114 oder wenn die vorhandene Einschränkung
wegen verzögerter Wirkung greift. Bei Kostengleichheit hat die
Grundentscheidung Vorrang, sonst die zuerst erreichte kleinere
Rasterposition. Alle Zahlen sind vor dem ersten Versuch festgelegt.
Kein automatischer Eingriff in das Profil und keine Weitergabe
von Vorhersagen oder Aktionen an eine physische Schnittstelle.

[Vorab festgelegte Auswertung](BANDS_EVALUATION.md)
