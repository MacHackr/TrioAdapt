# Messdaten TA‑01

Das [Protokoll](../../PROTOCOL.md) legt die Entscheidung vor dem Vergleich
fest. Die [Auswahl](../Search/README.md) ist durch Commit
`40664087d1d816cb9a429cbafd20d9551df3af57` abgeschlossen.
Alle vier Pläne nutzen dieselbe unveränderte Release-Datei (Linux, Swift
6.2.3, SHA256 `8653b1136eb6d8e9b0a83db2b29af9f2c62b1903c94e3502f82aba2dc50664ad`).
Jeder Versuch enthält 576 Einlauf- und 1 728 Auswertungsschritte.

| Plan | Fälle je Arm | Gegenstand |
|---|---:|---|
| primary | 320 | fünf Szenarien, festes Profil oder Eingriffsregel |
| stress | 256 | 16 Störungen bei festem Profil |
| settings | 64 | strengere und weniger strenge Eingriffsregel |
| model | 96 | alternatives Ausgangsprofil oder keine Rettungen |

```bash
Research/swift.sh build -c release --product trio-study
for plan in primary stress settings model; do
    python3 Research/Study/campaign.py "$plan" --arms adapt ablation --jobs 1 --output Research/.build/confirm
done
for plan in primary stress settings model; do
    python3 Research/Study/campaign.py "$plan" --arms trio --jobs 3 --output Research/.build/confirm
done
```

Jede CSV-Zeile entspricht einem vollständigen Acht-Tage-Lauf. Die Spalten
und die Wiederaufnahme nach einem Abbruch beschreibt die
[Reproduktionsanleitung](../../Study/README.md). Der Hash `sha256` gilt für
den jeweiligen vollständigen Verlauf. `stimuli` muss bei gleichem Plan, Profil,
Startwert, Szenario, Prüfregel und Modelloption über alle Arme übereinstimmen.

## Zwischenstand der kontrollierten Ausschaltung des Lernens

1 472 vollständige Läufe in `*-adapt-ablation.csv`. 736 Paare mit identischen
externen Reizen. Ohne Profileingriffe wurde der halbe dauerhafte Sprung bei
32/32 Anstiegen und 32/32 Abfällen binnen 48 Stunden erreicht. Bei konstantem
Bedarf wurden in 3/32 Fällen Fehlreaktionen beobachtet. Die TIR lag in der
stabilen Kontrolle im Mittel bei 95,83 % mit und 96,51 % ohne Nachlernen.
Eine Auswertung gegenüber Trio 1.1.0 erfordert die separate Referenzserie.
