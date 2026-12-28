# Messdaten TA‑01

Das [Protokoll](../../PROTOCOL.md) legt die Entscheidung vor dem Vergleich
fest. Die [Auswahl](../Search/README.md) ist durch Commit
`40664087d1d816cb9a429cbafd20d9551df3af57` abgeschlossen.
Für **beide prädiktiven Arme aller vier Pläne** sowie für die direkten
Originalmessungen in `primary` und `model` gilt die historische
Release-Datei aus diesem Stand (Linux, Swift 6.2.3, SHA-256
`8653b1136eb6d8e9b0a83db2b29af9f2c62b1903c94e3502f82aba2dc50664ad`).
Für **die Originalmessungen in `stress` und `settings`** gilt der vor
Beginn dieser beiden Serien dokumentierte [technische Zusatz](../../Study/SENSITIVITY_EXECUTION.md).
Die Kontrollfälle werden direkt mit der historischen Fassung und
mit der gruppierten Rechnung aus `7c408bf46` ausgewertet.
Jeder Versuch enthält 576 Einlauf- und 1 728 Auswertungsschritte.

| Plan | Fälle je Arm | Gegenstand |
|---|---:|---|
| primary | 320 | fünf Szenarien, festes Profil oder Eingriffsregel |
| stress | 256 | 16 Störungen bei festem Profil |
| settings | 64 | strengere und weniger strenge Eingriffsregel |
| model | 96 | alternatives Ausgangsprofil oder keine Rettungen |

## Rechnen und prüfen

Für eine **Fortsetzung** nur den gerade fehlenden Schritt mit der
aufbewahrten Binärdatei ausführen. Die historische Datei liegt lokal
unter `Research/.build/pilot-v4/trio-study` und als Kopie im Ordner
`confirm`. Pro Ordner nur eine Kampagne gleichzeitig starten.
Datenordner und ausführbare Dateien sind nicht versioniert.

Für einen **unabhängigen Nachbau** die Quellen des früheren Stands in
einem leeren Verzeichnis auspacken und die Tabellen separat erzeugen.
Das Beispiel verwendet die aktuelle Linux-Bauhilfe und verändert
keinen Branch. Die Prüfsumme eines Neubaus kann etwa wegen anderer
Pfade abweichen. Keine historischen Manifeste ändern.

```bash
set -eu
rev=40664087d1d816cb9a429cbafd20d9551df3af57
mkdir -p Research/.build
work=$(mktemp -d "$PWD/Research/.build/ta01-rebuild.XXXXXX")
git archive "$rev" AlgorithmPackage Trio/Sources TrioTests GlucoseSmoothing | tar -xf - -C "$work"
TRIO_PACKAGE="$work/AlgorithmPackage" Research/swift.sh build -c release --product trio-study
binary="$work/AlgorithmPackage/.build/release/trio-study"
for plan in primary stress settings model; do
    python3 Research/Study/campaign.py "$plan" --arms adapt ablation --jobs 1 \
        --binary "$binary" --output "$work/confirm"
    cmp "$work/confirm/$plan-adapt-ablation.csv" "Research/Results/TA01/$plan-adapt-ablation.csv"
done
for plan in primary model; do
    python3 Research/Study/campaign.py "$plan" --arms trio --jobs 2 \
        --binary "$binary" --output "$work/confirm"
    if test -f "Research/Results/TA01/$plan-trio.csv"; then
        cmp "$work/confirm/$plan-trio.csv" "Research/Results/TA01/$plan-trio.csv"
    fi
done
```

