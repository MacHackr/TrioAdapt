# TA‑17 · Was setzt der virtuelle Regelkreis tatsächlich um?

Die Geschwindigkeit des internen Faktors reicht für eine Beurteilung
der Regelung nicht aus. Ein Gegenbeispiel liefert der Wechselfilter
bei dauerhaft steigendem Bedarf. Der Faktor überschreitet die Schwelle
am ersten Tag in **2 von 32** Fällen. Die im Modell verbuchte
Tagesmenge steigt im selben Zeitraum in **30 von 32** Fällen um
mindestens 12,5 %. Bei nur einem Fall treffen beide Aussagen zu.

Noch deutlicher wird der Unterschied im Gegenversuch mit festem
Bedarfsfaktor. Selbst dieser Regler reagiert über die
Glukoseprognose. Die Tagesmenge verändert sich in der erwarteten
Richtung um mindestens 12,5 % bei 19 von 32 Anstiegen und 27 von
32 Abfällen. Das ist keine Messung des persönlichen Bedarfs und
keine Aussage über die angemessene Höhe einer Abgabe.

[Vorab festgelegter Zusatzvergleich](../../Study/ACTUATION.md) ·
[Nachrechnung und Spalten](../../Study/ACTUATION_RUN.md) ·
[Gegenproben mit identischen Reizen](../TA13/README.md) ·
[Grenzen des Faktors](../TA16/README.md)

## Die ersten 24 Stunden

Acht simglucose-Profile mit jeweils vier Startwerten. Festes Profil.
Jede Messung vergleicht **dasselbe** Verfahren in zwei Welten,
einmal mit dauerhafter Störung um 25 %, einmal ohne. Bei einer
Störung über nur einen Tag ist der erste Tag identisch und wird
hier nicht nochmals gezählt.

| Verfahren | Wechsel | Faktor | Tagesmenge | Beides | CGM-Abstand | Mittlere Tagesdifferenz |
|---|---|---:|---:|---:|---:|---:|
| Lernen aus | Anstieg | 0 | 19 | 0 | 0 | +13,73 % |
| Erster Entwurf | Anstieg | 29 | 30 | 28 | 5 | +18,47 % |
| Wechselfilter | Anstieg | 2 | 30 | 1 | 0 | +16,57 % |
| Lernen aus | Abfall | 0 | 27 | 0 | 0 | −16,18 % |
| Erster Entwurf | Abfall | 31 | 31 | 31 | 0 | −19,05 % |
| Wechselfilter | Abfall | 23 | 30 | 21 | 3 | −19,35 % |

Alle Zählungen haben den Nenner 32. Die drei Tests beantworten
unterschiedliche Fragen.

- **Faktor** zählt einen Ausschlag um mindestens die Hälfte des
  Wechsels relativ zum zeitgleichen ungestörten Faktor in mindestens
  80 % eines vollständigen Sechsstundenfensters. Hier sind es beim
  ersten Entwurf 29 Anstiege. Mit dem eigenen Vortagsmedian aus
  TA‑01 und TA‑16 sind es 28.
- **Tagesmenge** zählt eine relative Differenz von mindestens
  12,5 % in Richtung des Wechsels. Die gesamte Quittung der
  virtuellen Pumpe fließt ein. Bei den sechs gezeigten Reihen
  kommt die Differenz am ersten Tag aus der laufenden Rate.
- **CGM-Abstand** verlangt nach der TA‑13-Regel spätestens nach
  24 Stunden einen bis zum Beobachtungsende anhaltend kleinen
  Abstand der Sensorverläufe. In jedem folgenden vollständigen
  Sechsstundenfenster müssen mindestens 80 % der paarigen Werte
  höchstens 10 mg/dl auseinanderliegen. Diese Aussage erfordert
  Rückschau. Sie ersetzt weder Zielzeit noch Tiefzeiten.

