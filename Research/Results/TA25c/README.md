# TA‑25c · Rückkopplung unter allen 81 Tagesregeln

[Versuch](../../Study/RULE_COMPLETION.md) ·
[Nachbau und Prüfung](../../Study/RULE_COMPLETION_RUN.md) ·
[Konservative Grenzen](../TA25b/README.md)

Die Ausgangsdaten sind die beiden ursprünglichen Konfigurationen
der Hauptgruppe mit festem und täglich geprüftem Profil. Jede
vollständige Tagesregel wird beiden Reglern zugeordnet. Anders
als bei einer bloßen Entscheidung auf einer alten Messkurve
wird ein abweichender Profilstand in der Simulation wirksam.
Sobald kein vorhandener Verlauf mehr passt, muss dafür ein
neuer Lauf ab dem ursprünglichen Anfang vorliegen.

## Verifizierte Ausgangsverläufe

Die [Abschnittsprüfsummen](days.json.gz) umfassen je 320 Verläufe
mit dem ersten ausgewählten Entwurf und mit Trio 1.1.0.
Für alle **640 Exporte** wurden die 2.304 Zeilen und die
ursprüngliche Auswertung geprüft, insgesamt **1.474.560
Simulationsschritte**. Pro Verlauf gibt es sieben Nachweise für
den Einlauf und die sechs Tage. Solange dieselben Änderungen
ausgeführt wurden, stimmen die jeweiligen Abschnitte beider
Prüfregeln innerhalb eines Reglers überein. Prüfmarkierungen ohne
Änderung dürfen abweichen und werden getrennt geprüft.

Die Grenzen aus TA‑25b und die seinerzeit unbekannten Fortsetzungen
bleiben als eigener Datensatz erhalten. Die ursprüngliche
Hauptprüfung bleibt maßgeblich. Alle Rechnungen beziehen sich auf
den virtuellen Versuch.

## Kontrolle des historischen Versuchsaufbaus

Vor dem Wechsel der Tagesregeln reproduzierte der neu gebaute
Versuchsstand **beide** festgelegten Kontrollverläufe mit der
ursprünglichen Regel bytegenau. Es handelt sich um Profil 010 mit
Startwert 4101 im adaptiven Arm (417.468 Byte) und Profil 009 mit
Startwert 4102 im Originalarm (338.503 Byte). Beide betreffen den
anhaltenden Anstieg. Der [Nachweis](controls.json) enthält die
Prüfsummen des Aufbaus und der vollständigen unkomprimierten
Kurven. Diese Kontrolle betrifft die Reproduktion der Software,
nicht die physiologischen Modellannahmen.

## Unabhängige Kontrolle der dauerhaften Änderungen

**Die 18 bisher offenen Regeln sind geklärt.** Über alle 81
Tagesregeln gibt es in der Hauptgruppe weniger simulierte Änderungen
bei dauerhaft höherem und dauerhaft niedrigerem Bedarf als mit
Trio 1.1.0. In **keinem** Fall ist diese Einsparung in beiden
Richtungen größer als bei unverändertem Bedarf.

Die Tabelle zeigt die Differenz der Anzahl ausgeführter Änderungen
je 32 Verläufe, also erster Entwurf minus Trio. Ein negatives
Vorzeichen steht für weniger Änderungen.

| Regeln | Konstanter Bedarf | Anstieg | Rückgang |
|---:|---:|---:|---:|
| 27 | −3 | −3 | −4 |
| 27 | −3 | −3 | −3 |
| 27 | −3 | −2 | −5 |

Bei neun der zuvor offenen Regeln beträgt der Vorteil beim Anstieg
drei Änderungen, bei den anderen neun zwei. Der Unterschied bei
konstantem Bedarf beträgt durchgängig drei. Die zuvor mit Schranken
ausgeschlossenen 63 Regeln bleiben ausgeschlossen.

Die [kleine unabhängige Prüfung](../../Study/sustained_audit.cjs)
liest die sicheren Zählungen aus TA‑23. Für die 135 in diesen drei
Szenarien noch unbestimmten Zählungen liest sie fünf ergänzende
Simulationskurven. Jedes Mal werden alle fünf Tagesentscheidungen aus
je 288 Messungen neu bestimmt. Die gesamte Folge muss zum simulierten
Profilstand und zum bekannten Anfang passen. Damit lassen sich auch
die früheren Grenzen von TA‑25b erneut kontrollieren.

Aus dem Repository-Stamm mit Node.js ausführen.

```bash
node Research/Study/sustained_audit.cjs
```

Dieser Teil beantwortet ausschließlich die Zählfrage bei konstantem und
dauerhaft geändertem Bedarf. Die Belastung realer Menschen wurde nicht
gemessen.

## Unabhängige Kontrolle aller 14 Hauptbedingungen

Auch der Zielkonflikt bleibt bestehen. **Alle 81 Prüfregeln erreichen
12 von 14 Kriterien.** Bei sinkendem Bedarf ist die Zeit im Zielbereich
sowohl bei festem als auch bei täglich geprüftem Profil kürzer. Dies
sind bei jeder Regel dieselben zwei verfehlten Kriterien.

