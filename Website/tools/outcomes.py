"""Produce the human-readable ledger of complete two-direction comparisons in the website."""
from __future__ import annotations

import argparse

from alternatives import ARMS, build, criterion
from files import RESULTS, read, require

DESTINATION = RESULTS/"README.md"
NAMES = {
    "adapt":"Erster Entwurf", "combined":"Kombination", "memory":"Mahlzeitengedächtnis",
    "regime":"Wechselfilter", "regimeMemory":"Filter mit Gedächtnis",
    "pool":"Gewichtete Prognosen", "onlineBand":"Lernende Grenzen",
    "logarithmic":"Trio logarithmisch", "sigmoid":"Trio sigmoid",
}
SECTIONS = {
    "primary": ("Hauptgruppe", "TA01",
                "Der erste Entwurf stand vor dem Hauptvergleich fest. Die weiteren Verfahren "
                "sind spätere Untersuchungen an denselben Profilen."),
    "dynamic": ("Dynamische Insulinempfindlichkeit im Original", "TA02",
                "Der erste Entwurf ist in beiden Zeilenpaaren derselbe. Gewechselt wird die "
                "Vergleichseinstellung in Trio. Die Vorgeschichte der Tagesmengen ist simuliert. "
                "Diese Profile und Reize werden auch in der Hauptgruppe verwendet."),
    "transfer": ("Wechsel der Modellfamilie", "TA03",
                 "Hier wird der erste Entwurf in einem Modell nach Hovorka erprobt. "
                 "Die Wirkungsdynamik unterscheidet sich von der Hauptgruppe."),
    "validation": ("Neue Profile für die Prognose", "TA04",
                   "Die Kombination stand bei dieser Gruppe im Mittelpunkt. "
                   "Der Versuchsname validation bezeichnet eine Modellprüfung."),
    "coordination": ("Neue Profile für das Mahlzeitengedächtnis", "TA07",
                     "Diese acht Profile waren von der Auswahl des Mahlzeitengedächtnisses getrennt."),
    "offset": ("Absichtlich verschobener Profilstart", "TA11",
               "Vier Profile beginnen jeweils einmal 15 % zu tief und einmal 15 % zu hoch. "
               "Untersucht wurde vor allem der Wechselfilter."),
}


def show(x):
    if x == 0:
        return "0"
    magnitude = "unter 0,001" if abs(x) < 0.0005 else f"{abs(x):.3f}".replace(".",",")
    if magnitude.startswith("unter"):
        return ("↑ " if x>0 else "↓ ")+magnitude
    return ("+" if x>0 else "−")+magnitude


def mark(text, passed):
    return text if passed else "**"+text+"**"


def evaluated(item, scenario, policy, key):
    a,b,d,low,high = item["data"][scenario+"-"+policy][key]
    ok, interval = criterion(key,dict(difference=d,lo=low,hi=high))
    if key == "edits":
        n = item["pairs"]
        x,y = round(n*a),round(n*b)
        require(abs(n*a-x)<1e-8 and abs(n*b-y)<1e-8 and abs(n*d-(x-y))<1e-8,
                "Invalid event totals")
        value = f"{x} / {y}"
    else:
        require(abs((a-b)-d)<1e-8,"Metric difference does not match the two arms")
        value = show(d)
    return mark(value,ok),int(ok),int(interval=="meets")


def block(item):
    """Two directions, seven tests each. Keep raw signs even close to zero."""
    name = item["left"] if item["right"]=="trio" else item["right"]
    title = f'[{NAMES[name]}]({item["source"]})'
    output = []
    total = [0,0]
    for event,sign in (("up","+25 %"),("down","−25 %")):
        values = [evaluated(item,event,"standard","edits")]
        for metric in ("tir","tbr70","tbr54"):
            values += [evaluated(item,event,p,metric) for p in ("fixed","standard")]
        cells = [title,sign,values[0][0]]
        cells += [" · ".join((values[i][0],values[i+1][0])) for i in (1,3,5)]
        output.append(cells)
        total = [count+sum(v[i+1] for v in values) for i,count in enumerate(total)]
    require(total == item["passes"], "Different 14-condition comparison")
    return ["| "+" | ".join([*line, f"{total[0]} · {total[1]}"])+" |" for line in output]


