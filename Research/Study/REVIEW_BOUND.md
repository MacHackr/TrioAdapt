# TA‑09b · Wie früh steht fest, dass eine Änderung unmöglich ist?

Folgefrage nach [der eingefrorenen Rangregel](../Results/TA09/README.md).
Die Modelle sind bereits bekannt. Die kleine Zahl simulierter
Eingriffe hat die vorab geplante Auswahl von Terminen verhindert.
Die ursprüngliche Regel und alle Ergebnisse bleiben bestehen.
Dieses Protokoll wird vor der Auswertung der folgenden Kombination
aus zeitlichem Vorlauf und spätem Kontrollpunkt abgelegt.

## Zwei verschiedene Zusagen

Ein Modell kann auf früheren Prüfungen lernen, welche Anlässe
häufig vorkommen. Eine Garantie für einen neuen Verlauf folgt
daraus nicht. Für die eng definierte künstliche Tagesprüfung lässt
sich jedoch aus einem Teil der Daten entscheiden, ob **irgendeine**
Vervollständigung noch zu einer Änderung führen könnte. Das
funktioniert ausschließlich für den programmierten Beobachter.
Die Erreichbarkeit eines Grenzwertes ist keine Aussage über
physiologische Wahrscheinlichkeit oder medizinische Dringlichkeit.

Wir fragen, wie viele Termine mit sechs Stunden Vorlauf planbar sind,
wie viele erst kurzfristig hinzukommen und wie viele ganz entfallen.
Die tatsächlich ausgelösten Modelländerungen und der Glukoseverlauf
müssen dabei **identisch** zur täglichen Prüfung bleiben. Die
Einsparung an Änderungen gegenüber Trio müsste aus dem jeweils
verwendeten Regler stammen. Eine Terminregel mit dieser Zusage kann
selbst keine zusätzliche Profiländerung verhindern.

## Exakte Schranke für die Tagesregel

Ein Tag hat 288 Zeitpunkte. Bei noch r unbekannten Messungen liegen
n gültige Werte vor, davon L unter 70, V unter 54 und H über 180.
Setze N = n + r. Fehlende Messungen sind zulässig. Die zulässigen
zukünftigen Eingaben sind einzelne ganze Messwerte von 39 bis 400 oder
Ausfälle ohne Annahme über Änderungsraten. Die Modellprüfung kann nur
bei 10N ≥ 9 × 288 und offener Sperre zu einer Änderung führen.
Für die beiden möglichen Richtungen gelten dann genau die Bedingungen

- Abwärts möglich, falls 100(L + r) > 4N oder 100(V + r) > N.
- Aufwärts möglich, falls 100(H + r) > 25N und 100L < N.

Extremwerte als Zeugen genügen. Ersetze sämtliche unbekannten
Messungen durch 39 für eine Senkung oder durch 400 für eine Erhöhung.
Weder das Weglassen noch eine andere Wahl eines Werts kann die
betreffende Anteilsschranke weiter in die günstige Richtung bewegen.
Im zweiten Fall verhindert 100L < N zugleich das vorrangige
Abwärtskriterium. Eine ungenügende Abdeckung im bekannten Teil kann
je nach verbleibender Zeit noch aufholbar sein. Ist die Sperre aktiv,
gibt es trotz möglicher Grenzverletzung keine zulässige Änderung.
Vor der fünften Gelegenheit sind mit der 48-Stunden-Sperre höchstens
zwei Änderungen möglich. Im betrachteten Versuch liegen deshalb vor
jeder Prüfung beide benachbarten Profilstufen innerhalb der Grenzen
von 7 bis 13 Zehnteln. Außerhalb dieser engen Regeln gilt die
Aussage nicht.

**Konsequenz.** Bereits drei noch unbekannte Messungen unter 54
überschreiten ein Prozent der maximalen Tageszahl. Solange die
Abdeckung erreichbar bleibt und keine Sperre gilt, lässt sich
deshalb 15 Minuten oder früher eine Senkung nie ausschließen.
Zehn Minuten vorher bleiben zwei Datenpunkte offen. Dies ist der
erste Kontrollpunkt auf dem verwendeten Raster, an dem eine
Selektivität über die Datenqualität und Sperre hinaus möglich ist.
Keine Annahme einer tatsächlich derart schnellen Glukosebewegung.
Der Abstand bezieht sich auf den Simulationsaufruf vor dem nächsten
Messwert, wie im [ersten Versuch](NOTICE.md).

## Vorab festgelegte Zeitpläne

Die Regel bekommt ausschließlich den jeweiligen zeitlichen
Ausschnitt und das eine Sperrbit. Weder der Eingriffsvorschlag des
Beobachters noch das Szenario gehen in die Terminentscheidung ein.
Jede Einladung bleibt bis zur Grenze bestehen, auch wenn sie sich im
Nachhinein als unnötig erweist.

1. `bound` entscheidet erst zehn Minuten vorher. Einladen, wenn
   mindestens eine Änderung noch möglich ist. Kein erlernter Rang.
