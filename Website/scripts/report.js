"use strict";

(function speedChart() {
  const figure = $(".speed-figure"), slider = $("#hour"), common = $("#common");
  const model = $("#speedModel");
  model.value = choose("zeitmodell", ["primary","transfer"], "primary");
  let mode = choose("zeitmass", ["first","hold"], "first");
  let scenario = choose("richtung", ["up","down"], "up");
  const initial = Number(pageState.get("stunde"));
  if (Number.isInteger(initial) && pageState.has("stunde") && initial >= 0 && initial <= 72) slider.value = initial;
  common.checked = pageState.get("vergleichbar") === "1";
  const plot = $("#speedGraph");
  const name = {adapt: "TrioAdapt", trio: "Trio 1.1.0"};

  function draw() {
    const w = Math.max(220, Math.round(plot.getBoundingClientRect().width)), h = w > 470 ? 248 : 208;
    const hour = Number(slider.value), margin = 32, top = 14, end = h - 29;
    const data = model.value === "primary" ? TrioReport.responses : TrioReport.secondResponses;
    const cohort = Object.values(data[scenario]);
    const unavailable = cohort.filter(p => !p.trio[1]).length;
    const held = mode === "hold";
    const pairs = common.checked ? cohort.filter(p => p.adapt[1] && p.trio[1]) : cohort;
    const n = pairs.length;
    const x = t => Math.round((margin + t/72 * (w - margin - 15))*10)/10;
    const y = count => Math.round((end - count/n * (end-top))*10)/10;
    const tickList = arm => pairs.map(p => p[arm][held ? 2 : 0]).filter(t => t != null && t <= 864).sort((a,b) => a-b);
    const ticks = {adapt: tickList("adapt"), trio: tickList("trio")};
    const current = arm => ticks[arm].filter(t => t <= hour * 12).length;
    const path = arm => {
      let d = `M${x(0)} ${end}`;
      ticks[arm].forEach((t, i) => { d += `H${x(t/12)}V${y(i+1)}`; });
      return d + `H${x(72)}`;
    };
    const verticals = Array.from({length: 7}, (_,i) => i*12);
    const dots = ["adapt","trio"].map(arm => `
      <circle cx="${x(hour)}" cy="${y(current(arm))}" r="11" fill="var(--${arm})" opacity=".17"/>
      <circle cx="${x(hour)}" cy="${y(current(arm))}" r="5.8" fill="var(--${arm})" stroke="var(--night)" stroke-width="2.5"/>`).join("");
    plot.setAttribute("viewBox", `0 0 ${w} ${h}`);
    plot.innerHTML = `<defs>
      <linearGradient id="tintA" x1="0" x2="0" y1="0" y2="1">
        <stop stop-color="#55dcb2" stop-opacity=".25"/><stop offset="1" stop-color="#55dcb2" stop-opacity=".01"/>
      </linearGradient></defs>
      ${[0,.25,.5,.75,1].map(f => Math.round(n*f)).map(k => `<path class="grid" d="M${margin} ${y(k)}H${w-15}"/>
        <text class="axis" x="${margin-8}" y="${y(k)+4}" text-anchor="end">${k}</text>`).join("")}
      ${verticals.map(t => `<path class="grid grid-v" d="M${x(t)} ${top}V${end}"/>
        <text class="axis" x="${x(t)}" y="${h-6}" text-anchor="middle">${t}</text>`).join("")}
      <path d="${path("adapt")} V${end}H${margin}Z" fill="url(#tintA)"/>
      <path d="${path("adapt")}" class="curve line-a"/>
      <path d="${path("trio")}" class="curve line-b"/>
      <path stroke="currentColor" stroke-opacity=".7" stroke-width="1.2" d="M${x(hour)} 3V${end}"/>
      <rect x="${x(hour)-7}" y="1" width="14" height="6" rx="3" fill="currentColor"/>
      ${dots}`;
    $("#speedValues").innerHTML = ["adapt", "trio"].map((arm, i) =>
      `<div class="${i ? "b" : "a"}"><span>${name[arm]}</span><strong>${current(arm)}</strong> <small>von ${n}</small></div>`
    ).join("");
    $("#speedTime").textContent = `${held ? "Ab" : "Bis"} ${hour} h`;
    slider.setAttribute("aria-valuetext", `${held ? "Durchgehend ab" : "Erstmals bis"} Stunde ${hour}, ${current("adapt")} von ${n} bei TrioAdapt und ${current("trio")} bei Trio`);
    $("#speedDesc").textContent = (held
      ? "Der Faktor trifft ab dieser Stunde in jedem Fenster bis zum Ende von Tag sechs. "
      : "Gezählt wird der erste Treffer des internen Faktors bei festem Profil. ")+
      (!unavailable ? `Die Schwelle war für beide in allen ${n} Fällen erreichbar.`
        : common.checked ? `${n} der ${cohort.length} Paare bleiben für diesen Vergleich.`
        : `In ${unavailable} von ${n} Fällen konnte Trio die Schwelle rechnerisch nicht erreichen.`);
  }
  const save = () => storeState({richtung: scenario, stunde: slider.value, vergleichbar: common.checked ? "1" : "0",
                                 zeitmodell: model.value, zeitmass: mode});
  selectGroup(figure, "dir", scenario, value => { scenario = value; draw(); save(); });
  selectGroup(figure, "clockmode", mode, value => { mode = value; draw(); save(); });
  model.addEventListener("change", () => { draw(); save(); });
  slider.addEventListener("input", draw);
  slider.addEventListener("change", save);
  common.addEventListener("change", () => { draw(); save(); });
  $("#speedToggle").addEventListener("click", () => {
    const hint = $("#speedExplanation");
    hint.hidden = !hint.hidden;
    $("#speedToggle").setAttribute("aria-expanded", !hint.hidden);
  });
  draw();
  watchSize(plot, draw);
})();

