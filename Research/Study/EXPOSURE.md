# Wie verteilen sich die niedrigen Messwerte?

Diese **nachträgliche Aufschlüsselung** nutzt nur Messgrößen,
die bereits im ursprünglichen [Auswertungsprogramm](metrics.py)
vorliegen. Anlass ist die Beobachtung auf [TA‑04](../Results/TA04/README.md),
dass die simulierten Rettungen trotz kürzerer Zeit unter 70
zunehmen können. Alle Glukosezeiten, Entscheidungsregeln und
früheren Beurteilungen bleiben unverändert. Kein weiteres
Optimierungsziel, keine nachträgliche Wahl eines Reglers und
keine Interpretation der Dauer als klinisches Ereignis.

## Welche Vergleiche?

| Gruppe | Linke Seite | Rechte Seite | Paare |
|---|---|---|---:|
| TA‑01 Hauptgruppe | erster Entwurf | Trio | 320 |
| TA‑01 Störungen | erster Entwurf | Trio | 256 |
| TA‑01 andere Prüfregeln | erster Entwurf | Trio | 64 |
| TA‑01 Modellannahmen | erster Entwurf | Trio | 96 |
| TA‑02 Hauptgruppe | erster Entwurf | logarithmische bzw. sigmoidale Option | 2 × 320 |
| TA‑03 Übertragung | erster Entwurf | Trio | 160 |
| TA‑04 Profile 201–208 | Kombination | Trio | 80 |
| TA‑05 längere Abstände | Kombination | Trio, beide mit zwei Terminen | 40 |
| TA‑07 Profile 301–308 | Gedächtnis | Trio | 80 |
| TA‑11 Profile 401–404 | Zustandsfilter | Trio | 80 |

Alle 1.816 Paare werden **getrennt** nach Gruppe, Regler, Szenario,
Prüfregel und Modelloption ausgewiesen. Bei TA‑11 werden zusätzlich
die beiden Ausgangsprofile getrennt. Es werden identische äußere
Signale sowie die gleiche Zahl beobachteter Zeitpunkte verlangt.
Bei TA‑02 wiederholen sich die linken Verläufe der Hauptgruppe.
Auch andere Gruppen verwenden teilweise dieselben virtuellen
Profile und Eingaben. Die Summe ist keine Stichprobengröße.

## Zählweise

Ein beobachteter Sensortakt entspricht fünf Minuten. Unter 70
schließt unter 54 ein. Gezählt wird **streng kleiner** als die
Grenze in mg/dl. Eine Folge von mindestens drei unmittelbar
aufeinanderfolgenden niedrigen Werten ergibt einen Abschnitt
ab 15 Minuten. Jeder längere ununterbrochene Abschnitt zählt
weiter genau einmal. Eine Lücke beendet die Folge, eine Tagesgrenze
nicht. Bei den Minuten, beim längsten Abschnitt unter 70 und
in der iPhone-Navigation zählen auch Folgen mit nur ein oder
zwei Werten. Zwei kurze Folgen unter 54 können zum selben
langen Abschnitt unter 70 gehören.

Für jedes Paar werden die Zahl der niedrigen Minuten und Abschnitte
je Schwelle, der längste Abschnitt unter 70, die gesamte Zielzeit,
die Änderungen und die simulierten Rettungen verglichen. Berichtet
werden pro Gruppe beide Summen, die Zahl der Fälle mit einer Abnahme,
Gleichstand oder Zunahme und die folgenden Überschneidungen.

- Kürzere Zeit unter 70 bei gleichzeitig mehr Abschnitten ab
  15 Minuten unter 70, längerem längsten Abschnitt, mehr Rettungen
  oder mindestens einer dieser drei Veränderungen.
- Gleiche Zeit unter 70 bei mindestens einer dieser Veränderungen.
- Kürzere Zeit unter 54 bei gleichzeitig mehr Abschnitten unter 54.
- Weniger Einstellungen geändert bei mindestens gleicher Zielzeit
  und keiner Zunahme beider niedrigen Zeitanteile. Davon diejenigen
  mit mehr Abschnitten unter 70 oder 54, längerem längsten
  Abschnitt unter 70 oder mehr Rettungen.
- Ergänzend die Minuten unter 70 im Modellplasma und Fälle mit
  kürzerer niedriger Sensorzeit, aber längerer niedriger Plasmazeit.

Fallüberschneidungen werden direkt auf ganzzahligen Taktzählungen
bestimmt. Ein Fall kann mehrere Gründe haben und wird in einer
Vereinigung nur einmal gezählt. Rettungen sind Teil der
[Simulation](../PROTOCOL.md) und verändern den weiteren Verlauf.
Die Tabelle beschreibt gemeinsame Beobachtungen. Sie identifiziert
weder eine Ursache noch die ohne Rettung eingetretenen Werte.

## Nachvollziehen

