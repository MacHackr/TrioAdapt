# TA‑25b · Bleibt der zusätzliche Vorteil bei anderen Tagesregeln?

[Vorab festgelegte Rückfrage](../../Study/STABLE_BOUNDS.md) ·
[Tagesregeln und offene Fortsetzungen](../TA23/README.md) ·
[Dreiervergleich mit und ohne Nachlernen](../TA25/README.md)

Eine Gruppe kann bei verändertem Bedarf weniger Profiländerungen
als Trio aufweisen und diesen Vorsprung schon bei konstantem Bedarf
haben. Wir prüfen, wie sich diese Unterscheidung bei 81 nah
benachbarten Tagesregeln verhält. Gezählt werden modellierte
Änderungen über sechs Tage. Die Zahl der Prüftermine ist fest.
Die Wirkung veränderter Regeln auf die Glukose wird hier nicht
geschätzt.

## Leseschlüssel

| Bedingung | Wann ist sie für eine Regel gesichert? |
|---|---|
| Direkt | Der experimentelle Regler benötigt bei Mehr- **und** Minderbedarf weniger Änderungen als die Referenz. |
| Zusätzlich | In beiden Richtungen ist der Abstand zur Referenz günstiger als bei konstantem Bedarf. |
| Gemeinsam | Beide Bedingungen gelten für dieselbe Regel. |

Die ungünstigere Richtung zählt erst **nach** dem Summieren der
zugehörigen Einzelfälle. Bei den vorübergehenden Verläufen ändert
sich der Bedarf für einen Tag. Betrachtet werden weiterhin sechs
Tage. Mögliche Folgen einer abweichenden Entscheidung begrenzen
wir wie in TA‑23. Ein offener Fall ist weder Nachweis noch
Ausschluss eines Vorteils. Eine gesicherte Null erfüllt keine
der strikten Einsparbedingungen. Die 81 Regeln sind voneinander
abhängig.

## Reproduktion

```bash
export OPENBLAS_NUM_THREADS=1
python3 Research/Study/stable_report.py primary
python3 Research/Study/stable_report.py primary --reference logarithmic
python3 Research/Study/stable_report.py all
```

Der letzte Befehl setzt alle sieben Quelldatensätze mit acht
Gruppenvergleichen voraus. Alternativen für `primary` sind
`transfer`, `validation`, `coordination` und `offset`. Nur bei
`primary` dürfen zusätzlich `logarithmic` und `sigmoid` anstelle
von `trio` gewählt werden. Zum erstmaligen Schreiben eines
vollständigen Vergleichs `--write` anhängen. Vorhandene abweichende
Ergebnisse werden zurückgewiesen.

Der [Prüflauf](../../Study/stable_report.py) reproduziert TA‑23
aus den Messreihen und prüft die TA‑13-Eingänge unabhängig davon.
In jeder Version müssen die Einlaufgeschichte und die vorgesehenen
gemeinsamen Einflussgrößen stimmen. Zwischen den Verfahren sind
verschiedene Einlaufgeschichten erlaubt. Die Mengen der
Profil- und Startwertpaare sowie die äußeren Einflüsse müssen
übereinstimmen. Änderungen der Entscheidungen und Glukose sind
ausdrücklich zulässig.

- `groups` enthält beide Zeitfenster je Gruppe und Regel.
  `stable`, `up` und `down` beziehen sich jeweils auf den direkten
  Abstand zur Referenz. `up_extra` und `down_extra` ziehen den
  konstanten Abstand ab. `direct`, `extra` und `joint` sind die
  drei Bedingungen aus der Tabelle.
- `profiles` wiederholt diese Rechnung je Profil. Ein Startwert
  in TA‑11 steht jeweils für eine der beiden getrennten Startlagen.
- `summary` zählt gesicherte, offene und ausgeschlossene Erfolge.
  `exact_zero` ist Teil der Ausschlüsse. `unresolved_zero` zählt
  nicht entartete Intervalle, die null berühren oder enthalten.
  Die acht einzelnen Regelabweichungen und die Originalregel sind
  Teil des vollständigen Gitters.
- Die JSON-Datei dokumentiert Zuordnung, Umfang und Prüfsummen.
  Alle Zählungen der Regelvarianten betreffen dieselben
  ursprünglichen Modellversuche.

## Erster Entwurf und Trio in der Hauptgruppe

[Übersicht](primary-trio-summary.csv) · [Regeln](primary-trio-groups.csv) ·
[Profile](primary-trio-profiles.csv) · [Prüfsummen](primary-trio.json)

