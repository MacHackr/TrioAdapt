# TA‑07 · Helfen Erinnerungen an frühere Mahlzeiten?

Dieses Experiment betrifft ausschließlich den numerischen Prüfstand.
Die unveränderte Trio-Referenz und die früheren Versuche bleiben erhalten.
TA‑07 verändert zusätzlich die Steuerung des simulierten
Mahlzeitenanteils. Eine Differenz zu Trio kann hier allein noch
keinen Effekt des Gedächtnisses belegen. Dazu dienen drei getrennte
Kontrollen mit demselben übergeordneten Regler.

## Ergebnis der Entwicklung

In der zweiten Modellfamilie half die neue Komponente im Mittel
vor allem bei dauerhaft sinkendem Bedarf. Bei vorübergehend
sinkendem Bedarf fiel die Zielzeit am Folgetag. Im ersten Modell
griff die neue Komponente selten ein. Die folgenden Zahlen stammen
aus der Auswahl und sind **keine unabhängige Prüfung**.

1. Direkt vor jeder Meldung denselben künstlichen Organismus und
   alle Reglerzustände viermal weiterrechnen. Nur die erste virtuelle
   Mahlzeitenentscheidung unterscheidet sich gezielt, danach reagiert
   jeweils die bisherige Kombination mit eigener Rückkopplung.
2. Nach fünf Stunden die vier möglichen Zukünfte paarweise vergleichen.
   Für 46.142 Meldungen in 2.016 Ausgangsläufen liegen alle vier
   Fortsetzungen vor. 1.378 Meldungen hatten zu wenig verbleibende Zeit.
3. Je 48 Entscheidungsbäume mit und ohne Gedächtnis anpassen. Die
   Bäume bleiben anschließend fest. Die Erinnerung wächst aus den
   Beobachtungen und eigenen Entscheidungen des jeweiligen Verlaufs.
   Sie wird nach einer Profiländerung gelöscht. Die Auswahl darf
   nur einen Teil der bereits vorgesehenen virtuellen Eingabe
   weglassen. Es gibt keine nachträgliche Warteschlange.
4. Den kurzfristigen Lernerfolg in der Rückkopplung über acht ganze
   Tage mit anderen Zufallsfolgen prüfen. Eine kurzfristig günstigere
   Entscheidung verändert auch den Ausgangspunkt der nächsten.
   Die Regeln für die Reihenfolge der Kandidaten standen vorher fest.

Die [Rangliste](Selection/ranking.csv) beruht auf
[20.160 Versuchen](Selection/measurements.csv.gz) mit sechs
Entwicklungsprofilen. Je 1.008 Versuche pro Ausführung, darunter
je 336 in simglucose und 672 in Hovorka. Die fünf Kernverläufe und
neun zusätzliche Störungen, jeweils mit und ohne automatisierte
Prüfung der synthetischen Einstellungen. Von neun Kandidaten mit
Gedächtnis erreichen drei die Prioritätskosten null, der
anschließende Vergleich ergibt **Index 5**. Das bedeutet nur,
dass die fünf vorgegebenen mittleren Belastungen in keiner der beiden
Modellfamilien steigen. Schon die Zielzeit ist darin nicht enthalten.
Der Vergleich ohne Gedächtnis verwendet planmäßig dieselben Gewichte,
obwohl dort Index 3 in der eigenen Rangfolge vorne liegt.

### Was sich gegenüber der Kombination aus TA‑04 ändert

Differenzen pro simuliertem Verlauf über die sechs ausgewerteten Tage.
Angaben zur Glukose sind Prozentpunkte. Ein positives Vorzeichen bei
der Zielzeit ist günstig, bei Tiefs und Eingriffen ungünstig. Die
Mittelwerte enthalten beide Profilregeln. Der tatsächliche Aufwand
eines Menschen ist daraus nicht ablesbar.

