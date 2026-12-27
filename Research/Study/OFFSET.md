# TA‑11 · Anfangsfehler oder neuer Bedarf?

Zusätzlicher Versuch, festgelegt **vor** der Wahl der Regel von
[TA‑10b](REGIME_FEEDBACK.md) und vor Erzeugung der vier neuen
numerischen Profile. Die Primärfrage und die früheren
Ergebnisgruppen bleiben unverändert. Kein medizinisches
Einstellverfahren. Alle Mengen und Zustände gehören ausschließlich
zu künstlichen Welten.

## Hypothese und Gegenprobe

Ein Regler kann eine von Beginn an falsche Einstellung und eine
spätere Änderung des Bedarfs verwechseln. Das fällt in einem Test,
der immer mit einer gut passenden Einstellung beginnt, nur bedingt
auf. Daher wird derselbe virtuelle Organismus mehrfach mit exakt
demselben Ausgangszustand, denselben äußeren Beobachtungsfehlern
und demselben Mahlzeitenmuster berechnet. Geändert wird nur das
dem Regler gegebene Anfangsprofil. Nach dem Start laufen die Welten
unabhängig. Dieselben äußeren Bedingungen bedeuten **nicht**
identische spätere Messungen.

Die vorab bezeichnete neue Hauptpaarung ist `regime` gegen
`trio` mit der gemeinsamen Mahlzeitenvorgabe. Für die günstigere
Auslegung der Nutzerfrage müssen die 14 Bedingungen des
[Hauptprotokolls](../PROTOCOL.md) in der gemeinsamen Auswertung
erfüllt sein. Zusätzlich beide Anfangsfehler einzeln berichten.
Ein positives Mittel bei gegenläufigen Ergebnissen der beiden
Stufen genügt nicht für die Behauptung, beide Ausgangsfehler
robust zu beherrschen. Ein negatives Ergebnis bleibt bestehen,
auch wenn ein anderer Arm günstiger abschneidet.

## Neue Modellabwandlungen

- Erst nach dem geprüften Swift-Export von TA‑10b aus
  `scipy.stats.qmc.LatinHypercube(d=7, seed=20261229)` mit
  SciPy 1.17.0 vier Zeilen ziehen. Dieselben sieben physiologischen
  Dimensionen, Bereiche und Rundungen wie in den
  [zuvor dokumentierten Grenzen](../Model/forecast_design.py).
  Genau eine Zeile pro Intervallviertel und Dimension vor dem
  Runden. Keine nachträgliche Auswahl, Sortierung oder Wiederholung
  nach einem ungewöhnlichen Ergebnis. Profile 401–404, Startminute
  95, 445, 830 und 1.195 ab Tagesbeginn in dieser Reihenfolge.
- Die Ausgangsabweichung wird unabhängig davon gesetzt. Für jeden
  Organismus den stationären synthetischen Eingang vor der Rundung
  einmal mit 0,85, einmal mit 1,15 multiplizieren. Danach
  `TransferTrial.makeWorld` einschließlich Rundung und Ableitung
  des gesamten virtuellen Profils unverändert anwenden. Dadurch
  ändern sich die dem Regler angebotene Basalgröße, Empfindlichkeit
  und Mahlzeitenregel gemeinsam. Der physiologische Anfangszustand
  bleibt derjenige des ungestörten Modells. Die tatsächliche
  Abweichung kann wegen der virtuellen Auflösung von 15 % abweichen.
- **9301** kennzeichnet den niedrigeren, **9302** den höheren
  Profileingang. **9300** bezeichnet den neutralen Zusatzversuch
  mit Multiplikator 1. Diese Kennungen sind keine zufälligen
  Wiederholungen. Die Erzeugung der Reizfolge verwendet in **allen**
  Fällen ausschließlich 9300, die jeweilige Modellnummer und
  die ursprüngliche Mahlzeitenrotation ab der Startminute.
  Paarung auch zwischen den beiden Profileingängen zwingend.
- Je Profil und Eingang fünf Aufgaben in der Reihenfolge
  dauerhaft +25 %, dauerhaft −25 %, 24 h +25 %, 24 h −25 %
  und konstant. Bei allen fünf zwei Tage Vorlauf, anschließend
  sechs Auswertungstage. Das Hovorka-Modell ändert nur den
  Parameter für den Insulinabbau wie in TA‑03. Feste Einstellung
  oder fünf modellierte tägliche Prüftermine mit derselben
  Sperrregel. Kein vorgeschriebener Termin im Einlauf.
- 4 × 2 × 5 × 2 = **80** Paarungen pro Arm in der Hauptgruppe,
  je 40 pro Anfangsfehler. Der unveränderte Trio-Code verwendet
  seine Konfiguration aus TA‑01. Zusätzlich die folgenden acht
  Verfahren bei **allen drei** Ausgangslagen ausführen, insgesamt
  960 prädiktive Verläufe. Der neutrale Zusatzversuch hat keinen
  Originalarm und darf nicht als dessen Vergleich dienen.

