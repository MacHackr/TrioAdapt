# TA‑16 · Kann der interne Faktor die Messschwelle erreichen?

Ergänzende **deskriptive** Auswertung. Festgelegt nach früheren
Ergebnissen der lernenden Regler und während der Originalrechnungen.
Keine neue Auswahl, keine Änderung an den Reglern, den Uhren von
[TA‑01](../PROTOCOL.md) und [TA‑13](PAIRED_TIME.md) oder den
Bedingungen für den Gesamterfolg.

## Warum diese Frage nötig ist

Ein fehlender Ausschlag innerhalb von sechs Tagen kann auf eine
langsame oder ausbleibende Reaktion hindeuten. Manchmal lässt die
Skala den verlangten Ausschlag von der Ausgangslage aus überhaupt
nicht zu. Das betrifft sowohl Trio als auch die Neuentwicklungen.

Geprüft wird die Zeit relativ zum Median der letzten 24
Einlaufstunden, der in der Falltabelle als `pre_factor` steht.
Die Auswertung verwendet **nicht** das Verhältnis zur parallel
simulierten stabilen Welt. Deren Faktor kann sich seinerseits ändern.
Das Verhalten des Faktors ist auch kein Nachweis einer passenden
Glukosereaktion oder der richtigen Höhe einer Abgabe.

## Mathematische Bedingung

Sei `p > 0` der Ausgangsmedian und `[l,u]` das abgeschlossene
Intervall aller in dieser Konfiguration zulässigen Faktoren.

- Beim Anstieg verlangt der Zeitmesser `f/p >= 1 + h`. Falls
  `u/p < 1 + h`, kann kein einziger Wert die Bedingung erfüllen.
- Beim Abfall verlangt er `f/p <= 1 - h`. Falls `l/p > 1 - h`,
  kann kein einziger Wert die Bedingung erfüllen.

Damit ist auch jedes Sechsstundenfenster mit mindestens 58
passenden von 72 Messpunkten ausgeschlossen. Die Umkehrung gilt
nicht. Eine offene Grenze sagt nichts über die realisierbare
Geschwindigkeit, erlaubte Schrittweiten, Schutzreaktionen, eine
ausreichende Beobachtung oder den erwarteten Nutzen aus.

`h` ist wie in `metrics.timing` gleich 0,06 beim milden, 0,20
beim starken und 0,125 beim übrigen untersuchten Wechsel. Es
gilt die dort verwendete Division in binärer 64-Bit-Arithmetik,
ohne Toleranz oder Rundung der Anzeige. Die Grenze selbst zählt
als erreichbar. Beispiele mit einem Ausgangswert direkt an der
Grenze sowie seinen benachbarten Maschinenzahlen gehören in die Tests.

- Nominale Originalreferenz mit Autosens. Die Studienkonfiguration
  übernimmt 0,70 und 1,20 aus `Preferences`. `AutosensGenerator`
  begrenzt das Verhältnis und rundet auf zwei Dezimalstellen. Beide
  Endpunkte bleiben darstellbar. Bei fehlenden Messungen gilt der
  vorherige Wert oder 1. Keine dynamische ISF in diesem Vergleich.
- Die untersuchten lernenden Regler begrenzen auf 0,65 und 1,45
  in `NeedEstimator`, `ReversibleEstimate` oder `RegimeResponse`.
  Zeitweise engere Grenzen bleiben außer Betracht. Auch dieses
  Intervall ist nur eine äußere Schranke.

Es geht um Eigenschaften der **festen Versuchsprogramme**.
Keine Empfehlung für einen Einstellbereich. Kein nachträgliches
Erweitern eines Intervalls, Ändern der Ausgangslage oder Umstellen
des Zeitmessers.

## Fälle

Jeweils vollständige Falltabellen und beide Arme mit identischen
äußeren Reizen. Die Paarung schließt Modell, Szenario, Startwert,
Prüfregel und Modelloption ein. Alle Eingänge müssen die bekannten
Konsistenzprüfungen der Falltabellen bestehen. Kein Laden von
Teiltabellen, auch wenn bereits einzelne Profile vollständig sind.