Beim Anstieg liegen die 29 Fälle mit Mengenreaktion ohne
Faktortreffer des Wechselfilters über alle acht Profile verteilt.
Die Tagesdifferenz ist über den gesamten Zeitraum nicht unbedingt
stabil. Nach einem ersten Treffer verfehlen bei diesem Verfahren
vier von 32 Anstiegen die Mengenschwelle später erneut. Am
Beobachtungsende bleibt sie bei drei Fällen verfehlt.

## Einen Tag nach einem vorübergehenden Abfall

Bei gleichem Wechselfilter liegt die Tagesmenge in 30 von 32
Fällen bereits wieder innerhalb von ±10 % der stabilen Welt. Nur
28 der 30 hatten zuvor einen Treffer bei der Menge. Die
Faktornähe tritt bei 12 von 32 Fällen innerhalb der ersten
24 Stunden nach Pulsende ein. Nur 11 von 32 erfüllen bis dahin
den dauerhaft kleinen Sensorabstand.

Auch in absoluten Größen bleibt ein Unterschied. Über diese
32 Tage mit je 288 Messungen erreichen 8.379 von 9.216
Sensorwerten den Zielbereich, gegenüber 8.917 in der stabilen
Gegenwelt. Unter 70 mg/dl liegen 48 gegenüber 16 Werten.
Eine ähnliche Tagesmenge kann folglich mit einer anderen
Glukoseverteilung einhergehen. Eine direkte Angabe zur
manuellen Nachjustierung ist bei festem Profil nicht möglich.

## Quellen

[Erste Tageswerte und Zeitverlauf](Analysis/primary-controllers-daily.csv) ·
[Gemeinsame Fälle](Analysis/primary-controllers-summary.csv) ·
[Einzelprofile](Analysis/primary-controllers-profiles.csv) ·
[Gepaarte Häufigkeitsdifferenzen](Analysis/primary-controllers-effects.csv) ·
[Beiträge der drei Komponenten](Analysis/primary-controllers-contributions.csv) ·
[Gekürzte Differenzen](Measurements/primary-controllers.csv)

Der Zusatzvergleich ist explorativ. Ergebnisse früherer Studien
waren vor Festlegung bekannt. Die unabhängige Kontrollrechnung
der Hauptgruppe bestätigte die 528 Berichtszeilen aus 960
Quellverläufen mit festem Profil und 4.608 gepaarten Tageswerten.
Dies sind wiederverwendete synthetische Verläufe. Vergleiche mit
dem unveränderten Trio erfordern die jeweiligen vollständigen
Originalgruppen.

## Wie weit trägt der Befund?

Die folgende Gegenprobe verwendet den Wechselfilter ohne
Mahlzeitengedächtnis. In jeder Zelle steht der Anteil der Fälle
mit entsprechendem Ausschlag innerhalb des ersten Tages bei
dauerhaftem Wechsel. Angegeben sind Zähler und Nenner.

| Gruppe | Anstieg · Faktor | Anstieg · Menge | Abfall · Faktor | Abfall · Menge |
|---|---:|---:|---:|---:|
| [simglucose](Analysis/primary-controllers-summary.csv) | 2/32 | 30/32 | 23/32 | 30/32 |
| [Hovorka I](Analysis/transfer-controllers-summary.csv) | 7/16 | 16/16 | 15/16 | 13/16 |
| [Hovorka II](Analysis/validation-controllers-summary.csv) | 4/8 | 8/8 | 8/8 | 7/8 |
| [Hovorka III](Analysis/coordination-controllers-summary.csv) | 3/8 | 8/8 | 7/8 | 6/8 |
| [Abweichende Startprofile](Analysis/offset-controllers-summary.csv) | 5/8 | 8/8 | 6/8 | 7/8 |

Bei Anstieg reagiert die Tagesmenge in allen fünf Gruppen
häufiger als der Faktor. In keiner Gruppe erfüllt ein Fall
dieses Verfahrens bei Anstieg schon binnen 24 Stunden das
rückblickende Dauerkriterium für den Sensorabstand. Bei Abfall
tritt in drei Hovorka-Gruppen das umgekehrte Verhältnis der
beiden Ausschläge auf. Die Startfehler umfassen vier Profile
mit je zwei Zuständen, keine acht unabhängigen Profile.

