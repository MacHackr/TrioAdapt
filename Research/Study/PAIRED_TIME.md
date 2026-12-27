# TA‑13 · Wie lange wirkt sich der Wechsel in den Messungen aus?

Ergänzende Auswertung bereits festgelegter synthetischer Versuche.
Keine neue Auswahl von Algorithmen. Explorativ, da die
Entwicklung, ein Teil der Referenzläufe und frühere Vergleiche
zum Zeitpunkt dieser Festlegung schon vorlagen. Alle Gruppen
einzeln berichten. [TA‑01](../PROTOCOL.md) bleibt maßgeblich.

## Unterschied zum bisherigen Zeitmaß

Ein interner Faktor von Trio hat eine andere Bedeutung als der
eines lernenden Verfahrens. Beide können schon bei unverändertem
Bedarf im Tagesverlauf schwanken. Für diese Gegenprobe bilden wir
deshalb zu **jedem** Verlauf mit einem Wechsel eine zweite Welt
desselben Reglers, in der der Wechsel unterbleibt. Beide erleben
die gleiche Reizfolge. Im Versuch mit festem Profil vergleichen
wir die Differenzen der CGM-Werte und der Modellglukose zwischen
den beiden Welten zum jeweils gleichen Zeitpunkt. Der Regler
hat keinen Zugriff auf die andere Welt.

**Eine kleine Differenz ist für sich kein gutes Glukoseergebnis.**
Eine unverändert schlechte Kurve kann die geringste Abweichung
haben. Deshalb die absoluten Zielzeiten, Tiefs und simulierten
Rettungen mitberichten. Das Zeitmaß beschreibt die Spuren der
Störung im Modell. Es liefert keine therapeutische Frist.

## Bestände und Vergleich

- Gruppen `primary`, `transfer`, `validation`, `coordination` und
  `offset` wie in [TA‑12](NECESSITY.md), mit je allen dort
  verwendeten prädiktiven Verfahren und dem ursprünglichen Trio.
  Bei TA‑11 die Paare 9301 und 9302 einzeln und gemeinsam
  darstellen. Sie sind zwei Ausgangsbedingungen je Modell.
  Kein neutraler Zusatzfall.
- Die beiden dynamischen Varianten aus TA‑02 getrennt mit
  derselben Auswertungsmethode nach vollständigem Abschluss
  beider Serien. Keine Teilserie auswerten. Kein Zusammenwerfen
  der Bedienregeln. TA‑01 ist weiterhin das vorab bestimmte
  Hauptverfahren. Für den Vergleich mit Trio bleiben die
  früher gewählten Ergänzungen eigene Zeilen.
- Fünf Szenarien je Regler, Modell und Startwert. Beide
  Profileingriffsregeln, feste und tägliche. Alle zehn vollständigen
  CSV-Verläufe müssen ihren früher gesicherten Prüfsummen
  entsprechen. Die Reizfolge aus Mahlzeiten, Meldungen und
  Messfehlern ist in allen zehn Welten bytegleich zu prüfen.
  Keine Ausfälle im gewöhnlichen Messplan. Keine externe
  Veröffentlichung von Geräte- oder Abgabedaten.

## Zeitliche Kausalität

Während der 48 Einlaufstunden müssen alle zehn vollständigen
Verläufe identisch sein. Dauerhafter Wechsel und der entsprechende
24-Stunden-Puls sind zusätzlich bis zum Ende des ersten
Auswertungstags identisch. Dasselbe gilt bis dahin für festes
und täglich geprüftes Profil. Beim ersten Takt nach diesen 24
Stunden muss der Puls bei gleicher Prüfregel noch **dieselbe
Entscheidung** wie der dauerhafte Wechsel liefern. Dies schließt
das Ergebnis der ersten Profilprüfung ein. Zu diesem Zeitpunkt
ist die letzte Messung bereits erfolgt. Erst danach wird im
physiologischen Modell die neue Bedingung für das kommende
Intervall wirksam. Nur die beiden wahren Bedarfsfelder und der
nachfolgende Tiefstwert dieses Fünf-Minuten-Intervalls sind
bei diesem Takt vom Gleichheitsvergleich ausgenommen.

Prüfen, wann danach die erste unterschiedliche Sensormessung,
die erste abweichende virtuelle Gesamtquittung und der erste
abweichende Faktor vorliegen. Eine Gesamtquittung umfasst auch die
virtuelle Mahlzeitenregel. Vor der ersten unterschiedlichen
Messung dürfen sich im selben Profilplan die Entscheidung,
die Profilschritte und die Quittung nicht unterscheiden.
Keine Divergenz als fehlendes Ereignis erhalten. Die Zeit bezieht
sich auf die Rückkehr nach 24 Stunden, nicht auf den Versuchsbeginn.

## Vergleich mit der ungestörten Welt

