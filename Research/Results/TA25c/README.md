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

## Unabhängige Kontrolle der dauerhaften Änderungen

**Die 18 bisher offenen Regeln sind geklärt.** Über alle 81
Tagesregeln gibt es in der Hauptgruppe weniger simulierte Änderungen
bei dauerhaft höherem und dauerhaft niedrigerem Bedarf als mit
Trio 1.1.0. In **keinem** Fall ist diese Einsparung in beiden
Richtungen größer als bei unverändertem Bedarf.

Die Tabelle zeigt die Differenz der Anzahl ausgeführter Änderungen
je 32 Verläufe, also erster Entwurf minus Trio. Ein negatives
Vorzeichen steht für weniger Änderungen.

| Regeln | Konstanter Bedarf | Anstieg | Rückgang |
|---:|---:|---:|---:|
| 27 | −3 | −3 | −4 |
| 27 | −3 | −3 | −3 |
| 27 | −3 | −2 | −5 |

Bei neun der zuvor offenen Regeln beträgt der Vorteil beim Anstieg
drei Änderungen, bei den anderen neun zwei. Der Unterschied bei
konstantem Bedarf beträgt durchgängig drei. Die zuvor mit Schranken
ausgeschlossenen 63 Regeln bleiben ausgeschlossen.

Die [kleine unabhängige Prüfung](../../Study/sustained_audit.cjs)
liest die sicheren Zählungen aus TA‑23. Für die 135 in diesen drei
Szenarien noch unbestimmten Zählungen liest sie fünf ergänzende
Simulationskurven. Jedes Mal werden alle fünf Tagesentscheidungen aus
je 288 Messungen neu bestimmt. Die gesamte Folge muss zum simulierten
Profilstand und zum bekannten Anfang passen. Damit lassen sich auch
die früheren Grenzen von TA‑25b erneut kontrollieren.

Aus dem Repository-Stamm mit Node.js ausführen.

```bash
node Research/Study/sustained_audit.cjs
```

Dieser gesonderte Vergleich beantwortet nur die Zählfrage bei
konstantem und dauerhaft geändertem Bedarf. Er enthält keine
Bewertung der Sensorzeiten und keine Messung menschlicher Arbeit.