**Ein gegenläufiger Beitrag ändert die Einordnung.** Bei Profil
404, Start 9302, Abfall, festem Profil und Verfahren
`memory` liegt die Änderung aus der laufenden Rate allein bei
−13,29 Prozentpunkten, relativ zur ungestörten Tagesmenge.
Der Mahlzeitenanteil trägt +1,23 Punkte bei. Die Mikrokomponente
bleibt unverändert. Damit beträgt die Tagesdifferenz −12,06 %.
Der Grenzwert −12,5 % ist verfehlt, obwohl die Rate für sich
genommen darüber hinausging. Direkt prüfbar an den gekürzten
[Werten des ersten Tages](Measurements/offset-controllers.csv)
mit `(−260 + 0 + 24) / 1957`. Das ist eine Zerlegung der
gebuchten Werte. Sie schätzt keinen isolierten kausalen Effekt
einer einzelnen Komponente auf die Glukose.

Über alle fünf Gruppen sind 2.080 Kurven mit festem Profil,
9.984 gepaarte Tageswerte und fünf Tabellen pro Gruppe
gesichert. Die unabhängige Berechnung aus den Rohwerten und
den gekürzten Differenzen ist in
[ACTUATION_RUN.md](../../Study/ACTUATION_RUN.md) beschrieben.

## Vergleich mit dem unveränderten Trio 1.1.0

**Trio reagiert auf Mehrbedarf auch ohne großen Ausschlag im
internen Faktor.** In 19 von 32 Fällen verändert sich die
Tagesmenge in die erwartete Richtung um mindestens 12,5 %,
während der Faktor die oben beschriebene Bedingung verfehlt.
Beim ersten Entwurf kommt das in zwei Fällen vor.

| Erste 24 Stunden · je 32 | Faktor | Tagesmenge | Beides | CGM-Abstand | Mittlere Tagesdifferenz |
|---|---:|---:|---:|---:|---:|
| Anstieg · Trio | 7 | 26 | 7 | 0 | +16,54 % |
| Anstieg · erster Entwurf | 29 | 30 | 28 | 5 | +18,47 % |
| Abfall · Trio | 16 | 29 | 15 | 0 | −18,56 % |
| Abfall · erster Entwurf | 31 | 31 | 31 | 0 | −19,05 % |

Die Differenz zwischen den Reglern schrumpft beim Anstieg von
22 Fällen für den Faktor auf vier für die Tagesmenge. Beim
Abfall sind es 15 und zwei. Der Effekt auf die modellierte
Abgabe relativ zum jeweils eigenen stabilen Verlauf sagt wenig
darüber aus, wie rasch die Sensorkurven wieder zusammenkommen.
Bei Abfall erreicht kein Fall eines der beiden Regler innerhalb
eines Tages das Dauerkriterium für den CGM-Abstand.

Die [ursprüngliche Auswertung](../TA01/README.md) mit dem eigenen
Vortagswert bleibt bestehen. Sie beantwortet eine andere Frage.
[Zeitgleiche Paarmessungen](Measurements/primary-trio.csv) ·
[Zusammenfassung](Analysis/primary-trio-summary.csv) ·
[Beitragszerlegung](Analysis/primary-trio-contributions.csv)

## Gruppe 301–308 · Gleiche Tagesreaktion trotz unterschiedlicher Signale

Beim dauerhaften Anstieg erreichen am ersten Tag beide Systeme
in **allen acht Fällen** die Schwelle für die virtuelle Tagesmenge.
Das interne Signal gegenüber dem jeweils eigenen zeitgleichen
stabilen Modell erreicht bei Trio in nur zwei Fällen die Schwelle.
Die sechs anderen Fälle zeigen, wie stark die Aussage zur
Anpassungsgeschwindigkeit von der Wahl der Messgröße abhängt.