(function outcomes() {
  const host = $("#results");
  let scenario = choose("bedarf",scenarios,"down"), policy = choose("pflege",["standard","fixed"],"standard");
  host.innerHTML = `<div class="controls">
    ${group(scenarios,"scenario","Verlauf des Insulinbedarfs")}
    ${group(["standard","fixed"],"policy","Manuelle Profilprüfung")}
  </div>
  <div id="resultData" aria-live="polite"></div>`;
  const formatPct = n => decimal(n,3) + " %";
  function draw() {
    const result = TrioReport.results[scenario+"-"+policy], matrix = TrioReport.clocks[scenario+"-"+policy].sensor0;
    const pulse = scenario.startsWith("pulse");
    const count = v => Math.round(v*32);
    const fixed = policy === "fixed";
    const days = scenario === "pulseUp" ? "d2_tbr70" : "d2_tir";
    const high = matrix[3]+matrix[7]+matrix[11]+matrix[15]-matrix.slice(12).reduce((a,b) => a+b);
    const tier = (metric, label, caption) => {
      const row = result[metric];
      const positive = metric === "tir" ? row.difference >= 0 : row.difference <= 0;
      const edits = metric === "edits";
      const texts = edits ? [count(row.left),count(row.right)] : [formatPct(row.left),formatPct(row.right)];
      return `<article class="metric">
        <span class="meter-name">${label}</span>
        <div class="two"><b>${edits && fixed ? "–" : texts[0]}</b><span>${edits && fixed ? "–" : texts[1]}</span></div>
        <div class="direction ${row.difference === 0 ? "" : positive ? "gain" : "loss"}">${edits
          ? fixed ? "Profil unverändert" : delta(count(row.difference),0)+" Änderungen"
          : delta(row.difference)+" Prozentpunkte"}</div><small>${caption}</small></article>`;
    };
    const notes = {
      down: fixed ? "Beide Regler verbrachten weniger als ein Prozent der Zeit unter 70 mg/dl. Mit TrioAdapt lagen die Werte länger über 180 mg/dl." :
        "Alle drei eingesparten Änderungen bei Minderbedarf entfielen auf ein einziges Profil, die Nummer 009.",
      up: fixed ? "Der Zielzeitgewinn beim Anstieg war ungleich verteilt. In elf von 32 Paaren verlor der erste Entwurf Zielzeit." :
        "In vier Paaren gab es weniger Änderungen, in 27 gleich viele und in einem mehr. Die mittlere Zielzeit nahm zu.",
      pulseUp: "Der höhere Bedarf endete nach 24 Stunden. Am Folgetag lag die Zeit unter 70 mg/dl um "+decimal(result[days].difference,3)+" Prozentpunkte höher.",
      pulseDown: "Am Tag nach der Rückkehr zum Ausgangsbedarf fehlten mit TrioAdapt im Mittel "+decimal(-result[days].difference*14.4,1)+" Minuten im Zielbereich.",
      stable: fixed ? "Der Bedarf blieb gleich und beide Profile waren fest. Auch hier können sich die Glukoseverläufe unterscheiden." : "Obwohl der Bedarf gleich blieb, unterschieden sich die Regler. Der Abstand bei den Änderungen zeigt sich bereits ohne Bedarfswechsel."
    };
    $("#resultData").innerHTML = `
      <div class="reading-key"><span class="a">TrioAdapt</span><span class="b">Trio 1.1.0</span>
      <span class="pairs">32 Paare · 6 Tage${pulse ? " · Änderung nur an Tag 1" : ""}</span></div>
      <div class="metric-row">
        ${tier("edits","Profiländerungen",fixed ? "Keine manuelle Prüfung" : "Summe über 32 Verläufe")}
        ${tier("tir","Zeit im Ziel","70 bis 180 mg/dl")}
        ${tier("tbr70","Niedrige Werte","Unter 70 mg/dl")}
        ${tier("tbr54","Sehr niedrige Werte","Unter 54 mg/dl")}
      </div>
      <div class="reading">
        <p>${notes[scenario]}</p>
        <div><span>Mittlere Differenz über sechs Tage</span>
        <dl>${[["Unter 70",result.tbr70.difference*86.4],["Im Ziel",result.tir.difference*86.4],["Über 180",high]].map(([label,v]) =>
          `<div><dt>${label}</dt><dd>${delta(v,1)} min</dd></div>`).join("")}</dl>
        </div>
      </div>`;
  }
  const changed = () => { draw(); storeState({bedarf:scenario, pflege:policy}); };
  selectGroup(host,"scenario",scenario, value => { scenario=value; changed(); });
  selectGroup(host,"policy",policy, value => { policy=value; changed(); });
  draw();

  const verdict = (ok, maybe=false) => `<span class="verdict ${ok ? "gain" : maybe ? "" : "loss"}">${ok ? "Erfüllt" : maybe ? "Offen" : "Verfehlt"}</span>`;
  const checks = [];
  for (const s of ["up","down"]) {
    for (const p of ["fixed","standard"]) {
      const entries = TrioReport.results[s+"-"+p];
      for (const m of ["tir","tbr70","tbr54","edits"]) {
        const entry = entries[m];
        if (!Object.hasOwn(entry,"point")) continue;
        checks.push(`<tr><th scope="row">${s === "up" ? "+25 %" : "−25 %"} · ${p === "fixed" ? "fest" : "täglich"}<br>${labelFor[m]}</th>
          <td>${delta(entry.difference)}<br>${verdict(entry.point)}</td>
          <td>${delta(entry.lo)} bis ${delta(entry.hi)}<br>${verdict(entry.interval==="meets",entry.interval==="uncertain")}</td></tr>`);
      }
    }
  }
  $("#criterionTable").innerHTML = `<table class="criteria"><thead><tr><th>Messgröße</th><th>Δ Mittel</th><th>95-%-Intervall</th></tr></thead><tbody>${checks.join("")}</tbody></table>`;
})();
