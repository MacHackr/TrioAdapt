# TA‑25c · Rückkopplung unter allen 81 Tagesregeln

[Versuch](../../Study/RULE_COMPLETION.md) ·
[Nachbau und Prüfung](../../Study/RULE_COMPLETION_RUN.md) ·
[Konservative Grenzen](../TA25b/README.md)

Die Ausgangsdaten sind die beiden ursprünglichen Konfigurationen
der Hauptgruppe mit festem und täglich geprüftem Profil. Jede
vollständige Tagesregel wird beiden Reglern zugeordnet. Anders
als bei einer bloßen Entscheidung auf einer alten Messkurve
wird ein abweichender Profilstand in der Simulation wirksam.
Sobald kein vorhandener Verlauf mehr passt, muss dafür ein
neuer Lauf ab dem ursprünglichen Anfang vorliegen.

## Verifizierte Ausgangsverläufe

Die [Abschnittsprüfsummen](days.json.gz) umfassen je 320 Verläufe
mit dem ersten ausgewählten Entwurf und mit Trio 1.1.0.
Für alle **640 Exporte** wurden die 2.304 Zeilen und die
ursprüngliche Auswertung geprüft, insgesamt **1.474.560
Simulationsschritte**. Pro Verlauf gibt es sieben Nachweise für
den Einlauf und die sechs Tage. Solange dieselben Änderungen
ausgeführt wurden, stimmen die jeweiligen Abschnitte beider
Prüfregeln innerhalb eines Reglers überein. Prüfmarkierungen ohne
Änderung dürfen abweichen und werden getrennt geprüft.

Die Grenzen aus TA‑25b und die seinerzeit unbekannten Fortsetzungen
bleiben als eigener Datensatz erhalten. Die ursprüngliche
Hauptprüfung bleibt maßgeblich. Alle Rechnungen beziehen sich auf
den virtuellen Versuch.

## Kontrolle des historischen Versuchsaufbaus

Vor dem Wechsel der Tagesregeln reproduzierte der neu gebaute
Versuchsstand **beide** festgelegten Kontrollverläufe mit der
ursprünglichen Regel bytegenau. Es handelt sich um Profil 010 mit
Startwert 4101 im adaptiven Arm (417.468 Byte) und Profil 009 mit
Startwert 4102 im Originalarm (338.503 Byte). Beide betreffen den
anhaltenden Anstieg. Der [Nachweis](controls.json) enthält die
Prüfsummen des Aufbaus und der vollständigen unkomprimierten
Kurven. Diese Kontrolle betrifft die Reproduktion der Software,
nicht die physiologischen Modellannahmen.