**Für jede der 81 Regeln ist der direkte Vorteil in beiden
dauerhaften Richtungen gesichert. Für keine der 81 Regeln ist
zugleich ein größerer Vorteil als bei konstantem Bedarf in
beiden Richtungen gesichert.** Bei 63 ist das ausgeschlossen.
Für 18 lässt es sich aus den ursprünglichen Verläufen nicht
entscheiden. Diese Grenze betrifft die ausgewerteten
Ausgangskurven. Eine zusätzliche Simulation könnte die offenen
Fälle klären.

| Dauerhafte Wechsel | Gesichert | Offen | Ausgeschlossen |
|---|---:|---:|---:|
| Direkt | 81 | 0 | 0 |
| Zusätzlich | 0 | 18 | 63 |
| Gemeinsam | 0 | 18 | 63 |

Für die acht Regeln mit nur einer verschobenen Grenze ist
der zusätzliche Vorteil in beiden Richtungen jeweils
ausgeschlossen. Bei fünf steht der ungünstigere Zusatzabstand
exakt bei null. Die ursprüngliche Regel ergibt beim direkten
Vergleich −3 und zusätzlich null. Der gemeinsame Abstand ist
daher null.

Bei den beiden 24-Stunden-Wechseln ist bereits der direkte
Vorteil in beiden Richtungen für alle 81 Regeln ausgeschlossen.
Die ungünstigere Richtung liegt je nach Regel und Fortsetzung
um eine bis drei Änderungen über Trio, um vier bis sechs
über dem jeweiligen konstanten Abstand. Pro Richtung gibt es
32 Paare.

## Kombination bei 201–208

[Übersicht](validation-trio-summary.csv) · [Regeln](validation-trio-groups.csv) ·
[Profile](validation-trio-profiles.csv) · [Prüfsummen](validation-trio.json)

Für die **Kombination aus TA‑04** ist in der ursprünglichen
Regel der ungünstigere direkte Unterschied null. Der zusätzliche
Unterschied beträgt −1. Diese Verbesserung allein bedeutet
keine direkte Einsparung in beiden Richtungen.

| Wechsel | Direkt gesichert | Zusätzlich gesichert | Gemeinsam gesichert |
|---|---:|---:|---:|
| Dauerhaft | 27 | 63 | 27 |
| Ein Tag | 0 | 54 | 0 |

Jeweils 81 Regeln mit acht Paaren pro Richtung. Hier sind sämtliche
übrigen Fälle ausgeschlossen. Nur eine der acht einzelnen
Grenzverschiebungen erreicht für die dauerhaften Wechsel beide
Bedingungen. Bei den vorübergehenden Wechseln ist der ungünstigere
direkte Unterschied bei allen Regeln exakt null. Es reicht
also nicht, nur den zusätzlichen Unterschied zu untersuchen.

## Regler mit Gedächtnis bei 301–308

[Übersicht](coordination-trio-summary.csv) · [Regeln](coordination-trio-groups.csv) ·
[Profile](coordination-trio-profiles.csv) · [Prüfsummen](coordination-trio.json)

Der ungünstigere direkte Unterschied der beiden dauerhaften
Richtungen liegt in der Ausgangsregel bei −1 Änderung. Bei
konstantem Bedarf sind es −2. Damit beträgt der zusätzliche
Unterschied **+1**. Die beiden direkten Einsparungen sind hier
keine Verstärkung des Vorteils aus konstanten Verhältnissen.

Über die 81 Regeln ist der direkte Vorteil in beiden dauerhaften
Richtungen 72-mal gesichert und neunmal offen. Die **zusätzliche
Bedingung ist 81-mal ausgeschlossen**, mit einer ungünstigeren
Richtung zwischen +1 und +4. Der gemeinsame Vorteil ist deshalb
auch dort ausgeschlossen, wo der direkte noch offen ist.

Für die zwei 24-Stunden-Wechsel gibt es 18 direkte Vorteile in
beiden Richtungen. Auch hier liegen die Grenzen für die zusätzliche
Bedingung stets über null. Keine der acht einfachen Verschiebungen
und keine der übrigen Regeln erfüllt beide Bedingungen zugleich.

## Weder direkt noch nach Abzug der konstanten Vergleichsfälle

[Übersicht](offset-trio-summary.csv) · [Regeln](offset-trio-groups.csv) ·
[Profile](offset-trio-profiles.csv) · [Prüfsummen](offset-trio.json)