1. `primary`, `transfer`, `validation`, `coordination` und `offset`
   nach TA‑13, festes Profil und fünf mögliche Prüfungen getrennt.
   Anstieg, Abfall sowie beide 24-Stunden-Pulse. Zusätzlich den
   stabilen Fall zur Kontrolle auf gleiche Ausgangsmediane je
   Regler, Profil und Startwert nutzen. In `offset` zählen die
   beiden Startbedingungen von vier Profilen zusammen und auch
   getrennt. Keine neutrale Zusatzserie.
2. `stress` mit festem Profil. Einbeziehen von Rampen, 6-Stunden-
   Pulsen, der ersten Richtung beim Wechsel nach 72 Stunden sowie
   den milden und starken dauerhaften Änderungen. Die sieben Fälle
   ohne definierten globalen Sprung haben keinen solchen Zeitmesser.
   Bei den Belastungsversuchen dürfen schon die Einlaufbedingungen
   einzelner Störungen voneinander abweichen.
3. Jeweils `adapt`, `combined`, `memory`, `regime` und
   `regimeMemory` gegen die nominale Originalreferenz. In
   `coordination` fehlt der erste Entwurf im Versuchsplan.
   Insgesamt 2.816 gerichtete Paare in den fünf regulären Gruppen
   und 720 weitere in `stress`. Wiederverwendung des gleichen
   Originalfalls ist keine unabhängige Replikation.

## Auswertung

Vor der Gegenüberstellung können die vollständigen prädiktiven
Reihen je Gruppe geprüft werden. Der Vergleich mit Trio folgt nur
für vollständig freigegebene Originalgruppen. Beim Nachweis einer
internen Verletzung (Median außerhalb der Grenzen, Treffer trotz
Ausschluss, unzulässige Zeit, fehlende oder widersprüchliche
Beobachtung) ist die betroffene Auswertung abzubrechen.

- Die ursprünglichen Fälle und Nenner bleiben erhalten. Ausweisen,
  wie oft pro Verfahren die Grenze das Signal ausschließt, wie oft
  es trotz offener Grenze ausbleibt und wie oft es eintritt. Die
  Zeit darf den aktiven Zeitraum nicht überschreiten. Bei den
  Rampen zählt der Beginn, bei `reverse` nur die erste Phase.
- Zweimal zählen, einmal bis 24 Stunden oder dem früheren Ende
  des aktiven Zeitraums und einmal bis zu dessen Ende. Letzteres
  ist ohne vorzeitiges Ende nach 144 Stunden. Nicht erreichte
  Ereignisse erhalten keine erfundene Reaktionszeit.
- Pro Paar vier Möglichkeiten für die Grenzen ausweisen. Die
  Skala lässt den Ausschlag bei beiden, nur beim neuen Verfahren,
  nur bei Trio oder bei keinem zu. Die Differenz der Trefferzahlen
  über **alle** Paare ist exakt die Summe aus der Differenz bei
  zwei offenen Grenzen und der Differenz in den übrigen Fällen.
  Beide Beiträge mit dem **gleichen** Gesamtnenner in
  Prozentpunkten berichten. Zusätzlich die Trefferquoten allein
  bei zwei offenen Grenzen mit ihrem eigenen Nenner nennen.
  Nenner null bleibt als fehlender Wert erhalten.
- Die zweite Gruppe ist keine Schätzung eines kausalen Effekts
  der Faktorskala. Schon der Ausgangsmedian ist ein Ergebnis
  des Reglers. Eine gemeinsame offene Grenze beschreibt eine
  ausgewählte Untergruppe. Sie ändert keine Schlussfolgerung
  über alle Fälle. Keine Zusammenfassung über Modellfamilien
  oder über Methoden. Die ursprünglichen Glukosezeiten und
  tatsächlichen Änderungen bleiben maßgeblich.

Die iPhone-Ansicht darf einen mechanisch ausgeschlossenen Treffer
als solchen erläutern. Sie darf weder die Grenze als Abgabeziel
darstellen noch die echte Konfiguration eines Geräts verwenden.