| Verfahren | Gegenüberstellung |
|---|---|
| `adapt`, `ablation` | TA‑01 mit und ohne sein Lernen |
| `combined`, `memory` | direkte Vorgänger TA‑04 und TA‑07 |
| `regime`, `regimeMemory` | gemeinsamer Filter ohne und mit Änderung der Mahlzeitenregel |
| `regimeZero`, `regimeMemoryZero` | dieselben Reaktionen, aber die Ausgangsabweichung im Filter ist auf null festgelegt |

Außer der Hauptpaarung werden die drei früheren vollständigen
Verfahren und `regimeMemory` mit dem ursprünglichen Trio verglichen.
Innerhalb der prädiktiven Systeme jeweils `adapt` gegen `ablation`,
`regime` gegen `combined` und `regimeZero`, `regimeMemory` gegen
`memory`, `regime` und `regimeMemoryZero`. Keine neue Optimierung
oder Wahl eines Gewinnerarms auf diesen Daten.

## Was wird beobachtet?

1. Das Tages- und Gesamtverfahren von TA‑01 mit allen 14 Bedingungen,
   den dortigen zeitlichen Kriterien einschließlich der verpassten
   Wechsel, Einzelverlusten, Rettungen und zusätzlichen
   Plasmabetrachtungen beibehalten. Die getrennten Ausgangslagen
   und die gemeinsame Auswertung haben jeweils nur **vier**
   unabhängige Modellprofile. In der gemeinsamen Rechnung die
   beiden Ausgangslagen im Bootstrap immer zusammen halten.
   Zusätzlich für die 14 Hauptbedingungen das Perzentilintervall
   aus allen 4⁴ = 256 gleich wahrscheinlichen geordneten
   Ziehungen von vier Profilen mit Zurücklegen exakt bestimmen.
   Es bleibt ein beschreibendes Intervall im Modell.
2. Für Pulse die Zielzeit und beide Niedrigbereiche auf dem
   ersten vollen Folgetag (Tag 2 der Auswertung) sowie die
   Rückkehr des gelernten Signals nur unter den vorherigen
   Treffern gesondert darstellen. Die Häufigkeit von Eingriffen,
   von der Prüfregel ausgelösten und durch die Sperre verhinderten Änderungen
   sowie unbeobachteten Zeitpunkten offenlegen. Ein Modelltermin
   ist kein beobachteter Zeitaufwand eines Menschen.
3. Für die vier Filterverfahren in den festen Welten die
   logarithmische Anfangsabweichung gegen
   `log(stationärer Eingang / gerundeter Profileingang)`
   und die Änderung gegen den Logarithmus des tatsächlichen
   Bedarfsmultiplikators prüfen. Das erste Ziel bezieht sich
   ausschließlich auf den stationären Nüchternwert. Es hat
   keine eindeutige Entsprechung für die Mahlzeitengröße.
   Zum Ende des zweitägigen Einlaufs, nach 6, 12, 24, 48, 72
   und 120 Stunden sowie zur letzten vollen Stunde der
   Auswertung die beiden getrennten Fehler und den Fehler
   der Summe berichten. Zum Wechselzeitpunkt gehört die bis
   dahin beobachtete Stunde noch zum Einlauf. Der Referenzwert
   ist jeweils die letzte abgeschlossene Fünf-Minuten-Periode.
   Bei konstantem Bedarf ist die richtige Änderung null.
   Vor dem ersten Bedarfssprung keine mehrfach gezählten
   Messungen derselben Vorgeschichte.
4. Unterschied zwischen den zwei Ausgangseinstellungen je
   Organismus, Richtung und Prüfregel bei gleicher Reizfolge.
   Außerdem beide Abweichungen für die prädiktiven Verfahren
   mit dem neutralen Eingang vergleichen. Die vier Profile
   reichen nicht für eine Verallgemeinerung über Personen aus.
   Eine Verbesserung des geschätzten Anfangsfehlers ersetzt
   keine Prüfung der Glukoseergebnisse.

## Referenz und Bindung

Die technische Ausführung mit identischen Vorgeschichten folgt
[PREFIX.md](PREFIX.md). Für diese neue Programmfassung beide
Originalstapel 003/4101 und 201/9101 vorab gegen die 20
ursprünglich separat berechneten vollständigen Kontrollen prüfen.
Hier gibt es keine dynamische Variante. Die beiden direkten
Stichproben nach Beginn sind 401/9301/aufwärts/fest und
404/9302/abwärts/täglich. Zusätzlich die 73 Quelldateien und
die gemeinsame Referenzklasse auf unveränderten Inhalt prüfen.
Abweichungen sind zu klären, kein Übernehmen von Ergebnissen
nach einem ungeklärten Unterschied.

Bei allen 80 Referenzläufen die vollständige unabhängige
Rekonstruktion der gemeinsamen Vorgeschichte durchführen. Bei
den anderen Armen jede virtuelle Quittung, Profiländerung,
Messabdeckung und Mahlzeit sowie alle vier Filter zeitlich
nachprüfen. Die Eingangseinstellungen des Filters sind im Voraus
fixiert. Der Schätzer erhält keine wahren Modellparameter,
Zukunftsdaten oder Kennzeichnungen des Ausgangsfehlers.
Unvollständige Serien nicht mitteln oder auf acht Paare
hochrechnen. Die Ergebnisse der vollständig berechneten
prädiktiven Welten bleiben separat dokumentierbar.
