# Zweite virtuelle Strecke

Der [Plan für TA‑03](../Study/TRANSFER.md) enthält Quellen, Abweichungen,
synthetische Parameter und die Prüfgrenze von 0,01 mg/dl. Die
[Swift-Fassung](../../Trio/Sources/APS/TrioAdapt/Hovorka.swift) benutzt
keine Zustände oder Koeffizienten von simglucose. Der neue Regler hat
keinen Zugriff auf diese Strecke.

## Bilanz

Die beiden Glukosemengen Q₁ und Q₂ sind in mmol, G = Q₁ / Vg in mmol/l.
Die Multiplikation mit 18,0156 liefert mg/dl. Ein gemeldetes Ereignis in
der mathematischen Umgebung füllt die erste von zwei Verdauungsstufen,
unabhängig davon, ob es der Regler erfährt. Die effektive Menge beträgt
0,8 / 0,180156 mmol je Gramm. Beide Stufen haben die Zeitkonstante τD.
Für ein einzelnes Ereignis M um t = 0 sind die verbleibenden Mengen
M exp(−t/τD) und M (t/τD) exp(−t/τD). Das dient als analytische Gegenprobe.

S₁ und S₂ enthalten die subkutanen Mengen in mU, I bezeichnet die
Plasmakonzentration in mU/l. Die Gesamtbilanz der drei Kompartimente ist

```text
d(S₁ + S₂ + Vi I)/dt = u − ke D Vi I
```

Der experimentelle Bedarf D ändert die Eliminationsgeschwindigkeit.
Stationär ist I = u / (ke D Vi). Daher erhält eine proportionale Änderung
von u und D die gleiche stationäre Konzentration. Direkt nach einem Sprung
ändert sich die Elimination früher als die Absorption an der Haut. Die
Glukose darf sich daher auch bei später vollständigem Ausgleich zunächst
verschieben.

Drei verzögerte Wirkgrößen x₁, x₂ und x₃ folgen ihrer jeweiligen stationären
Größe sᵢ I. Der Austausch x₁ Q₁ − k₁₂ Q₂ fällt aus der Gesamtbilanz heraus.
Die verbleibende Stoffbilanz beider Glukose- und Verdauungsmengen lautet
zwischen den Mahlzeiten

```text
d(Q₁ + Q₂ + D₁ + D₂)/dt =
    EGP₀ max(0, 1 − x₃) − F₀₁ min(1, G / 4,5)
    − 0,003 Vg max(0, G − 9) − x₂ Q₂
```

Für den Nüchternstart bei 120 mg/dl ist die Nierenausscheidung null.
Q₂ = s₁ I Q₁ / (k₁₂ + s₂ I). Einsetzen in die Stoffbilanz liefert eine
auf dem Intervall 0 bis 1/s₃ streng fallende Funktion von I. Die
Startkonzentration ergibt sich in Swift aus einer Intervallhalbierung.
Das Sensorsignal ist eine Verzögerung erster Ordnung der Plasmaglukose.

## Unabhängige Kontrolle

[Python](hovorka_reference.py) setzt die Gleichungen in anderen Einheiten
mit einer anderen Zustandsreihenfolge um. Die Verfahren sind unabhängig
implementiert und beruhen auf derselben mathematischen Modellannahme.
Die Nullstelle wird mit Brent bestimmt. SciPy DOP853 startet bei jeder
Unstetigkeit neu und wählt die weiteren Schritte adaptiv. Swift integriert
mit vier RK4-Teilschritten pro Minute. Unterschiede an den Schwellen für
Umsatz, Ausscheidung und Produktion sind numerisch besonders relevant.

```bash
OPENBLAS_NUM_THREADS=1 python3 Research/Model/hovorka_reference.py
Research/swift.sh test --filter HovorkaTests
```

Die Python-Prüfung benötigt NumPy 2.3.5 und SciPy 1.17.0. Nur für eine
bewusste Neuerzeugung der Referenzwerte gibt es die Option `--write`.
Die [Tests](../../TrioTests/TrioAdaptTests/HovorkaTests.swift) benötigen
ausschließlich Swift. Die Referenzsignale sind synthetische Belastungen
über zwölf Stunden. Sie enthalten zwei Wechsel der Eliminationsrate,
drei Mahlzeiten, eine unterbrochene Zufuhr und zwei kurze Impulse.
Die Extreme des Testsignals sind kein medizinischer Befund.

## Grenzen

Die Modellfamilien haben gemeinsame Vereinfachungen, darunter fehlende
Glukagon-Gegenregulation und unvollständige Modelle von Bewegung, Krankheit
und variabler Verdauung. Auch zwei übereinstimmende numerische Löser
beweisen keine physiologische Gültigkeit. Ein guter Regler kann außerdem
durch die gewählte Nachbildung der Mahlzeiten und die optionalen virtuellen
Rettungen begünstigt werden. Für den eigentlichen Vergleich gelten daher
weiterhin alle Gegenproben und Ausschlussgrenzen des Studienplans.

## Warum der erste Gleichgewichtstest fehlschlug

Das Modell hat bei stationärer Insulinwirkung im Bereich von 4,5 bis
9 mmol/l die folgende lineare Austauschmatrix für die beiden Glukosemengen.

```text
[ −x₁      k₁₂    ]
[  x₁   −k₁₂ − x₂ ]
```

Der betragsmäßig kleinere Eigenwert liefert die langsame Halbwertszeit
ln(0,5) / λ. Sie reicht in der festgelegten Kohorte von 5,83 bis
16,75 Stunden. Bei Profil 106 klingt die entsprechende Komponente
innerhalb von fünf Tagen nur auf etwa 0,7 % ab. Ein Rest von mehr als
0,01 mg/dl ist daher trotz korrekter Integration plausibel.

Die erste Prüfung auf Gleichgewicht schon nach 120 Stunden scheiterte mit
0,18629 mg/dl maximaler Abweichung. Die Gegenrechnung mit
[Python](hovorka_relaxation.py) ergab nach demselben Sprung bei 106
−0,18628982 mg/dl. Deshalb wird der 120-Stunden-Wert als eigener
Testpunkt beibehalten und mit dem unabhängigen Löser verglichen. Dazu
kommt ein zweiter Testpunkt nach zwölf Tagen für die Annäherung ans
Gleichgewicht. Die Glukose-Prüfgrenze bleibt 0,01 mg/dl. Weder der
Regler noch die Modellparameter oder die Dauer der Reglervergleiche
wurden geändert.

```bash
OPENBLAS_NUM_THREADS=1 python3 Research/Model/hovorka_relaxation.py
```

Die größte Differenz an den ursprünglichen 288 Kontrollwerten beträgt
0,00002178 mg/dl, aufgerundet. Beim Langzeittest über 16 Kombinationen
beträgt die größte Abweichung vom zweiten Löser an den beiden Kontrollzeiten
weniger als 0,000000005 mg/dl. Die größte Restabweichung vom Startwert nach
zwölf Tagen sinkt auf 0,000179 mg/dl. Alle fünf Swift-Tests bestehen.