Die zweite Berechnung im Skript nutzt die Tagesanteile aus TA‑01. Jeder
Anteil muss sich auf eine ganze Anzahl von Messungen zurückführen
lassen. Für jede Regel muss ein vollständiger Verlauf aus eigener
Rückkopplung zu allen fünf Entscheidungen passen. Stimmen mehrere
überein, müssen die Änderungen und Glukosezeiten identisch sein. Vor
der ersten abweichenden Änderung müssen auch die Tageszählungen
übereinstimmen. Fehlende Daten oder ein unpassender Verlauf beenden die
Prüfung. Bei den Zusatzkurven werden die Zeitbereiche direkt aus den
Sensormessungen gezählt.

| Dauerhafter Bedarf bei täglicher Prüfung | Minuten im Ziel | Minuten unter 70 | Minuten unter 54 | Änderungen |
|---|---:|---:|---:|---:|
| Anstieg | +82,19 bis +104,06 | −4,53 bis −3,44 | 0 | −3 bis −2 |
| Rückgang | −13,91 bis −8,91 | −25,94 bis −23,13 | −2,34 bis −0,78 | −5 bis −3 |

Alle Spannen umfassen die 81 Varianten. Zeitangaben sind mittlere
Differenzen je Sechstageverlauf, Änderungen sind Differenzen der Summen
aus 32 Verläufen. Gerechnet wird mit ganzen Fünf-Minuten-Schritten.
Die Spannen sind keine Konfidenzintervalle. Die Profile und die
Startwerte sind bei allen 81 Regeln dieselben. Für die kurzen Wechsel
und das zweite Glukosesignal wird die getrennte Gesamtprüfung benötigt.

## Vollständige Rückkopplung einschließlich kurzer Wechsel

[Regelzuordnung je Fall](assignments.csv.gz) · [Gruppensummen](groups.csv) ·
[Änderungen](comparisons.csv) · [14 Bedingungen](criteria.csv) ·
[Zusatzkurven](launches.csv) · [Prüfsummen](report.json)

**Der eintägige Anstieg führt bei jeder der 81 Regeln zu mehr
Profiländerungen.** Bei einem vorübergehenden Rückgang fallen weniger
Änderungen an. In beiden Richtungen verliert der erste Entwurf im
Mittel Sensorzeit im Ziel. Auch die niedrigen Zeiten nehmen ab oder
bleiben gleich. Die Zielzeitverluste sind beim eintägigen Rückgang
größer als beim dauerhaften Rückgang.

| Verlauf | Minuten im Ziel | Minuten unter 70 | Minuten unter 54 | Änderungen |
|---|---:|---:|---:|---:|
| Ein Tag höherer Bedarf | −11,88 bis −1,41 | −2,81 bis −0,16 | −0,63 bis 0 | +2 bis +3 |
| Ein Tag niedrigerer Bedarf | −59,53 bis −36,56 | −16,41 bis −14,38 | −2,50 bis −1,88 | −4 bis −2 |
| Konstant | −53,44 | −17,34 | −1,09 | −3 |

Die Zeitangaben betreffen **alle sechs Tage** mit täglicher Prüfung,
einschließlich des Wechseltags. Sie sagen nichts über die Verteilung
der Minuten am jeweiligen Folgetag. Dafür zeigt der
[Zeitvergleich der ursprünglichen Tagesregel](../TA24/README.md)
die Tagesfenster und die zeitliche Überlappung.

### Modellglukose und Rettungsereignisse

Die separat ausgewertete Zielzeit im Glukosemodell sinkt bei einem
Tag Minderbedarf um 47,66 bis 77,19 Minuten je Verlauf. Bei einem
Tag Mehrbedarf reicht die Spanne von −12,03 bis +5,63 Minuten.
Damit bleibt bei diesem kurzen Wechsel das Vorzeichen der
Modellzeit im Ziel von der Prüfregel abhängig, während die
Sensorzeit im Ziel bei jeder Variante verliert. Simulierte
Rettungsereignisse verändern sich bei kurzem Mehrbedarf um
−3 bis −1, bei kurzem Minderbedarf um −12 bis −10 pro 32 Verläufe.
Sie beeinflussen die weitere Glukoseentwicklung. Aus diesen
Zeitverschiebungen folgt keine klinische Sicherheitsbewertung.

### Prüfweg

Für 320 tägliche Ausgangsfälle beider Regler und alle 81 Regeln
wurden 25.920 Rückkopplungsfolgen aufgelöst. Die Zuordnung zu
vollständigen Simulationen kann Kurven mit denselben ausgeführten
Änderungen wiederverwenden. 270 Zuordnungen benötigen zehn
ergänzende Simulationskurven. Zwei zusätzliche Kontrollläufe
stimmen mit dem aus den übrigen Daten bestimmten Verlauf überein.
Die 12.960 Paare sind folglich keine unabhängigen neuen Probanden.

```bash
python3 -B Research/Study/rule_report.py
node Research/Study/sustained_audit.cjs --compare
```

Der Python-Bericht wurde aus dem Rechenordner erstellt, dort erneut
geprüft und allein aus den veröffentlichten Daten bytegenau bestätigt.
Die unabhängige Node-Prüfung bestätigt alle 1.134 Einzelbedingungen
und 1.944 Vergleiche der Gruppensummen für die dauerhaften Änderungen
und konstanten Bedarf. Die Summen bei festem Profil sind dabei
in allen 81 Vergleichen identisch. Für die Zählungen der kurzen
Wechsel ist der Python-Bericht maßgeblich.
