# Versuchsplan TA‑01

Festgelegt vor dem ersten Reglervergleich. Änderungen nach diesem Zeitpunkt
werden mit Anlass, Zeitpunkt und betroffenen Ergebnissen im Entwicklungslog
protokolliert. Der Plan betrifft ein technisches Experiment mit synthetischen
Daten. Er ist keine klinische Studie.

## Frage und Entscheidungsregel

Reduziert ein fortlaufend lernender Regler bei einem innerhalb weniger Tage
veränderten Insulinbedarf die Zahl modellierter Profileingriffe? Bleibt dabei
die Zeit von 70 bis einschließlich 180 mg/dl (TIR) mindestens erhalten, ohne
dass die Zeit unter 70 oder unter 54 mg/dl (TBR) steigt?

Primär werden die beiden **dauerhaften** Änderungen getrennt ausgewertet.
Alle Differenzen sind gepaart, TrioAdapt minus Trio 1.1.0, Zeiten in
Prozentpunkten, Eingriffe als Anzahl pro sechs Auswertungstage. Die Frage gilt
im Modell nur dann deskriptiv als erfüllt, wenn in **beiden** Richtungen

1. mit identischer Eingriffsregel im Mittel strikt weniger Einstellungen geändert werden,
2. sowohl bei festen Einstellungen als auch mit dieser Regel die mittlere
   TIR-Differenz ≥ 0 und die beiden mittleren TBR-Differenzen ≤ 0 sind.

Keine Rundung vor dem Vergleich, keine nachträgliche Toleranz. Eine gleiche
Anzahl von null Änderungen ist keine Einsparung. Das Ergebnis wird zusätzlich
mit gepaarten 95%-Bootstrap-Intervallen geprüft. Ein Intervall jenseits der
Grenze in ungünstiger Richtung oder über der Grenze hinweg bedeutet
Unsicherheit oder Widerspruch. Das sind explorative Modellintervalle, kein
statistischer Nachweis klinischer Nichtunterlegenheit. Gegenbeispiele und
schlechtere Einzelverläufe bleiben sichtbar. Ein Vorteil in einem Szenario
kompensiert keine Zunahme von Tiefs im anderen.

## Vergleich

- **Trio 1.1.0** verwendet die unveränderten Swift-Funktionen für Profil,
  Autosens (kleineres Ergebnis aus 8 h und 24 h, Cache 30 min), Mahlzeiten,
  IOB und Entscheidung des [Originals](README.md). Eingaben und Pumpeneffekte
  werden nachgebildet. Weder iOS-Hintergrundbetrieb noch Funkkommunikation
  werden in den Zeitreihen emuliert.
- Konfigurierter Closed Loop mit UAM und SMB Always, maximalem IOB 6,
  schneller Kurve, 6 h DIA, einem konstanten Ziel von 120 mg/dl,
  Autosens 0,7–1,2 und ohne dynamische ISF, temporäres Ziel, Override oder
  Glättung. Virtuelle Pumpe mit Schritten von 0,05, maximaler Basalrate 4.
  Es handelt sich um eine definierte Konfiguration des Originals. Die
  mitgelieferten Voreinstellungen begrenzen das maximale IOB auf null.
- **TrioAdapt** erhält dieselben Beobachtungen und Geräteauflösungen, aber
  keine zukünftigen Werte, Modellparameter, Szenario-, Profilnummern,
  Zufallsquellen oder tatsächlichen Bedarfsfaktoren. Die Regler sehen nur
  die eigenen vergangenen Abgaben und ihre eigenen resultierenden Messungen.
  Das neue Verfahren läuft zusätzlich mit ausgeschaltetem Lernen als
  Ablation. So lassen sich Effekte des Reglers und des Lernens trennen.
- Für jeden Arm ein eigener virtueller Organismus und eine eigene
  Pumpenhistorie. Identische externe Mahlzeiten, Meldefehler, Zeitpunkte
  und Sensorfehler pro Paar. Kein Wiedergeben einer von einem anderen
  Regler erzeugten Glukosekurve als Wirksamkeitsbeleg.
