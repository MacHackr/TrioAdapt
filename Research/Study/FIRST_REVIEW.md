# TA‑20 · Welche Entscheidung kostet die unbekannte Dauer?

Explorativer Zusatz vom 27. Dezember 2026. Vor der ersten
gemeinsamen Auswertung der Terminpläne festgelegt. Die einzelnen
Verläufe aus [TA‑12](NECESSITY.md), die Zeitmessungen aus
[TA‑13](PAIRED_TIME.md) und Ergebnisse einschließlich der
Hauptreferenz sind bereits bekannt. Keine erneute Auswahl
eines Reglers. Kein nachträgliches Ändern der Hauptkriterien.

## Frage und Informationsstand

Ein Anstieg um ein Viertel kann nach einem Tag enden oder
sechs Tage anhalten. Bis einschließlich der Entscheidung an
der ersten Tagesgrenze sind die Sensorgeschichten identisch.
Beim Abfall gilt das Gleiche. Würde jemand, der die Dauer vorab
kennt, bei der **ersten Prüfung** weniger Profiländerungen
benötigen als ein Verfahren, das beide Welten zunächst gleich
behandeln muss?

Dies ist eine Teilfrage für jeden **festgehaltenen** virtuellen
Regler. Untersucht wird nur die Möglichkeit, eine oder mehrere
der fünf Prüfungen auszulassen. Es gibt keine Änderung der
automatischen Regelung, der täglichen Entscheidungsregel, der
Höhe einer modellierten Profiländerung oder der Reizfolgen.
Es geht um tatsächlich vorgenommene Änderungen. Ein angebotener
Termin kann folgenlos bleiben.

## Paare und Nachweise

- Alle fünf Gruppen und alle dort in TA‑12 ausgewerteten
  prädiktiven Verfahren, einschließlich der jeweiligen
  Kontrollarme. Die 32 Terminpläne wurden nur für diese
  Verfahren vollständig gemessen. 401–404 zusätzlich je
  Ausgangszustand darstellen. Kein neutraler Zusatzfall.
- Je Verfahren, Richtung, Profil und Startwert den dauerhaften
  Wechsel mit dem gleichgerichteten eintägigen Wechsel paaren.
  Das sind 832 Paare aus den 2.080 Aufgaben von TA‑12.
  Die 416 stabilen Aufgaben haben keinen Wechselpartner.
  Die Zählung umfasst wiederverwendete Profile und Verfahren.
- Gleiche Vorgeschichte bis zur Entscheidung durch beide
  Zeitnachweise von TA‑13 prüfen, für das feste und das täglich
  geprüfte Profil. Die Referenzen der Verlaufsdateien abgleichen.
  Am ersten Tag gibt es vor der Grenze keinen früheren
  Eingriff. Daher müssen alle 32 Pläne je Welt dieselben
  Tageszähler und dieselbe mögliche erste Aktion liefern.
- Ein Terminplan ist eine Fünf-Bit-Zahl. Das niederwertigste
  Bit steht für die erste Tagesgrenze. Ein gesetztes Bit bietet
  eine Prüfung an. Ob daraus eine Änderung wird, hängt vom
  aktuellen Verlauf ab. Gesperrte Prüfungen zählen als
  unverändert. Alle Zähler bleiben ganzzahlig.

## Zielwerte und Vergleich

Wie in TA‑12 muss jede der beiden Welten ihre **eigenen**
Zielwerte erreichen. Es gibt keine Verrechnung von Glukose
zwischen den beiden Verläufen. Zuerst gegen das Ergebnis bei
täglicher Prüfung desselben Reglers. Zusätzlich gegen das
jeweils täglich geprüfte originale Trio 1.1.0, sobald die
betreffende Referenzgruppe vollständig vorliegt. Das originale
Trio liefert dafür die Zielwerte. Über dessen übrige 30 Pläne
werden keine Annahmen gemacht.

Getrennt ausweisen, ohne Ausgleich zwischen Bedingungen.

1. `sensor` verlangt keine niedrigere Zielzeit, keine höhere
   Zeit unter 70 und keine höhere Zeit unter 54 auf dem CGM.
2. `guarded` fordert zusätzlich die drei Kriterien am
   Modellplasma und höchstens gleich viele Rettungen.
3. `daily` fordert zusätzlich die drei CGM-Kriterien für
   jeden der sechs Tage.

Sei m(w,b) das Minimum der Zahl der Änderungen für die Welt w
(langer oder kurzer Wechsel) unter den 16 Terminplänen mit
erstem Bit b. Fehlt ein zulässiger Verlauf, bleibt das Minimum
offen. Es wird weder durch null noch durch eine hohe Zahl ersetzt.

| Informationsstand | Zulässige Paare von Plänen | Maß |
|---|---:|---|
| Dauer schon vorher bekannt | 32 × 32 = 1.024 | Summe der beiden getrennten Minima |
| Erste Prüfung gleich, beide später frei | 2 × 16 × 16 = 512 | Kleinere der vorhandenen Summen mit gemeinsamem b |
| Alle Termine gleich | 32 | Kleinste Summe unter identischem Terminplan |

Aus allen Paaren die **beiden** Einzelminima zur selben Zeit
erreichen zu können ist strenger als ein günstiges Ergebnis
über verschiedene Profile. Den Mehrbedarf an Änderungen als
Differenz der Summen je Paar ausweisen. Dazu für beide
gemeinsamen Anfangsentscheidungen getrennt prüfen, ob sie
zulässig sind und beide Einzelminima erreichen. Die Anzahl
zulässiger Planpaare, die besten Werte sowie reproduzierbare
Zeugen werden nachgerechnet. Unter gleich guten Zeugen zuerst
den kleineren Plan für den dauerhaften, dann für den kurzen
Wechsel auswählen. Kein klinischer Vorrang.

## Berichtsregeln

Vollständige Fallzahlen mit vier disjunkten Ergebnissen je
Einschränkung. Schon mit Vorwissen mindestens eine Welt
unerreichbar. Beide einzeln erreichbar, aber unter der
Einschränkung gemeinsam ausgeschlossen. Gemeinsam erreichbar
mit zusätzlichen Änderungen. Beide Einzelminima gemeinsam
erreichbar. Nur im letzten Fall kann keine der beiden Welten
mehr durch getrennte Wahl profitieren. Zusätzlich prüfen,
ob beide Welten **jeweils** weniger Änderungen als der
Zielverlauf zulassen. Einen bereits unveränderten Zielverlauf
als eigene Schranke mitzählen.

Für die erste Prüfung ist die Gleichheit notwendig. Die
späteren Termine bleiben in dieser Rechnung selbst dann frei,
wenn eine lernende Regel die Zukunft weiter nicht kennt.
Ein Konflikt ist deshalb ein Hinderungsgrund für alle
Verfahren innerhalb des festgehaltenen Problems. Das Fehlen
eines Konflikts beweist keine praktisch lernbare Entscheidung.
Das Verhältnis zwischen den beiden Welten wird nicht als
geschätzte Wahrscheinlichkeit verwendet. Die Differenz beim
durchgehend identischen Plan umfasst zusätzliche Einschränkungen
und ist kein isolierter Effekt des ersten Tages.

Die Auswertung benötigt nur die veröffentlichten Zähler,
Verlaufshinweise und Prüfsummen. Bevor Ergebnisse verwendet
werden, die reduzierte Berechnung gegen die explizite Aufzählung
aller geordneten Planpaare prüfen. Keine zukünftigen Informationen
an die App-Regelung, keine Dosis- oder Anwendungsempfehlung.
