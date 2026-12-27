# TA‑19 · Reproduktion allein aus den Falldateien

[Plan und Interpretation](PROFILE_WEIGHTS.md)

Im Stammverzeichnis des Repositorys. Python 3.12 und NumPy 2.3.5.
Die Auswertung benötigt weder App noch Swift, Netzwerk, Rohkurven
oder abgeleitete lokale Caches. Jede Stufe setzt vollständige
Veröffentlichungen der beteiligten Vergleiche voraus.

```bash
export OPENBLAS_NUM_THREADS=1
python3 -m unittest discover -s Research/Study -p 'test_profile*.py'
python3 Research/Study/profile_sensitivity.py primary transfer validation coordination
python3 Research/Study/profile_sensitivity.py primary transfer validation coordination --stage trio
python3 Research/Study/profile_sensitivity.py primary --stage dynamic
```

Ohne `--write` wird nur verglichen. Das erstmalige Schreiben mit
`--write` ersetzt keine bereits vorhandene Datei. Die
Manifeste in `Research/Results/TA19` enthalten die
Prüfsummen der Programme, des Messplans, aller verwendeten
Fall- und Berichtstabellen und der vier Ergebnisdateien.
Namensbestandteile sind Versuchsgruppe und Stufe. Die beiden
optionalen dynamischen Varianten bilden zusammen die Stufe
`dynamic`. In `controllers` stehen die internen Paare.

## Ablauf

1. `profile_records.py` liest die vollständigen Messreihen für
   exakt acht Profile und alle zugehörigen Startwerte ein.
   Es verlangt alle zehn Fälle je Paar aus Profil und Startwert.
   Die drei CGM-Zeitanteile ergeben wieder ganzzahlige
   Messintervalle, tageweise und über sechs Tage. Die gemeinsame
   Kombination aus TA‑04 und TA‑07 und die äußeren Reize beider
   Vergleichsarme müssen übereinstimmen.
2. `profile_space.py` erzeugt die Gewichte ohne Rückgriff auf das
   frühere Programm. Die Multinomialzahlen und eine zweite
   Rechnung mit schrittweiser Weitergabe von Häufigkeiten müssen
   übereinstimmen. Für jedes Intervall liegen die verwendeten
   Ordnungsstatistiken auf einem ganzzahligen Raster. Die
   lineare Interpolation bleibt bis zur Ausgabe rational.
3. `profile_audit.py` prüft alle 14 Bedingungen des jeweiligen
   Berichts. Ausgehend von den Zählständen müssen je Bedingung
   beide Mittelwerte, deren Differenz, die ersten Intervallgrenzen
   und die Anzahl positiver, gleicher und negativer Profile
   dem ursprünglichen CSV-Bericht entsprechen. Das gesamte
   14-teilige JSON-Urteil muss übereinstimmen. Die ergänzende
   Kontrolltabelle 201–208 für den ersten Entwurf wurde im Zuge
   dieser Prüfung [nachgetragen](../Results/TA04/README.md).
4. `profile_sensitivity.py` verbindet diese Schritte und
   vergleicht auch die vollständigen gespeicherten
   Neugewichtungsberichte Byte für Byte.

## Tabellen

- `summary` enthält pro Paar die Zahl erfüllter Punktbedingungen,
  die Zahl stützender Intervalle ursprünglich und bei Vollzählung,
  die Zahl geänderter Intervalleinstufungen und die Spanne der
  erfüllten Kriterien beim Weglassen einzelner Profile.
- `conditions` nennt die beiden Mittelwerte, die ursprüngliche
  Differenz, die veröffentlichten und vollständigen
  Intervallgrenzen sowie Änderungen der Einstufung. Ein
  `leave_reversed`-Wert zählt die ausgelassenen Profile, bei denen
  die ursprüngliche Punktaussage zu dieser Bedingung umschlägt.
- `profiles` enthält die **Anzahldifferenzen** je Profil.
  Positiv bedeutet mehr Messungen im genannten Bereich bzw.
  mehr Änderungen auf der linken Seite. Diese ganze Zahl summiert
  alle zugehörigen Startwerte. Die `leave_*`-Spalten sind neu
  berechnete **Mittelwertdifferenzen** ohne dieses Profil, in
  Prozentpunkten oder Änderungen je Verlauf. `leave_fails` benennt
  die dann verfehlten Bedingungen.
- `distributions` enthält die Zählungen der gemeinsamen Erfüllung
  und der Teilmengen und die vollständige Verteilung von
  `met0` bis `met14`. Jede Zeile hat ihren eigenen Nenner
  `draws`. Die Anzahlen bei `ordered` verwenden die 16.777.216
  Häufigkeiten der geordneten Profilziehungen, jene bei
  `sampled` die 10.000 ursprünglichen Wiederholungen.

Der Prüflauf umfasst die gemeinsamen Bedingungen und ihre
zugrunde liegenden Fallwerte. Er reproduziert weder jeden
Nebenendpunkt noch die eigentlichen dynamischen Simulationen.
Dafür gelten die ursprünglichen [Studienanleitungen](README.md).