- Profilwerte stammen aus virtuellen Erwachsenen von simglucose 0.2.11.
  Basalwert aus dem stationären Modellzustand, Kohlenhydratverhältnis aus
  Quest, initiale Empfindlichkeit aus 1800 / virtueller Tagesmenge (auf
  ganze Zahlen gerundet). Die Wahl einer gemeinsamen Heuristik wird wegen
  der stark abweichenden CF-Werte in Quest zusätzlich hinterfragt.
  Beide Arme erhalten denselben virtuellen Mahlzeitenbolus aus gemeldeter
  Menge und aktuellem Profil ohne Korrektur. Keine Empfehlung für Menschen.

## Daten und Szenarien

- Primäres Streckenmodell ist eine Swift-Übertragung der 13 Gleichungen
  des öffentlichen [simglucose](https://pypi.org/project/simglucose/0.2.11/).
  Vor dem Vergleich wird das unveränderte Modell numerisch gegen Python
  geprüft. Es ist eine ältere Modellgeneration. Glukagon-Gegenregulation
  und neuere Nichtlinearitäten bei Hypoglykämie fehlen.
- Verändert wird die wirksame Insulinkonzentration beim Eintritt in die
  verzögerten peripheren und hepatischen Wirkungspfade durch Division durch
  einen Faktor D. Damit ist D der stationäre Mehr- oder Minderbedarf im
  Modell. Dies ist eine eigene Störung, kein Bestandteil des Originalmodells.
- Zwei Einlauftage, sechs Auswertungstage, Schritte von 5 min, Integration
  im Minutenraster. Die Hauptfälle sind ein Sprung auf D = 1,25 bzw. 0,75,
  jeweils für den gesamten Auswertungszeitraum. Vorübergehende Störung
  jeweils 24 h mit Rückkehr auf 1. Dazu ein unveränderter Kontrollverlauf.
  Der Wechsel ist für den Regler nicht markiert. Geplante Belastungstests
  umfassen Rampen, kurze Pulse, Messausfälle, Fehler bei Mahlzeiten und
  Änderungen ohne globale Bedarfsverschiebung.
- Drei Hauptmahlzeiten pro Tag mit zeitlicher Streuung, variabler Menge und
  Meldefehlern. Zeitlich korreliertes Sensorrauschen. Simulierte
  Rettungskohlenhydrate bei zwei aufeinanderfolgenden Werten unter 65,
  frühestens wieder nach 30 Minuten. Diese modellierte Zusatzintervention
  wird separat gezählt, da sie die gemessene TBR reduzieren kann.
- Entwicklung ausschließlich an den virtuellen Erwachsenen 001 und 002
  mit anderen Zufallsfolgen. Für die Schlussauswertung 003–010 mit den
  vier Startwerten 4101, 4102, 4103 und 4104 je Szenario. Die Reglerfassung
  vor dem ersten Zugriff auf diese Vergleichsergebnisse in Git sichern.
  Eine nachträgliche Auswahl anhand der Schlussauswertung ist explorativ
  zu kennzeichnen. Ergebnisse eines ungünstigen Laufs bleiben erhalten.

## Manuelle Eingriffe als Modell

Es gibt zwei parallele Versuche. Im ersten bleiben sämtliche eingegebenen
Profile unverändert, auch bei ungünstigem Verlauf. Im zweiten beurteilt
dieselbe deterministische Regel für beide Regler täglich die zurückliegenden
24 Stunden der **beobachteten** Sensordaten, erstmals nach dem ersten
Auswertungstag, letztmals vor dem letzten. Mindestens 90 % Abdeckung.
Nach einer Änderung gilt eine Sperre von 48 Stunden.

- Bei TBR unter 70 > 4 % oder TBR unter 54 > 1 % hat die Verringerung des
  virtuellen Profilfaktors um 0,10 Vorrang.
- Sonst bei mehr als 25 % oberhalb 180 und weniger als 1 % unter 70 steigt
  der Faktor um 0,10.
- Wertebereich 0,7 bis 1,3 relativ zum Start. Ein Ereignis passt im
  Modell gemeinsam Basalrate, ISF und Kohlenhydratverhältnis an. Gezählt
  wird nur eine tatsächlich ausgeführte Änderung. Gesperrte bzw. am Limit
  verbliebene Anlässe und simulierte Rettungen werden separat betrachtet.

Diese Modellregel ist weder eine Therapieanleitung noch ein validiertes
Modell für menschliche Entscheidungen. Sie misst keinen Zeitaufwand.
Weniger Eingriffe sind kein Beleg dafür, dass Menschen die App seltener
überprüfen müssten. Ein Vergleich mit alternativen Schwellen prüft die
Abhängigkeit der Aussage von der gewählten Definition.

## Auswertung

- TIR und beide TBR aus gültigen 5-Minuten-Sensormessungen, zusätzlich
  wahre Modellglukose und Abdeckung. Ebenfalls erfassen Zeit > 180,
  Mittelwert, Variabilität, Anzahl zusammenhängender Tiefs von mindestens
  15 min und simulierte Rettungen. Fehlende Werte nie als im Ziel werten.
- Anpassung ohne manuelle Eingriffe relativ zum Median des letzten
  Einlauftags. Für Trio den verwendeten Autosens-Faktor, für TrioAdapt den
  geschätzten Bedarfsfaktor verwenden. Erster **abgeschlossener** Zeitraum
  von sechs Stunden, in dem mindestens 80 % der Werte die Hälfte des
  Sprungs in korrekter Richtung abbilden. Anteil bis 24, 48, 72 und 144 h.
  Für Rückkehr nach 24 h Störung entsprechend ±10 % des Ausgangsniveaus.
  Fälle ohne Treffer werden als zensiert im Nenner gelassen. Keine
  Gleichsetzung von interner Faktorerkennung und Glukosekontrolle.
- Für konstante Verläufe Fehlanpassungen in beide Richtungen prüfen.
  Bei temporären Verläufen auch Tiefs in den 24 Stunden nach Rückkehr und
  verbleibende Abweichungen zeigen. Geänderte Ernährung oder Sensorfehler
  können mit geändertem Bedarf verwechselt werden.
- Ein Paar pro virtuellem Profil, Startwert und Szenario. Gleiche Gewichte
  pro Fall. 10 000 Bootstrap-Ziehungen über ganze virtuelle Profile, die
  gepaarten Startwerte bleiben zusammen. Anzahl individueller Verschlechterungen,
  Extremfälle und zusätzliche Modelltests getrennt ausweisen. Keine
  Hochrechnung der Zahl unabhängiger Beobachtungen aus 5-Minuten-Werten.

## Bezug zur Forschung

- [Battelino et al. 2019](https://doi.org/10.2337/dci19-0028) begründen die
  getrennte Betrachtung von TIR und zwei niedrigen Bereichen. Die kurzen
  Modellfenster ersetzen keine klinische CGM-Auswertung.
- [Magni et al. 2009](https://doi.org/10.1177/193229680900300512) und
  [Toffanin et al. 2018](https://doi.org/10.1109/TBME.2017.2652062)
  untersuchen wiederholtes Nachlernen und die Trennung von nächtlicher
  Basal- und Mahlzeitenwirkung. Ein globaler Faktor kann diese Ursachen
  nicht eindeutig trennen.
- [Hajizadeh et al. 2019](https://doi.org/10.1016/j.jprocont.2019.03.009)
  berücksichtigen verzögerte Insulinwirkung im adaptiven prädiktiven Regler.
  [Sun et al. 2022](https://doi.org/10.1177/19322968211059149) motivieren
  Vorwissen zur Stabilisierung der Online-Identifikation. Diese Arbeiten
  liefern Hintergrund, keine Validierung von TrioAdapt.
- [Dalla Man et al. 2014](https://doi.org/10.1177/1932296813514502)
  beschreiben wichtige Unterschiede jüngerer Modellgenerationen gerade
  bei niedriger Glukose. Kein Anspruch auf Gleichwertigkeit mit dem
  regulatorisch bewerteten Simulator.