2. `hybrid` ist die Hauptvariante. Sechs Stunden zuvor bei offener
   Sperre wie in TA‑09 vorplanen, mit **gemeinsamer Rangliste**
   der beiden Modellfamilien pro Richtung. Unveränderte
   Regressionsgewichte und Gruppenminima aus der Entwicklung.
   Wieder den Rang floor((n + 1) / 20) ab eins, nun über alle
   Gruppen einer Richtung. Geringe Abdeckung bleibt ein Anlass.
   Ohne frühe Einladung zehn Minuten vorher die Schranke anwenden
   und gegebenenfalls kurzfristig ergänzen. Die zusammengefasste
   Liste dient nur der Planung des Vorlaufs. Keine Deckungsaussage
   für einzelne Modellfamilien oder neue Fälle.
3. `early` ist ein **Diagnosewert**. Zähle für denselben Verlauf die
   frühen Einladungen allein und die zu diesem Zeitpunkt nicht
   vorhergesehenen, später veranlassten Änderungen. Es gibt keinen
   Rückkopplungsarm ohne die zusätzliche Schranke. Vermeide
   Aussagen über die ungemessenen Folgen eines solchen Auslassens.
4. Zum Einordnen die Zahl möglicher Einladungen für 360, 60, 30, 15,
   10, 5 und 0 Minuten Vorlauf aus den täglichen Daten bestimmen.
   Der Wert bei null Minuten muss genau die tatsächlichen Änderungen
   zählen. Zusätzlich täglich, nur entsperrt und den ursprünglichen
   TA‑09-Vorlauf als Kontrollen heranziehen.

## Messung und Überprüfung

- Entwicklungsdaten, Merkmale und Regressionsgewichte bei
  `b876e0ef4` belassen. Die beiden neuen Grenzen ausschließlich aus
  der eingefrorenen Gruppentabelle bestimmen. Keine Nachwahl der
  Schwellen, des Vorlaufs oder der Vergleichsregler.
- In Swift den Sechsstundentermin und den späteren Kontrollpunkt
  auf der jeweils schon vorhandenen Geschichte entscheiden, dann
  die unabhängige Modellwelt mit bzw. ohne Eingriff weiterführen.
  Zur Abgrenzung nur die Regel `.standard`, genau fünf mögliche
  Prüfungen und beide unveränderten Regler. Keine Geräte, externen
  Meldungen, Kalender oder von Menschen gemessenen Veränderungen.
- Separat in Python für die zugelassene Menge an Messungen die
  algebraische Schranke mit rekonstruierten Zeugen und vollständiger
  Enumeration kleiner Restfenster einschließlich Ausfällen prüfen.
  Sperre, Abdeckung, exakte strenge Ungleichungen, Ranggleichheit
  und alle Tagesereignisse unabhängig aus den Messungen prüfen.
- Pro Fall beide rückgekoppelten Versuche über alle 2.304 Takte mit
  der bereits bestätigten täglichen Referenz desselben Reglers
  vergleichen. Ausschließlich das Feld der Prüfung darf außerhalb
  der Eingriffe abweichen. Ausgelassene zulässige Eingriffe, ein
  veränderter weiterer Verlauf, ein falscher Zeitpunkt oder eine
  Änderung der Quellgrundlage führen zum Abbruch und zur Klärung.
- Die vier TA‑09-Gruppen, alle fünf Kernfälle und beide Regler
  liefern je Variante 640 Fälle mit je fünf möglichen Terminen.
  Hauptgruppe 301–308, Gedächtnis. Getrennt nach Gruppe, Regler
  und Szenario berichten. Gepaarte Unterschiede und deskriptive
  Intervalle über Profile wie in TA‑09. Keine Ausweitung zur
  klinischen Aussage. Dieselben Daten wurden bereits untersucht.

## Fragen vor der Messung

Je dauerhafter Richtung muss die Hauptvariante weniger Termine
als die einfache Sperrregel erfordern und weniger kurzfristige
Einladungen als die reine Zehnminutenregel. Mehr Einladungen
insgesamt als bei der Zehnminutenregel sind als Preis des Vorlaufs
auszuweisen. Beide Regler haben für ihre jeweilige tägliche
Referenz sämtliche Änderungen und alle physiologischen Messungen
zu erhalten. Unvorhergesehene und erst kurzfristig erfasste
Änderungen, Anlässe ohne Änderung, Absenkungen, Rückkehr und
Fehlreaktionen bei konstantem Bedarf getrennt zeigen.

Gegen tägliches Trio 1.1.0 dieselben zehn gemeinsamen Bedingungen
und zusätzlichen Warnzeichen wie im [ersten Versuch](NOTICE.md)
für die beiden dauerhaften Richtungen bestätigen oder verwerfen.
Die Terminmessungen sind weiter nur ein Modell für Arbeitsaufwand.
Die Kosten einer kurzfristigen gegenüber einer frühen Einladung
werden nicht in ein fiktives Maß für menschliche Zeit verrechnet.
