# TA‑17 · Wie stark reagiert der virtuelle Regelkreis?

Ergänzende deskriptive Analyse. Festgelegt nach früheren
Ergebnissen der lernenden Regler einschließlich TA‑13 und TA‑16,
während die Originalrechnungen laufen. Vor der Berechnung dieser
Kennzahlen für die Kohorten. Keine Auswahl neuer Regler, keine
nachträgliche Änderung der Erfolgskriterien. Kein Geräteversuch.

## Fragestellung

Der Bedarfsfaktor ist eine interne Zustandsgröße. Bei Trio kommen
auch ohne großen Ausschlag dieses Faktors Reaktionen über die
Glukoseprognose in Betracht. In TrioAdapt kann die Glukoseprognose
einen veränderten Faktor teilweise ausgleichen. Ein Zeitvergleich
nur mit diesem Faktor könnte ein irreführendes Bild ergeben.

Wir vergleichen die **tatsächlich im Modell gebuchte Tagesmenge**
mit ihrem ungestörten Gegenstück, den jeweiligen Faktor und den
Abstand der Glukosekurven. Eine große Reaktion ist weder ein Ziel
noch ein Wirksamkeits- oder Sicherheitsnachweis. Ein physiologischer
Parameterwechsel um 25 % erfordert keineswegs eine um 25 %
veränderte Tagesmenge. Bewertung der Zielzeit, der beiden
Tiefzeiten und des Prüfaufwands bleibt bei den Hauptanalysen.

## Paare, Uhr und Daten

- Dieselben fünf Gruppen, Verfahren und Paarungen wie in
  [TA‑13](PAIRED_TIME.md). Erst die bereits vollständigen
  `controllers`, je vollständiger Originalgruppe danach `trio`.
  Die beiden dynamischen Optionen nur zusammen in `primary`.
  Startfehler zusätzlich getrennt, nie als zusätzliche Profile.
- Ausschließlich festes Profil. Pro Verfahren, virtuellem Profil
  und Startwert je ein Anstieg und Abfall um 25 %, je ein Puls
  gleicher Höhe über 24 Stunden und die eigene zeitgleiche
  Kontrolle ohne Wechsel. Identischer Einlauf und identische
  äußere Reize, einschließlich Messrauschen. Reaktionen des
  geschlossenen Regelkreises dürfen sich unterscheiden.
- Die Änderungen beginnen nach 48 Einlaufstunden. Sechs
  aufeinanderfolgende vollständige 24-Stunden-Abschnitte ab
  diesem Zeitpunkt. Keine überlappenden Fenster. Der erste
  Tageswert kann erst nach 24 Stunden vorliegen. Kurze
  gegenläufige Reaktionen können sich im Tageswert aufheben.
- SHA‑256 jeder unkomprimierten Kurve und Zuordnung zur geprüften
  TA‑13-Messung, Tagesmittel über die sechs Tage gegen
  `daily_total`, Raster und Summe je Schritt gegen die Quittung
  der virtuellen Pumpe prüfen. Gesamte erste Tagesreihe bei
  Sprung und Puls identisch. Inkonsistenzen, fehlende Fälle und
  stabile Tagesmengen von null stoppen die Gruppenrechnung.

## Definitionen vor der Auswertung

Für jeden Tag bedeuten `B`, `M`, `E` die Summen aus tatsächlich
wirksamer Rate pro Fünfminutenintervall, Mikroabgaben und
Mahlzeitenkomponente. Fortlaufende temporäre Raten zählen wie
gebucht. Maßgeblich sind die Quittungen, keine Anforderung des
Reglers. Alle drei Komponenten liegen auf einem gemeinsamen
ganzzahligen Raster. `VirtualPump` akzeptiert Schritte von 1/20,
die Rate wirkt pro Intervall zu 1/12. Für die Rechnung daher
die drei Rasterindizes mit 1, 12 und 12 gewichten.

Sei `S = B₀ + M₀ + E₀ > 0` die Tagesgesamtsumme der stabilen
Kontrolle. Dann gilt

```text
D = (B − B₀)/S + (M − M₀)/S + (E − E₀)/S.
```

Die drei Summanden zeigen die Beiträge relativ zum **selben**
Nenner. Gerade bei variiertem Mahlzeitenanteil können sich
Beiträge gegenseitig aufheben. Im Zusatzarchiv nur die
gemeinsam gekürzten Differenzen mit ihrem gemeinsamen Nenner,
keine neuen absoluten Mengen. Schwellen mit ganzen Zahlen
prüfen. Tagesmittel in Prozent sind arithmetische Mittel der
jeweiligen Quotienten, keine Quotienten gepoolter Summen.

- Beim Anstieg `D >= 1/8`, beim Abfall `D <= −1/8`. Wenn
  `D` das entgegengesetzte Vorzeichen hat, separat zählen.
  Die Schwelle entspricht nominell dem halben Wechsel. Sie ist
  eine Beschreibung, kein Sollwert. Bei Pulsen gilt sie nur
  für den ersten Tag.
- Nach Pulsende gilt `abs(D) <= 1/10` als Nähe zur Kontrolle.
  Die Tage 2–6 vollständig einbeziehen, auch ohne einen
  vorigen Ausschlag. Nähe ohne vorigen Ausschlag ist keine
  nachgewiesene Rückkehr. Den Teil mit vorigem Ausschlag
  separat benennen.
- Für dauerhafte Wechsel und für die Zeit nach Pulsende je
  erster passender Tag, erster bis zum Beobachtungsende
  durchgehend passender Tag und erneutes Verlassen nach einem
  Treffer. Offenes Ende gesondert erhalten, keine Fortschreibung.
  Relative Tagesnummer nach Pulsende beginnt bei eins. Ein
  Treffer erst am letzten Tag ist nur für diesen Tag belegt.
- Gemeinsame Zählung für die ersten 24 Stunden **Faktor**
  relativ zum ungestörten Zwilling nach TA‑13 gegenüber
  **Tagesmenge**. Bei dauerhaften Wechseln zusätzlich
  **CGM** aus TA‑13, dauerhaft innerhalb der 10-mg/dl-Regel
  bis zu diesem Zeitpunkt. Bei Pulsen den entsprechenden
  Dreiervergleich ab Pulsende mit der faktorbasierten
  Nähe zur Kontrolle durchführen. Der Faktor erfordert ein
  Sechsstundenfenster, der CGM-Abstand zusätzlich alle folgenden
  Fenster, die Mengenprüfung einen ganzen Tag. Die Kategorie
  für CGM ist erst rückblickend bekannt.
- Zahlen je Gruppe und pro Profil, gepaarte Differenzen
  ausgewählter Häufigkeiten und der täglichen Gesamt- und
  Komponentenanteile innerhalb derselben Fälle. Für die
  Kennzahlen mit allen Fällen stets den vollständigen
  Nenner beibehalten, auch bei festgehaltenem Faktor.
  Keine Unabhängigkeitsannahme über Tage, Startwerte,
  Faktoren und Reaktionen. Keine Signifikanztests.

## Grenzen

Alle Größen stammen aus denselben synthetischen Regelkreisen.
Der Zwilling ist nur in der Simulation verfügbar. Das Ergebnis
misst keine physiologische Wahrheit, keine optimale Abgabe,
keinen individuellen Bedarf und kein Verhalten realer Nutzer.
Auch ein kleiner Sensorabstand kann zwei ungünstige Verläufe
vergleichen. Künstliche Rettungen, Mahlzeiten und die Wahl
der Skalen können die Antwort verändern. Diese Informationen
werden keinem Regler zurückgespielt.