def report(data):
    require(set(data).issubset(SECTIONS) and "primary" in data,"Unknown group or no main series")
    groups = list(data.values())
    count = sum(len(items) for items in groups)
    passed = [sum(d["passes"][i]==14 for items in groups for d in items) for i in (0,1)]
    headline = (f"**Keiner der {count} Vergleiche** erfüllt alle 14 Bedingungen anhand der Mittelwerte. "
                if passed[0] == 0 else
                f"In **{passed[0]} von {count} Vergleichen** erfüllen die Mittelwerte alle 14 Bedingungen. ")
    intervals = ("Auch bei den 95-%-Intervallen erfüllt kein Vergleich alle Bedingungen. "
                 if passed[1] == 0 else
                 f"In **{passed[1]} von {count} Vergleichen** liegen alle 14 einzelnen 95-%-Intervalle "
                 "vollständig auf der geforderten Seite. ")
    text = [
        "# TrioAdapt im direkten Vergleich mit Trio 1.1.0", "",
        "**Simulationen für einen isolierten technischen Prüfstand.** "
        "Keine Aussagen zur Behandlung oder zur tatsächlich eingesparten Arbeit von Menschen.", "",
        headline+intervals+"Mehrere Vergleiche verwenden dieselben Verläufe. Die Anzahl ist "
        "keine Schätzung einer Erfolgswahrscheinlichkeit.", "",
        "[Hauptbefund und Unsicherheit](Analysis/README.md) · [Versuchsplan](../PROTOCOL.md) · "
        "[Verfahren und Datensätze](../ATLAS.md) · [Originalkurven](Originals/README.md)", "",
        "## So liest sich eine Zeile", "",
        "- **Fettdruck** kennzeichnet einen verfehlten Mittelwert. Entscheidend ist die ungerundete Differenz. "
        "Pfeile zeigen die Richtung sehr kleiner Unterschiede.",
        "- **Änderungen** sind Summen bei täglicher Prüfung über alle Paare der Zeile, jeweils "
        "TrioAdapt / Trio. Nur eine kleinere Zahl erfüllt die Bedingung.",
        "- **Sensorzeiten** sind mittlere Differenzen in Prozentpunkten über sechs Auswertungstage, "
        "TrioAdapt minus Trio. Der erste Wert steht für das feste Profil, der zweite für die tägliche Prüfung. "
        "Die Zeit von 70 bis 180 mg/dl darf nicht abnehmen. Die beiden niedrigen Zeitanteile dürfen "
        "nicht zunehmen. Unter 54 ist in unter 70 mg/dl enthalten.",
        "- **Erfüllt** zeigt für beide Richtungen zusammen, wie viele von 14 Bedingungen anhand der "
        "Mittelwerte und wie viele anhand der Einzelintervalle erfüllt sind. Deshalb steht dieselbe Zahl "
        "in beiden Zeilen eines Vergleichs. Die Intervalle beziehen sich auf das wiederholte Ziehen "
        "ganzer virtueller Profile und sind keine gemeinsame Absicherung aller Bedingungen.", "",
        "Ein Link in der Verfahrensspalte führt zur Tabelle mit beiden Ausgangswerten und Intervallen. "
        "Der reguläre Vergleich verwendet den ursprünglichen Algorithmus mit Autosens. "+
        ("Im Abschnitt zur dynamischen Insulinempfindlichkeit sind die abweichenden Einstellungen "
         "im Namen angegeben." if "dynamic" in data else "Die dynamischen Optionen sind getrennte Versuche."), "",
    ]
    for key,(title,folder,explanation) in SECTIONS.items():
        if key not in data:
            continue
        items = data[key]
        columns = [d["right"] if key=="dynamic" else d["left"] for d in items]
        require(columns==ARMS[key] and len({(d["subjects"],d["pairs"]) for d in items})==1,
                "Incomplete or reordered group")
        text += [
            f"## [{title}]({folder}/README.md)", "",
            f'{items[0]["subjects"]} Profile, {items[0]["pairs"]} Paare je Richtung und Prüfregel. '+explanation, "",
            "| Verfahren | Bedarf | Änderungen | Im Ziel | Unter 70 | Unter 54 | Erfüllt |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
        for item in items:
            text += block(item)
        text.append("")
    remaining = [title for k,(title,_,_) in SECTIONS.items() if k not in data]
    if remaining:
        text += ["Noch ausstehende Gruppen für diese Übersicht sind "+" und ".join(remaining)+
                 ". Die Übersicht enthält nur vollständig veröffentlichte Gruppen.", ""]
    text += ["## Fragen außerhalb dieser 14 Bedingungen", "",
        "- [Wann folgt der interne Faktor dem Wechsel?](TA16/README.md) "
        "Und [wann klingt die Wirkung einer kurzen Änderung ab?](TA13/README.md)",
        "- [Wie viele mögliche Prüftermine bleiben?](TA18/README.md) "
        "Und [wie viel der Einsparung gibt es bereits bei konstantem Bedarf?](TA25/README.md)",
        "- [Wann unterscheiden sich Sensor und Modell?](Exposure/README.md) "
        "Und [wie oft erfüllt dasselbe Paar alle Ziele?](TA15/README.md)",
        "- [Welche Rolle spielen andere Prüfschwellen?](TA25c/README.md) "
        "Und [hilft die freie Wahl eines Verfahrens je Profil?](TA26/README.md)", "",
        "Die Tabelle enthält nur vollständige Vergleiche mit allen 14 Bedingungen und beiden "
        "dauerhaften Bedarfsrichtungen. Weitere Kontrollen, Störungen und Fragestellungen stehen im "
        "[Wegweiser](../ATLAS.md). [Nachbau dieser Übersicht](../../Website/README.md).", ""]
    return "\n".join(text).encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    output = report(build())
    if args.write:
        require(not DESTINATION.is_symlink(),"Refuse indirect report path")
        DESTINATION.write_bytes(output)
    require(read(DESTINATION)==output,"Regenerate the outcome ledger")
    print("Verified",DESTINATION.relative_to(RESULTS.parent.parent),len(output),"bytes")


if __name__ == "__main__":
    main()