Für die Originalarme der beiden anderen Pläne ausschließlich
[Direktkontrollen, getrennter Ordner und Abschlussprüfung](../../Study/SENSITIVITY_RUN.md)
verwenden. Der erste Abgleich mit den zehn direkten Verläufen steht in
[`sensitivity-primary-control.json`](sensitivity-primary-control.json).
Ein `*.partial.csv` dient der Datensicherung und darf nicht für eine
Schlussfolgerung über die Gruppe verwendet werden. Mit einer vollständigen
Tabelle lässt sich jeder Originalfall per [direkter Gegenprobe](../../Study/README.md#originalrechnungen-einzeln-nachprüfen)
einzeln aus dem aktuellen Quelltext wiederholen.

Jede CSV-Zeile entspricht einem vollständigen Acht-Tage-Lauf. Die Spalten
und die Wiederaufnahme nach einem Abbruch beschreibt die
[Reproduktionsanleitung](../../Study/README.md). Der Hash `sha256` gilt für
den jeweiligen vollständigen Verlauf. `stimuli` muss bei gleichem Plan, Profil,
Startwert, Szenario, Prüfregel und Modelloption über alle Arme übereinstimmen.

## Vollständiger Hauptvergleich

[320 direkte Originalrechnungen](primary-trio.csv), acht Profile
003–010, vier Startwerte pro Profil, fünf Situationen und zwei
Prüfregeln. 737.280 simulierte Schritte einschließlich Einlauf im
Originalarm. Kein Rückgriff auf eine Ersatzentscheidung, kein
Wartezustand während der sechs Auswertungstage, vollständige
Messabdeckung in beiden Armen. Die byteweise neu berechnete
Tabelle stimmt mit dem direkten Export und allen früheren
Zwischenständen überein. SHA‑256
`eb6b46c9f21d0f102c2d5b676ca045a1b35ab09f5e618e35b89f17f2269ae8ee`.
Die äußeren Reize aller 320 Paare stimmen überein.

Zum [Ergebnis](../Analysis/README.md) gehören die
[gepaarten Schätzungen](../Analysis/primary-vs-trio.csv) und
[14 Kriterien samt Faktorzeiten](../Analysis/primary-vs-trio.json).
Das Ergebnis ist auf die Gruppe `primary` bezogen. Die drei
Zusatzpläne, die dynamischen Konfigurationen von Trio und die
zweite Modellfamilie bleiben davon getrennt.

## Kontrollierte Ausschaltung des Lernens

1 472 vollständige Läufe in `*-adapt-ablation.csv`. 736 Paare mit identischen
externen Reizen. Ohne Profileingriffe wurde der halbe dauerhafte Sprung bei
32/32 Anstiegen und 32/32 Abfällen binnen 48 Stunden erreicht. Bei konstantem
Bedarf wurden in 3/32 Fällen Fehlreaktionen beobachtet. Die TIR lag in der
stabilen Kontrolle im Mittel bei 95,83 % mit und 96,51 % ohne Nachlernen.
Diese Zahlen betreffen allein die beiden prädiktiven Arme.

## Strengere und großzügigere Tagesregel mit der Originalreferenz

Die [64 vollständigen Verläufe](settings-trio.csv) bilden je
acht Profile, zwei Reizfolgen, zwei dauerhafte Bedarfsänderungen
und zwei Prüfregeln ab. Die Prüfregel gehört zur nachgebildeten
Profilprüfung außerhalb des Reglers. Der Algorithmus von Trio
v1.1.0 bleibt in beiden Varianten unverändert.

Vorab stimmen die [vier Kontrollläufe](settings-controls.json)
über 1.363.162 Byte mit der direkten Rechnung überein. Nach
der Zusammenfassung gleicher Vorgeschichten umfasst der
[Rechenbeleg](settings-trio-history.json) 77.110 Aufrufe für
147.456 Fünf-Minuten-Schritte. Die zusätzliche direkte
Gegenprobe für Profil 010, Startwert 6102, Abfall und
großzügigere Regel stimmt über 337.413 Byte überein.

## TA‑01 · Vollständige Originalreihe zu zwei Modellannahmen

Die [96 direkten Einzelläufe](model-trio.csv) bilden je acht Profile,
zwei Reizfolgen und drei Bedarfsverläufe bei festem Profil ab.
Der erste Kontrollversuch (`quest`) nimmt die Ausgangsempfindlichkeit
direkt aus dem jeweiligen virtuellen Profil. Der zweite (`noRescue`)
lässt bei regulärem Ausgangsprofil die sonst nachgebildeten Rettungen
weg. Diese beiden Änderungen werden **getrennt** untersucht. Die
zweite Variante ist ausschließlich eine Modellrechnung.

Alle früheren Komplettprofile wurden aus den 2.304 Schritten je Lauf
erneut geprüft. Die Ergebnistabelle stimmt bytegenau mit dem direkten
Export überein. SHA‑256
`c2ee7fb94b4155917689c9d3918fbb078b66eb558e46c79a630465fe205f423e`.

## TA‑01 · Originalreihe mit 16 Störungen je Start

Die [256 vollständigen Läufe](stress-trio.csv) bilden 16 Belastungen
je Kombination aus acht virtuellen Profilen und zwei Startwerten ab.
Das Profil bleibt fest. Die [16 direkten Kontrollen](stress-controls.json)
stimmen über 5.534.572 Byte mit der gruppierten Berechnung überein.
Der [Nachweis](stress-trio-history.json) umfasst 446.778 Aufrufe und
143.046 Nutzungen einer Entscheidung bei bis dahin identischer
Vorgeschichte, insgesamt 589.824 Fünfminutenschritte.

Die gezielt späten Einzelkontrollen für Profil 010 und Startwert 5102
stimmen mit dem gruppierten Export vollständig überein. Das sind
335.156 Byte bei Ausfall und 333.876 Byte bei Kompression. Die
tatsächlichen Beobachtungslücken bleiben im Export enthalten.
SHA‑256 der vollständigen Tabelle
`09aa69cbade60ed0804f86be6778a03eee7bc06bf652913eab9e051f08f64fcd`.