| Erste 24 Stunden · je acht | Faktor | Tagesmenge | Beides | CGM-Abstand | Mittlere Tagesdifferenz |
|---|---:|---:|---:|---:|---:|
| Anstieg · Trio | 2 | 8 | 2 | 0 | +19,41 % |
| Anstieg · Gedächtnis | 8 | 8 | 8 | 0 | +21,75 % |
| Abfall · Trio | 3 | 4 | 2 | 0 | −15,68 % |
| Abfall · Gedächtnis | 8 | 8 | 8 | 0 | −20,40 % |

Nach Ende des eintägigen Anstiegs beträgt die mittlere Abweichung
der virtuellen Tagesmenge am zweiten Tag 0,00 % beim Gedächtnis
und +0,06 % bei Trio, nach eintägigem Abfall −0,30 % und +1,56 %.
Diese relativen Größen aus dem Modell erlauben keine Ableitung
einer realen Dosis. Hier dient der zeitgleiche stabile Zwilling
als Bezug. Die [Vortagsmetrik](../TA16/README.md) kann deshalb
zu anderen Trefferzahlen führen.

[Paarmessungen](Measurements/coordination-trio.csv) ·
[Zusammenfassung](Analysis/coordination-trio-summary.csv) ·
[Beiträge](Analysis/coordination-trio-contributions.csv)

## Kombination und Trio auf 201–208

Beim dauerhaften Anstieg erreichen beide Verfahren die Schwelle
der virtuellen Tagesmenge in **allen acht** Fällen am ersten Tag.
Bei Trio gelten vier dieser Fälle trotz ausbleibender
Faktorreaktion. Beim Rückgang ändert sich bei fünf Profilen die
virtuelle Tagesmenge ausreichend, ohne dass der Faktor in derselben
Frist reagiert. Bezugsgröße ist jeweils die zeitgleiche stabile
Gegenprobe desselben Reglers, bei festem Profil.

| Erste 24 Stunden · je acht | Faktor | Tagesmenge | Beides | CGM-Abstand | Mittlere Tagesdifferenz |
|---|---:|---:|---:|---:|---:|
| Anstieg · Trio | 4 | 8 | 4 | 0 | +21,42 % |
| Anstieg · Kombination | 8 | 8 | 8 | 0 | +22,17 % |
| Abfall · Trio | 2 | 6 | 1 | 0 | −15,39 % |
| Abfall · Kombination | 8 | 7 | 7 | 0 | −19,21 % |

Am Tag nach einem kurzen Anstieg liegen die mittleren
Abweichungen der Tagesmenge bei −1,31 % (Trio) und −0,47 %
(Kombination), nach einem kurzen Rückgang bei +0,04 % und
−0,26 %. Ein kleiner mittlerer Unterschied der Menge schließt
eine andere zeitliche Verteilung und Unterschiede der
[Glukosezeiten](../TA04/README.md) nicht aus.

[Paarmessungen](Measurements/validation-trio.csv) ·
[Zusammenfassung](Analysis/validation-trio-summary.csv) ·
[Beiträge](Analysis/validation-trio-contributions.csv)

## TA‑11 · Frühzeitige Reaktion trotz unauffälligem Faktor

Bei unveränderten Profileinstellungen vergleichen wir jedes
Verfahren mit seinem eigenen Verlauf ohne Störung. Dieser
Faktorvergleich zur selben Zeit ist vom
[Vortagsvergleich](../TA16/README.md) zu unterscheiden.

| Fall | Faktorsignal bis 24 h | Relative Änderung der Tagesmenge ab 12,5 % | Nur Mengenreaktion |
|---|---:|---:|---:|
| Anstieg · Wechselfilter | 5 / 8 | 8 / 8 | 3 / 8 |
| Anstieg · Trio | 1 / 8 | 7 / 8 | 6 / 8 |
| Rückgang · Wechselfilter | 6 / 8 | 7 / 8 | 1 / 8 |
| Rückgang · Trio | 3 / 8 | 6 / 8 | 3 / 8 |

