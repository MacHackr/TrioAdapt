# TA‑09b · Die Grenze der Vorausplanung

Die [Herleitung und Festlegung](../../../Study/REVIEW_BOUND.md)
folgt aus der künstlichen Tagesprüfung. Es geht um alle noch
zulässigen Ergänzungen eines Messprotokolls. Auch eine extrem
unwahrscheinliche Folge bleibt eine zulässige Ergänzung.
Es wird keine biologische Veränderungsgeschwindigkeit vorausgesetzt.

## Kontrolle durch Aufzählung

In jeder der vier Restlängen genügt eine endliche Menge
gleichwertiger Zählstände. Vorher schon mindestens zwölf Messungen
unter 70, drei unter 54 oder 73 über 180 zu haben, ist für alle
möglichen weiteren Eingaben in der entsprechenden Prüfung
gleichbedeutend mit exakt diesem Zählstand. Alle übrigen
Schwellenentscheidungen bleiben auch bei dieser Begrenzung
erhalten. Als kleinste gültige Abdeckung sind 260 von 288
Messungen erforderlich. Erfasst sind alle möglicherweise
ausreichenden Abdeckungen sowie die angrenzende unzureichende
Stufe, unterhalb derer keine Änderung mehr möglich ist.

| Unbekannte Werte | Vorlauf | Frühere Zählstände | Verschiedene Enden je Stand | Geprüfte Kombinationen |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 min | 102.120 | 1 | 102.120 |
| 1 | 5 min | 102.120 | 5 | 510.600 |
| 2 | 10 min | 102.120 | 15 | 1.531.800 |
| 3 | 15 min | 102.120 | 35 | 3.574.200 |

Berücksichtigt sind Ausfälle und die vier möglichen Messbereiche
unter 54, 54–69, 70–180 und über 180. Die Reihenfolge spielt
für den Beobachter keine Rolle. Die Vereinigung aller möglichen
Änderungen stimmt in allen Fällen mit der Formel überein. Bei
Sperre sind keine Änderungen zulässig. Die Zahlen beschreiben
[die rechnerische Abdeckung](bound.json), keine Häufigkeiten im
Alltag oder im Modell.

## Frühe Priorisierung

Die [ursprünglichen Gruppen](../Training/groups.csv) ergeben
zusammen 185 Gruppen für Erhöhungen und 204 für Senkungen.
Platz 9 und Platz 10 liefern −402.398.903 und −675.523.009
in der Ganzzahlrechnung. Diese Grenzen dienen ausschließlich
dem Sechsstundenvorlauf der Folgeuntersuchung. Die spätere
Kontrolle auf eine noch mögliche Änderung bleibt verpflichtend.
Die Entscheidung des [ursprünglichen Verfahrens](../README.md)
bleibt unverändert.

```bash
OPENBLAS_NUM_THREADS=1 python3 Research/Study/review_bound.py
python3 -m unittest discover -s Research/Study -p test_review_bound.py
```

Der erste Befehl überprüft auch die Quellstände, den Prüfvermerk
der Swift-Übertragung und die [neuen Grenzwerte](../../../../Trio/Sources/APS/TrioAdapt/Generated/ReviewPriority.swift).
Für eine erstmalige Erzeugung dient `--write`.
