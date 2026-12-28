"use strict";

(function challenges() {
  const datasets = window.TrioChallenges;
  const labels = {
    settings:"Andere Schwellen für Profiländerungen",
    model:"Andere Modellannahmen",
    stress:"Zusätzliche Störungen"
  };
  const names = {
    strict:"Engere Schwellen",
    lenient:"Weitere Schwellen",
    quest:"Andere Ausgangsempfindlichkeit",
    noRescue:"Ohne Rettungsereignisse"
  };
  const contexts = {
    strict:"Die simulierte Tagesprüfung reagiert bereits auf kleinere Zeitanteile außerhalb des Zielbereichs.",
    lenient:"Die simulierte Tagesprüfung verlangt größere Zeitanteile außerhalb des Zielbereichs. Dadurch können Änderungen bei beiden Reglern ganz ausbleiben.",
    quest:"Die Anfangsempfindlichkeit stammt direkt aus dem virtuellen Profil. Das Profil bleibt während des gesamten Laufs fest.",
    noRescue:"Das Profil bleibt fest. Die Simulation unterdrückt die sonst modellierte Gabe von Rettungskohlenhydraten. Das ist eine rechnerische Gegenprobe ohne praktische Anwendung.",
    stress:"Diese Störung gehört zur Belastungsreihe. Für beide Verfahren bleibt das eingegebene Profil über sechs Tage unverändert."
  };
  const picker = $("#challengeCase");
  const cells = {};
  for (const [plan, list] of Object.entries(datasets)) {
    const group = document.createElement("optgroup");
    group.label = labels[plan];
    for (const item of list) {
      const mode = plan === "stress" ? "stress" : plan === "settings" ? item.policy : item.option;
      const name = (names[mode] ? names[mode] + " · " : "") + labelFor[item.scenario];
      const key = mode+"-"+item.scenario;
      const compact = {strict:"Enger", lenient:"Weiter", quest:"Profil", noRescue:"Ohne Rettung"}[mode];
      cells[key] = {...item, mode, plan, name};
      const sign = {up:"+25 %", down:"−25 %", stable:"Stabil"}[item.scenario];
      group.append(new Option(compact && sign ? compact + " · " + sign : name, key));
    }
    picker.append(group);
  }
  $("#challengeSize").textContent = Object.keys(cells).length + " Zusatzversuche mit je 16 Paaren";
  picker.value = choose("zusatz",Object.keys(cells),"lenient-down");
  let signal = choose("zusatzsignal",["sensor","plasma"],"sensor");
  if (location.hash === "#belastung" || pageState.has("zusatz")) $("#belastung").open = true;

  function show() {
    const cell = cells[picker.value];
    let detail = contexts[cell.mode];
    if (cell.scenario === "gap") detail += " Täglich fehlen vier Stunden Sensordaten. Sensorzeiten beziehen sich nur auf die übrigen 20 Stunden, Modellzeiten auf den ganzen Tag.";
    const caption = document.createElement("b");
    caption.textContent = cell.name;
    $("#challengeContext").replaceChildren(caption, " ", detail);
    const button = $("#openStress");
    $("#stressBridge").hidden = cell.mode !== "stress" || !window.curves_stress;
    button.dataset.disturbance = cell.scenario;
    button.dataset.signal = signal;
    const values = cell.values;
    const sensor = signal === "sensor";
    const metric = key => {
      const v = values[(sensor ? "" : "plasma_")+key];
      const d = v.left-v.right;
      const good = key === "tir" ? v.higher : v.lower;
      const bad = key === "tir" ? v.lower : v.higher;
      const color = d === 0 ? "" : (key === "tir" ? d > 0 : d < 0) ? "gain" : "loss";
      const names = {tir:"70 bis 180 mg/dl", tbr70:"Unter 70 mg/dl", tbr54:"Unter 54 mg/dl"};
      return `<article>
        <h4>${names[key]}</h4>
        <div class="challenge-difference ${color}">${delta(d)} <small>Prozentpunkte</small></div>
        <p>(${delta(v.lo)} bis ${delta(v.hi)})</p>
        <dl><div><dt>TrioAdapt</dt><dd>${decimal(v.left,3)} %</dd></div>
        <div><dt>Trio 1.1.0</dt><dd>${decimal(v.right,3)} %</dd></div></dl>
        <div class="challenge-dots" aria-hidden="true">${Array.from({length:16},(_,i)=>
          `<i class="${i < good ? "better" : i >= 16-bad ? "worse" : ""}"></i>`).join("")}</div>
        <p>${good} besser · ${16-good-bad} gleich · ${bad} schlechter</p></article>`;
    };
    const count = (metric,label,explanation) => {
      const v = values[metric];
      return `<div><dt>${label}</dt><dd>${explanation || `${v.left} / ${v.right}`}</dd></div>`;
    };
    $("#challengeResults").innerHTML =
      `<div class="challenge-columns">${["tir","tbr70","tbr54"].map(metric).join("")}</div>
       <p>Über 16 Paare · TrioAdapt / Trio 1.1.0</p>
       <dl class="challenge-counts">
         ${count("edits","Profiländerungen",cell.policy === "fixed" ? "Festes Profil" : "")}
         ${count("rescues","Simulierte Rettungen",cell.mode === "noRescue" ? "Ausgeschaltet" : "")}
       </dl>`;
  }
  selectGroup($("#challengeSignal"),"channel",signal,value => {
    signal = value;
    show();
    storeState({zusatz:picker.value,zusatzsignal:signal});
  });
  picker.addEventListener("change",() => { show(); storeState({zusatz:picker.value}); });
  show();
})();