Vier Modelle mit je zwei Startabweichungen. In der Bewegung der
virtuellen Tagesmenge liegt nur **ein Fall** zwischen den
Verfahren, in der Faktorreaktion sind es vier bzw. drei.
Beim dauerhaften Rückgang beträgt die Abweichung der
Tagesmenge vom ungestörten Vergleich am ersten Tag im Mittel
−17,72 % mit Wechselfilter und −17,68 % mit Trio. Nach einem
eintägigen Rückgang sind es am zweiten Tag −2,32 % und −0,28 %.
Diese relativen Größen beschreiben die Simulation.

[Messungen](Measurements/offset-trio.csv) ·
[Vergleiche](Analysis/offset-trio-summary.csv) ·
[Beiträge](Analysis/offset-trio-contributions.csv)

## Zweites Modell · Gleiche Reaktion der Tagesmenge trotz unterschiedlicher Faktoren

Je 16 feste Verläufe. Entscheidend ist hier der Unterschied gegenüber dem
ungestörten Zwilling im selben Zeitraum. Der Bezugspunkt für den Faktor
weicht deshalb vom Wert vor der Störung in [TA‑16](../TA16/README.md) ab.

| Erste 24 Stunden | Faktor reagiert | Tagesmenge reagiert | Nur Tagesmenge |
|---|---:|---:|---:|
| Anstieg · erster Entwurf | 16 | 16 | 0 |
| Anstieg · Trio | 10 | 16 | 6 |
| Rückgang · erster Entwurf | 16 | 13 | 0 |
| Rückgang · Trio | 5 | 10 | 7 |

Beim Anstieg wächst die simulierte Tagesmenge im Mittel um 20,98 %
bzw. 20,26 %. Beide Regler erreichen die 12,5-Prozent-Schwelle in
allen 16 Fällen. Bei Rückgang liegt der Mittelwert bei −16,05 %
und −14,49 %. Hier trennen die Verfahren elf Faktortreffer, aber
nur drei Reaktionen der Tagesmenge. Keine Aussage über Geräteabgaben.

[Messungen](Measurements/transfer-trio.csv) ·
[Vergleiche](Analysis/transfer-trio-summary.csv) ·
[Beiträge](Analysis/transfer-trio-contributions.csv)

## Dynamische Varianten · Auch bei ausbleibendem Faktortreffer verändert sich die Menge

Die erste Tagesmenge der sigmoidalen Option weicht in 26 von
32 Anstiegen und 29 von 32 Rückgängen um mindestens 12,5 %
in der vorgegebenen Richtung von ihrer eigenen stabilen Kontrolle
ab. Ihr interner Faktor erfüllt währenddessen **in keinem Fall**
das Kriterium relativ zum stabilen Zwilling. Dieser Vergleich ist
von der Messung relativ zum Vorwert in TA‑01 zu unterscheiden.

| Erste 24 Stunden, festes Profil | Faktor | Tagesmenge | Beides | Mittlere Mengenänderung |
|---|---:|---:|---:|---:|
| Anstieg · erster Entwurf | 29 | 30 | 28 | +18,47 % |
| Anstieg · logarithmisch | 3 | 25 | 3 | +16,52 % |
| Anstieg · sigmoidal | 0 | 26 | 0 | +16,54 % |
| Rückgang · erster Entwurf | 31 | 31 | 31 | −19,05 % |
| Rückgang · logarithmisch | 4 | 29 | 2 | −18,14 % |
| Rückgang · sigmoidal | 0 | 29 | 0 | −18,33 % |

Nach einem eintägigen Anstieg liegt die virtuelle Menge am Folgetag
beim ersten Entwurf im Mittel 2,33 % über der stabilen Gegenrechnung.
Bei den dynamischen Optionen sind es 0,19 % und 0,10 %. Nach einem
eintägigen Rückgang bleiben −2,45 % gegenüber −0,11 % und −0,09 %.

[Quittungen](Measurements/primary-dynamic.csv) ·
[Erster Tag](Analysis/primary-dynamic-summary.csv) ·
[Alle Tage](Analysis/primary-dynamic-daily.csv)
