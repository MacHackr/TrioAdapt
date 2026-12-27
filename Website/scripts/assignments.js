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
  const goalField = $("#boundGoal");
  const defaultGoal = () => plan === "transfer" ? "up-tbr70" : "down-tir";
  goalField.value = choose("wahlziel",[...goalField.options].map(option => option.value),defaultGoal());
  goalField.addEventListener("change",() => { boundsChart(); storeState({wahlziel:goalField.value}); });
  slider.value = choose("anzahl",groups[plan].counts.map((_,i) => String(i)),"8");
  if (location.hash === "#auswahl" || ["anzahl","wahlziel","wahlgruppe","wahlprofil"].some(k => pageState.has(k))) section.open = true;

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
      <p>${decimal(total("main"))} Zuordnungen erfüllen die 14 Hauptbedingungen. ${total("main_each_profile") ?
        "Bei " + decimal(total("main_each_profile")) + " davon halten auch alle acht Profile einzeln die zwölf Zeitbedingungen ein." :
        "Bei keiner davon halten alle acht Profile einzeln die zwölf Zeitbedingungen ein."} ${total("main_return") === 0 ?
        "Keine der " + decimal(total("main")) + " Zuordnungen erfüllt auch die Bedingungen nach beiden kurzen Wechseln." :
        decimal(total("main_return")) + " der " + decimal(total("main")) + " erfüllen auch die Bedingungen nach beiden kurzen Wechseln."}</p>`;
  }

  function boundsChart() {
    const data = groups[plan];
    const goal = $("#boundGoal").value;
    const edits = goal.endsWith("edits");
    const more = goal.endsWith("tir");
    const slots = edits ? ["standard"] : buttons;
    const values = data.bounds[`${goal}-${edits ? "standard" : policy}`];
    const total = values.reduce((a,b) => a+b,0);
    const limit = Math.max(1,...slots.flatMap(k => data.bounds[`${goal}-${k}`].map(Math.abs)));
    const n = data.starts*8;
    const units = edits ? "Änderungen" : "Minuten";
    $("#boundPolicies").hidden = edits;
    $("#boundUnits").textContent = `Beste Differenz je Profil in ${units}, über ${data.starts} Startwerte summiert. ${more ? "Mehr Zielzeit ist günstiger." : edits ? "Weniger Änderungen sind günstiger." : "Weniger Zeit unter der Grenze ist günstiger."}`;
    $("#boundChart").innerHTML = values.map((value,i) =>
      `<div class="assign-bound"><span>${data.profiles[i]}</span>
        <div aria-hidden="true"><i class="${value < 0 ? "left" : "right"} ${(more ? value > 0 : value < 0) ? "gain" : "loss"}" style="width:${50*Math.abs(value)/limit}%"></i></div>
        <b>${delta(value,0)}</b></div>`).join("");
    const impossible = more ? total < 0 : edits ? total >= 0 : total > 0;
    const unit = edits && Math.abs(total) === 1 ? "Änderung" : units;
    $("#boundNet").innerHTML = `<b>${delta(total,0)} ${unit}</b> über ${n} Fälle${edits ? " bei täglicher Prüfung" : ""}.
      Im Mittel sind das ${more ? "höchstens" : "mindestens"} ${delta(total/n,2)} ${units} je Sechstageverlauf.
      ${impossible ? "Schon diese Bedingung lässt sich ohne das Original nicht erfüllen." :
        "Dieses Einzelziel wäre erreichbar. Für alle anderen Bedingungen könnte eine andere Zuordnung nötig sein."}`;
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
      if (value !== plan) {
        plan = value;
        goalField.value = defaultGoal();
        renderGroup();
        storeState({wahlgruppe:plan, wahlziel:goalField.value});
      }
    });
  }
  $("#boundPolicies").innerHTML = group(buttons,"bound","Profilpflege für die Einzelgrenze");
  selectGroup($("#boundPolicies"),"bound",policy,value => {
    policy = value;
    boundsChart();
    storeState({wahlprofil:policy});
  });
  slider.addEventListener("input",() => { redrawCounts(); storeState({anzahl:slider.value}); });
  renderGroup();
})();