| Modell und Szenario | Läufe | Zeit 70–180 | Unter 70 | Unter 54 | Modell unter 70 | Rettungen | Profiländerungen |
|---|---:|---:|---:|---:|---:|---:|---:|
| simglucose, alle | 336 | +0,003 | −0,005 | 0 | −0,008 | 0 | −0,003 |
| Hovorka, alle | 672 | +0,037 | −0,345 | −0,080 | −0,424 | −0,804 | −0,034 |
| Hovorka, Anstieg | 48 | −0,171 | −0,033 | −0,005 | −0,023 | 0 | +0,021 |
| Hovorka, Rückgang | 48 | +0,699 | −1,403 | −0,286 | −1,659 | −3,583 | −0,208 |
| Hovorka, Anstieg für einen Tag | 48 | +0,013 | −0,273 | −0,040 | −0,338 | −0,375 | −0,063 |
| Hovorka, Rückgang für einen Tag | 48 | −0,206 | −0,111 | −0,027 | −0,248 | −0,333 | 0 |
| Hovorka, stabil | 48 | −0,049 | −0,147 | −0,014 | −0,186 | −0,208 | −0,021 |

Bei simglucose wurde in 32 von 336 Verläufen nach dem Einlauf
mindestens einmal eine andere Stufe gewählt, insgesamt 42 von
5.904 Meldungen. Bei Hovorka in 379 von 672 Verläufen, insgesamt
1.165 von 11.808 Meldungen. Die ungleiche Häufigkeit überrascht
angesichts der [früheren Beobachtungen](../TA06/README.md) wenig.
Sie schließt auch einen starken Einfluss von Modellbesonderheiten
auf das erlernte Verhalten ein.

### Was im Mittelwert verschwindet

- Von den 672 Hovorka-Verläufen hatten gegenüber der bisherigen
  Kombination 224 weniger Zielzeit, 52 mehr Sensorzeit unter 70,
  18 mehr Zeit unter 54 und 17 mehr simulierte Rettungen.
  Die Gruppen können sich überschneiden.
- Die größte Erhöhung der Zeit unter 70 lag bei **1,910 Prozentpunkten**
  für Profil 904, Startwert 9065, langsamer Rückgang und tägliche
  Prüfung. Bei nur eintägigem Rückgang verloren 24 der 48 Verläufe
  Zielzeit. Am Folgetag betrug die mittlere Abweichung −0,535 Punkte.
- Gegenüber der Entscheidung allein aus der aktuellen Situation
  stieg die Zeit unter 70 bei 92 der 672 Hovorka-Verläufe.
  Eine Erinnerung kann auch nachteilige Entscheidungen verursachen.
- Die 270 [Einzelvergleiche nach Familie, Fall und Prüfregel](Selection/development.csv)
  zeigen alle drei Kontrollen. Die Einträge mit `all` sind
  Zusammenfassungen derselben Verläufe, keine weiteren Stichproben.
  Pro Kennzahl bezeichnen `_increase` und `_decrease` die Anzahl
  größerer bzw. kleinerer Werte. `_worst` ist die ungünstigste
  Differenz einschließlich möglicher Gleichstände. `_case` ordnet
  sie dem ersten zutreffenden Fall zu.

### Reproduktion

- [Experiment und Vergleichsarme](../../Study/FORKS.md) ·
  [Merkmale und kausale Abfolge](../../Model/MEAL_MEMORY.md) ·
  [Entscheidungsregel und Rangfolge](../../Study/FORK_SELECTION.md)
- [Quellen](Training/sources.csv) · [Lernbeispiele](Training/decisions.csv.gz) ·
  [Prüfung der Übertragung](Training/forest-audit.json)
- [Befehle](../../Study/README.md) ·
  [Separater Entwicklungsbericht](../../Study/meal_development.py)

Die Auswertung der Entwicklungsunterschiede hat keinen Einfluss auf
die Wahl. Nach abgeschlossener Kontrolle von 672 Einzelverläufen
bleibt der Index für alle späteren Prüfungen unverändert.
