# TA‑22 · Festgelegter Messplan

[Definition des Verfahrens und Zählgesetz](BANDS.md)

Dieser Versuch prüft eine neue Entscheidungsregel nach Kenntnis der
Hauptauswertung von TA‑01. Keine Auswahl aus mehreren Parametersätzen.
Keine Korrektur von Grenzen nach dem Öffnen einer Ergebnisgruppe.
Es werden stets alle drei geschlossenen Modellversuche berechnet.

- **adapt** · gesperrter erster Entwurf.
- **staticBand** · derselbe Grundregler mit Zusatzsuche und festen
  Prognosegrenzen.
- **onlineBand** · dieselbe Suche und dieselben Anfangswerte, aber
  mit fortlaufend anhand der eingetretenen Beobachtungen
  aktualisierten Prognosegrenzen.

Jede Variante hat ausschließlich ihre eigenen Rückmeldungen. Auch
eine unveränderte Grundentscheidung gehört zum Versuch. Eine
Verbesserung gegenüber dem ersten Entwurf ist noch kein Beleg für
den Nutzen des Lernens. Dafür zählt der direkte Vergleich mit der
festen Zusatzsuche.

## Festgelegte Profile

Die Reihen bleiben getrennt. Es gibt keine nachträgliche Kombination
der Gruppen zu einer Gesamtpunktzahl.

| Reihe | Profile | Startwerte | Fälle pro Arm |
|---|---|---|---:|
| Technische Kontrolle | 001 und 002 | 101 | 20 |
| Neue Reizfolge, simglucose | 001 und 002 | 14101–14108 | 160 |
| Neue Reizfolge, Hovorka | 901–904 | 14101–14108 | 320 |
| Frühere Hauptgruppe | 003–010 | 4101–4104 | 320 |
| Frühere Übertragung | 101–108 | 8101 und 8102 | 160 |
| Frühere Störungen | 003–010 | 5101 und 5102 | 256 |

In den ersten fünf Gruppen die fünf Kernereignisse und beide
Prüfregeln aus TA‑01. 48 Stunden Einlauf und 144 Stunden Auswertung.
Für die beiden neuen Reizgruppen die zyklische Verschiebung der
Mahlzeiten um 0, 3, 6, 9, 12, 15, 18 und 21 Stunden wie in TA‑21.
Die Profile sind bekannt. Neue Startwerte schaffen keine neuen
unabhängigen Profile. Die 16 Störungen haben nur die feste
Prüfregel. Wie in TA‑01 gehören Messlücken, ungemeldete Mahlzeiten
und sensorische Artefakte dazu. Bei der technischen Kontrolle und
den früheren Gruppen ist die Übereinstimmung der vollständigen
Rohdatei von `adapt` mit der historischen Prüfsumme erforderlich.

## Hauptvergleich dieser Erweiterung

Die neuen Reizfolgen für `onlineBand` gegenüber `staticBand`,
getrennt nach beiden Modellfamilien. 14 Anforderungen wie in TA‑01.
Je Richtung, bei festem und täglich geprüftem Profil, keine
Einbuße der Zeit im Ziel und keine Zunahme der Zeit unter 70
bzw. 54. Bei täglicher Prüfung in beiden Richtungen strikt weniger
ausgeführte Änderungen. Ganze Profile 10.000-mal wie bisher
mit Zufallsstart 20261226 ziehen. Zusätzlich die Modellplasma-
und Rettungszahlen prüfen. Mittlere Zeitanteile und Änderungen
bei nur vorübergehenden Wechseln sowie die ersten 24 Stunden
danach getrennt zeigen. Bei konstantem Bedarf Fehlsignale
zählen. Die Signalzeiten betreffen den internen Schätzer.
Die Zusatzregel selbst ändert dessen Ausgabe nur indirekt durch
die Folgen ihrer vergangenen Entscheidungen.

Zusätzlich für beide Modellfamilien `onlineBand` gegenüber `adapt`.
Beide Vergleiche auf der früheren Haupt- und Übertragungsgruppe
wiederholen. Dort außerdem beide Varianten gegenüber dem
unveränderten Trio 1.1.0, ausschließlich mit den fertig geprüften
Originalgruppen. Die beiden neuen Reihen haben keine zusätzliche
Trio-Referenz. Keine Auswertung der technischen Gruppe als
Wirksamkeitsbeleg. Bei den 16 Störungen dieselben vier Kontraste
auf Basis der festen Profile, jeweils alle verfügbar gemessenen
Sensoranteile mit Angabe der Abdeckung. Die 14 Bedingungen sind
dort nicht gemeinsam entscheidbar.

## Technische Anforderungen

1. Im Swift-Versuch jeweils separat die Anzahl der gültigen,
   übersprungenen, abgeschlossenen und beim Abbruch oder Ende noch
   offenen Prognosen festhalten. Pro Horizont die Ergebnisse der
   bereits vor der Beobachtung ausgegebenen unteren, mittleren
   und oberen Prognose erfassen. Keine Entfernung ungünstiger
   oder überkreuzter Grenzen aus der Verlustrechnung.
2. Fehlerhäufigkeiten und Quantilverlust gegen **dieselben drei
   festen Ausgangsverschiebungen auf dem Lernverlauf** vergleichen.
   Der Verlust eines Quantils τ für eine Beobachtung y und eine
   Vorhersage q lautet (τ − 1[y < q]) · (y − q). Die Fälle mit
   y = q haben Verlust null. Der feste geschlossene Arm besitzt
   einen eigenen Verlauf und wird gesondert ausgewertet.
3. Das Zählgesetz auf jedem vollständigen Abschnitt und in jedem
   Kontext vor dem Neustart prüfen. Keine Fortschreibung offener
   Vorhersagen in einen anderen Abschnitt. Mechanische
   Zähler müssen exakt übereinstimmen, für die Summen der
   Fließkommafehler gelten höchstens 10⁻⁶ absolute Abweichung.
4. Eine zweite Implementierung erhält die gemessene Sensorfolge,
   die Meldungen und die tatsächlichen Profilwechsel. Aus diesen
   Eingängen unabhängig Zeitfolge, Filter, Kontext, fällige
   Bewertungen, Grenzen, Fehlerzahlen und Verlustsummen nachrechnen.
   In der virtuellen Suchregel Grundentscheidungen ohne Freigabe,
   Veränderungen in beide Richtungen und Sperren prüfen.
5. Die korrigierte Ausgabe bleibt ausschließlich im virtuellen
   Modell. Die iPhone-Darstellung erhält lediglich synthetische
   Messgrößen und Auswertungszähler, keine Aktion oder Menge.

Die Methodik des Online-Abgleichs ist mit dem Ansatz der
langfristigen Fehlerkontrolle bei veränderlichen Daten verwandt.
Die oben angegebene diskrete Rekursion ist eigenständig erklärt.
Sie erfordert weder unabhängige Messungen noch eine Annahme,
dass zukünftige Messwerte dieselbe Verteilung haben. Die
Aussage betrifft ausschließlich die tatsächlich abgerechneten
Prognosen im jeweils betrachteten Abschnitt.