Für beide Startlagen lässt sich die gemeinsame Einsparung
bei den dauerhaften Änderungen mit allen 81 Tagesregeln
ausschließen. In der jeweils ungünstigeren Richtung bleibt
die direkte Differenz genau null. Beim um 15 % zu niedrigen
Start liegt der Abstand des Wechselfilters zum Original mit der
ursprünglichen Regel im konstanten Fall bei −1 Änderung. Für
den Rückgang bedeutet die Differenz nach Abzug dieses Vorteils
**+1**, beim hohen Start **0**.

Beim hohen Start gibt es in 54 von 81 Regeln einen exakten
Gleichstand auch beim zusätzlichen Maß. Beim niedrigen Start
erlauben die Grenzen in 27 Regeln noch einen Gleichstand.
Selbst diese günstigsten Fortsetzungen reichen nicht für eine
strikte Einsparung in beiden Richtungen. Die kurzen Störungen
zeigen in beiden Startlagen direkt mindestens eine zusätzliche
Änderung in der ungünstigeren Richtung.

## Zweites Modell · Keine der 81 Regeln spart in beiden Richtungen

[Übersicht](transfer-trio-summary.csv) · [Regeln](transfer-trio-groups.csv) ·
[Profile](transfer-trio-profiles.csv) · [Prüfsummen](transfer-trio.json)

Bei der ursprünglichen Tagesregel sind es bei konstantem Bedarf neun
Änderungen in beiden Armen. Bei anhaltendem Anstieg spart der erste
Entwurf zwei, bei Rückgang braucht er drei mehr. Auch bei den
beiden kurzen Änderungen sind es jeweils drei mehr.

Die Tabelle zeigt den Unterschied zum Original in der jeweils
ungünstigeren Richtung über 16 Fälle. Die Grenzen umschließen
alle 81 Regeln einschließlich der unbestimmten Fortsetzungen.

| Dauer | Direkt | Nach Abzug der konstanten Differenz | Ungünstigerer der beiden Werte |
|---|---:|---:|---:|
| Anhaltend | +3 bis +4 | +1 bis +6 | +3 bis +6 |
| Ein Tag | +1 bis +4 | +1 bis +4 | +2 bis +4 |

Selbst der günstigste noch offene Verlauf erlaubt bei keiner
Regel eine gemeinsame Ersparnis. Das gilt auch bei Abzug der
Änderungen, die bereits bei konstantem Bedarf eingetreten wären.
Die Aussage ist auf diese Regelumgebung beschränkt.

## Logarithmische Option · Die Einsparung bleibt unter dem stabilen Vergleich

[Übersicht](primary-logarithmic-summary.csv) · [Regeln](primary-logarithmic-groups.csv) ·
[Profile](primary-logarithmic-profiles.csv) · [Prüfsummen](primary-logarithmic.json)

Mit der ursprünglichen Tagesregel sind es bei dauerhaftem
Anstieg eine, bei Rückgang vier Änderungen weniger als bei Trio.
Bei gleichbleibendem Bedarf beträgt die Einsparung ebenfalls
vier. In der ungünstigeren der beiden Richtungen fehlen somit
drei Änderungen, um überhaupt dieselbe Differenz wie ohne
Wechsel zu erreichen.

Unter den 81 Varianten ist eine direkte Einsparung in beiden
Richtungen 27-mal gesichert, 27-mal offen und 27-mal ausgeschlossen.
Ein größerer Abstand als bei konstantem Bedarf ist in beiden
Richtungen zusammen 81-mal ausgeschlossen. Die engste Untergrenze
für die ungünstigere Zusatzdifferenz liegt bei +1. Beim eintägigen
Wechsel liegt sie bei +5. Negative Werte wären für eine zusätzliche
Einsparung erforderlich.

## Sigmoidale Option · Keine gemeinsame Einsparung in beiden Richtungen

[Übersicht](primary-sigmoid-summary.csv) · [Regeln](primary-sigmoid-groups.csv) ·
[Profile](primary-sigmoid-profiles.csv) · [Prüfsummen](primary-sigmoid.json)

Über alle 81 Regeln ist eine direkte Einsparung in beiden
Richtungen ausgeschlossen. Bei konstantem Bedarf spart der erste
Entwurf stets vier Änderungen. Beim dauerhaften Anstieg entsteht
mindestens eine zusätzliche Änderung. Für die ungünstigere der
beiden Richtungen ergibt das eine Differenz gegenüber dem stabilen
Vergleich zwischen +5 und +7. Bei eintägigen Wechseln liegt sie
zwischen +5 und +6.

Auch bei den dynamischen Optionen sind die Ausgangsbedingungen
identisch. Die neuen Vergleichszeilen ändern daher die Referenz,
vergrößern jedoch nicht die Zahl der geprüften virtuellen Profile.
