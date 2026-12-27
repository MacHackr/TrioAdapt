"use strict";

// TA-28. Only a fixed profile in the matched synthetic histories.
// This panel has its own post-event window, independent of the graph cursor.
const returnProbe = (() => {
  const box = $("#rueckkehrtest");
  let selected, scope = choose("gegenprobe",["one","all"],"one");
  let period = choose("nachzeit",["first","all"],"first");
  const save = () => {
    storeState({gegenprobe:scope,nachzeit:period,gedaechtnis:box.open ? "1" : "0"});
    $("#copyStatus").textContent = "";
    $("#copyField").hidden = true;
  };

  function draw() {
    if (!selected || box.hidden) return;
    const {samples,key,event,model} = selected;
    const labels = ["Lernend", "Zurückgesetzt", "Trio 1.1.0"];
    const shift = model ? 4 : 0;
    const windowIndex = period === "first" ? 0 : 1;
    const cases = (scope === "one" ? [samples[key]] : Object.values(samples)).map(v => v[event][windowIndex]);
    const total = period === "first" ? 1440 : 7200;
    const group = scope === "all";
    const n = group ? 2 : 0;
    const sum = (arm,k) => cases.reduce((a,v) => a+v[arm][k],0);
    const value = (arm,k) => sum(arm,k)/cases.length;
    const difference = (arm,k) => delta(value(1,k)-value(arm,k),n);
    const title = group ? `Mittel aus ${cases.length} Fällen` : `Profil ${key.replace("/"," · Start ")}`;
    const panel = period === "first" ? "Tag 2" : "Tag 2 bis 6";
    const ranges = ["Im Ziel","Unter 70","Unter 54","Über 180","Rettungen"];
    const measures = [shift,shift+1,shift+2,shift+3,8];
    const rows = ranges.map((label,i) => `<tr><th scope="row">${label}</th>${labels.map((_,arm) =>
      `<td>${decimal(value(arm,measures[i]),n)}</td>`).join("")}</tr>`).join("");
    const bars = labels.map((label,arm) => `<div class="probe-bar"><span>${label}</span><div>${[1,0,3].map(k=>
      `<i class="zone-${k}" style="width:${100*value(arm,shift+k)/total}%"></i>`).join("")}</div></div>`).join("");
    $("#probeExplanation").textContent = (event === "stable"
        ? "Bei konstantem Bedarf endet keine Störung. Trotzdem setzen wir den Schätzer zum gleichen Zeitpunkt wie in den anderen Fällen zurück. So wird sichtbar, was dieser Eingriff allein verändert."
        : "Der Bedarf ist nach einem Tag wieder normal. Was wäre, wenn der Schätzer genau dann seinen Zustand von vor der Änderung zurückbekäme? Die bisherige virtuelle Abgabe und ihre Nachwirkung bleiben erhalten.");
    $("#probeReadings").innerHTML = `<h4>${title} · ${panel} · ${model ? "Modell" : "Sensor"}</h4>
      <p class="probe-main">Gegenüber dem unveränderten Lernen verschieben sich die Zeiten um <b>${difference(0,shift)} min im Ziel</b> und
      <b>${difference(0,shift+1)} min unter 70 mg/dl</b>. Im Vergleich zu Trio beträgt die Differenz im Ziel ${difference(2,shift)} min.</p>
      <div class="probe-scale" aria-hidden="true">
        <div class="probe-key"><span class="zone-1">Unter 70</span><span class="zone-0">70 bis 180</span><span class="zone-3">Über 180</span></div>
        ${bars}
      </div>
      <table><caption>Glukosezeiten in Minuten und Anzahl simulierter Rettungen${group ? " je Fall im Mittel" : ""}</caption>
        <thead><tr><th scope="col">Bereich</th><th scope="col">Lernend</th><th scope="col">Zurück&shy;gesetzt</th><th scope="col">Trio</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>`;
  }

  selectGroup(box,"scopeprobe",scope,v => { scope=v; draw(); save(); });
  selectGroup(box,"windowprobe",period,v => { period=v; draw(); save(); });
  box.addEventListener("toggle", () => { if (!box.hidden) save(); });
  box.open = pageState.get("gedaechtnis") === "1";
  return (plan,key,event,policy,view) => {
    const samples = TrioReport.diagnostic[plan];
    const visible = policy === "fixed" && !!samples?.[key]?.[event];
    box.hidden = !visible;
    selected = visible ? {samples,key,event,model:view === "model"} : null;
    draw();
  };
})();