```sh
python3 Research/Study/exposure.py primary --write
python3 Research/Study/exposure.py primary
python3 Research/Study/exposure.py primary --reference sigmoid
# Wenn alle 11 Vergleichsgruppen vorliegen
python3 Research/Study/exposure.py all
```

Der letzte Aufruf verlangt alle vollständigen Tabellen und die
Prüfsummen unter `Research/Results/Exposure/`. Kein Rohcache
oder Zugriff auf ein Gerät ist nötig. Eine fehlende vollständige
Tabelle wird nie durch den aktuellen Zwischenstand ersetzt.

## Wenn Sensor und Modell voneinander abweichen

Die zweite Ansicht stellt zwei Signale aus **demselben** virtuellen
Regelkreis gegenüber. Der Regler sieht nur erlaubte Beobachtungen
einschließlich der simulierten Sensormessung. Alle Angaben zum
inneren Zustand des Modells werden **nach Abschluss** eines
synthetischen Versuchs ausgewertet. Das sind keine Blutmessungen.
Die Kategorisierung verwendet den Wert `plasma` am Anfang eines
Takts, nicht den tiefsten Wert innerhalb der folgenden fünf Minuten.

Für jede Schwelle werden die 1.728 ausgewerteten Takte in sechs
disjunkte Kategorien aufgeteilt. Die Tabelle gibt Minuten an.

| Spalte | In diesem Takt unter der Grenze |
|---|---|
| `both` | Sensor und Modellplasma |
| `sensor_only` | Sensor, Modellplasma an oder über der Grenze |
| `model_only` | Modellplasma, Sensor an oder über der Grenze |
| `missing_low` | Modellplasma, Sensorwert fehlt |
| `missing_other` | Modellplasma an oder über der Grenze, Sensorwert fehlt |
| `neither` | Beide an oder über der Grenze |

Die Summe jeder Zeile beträgt 8.640 Minuten. Bei fehlenden
Sensorwerten zählen die beiden Lückenkategorien nur für die
Modellauswertung. Diese Unterteilung bestimmt **keine** Ursache
für die Abweichung. Sensorverzögerung, Störungen und die Modellwahl
beeinflussen beide Verläufe.

### Anzeigeprojektion und Nachrechnung

`app_plasma.py` ergänzt die bestehenden synthetischen
Referenzpakete um getrennte, kompakte Bereichswechsel in
`Trio/Resources/TrioAdaptPlasma`. Das Originalpaket bleibt byteweise
unverändert. Zu jedem Fall sind nur der bekannte SHA-256-Wert des
Rohverlaufs und die Wechsel gespeichert. Jedes Paar aus Takt und
neuem Bereich gilt bis zum nächsten Wechsel. Der erste Eintrag
gehört zu Takt 0 der Auswertung. Codes 0 bis 3 stehen für
unter 54, mindestens 54 und unter 70, 70 bis 180 einschließlich
sowie über 180 mg/dl. Die Einordnung geschieht vor jeder Rundung.
Weder der Einlauf noch Stoffwechselparameter oder Abgaben stehen
in diesen Ergänzungen.

```sh
# Nach Freigabe der Glukosetabellen und der zugehörigen Sensorpakete
python3 Research/Study/app_plasma.py validation --write
# Prüfung anhand von Messdatei, Prüfsummen und vorhandenen Paketen
python3 Research/Study/app_plasma.py validation
# Vollständige Rekonstruktion aus den historischen Verlaufsdateien
python3 Research/Study/app_plasma.py validation --raw
# Am Ende alle sieben Gruppen ohne Rohcache prüfen
python3 Research/Study/app_plasma.py all
```

Der vollständige Abgleich erfordert 96 Paare von Anzeigedateien
und 1.016 Verläufe in den Gruppen `primary`, `stress`, `transfer`,
`validation`, `cadence`, `coordination` und `offset`. Die
Prüfung ohne Rohcache bestätigt Dateizusammenhang, Bereiche,
Beobachtungszeiten und Überlappungen anhand der veröffentlichten
Zeitreihen. Erst mit `--raw` wird jeder einzelne Wechsel nochmals
direkt aus den ungerundeten Modellwerten bestimmt.

### Prüfung derselben Anzeige im Swift-Modul

```sh
TRIOADAPT_COMPLETE_LOWS=1 Research/swift.sh test -c release --filter LowArchiveTests
```

Der strenge Lauf verlangt alle 1.016 erwarteten Sensorverläufe
und 96 Paare von Projektdateien. Er vergleicht Häufigkeiten,
die längste Dauer unter 70, beide niedrigen Zeiten, die Zeit im
Modellzielbereich und die sechs getrennten Kategorien für beide
Grenzen mit den extern berechneten Werten. Ohne die Variable
können vollständige Einzelgruppen vorab geprüft werden. Der
[Weg zum Einzelfall](../BENCH.md#zeitlich-versetzte-niedrige-werte-im-einzelfall)
verwendet exakt denselben Code für die Anzeige.
