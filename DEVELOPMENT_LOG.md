# TrioAdapt · Entwicklungsprotokoll

Fortlaufende Übergabe für den isolierten technischen Prüfstand. Alle Zeiten in UTC.
Die zugehörigen Commits findet man mit `git log --oneline -- DEVELOPMENT_LOG.md`.

## 2026-12-26 20:15 · 01 · Ausgangspunkt

- Unveränderten Arbeitsbaum geprüft. GitHub meldet für `MacHackr/TrioAdapt`
  (`baseline/v1.1.0`, `experimental/development`, `main`) und `nightscout/Trio`
  (`main`, Tag `v1.1.0`) jeweils `3491b2b12894cabc5701f9b036be00e25c685485`.
  `Config.xcconfig` nennt 1.1.0. Alle 17 Submodule stehen auf den Gitlinks.
  Lokalen Tracking-Branch für den schon vorhandenen Entwicklungsbranch eingerichtet.
- Ziel ist ein geschlossener virtueller Regelkreis **in Trio** mit getrennter
  Gerätebeobachtung. Keine Verbindung des Experiments zu einer Person oder zu
  Insulin. Verglichen werden Anpassung, Rückkehr, Zielbereich, beide niedrigen
  Bereiche und modellierte Eingriffe. Die Website folgt nach der Auswertung.
- Umgebung Debian x86_64, Swift 6.2.3, kein Xcode oder angeschlossenes iPhone.
  Vorbereitete Linux-Kompatibilität für CoreGraphics und Lokalisierung vorgefunden.
  Unveränderte Pakettests angestoßen. Nächster Schritt ist die Bestandsaufnahme
  der tatsächlichen Algorithmusaufrufe und ein reproduzierbarer Referenzlauf.
