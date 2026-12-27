"use strict";

(function profileChoice() {
  const section = $("#auswahl");
  const groups = window.profileAssignments;
  const plans = Object.keys(groups);
  const buttons = ["fixed", "standard"];
  const slider = $("#assignNumber");
  const modes = {
    profile: "Je Profil",
    profile_or_trio: "Je Profil oder Trio",
    uniform: "Einheitlich",
    uniform_or_trio: "Einheitlich oder Trio"
  };
  let plan = choose("wahlgruppe",plans,"primary");
  let policy = choose("wahlprofil",buttons,"standard");
  slider.value = choose("anzahl",groups[plan].counts.map((_,i) => String(i)),"8");
  if (location.hash === "#auswahl" || pageState.has("anzahl")) section.open = true;

  function redrawCounts() {
    const k = Number(slider.value);
    const list = groups[plan].counts;
    const c = list[k];
    const total = field => list.reduce((sum,row) => sum + row[field],0);
    $("#assignNumberText").textContent = k;
    slider.setAttribute("aria-valuetext",`${k} von 8 Profilen mit Lernverfahren, ${8-k} mit Trio 1.1.0`);
    $("#assignMarks").innerHTML = Array.from({length:8},(_,i) =>
      `<i class="${i < k ? "learner" : ""}"></i>`).join("");
    $("#assignTotal").innerHTML = `<b>${decimal(c.draws)}</b> ${c.draws === 1 ? "Zuordnung" : "Zuordnungen"} insgesamt`;
    const row = (key,title) => `<div class="assign-row">
      <div><span>${title}</span><b>${decimal(c[key])}</b></div>
      <span class="assign-meter" aria-hidden="true"><i style="width:${c[key]/c.draws*100}%"></i></span>
    </div>`;
    $("#assignOut").innerHTML = row("fewer","Weniger Änderungen in beiden Richtungen") +
      row("sensor","Alle zwölf Zeitbedingungen") +
      row("main","Beides zusammen") +
      row("main_return","Auch nach beiden kurzen Wechseln");
    $("#assignConclusion").innerHTML = `<p><b>Über alle neun Stufen hinweg</b></p>
      <p>${decimal(total("main"))} Zuordnungen erfüllen die 14 Hauptbedingungen. Bei ${decimal(total("main_each_profile"))}
      davon halten auch alle acht Profile einzeln die zwölf Zeitbedingungen ein. ${total("main_return") === 0 ?
        "Keine der " + decimal(total("main")) + " Zuordnungen erfüllt auch die Bedingungen nach beiden kurzen Wechseln." :
        decimal(total("main_return")) + " der " + decimal(total("main")) + " erfüllen auch die Bedingungen nach beiden kurzen Wechseln."}</p>`;
  }

  function boundsChart() {
    const data = groups[plan];
    const values = data.bounds["down-"+policy];
    const total = values.reduce((a,b) => a+b,0);
    const limit = Math.max(1,...buttons.flatMap(k => data.bounds["down-"+k].map(Math.abs)));
    const n = data.starts*8;
    $("#boundUnits").textContent = `Beste Differenz je Profil in Minuten, über ${data.starts} Startwerte summiert`;
    $("#boundChart").innerHTML = values.map((value,i) =>
      `<div class="assign-bound"><span>${data.profiles[i]}</span>
        <div aria-hidden="true"><i class="${value < 0 ? "loss" : "gain"}" style="width:${50*Math.abs(value)/limit}%"></i></div>
        <b>${delta(value,0)}</b></div>`).join("");
    $("#boundNet").innerHTML = `<b>${delta(total,0)} Minuten</b> über ${n} Fälle. Im Mittel sind das höchstens
      ${delta(total/n,2)} Minuten je Sechstageverlauf.
      ${total < 0 ? "Schon für die Zielzeit allein reicht keine Zuordnung ohne das Original." :
        "Diese Grenze bezieht sich allein auf die Zielzeit. Sie sagt nichts über die Einhaltung der übrigen Bedingungen."}`;
  }

  function renderGroup() {
    redrawCounts();
    boundsChart();
    const data = groups[plan];
    $("#assignHeldNote").textContent = `Jeder der ${data.starts} Startwerte wurde einmal für alle Profile ausgeblendet.
      Ausgewählt wurde anhand der übrigen Simulationen, gewertet nur der jeweils ausgeblendete Teil.
      Die Zahlen für die Änderungen sind Differenzen zu Trio über alle ${data.starts*8} Fälle. Negative Werte bedeuten weniger Eingriffe.`;
    $("#assignHeld").innerHTML = `<table><thead><tr>
      <th scope="col">Auswahl</th><th scope="col">Zeiten</th><th scope="col">Anstieg</th><th scope="col">Rückgang</th>
      <th scope="col">Gesamt</th></tr></thead><tbody>${Object.entries(modes).map(([key,title]) => {
        const [times,up,down] = data.held[key];
        return `<tr><th scope="row">${title}</th>
          <td data-field="Zeitbedingungen">${times}/12</td><td data-field="Änderungen Anstieg">${delta(up,0)}</td>
          <td data-field="Änderungen Rückgang">${delta(down,0)}</td>
          <td data-field="Gesamt">${times + Number(up<0) + Number(down<0)}/14</td></tr>`;
      }).join("")}</tbody></table>`;
  }
  if (plans.length > 1) {
    const host = $("#assignGroups");
    host.innerHTML = `<div class="seg" role="group" aria-label="Profile für die Verfahrenswahl">${plans.map(name =>
      `<button type="button" data-choice="${name}">${name === "primary" ? "Hauptgruppe" : "Übertragung"}</button>`).join("")}</div>`;
    selectGroup(host,"choice",plan,value => {
      plan = value;
      renderGroup();
      storeState({wahlgruppe:plan});
    });
  }
  $("#boundPolicies").innerHTML = group(buttons,"bound","Profilpflege für die obere Grenze");
  selectGroup($("#boundPolicies"),"bound",policy,value => {
    policy = value;
    boundsChart();
    storeState({wahlprofil:policy});
  });
  slider.addEventListener("input",() => { redrawCounts(); storeState({anzahl:slider.value}); });
  renderGroup();
})();
