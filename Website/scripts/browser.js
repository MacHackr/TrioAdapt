"use strict";

(function browser() {
  const datasets = {
    primary: "Hauptstudie · TA01", transfer: "Modellwechsel · TA03", validation: "Prognose · TA04",
    cadence: "Zwei Prüfungen · TA05", coordination: "Mahlzeiten · TA07", offset: "Startprofil · TA11",
    stress: "Störungen · TA01"
  };
  const names = {adapt:"TrioAdapt", combined:"Kombination", memory:"Gedächtnis", regime:"Wechselfilter"};
  const notes = {
    primary: "Erster Entwurf im virtuellen Stoffwechselmodell aus der Hauptstudie.",
    transfer: "Derselbe Entwurf in einem zweiten Modell nach Hovorka.",
    validation: "Veränderliche Bedarfsschätzung und Korrektur von Prognosefehlern in acht neuen Hovorka-Profilen.",
    cadence: "Die Kombination und Trio bekommen je zwei statt fünf Prüftermine.",
    coordination: "Eine gelernte Mahlzeitenerinnerung verändert auch die simulierte Reaktion auf Mahlzeiten.",
    offset: "Der Wechselfilter startet mit einem absichtlich versetzten Profil.",
    stress: "Erster Entwurf unter kurzen, starken oder zeitlich veränderlichen Störungen."
  };
  const available = Object.keys(datasets).filter(name => window["curves_"+name]);
  const presets = [
    ["Am Tag danach","primary","009/4104","pulseDown","fixed",2,"sensor"],
    ["Sensor und Modell","validation","202/9101","down","standard",0,"sensor"],
    ["Mehr Zeit unter 70","coordination","308/9201","down","standard",0,"sensor"],
    ["Startwert zu hoch","offset","401/9302","down","standard",0,"factor"],
    ["Messlücken","stress","003/5101","gap","fixed",1,"sensor"]
  ].filter(row => available.includes(row[1]));
  const dayKeys = [1,2,3,4,5,6,0];
  const measures = ["sensor","model","factor"];
  const days = $("#dayControls"), views = $("#signalChoice"), quick = $("#presets");
  const controls = ["study","case","event","action"].map(n => $("#"+n+"Choice"));
  const [study, profile, event, action] = controls, slider = $("#trialTick");
  let plan = choose("reihe", available, "primary");
  let key = pageState.get("fall") || "009/4104";
  let scenario = pageState.get("szenario") || "pulseDown", policy = pageState.get("profil") || "fixed";
  let day = +choose("tag",dayKeys.map(String),"2"), view = choose("sicht",measures,"sensor");
  let pair, record, learner, inFlight = 0, index = 0, inspect = null;
  let loaded = false;
  const initialTick = Number(pageState.get("punkt"));
  const getEvent = () => scenario+"-"+policy;
  const match = list => list.findIndex(x => x[1] === plan && x[2] === key &&
    x[3] === scenario && x[4] === policy && x[5] === day);
  const title = () => day ? "Tag "+day : "Alle sechs Tage";

  function save() {
    storeState({reihe:plan,fall:key,szenario:scenario,profil:policy,tag:day,sicht:view,punkt:index});
    $("#copyStatus").textContent = "";
    $("#copyField").hidden = true;
  }
  function selectInputs() {
    record = window["curves_"+plan];
    learner = names[record.arm];
    const keys = Object.keys(record.cases);
    key = keys.includes(key) ? key : keys[0];
    const pairs = Object.keys(record.cases[key]).map(id => id.split("-"));
    const trials = Object.keys(labelFor).filter(label => pairs.some(p => p[0] === label));
    scenario = trials.includes(scenario) ? scenario : trials[0];
    const policies = pairs.filter(p => p[0] === scenario).map(p => p[1]);
    policy = policies.includes(policy) ? policy : policies[0];
    if (!trials.length || !policies.length) throw new Error("Missing experiment");
    study.innerHTML = options(available,plan,datasets);
    profile.innerHTML = options(keys,key,Object.fromEntries(keys.map(k => [k,k.replace("/"," / ")])));
    event.innerHTML = options(trials,scenario);
    action.innerHTML = options(policies,policy,{standard:"Täglich",fixed:"Fest",spaced:"Zwei Termine"});
    action.disabled = policies.length === 1;
    $("#trialNote").textContent = notes[plan] + (plan !== "offset" ? "" :
      key.endsWith("/9301") ? " Der nominelle Startwert liegt 15 % tiefer." : " Der nominelle Startwert liegt 15 % höher.");
  }

  function showTotals() {
    const signal = view === "model" ? "model" : "sensor";
    const {rows, missing, observed} = TrialPair.summarize(pair,day,signal);
    const labels = ["Im Ziel","Unter 70","Unter 54","Über 180"];
    const low = ["sensor","model"].map(type => TrialPair.summarize(pair,day,type).rows[1].net);
    const contrast = low[0]*low[1] < 0 && !TrialPair.summarize(pair,day,"sensor").missing
      ? `<p class="disagreement">Die beiden Messgrößen zeigen in unterschiedliche Richtungen. Unter 70 mg/dl beträgt die Differenz am Sensor <strong>${delta(low[0],0)} min</strong>, im Modell <strong>${delta(low[1],0)} min</strong>.</p>`
      : "";
    const once = i => pair[i].edits.map(t => 1+t/TrialPair.daySize);
    const edits = i => once(i).length ? "Tag "+once(i).join(", ") : "keine";
    const minute = n => decimal(n)+" min";
    const net = (r,k) => `<span class="${r.net === 0 ? "" : (k ? r.net < 0 : r.net > 0) ? "gain" : "loss"}">${delta(r.net,0)} min</span>`;
    $("#periodTotals").innerHTML = `<h4>${title()} · ${signal === "sensor" ? "Sensor" : "Modell"} im Vergleich</h4>
      <dl class="areas">${rows.map((r,k) => `<div><dt>${labels[k]}</dt><dd>${net(r,k)}</dd>
        <dd><span class="a"><span class="sr-only">${learner} </span>${decimal(r.total[0])}</span>
          <span aria-hidden="true"> / </span><span class="b"><span class="sr-only">Trio </span>${minute(r.total[1])}</span></dd></div>`).join("")}</dl>
      <p class="graph-hint">Differenz zwischen ${learner} und Trio. ${missing ? minute(missing)+" ohne Sensordaten bleiben unbewertet. " : ""}
        Werte unter 54 sind auch in „Unter 70“ enthalten.</p>${contrast}`;
    $("#periodOverlap").innerHTML = `<div class="overlap-body">
      <p>${minute(observed)} gemeinsame Messzeit. Die Differenz ergibt sich aus der Zeit, in der nur eines der Verfahren im jeweiligen Bereich liegt.</p>
      <table>
        <caption class="sr-only">Minuten im jeweiligen Glukosebereich</caption>
        <thead><tr><th scope="col">mg/dl</th><th scope="col">Beide</th><th scope="col" class="a">Nur ${learner}</th><th scope="col" class="b">Nur Trio</th></tr></thead>
        <tbody>${rows.map((r,k) => `<tr><th scope="row">${k === 0 ? "70–180" : labels[k]}</th>
          <td>${decimal(r.both)}</td><td>${decimal(r.only[0])}</td><td>${decimal(r.only[1])}</td></tr>`).join("")}</tbody>
      </table>
      <h4>Im gesamten Sechstageversuch</h4>
      <p>Profiländerungen bei ${learner} · ${edits(0)}. Bei Trio · ${edits(1)}.
        Simulierte Rettungsereignisse bei ${learner} und Trio · ${pair[0].rescueCount} und ${pair[1].rescueCount}.</p>
      <p>Beide Seiten beginnen mit denselben äußeren Vorgaben. Die Entscheidungen verändern den weiteren Verlauf schon während der zwei Einlauftage. Die angezeigte Uhrzeit ist die simulierte Ortszeit.</p></div>`;
  }

  function draw() {
    if (!loaded) return;
    inspect = trialPlot(pair,day,view,record.start[key],learner,index);
  }
  function display() {
    if (!loaded) return;
    setDay(String(day));
    setView(view);
    setExample(String(match(presets)));
    $("#leftName").textContent = learner;
    $("#graphTitle").textContent = {
      sensor:"Sensorglukose · mg/dl", model:"Glukose im Modell · mg/dl", factor:"Interner Faktor · Änderung zum Ausgangswert"
    }[view];
    const missing = TrialPair.summarize(pair,day,"sensor").missing;
    $("#graphDesc").textContent = {
      sensor:"Grün markiert den Zielbereich von 70 bis 180 mg/dl."+
        (missing ? " Schraffierte Abschnitte haben keine Messwerte." : "")+
        " Den Zeitzeiger verschieben oder mit den Pfeiltasten bewegen.",
      model:"Die Modellglukose ist nur in vier Bereichen archiviert. Jeder Schritt zeigt eine Klasse zum Messzeitpunkt. Der Sensor kann davon abweichen.",
      factor:"Änderung gegenüber dem eigenen mittleren Faktor am letzten Einlauftag (Median). Die Werte beschreiben interne Schätzungen. Die Zeitanteile darunter beziehen sich auf den Sensor."
    }[view];
    showTotals();
    returnProbe(plan,key,scenario,policy,view);
    draw();
  }
  function centerTick() {
    const [start,end] = TrialPair.interval(day);
    return Math.floor((start+end)/2);
  }

  async function loadPair(first = false) {
    const token = ++inFlight;
    loaded = false;
    inspect = null;
    $("#traceLab").setAttribute("aria-busy","true");
    $("#traceStatus").hidden = false;
    $("#traceStatus").textContent = "Verlauf wird geladen …";
    try {
      selectInputs();
      const next = await TrialPair.decode(record.cases[key][getEvent()]);
      if (token !== inFlight) return;
      pair = next;
      const [start,end] = TrialPair.interval(day);
      index = first && pageState.has("punkt") && Number.isInteger(initialTick) &&
              initialTick >= start && initialTick < end ? initialTick : centerTick();
      loaded = true;
      $("#traceStatus").hidden = true;
      $("#traceOutput").hidden = false;
      display();
      if (!first) save();
    } catch (error) {
      if (token !== inFlight) return;
      loaded = false;
      $("#traceStatus").hidden = false;
      $("#traceStatus").textContent = typeof DecompressionStream === "undefined"
        ? "Die einzelnen Kurven benötigen einen aktuellen Browser mit GZIP-Unterstützung. Die Vergleichstabellen sind unten verlinkt."
        : "Der Einzelfall ließ sich nicht vollständig lesen. Bitte die Website neu laden oder die verlinkte Vergleichstabelle verwenden.";
      $("#traceOutput").hidden = true;
      console.error(error);
    } finally {
      if (token === inFlight) $("#traceLab").setAttribute("aria-busy","false");
    }
  }

  days.innerHTML = dayKeys.map(d => `<button type="button" data-day="${d}" aria-label="${d ? "Tag "+d : "Alle sechs Tage"}">${d ? d === 1 ? "Tag 1" : d : "Alle"}</button>`).join("");
  quick.innerHTML = presets.map((row,k) => `<button type="button" data-preset="${k}">${row[0]}${icon("arrow")}</button>`).join("");
  const setDay = selectGroup(days,"day",String(day),d => {
    day = +d;
    const [start,end] = TrialPair.interval(day);
    if (index < start || index >= end) index = start + (index%TrialPair.daySize);
    display();
    save();
  });
  const setView = selectGroup(views,"view",view,next => { view = next; display(); save(); });
  const setExample = selectGroup(quick,"preset",String(match(presets)),k => {
    [,plan,key,scenario,policy,day,view] = presets[+k];
    loadPair();
  });
  $("#openStress").addEventListener("click", async event => {
    const { disturbance, signal } = event.currentTarget.dataset;
    const start = "003/5101";
    if (!window.curves_stress?.cases[start]?.[disturbance+"-fixed"]) return;
    plan = "stress";
    key = start;
    scenario = disturbance;
    policy = "fixed";
    day = 0;
    view = signal === "plasma" ? "model" : "sensor";
    const pending = loadPair();
    const sequence = inFlight;
    await pending;
    if (sequence !== inFlight) return;
    study.focus({preventScroll:true});
    $("#traceLab").scrollIntoView();
  });
  for (const control of controls) control.addEventListener("change", () => {
    plan = study.value;
    key = profile.value;
    scenario = event.value;
    policy = action.value;
    loadPair();
  });
  slider.addEventListener("input",() => { index = +slider.value; inspect?.(); });
  slider.addEventListener("change",save);
  $("#export").addEventListener("click",() => {
    if (!loaded) return;
    const csv = TrialPair.csv(pair,day,record.start[key],plan,key,getEvent(),record.arm);
    download(`TrioAdapt-${plan}-${key.replace("/","-")}-${getEvent()}-${day?"Tag"+day:"gesamt"}.csv`,csv);
  });
  $("#copyTrial").addEventListener("click",async () => {
    if (!loaded) return;
    save();
    if (!hasPageAddress) {
      $("#copyStatus").textContent = "Diese Ansicht hat keine eigene Adresse. Der CSV-Export bleibt verfügbar.";
      return;
    }
    const url = new URL(location.href);
    url.hash = "verlauf";
    url.search = pageState.toString();
    const local = location.protocol === "file:";
    try {
      await navigator.clipboard.writeText(url.href);
      $("#copyStatus").textContent = local ? "Lokale Adresse kopiert. Sie gilt nur auf diesem Gerät." : "Link kopiert.";
    } catch {
      $("#copyField").hidden = false;
      $("#trialUrl").value = url.href;
      $("#trialUrl").select();
      $("#copyStatus").textContent = local ? "Diese Adresse ist nur lokal gültig." : "Link zum Kopieren ausgewählt.";
    }
  });
  watchSize($("#trialGraph"),draw);
  loadPair(true);
})();