Nur für die festen Profile. Die Messfenster beginnen bei den
dauerhaften Veränderungen im Zeitpunkt des Wechsels. Bei den
Pulsen betrachten sie das Ende der Störung nach 24 Stunden.
Am Ende eines vollständigen Fensters von sechs Stunden
(72 Takte) prüfen wir jeweils die letzten 72 Paare, alle fünf
Minuten fortschreitend.

- Mindestens 58 absolute Differenzen von höchstens 10 mg/dl.
  Dies entspricht der zeitlichen Mindestquote in TA‑01. Die
  Distanz von 10 ist ein rein technischer Betrachtungsmaßstab.
  Zur Empfindlichkeitsprüfung zusätzlich 5 und 20 mg/dl.
  Für CGM und Modellplasma getrennt. Das sind keine
  Glukoseziele und keine medizinischen Grenzwerte.
- **Unauffällig** bedeutet, dass es im ganzen verbleibenden
  Beobachtungszeitraum kein verletztes Fenster gab. In diesem
  Sonderfall null Stunden ausweisen. Als **dauerhafte Annäherung**
  zählen wir sonst das erste abgeschlossene Fenster nach der
  letzten Verletzung. Bei verletztem Schlussfenster wird der
  Zeitpunkt nicht beobachtet. Der Blick bis zum Ende ist eine
  rückblickende Beschreibung, keine online verfügbare Meldung.
- Anzahl ohne Verletzung, verletztes Schlussfenster, erste
  Annäherung mit späterer erneuter Verletzung und Anteil
  dauerhaft angenähert nach 24, 48, 72 und 120 Stunden. Die
  Zeit bis zum letzten Fenster begrenzen, rechnerisch 144 bzw.
  120 Stunden für nicht beobachtete Fälle. Diesen begrenzten
  Mittelwert immer mit der Zahl der nicht beobachteten Fälle
  ausweisen. Eine späte erste Abweichung kann den Wert stark
  verlängern, auch wenn es davor kaum Unterschiede gab.
- Zusätzlich in 24 getrennten Sechsstundenblöcken ab
  Versuchsbeginn die mittlere vorzeichenbehaftete und absolute
  Differenz, die jeweiligen Messungen in 70–180, unter 70 und
  unter 54 und die simulierten Rettungen zählen. Bei Pulsen den
  ersten vollen Tag nach Ende gesondert darstellen. Zur
  Interpretation der Annäherung gibt es neben allen Fenstern
  die Anzahl der verletzten Fenster, den Maximalabstand und
  die mittlere absolute Abweichung über den ganzen Zeitraum.

Zur Einordnung des ursprünglichen Erkennungsmaßes zusätzlich
für die festen Profile das Verhältnis des internen Faktors zum
**zeitgleichen** Faktor desselben Reglers in der Welt ohne
Wechsel auswerten. Zeitregel und Schwellen wie in TA‑01,
einschließlich der Rückkehrprüfung. Die ursprüngliche Auswertung
relativ zum Median vor dem Wechsel bleibt unverändert. Dieses
zweite Maß erfordert Kenntnis der ungestörten Welt und ist
ebenfalls rein retrospektiv.

## Nachwirkungen der ersten Prüfung

Bei den Pulsen die Profilprüfung genau 24 Stunden nach Beginn
klassifizieren, auch bei späterer Änderung oder ohne Änderung.
Je Gruppe und Richtung die Fälle mit tatsächlich ausgeführter
Änderung zählen. Unter den täglichen Regeln den Zeitpunkt und
die Richtung des nächsten Eingriffs und die nach sechs Tagen
noch abweichende Einstellung ausweisen. In den ersten 24 Stunden
nach Rückkehr die tägliche gegen die feste Regel **desselben**
Reglers vergleichen. In diesem Fenster kann es keine weitere
Prüfung geben. Bei ausgebliebener Änderung muss dieser Abschnitt
abgesehen von den Prüfkennzeichen exakt übereinstimmen.
Für die Untergruppe mit Änderung einzeln die Differenzen in
Zielzeit, niedrigen Bereichen und Rettungen ausweisen. Es ist
eine vom vorherigen Verlauf abhängige Gruppe. Die Auswahl der
Fälle darf nicht als unabhängige Stichprobe behandelt werden.

## Darstellung

Alle Zeiten als Anzahl abgeschlossener Fünf-Minuten-Schritte
führen. Unterschiede immer mit Richtung, Nenner, Zeitfenster und
Referenz ausgeben. Bei gepaarten Vergleichen nur gemeinsame Welten
derselben Gruppe verwenden. Die 10.000 Wiederholungen für die
beschreibenden Intervalle ziehen mit dem in TA‑01 verwendeten
Verfahren vollständige Profile einschließlich aller Startwerte.
Die Störungsfolgen werden nicht anhand der Glukose ausgewählt.
Die technischen Zusatzmaße ersetzen keine der 14 vorab
festgelegten Bedingungen und dürfen nicht zur Auswahl einer
neuen Reglerversion verwendet werden.
