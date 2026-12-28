"use strict";

(function compareVariants() {
  const available = ["primary","transfer","validation","coordination","offset","dynamic"].filter(k => TrioComparisons[k]);
  const names = {
    primary:"Hauptgruppe · TA01", transfer:"Modellwechsel · TA03", validation:"Neue Profile · TA04",
    coordination:"Mahlzeiten · TA07", offset:"Startprofil · TA11", dynamic:"Dynamische Empfindlichkeit · TA02"
  };
  const notes = {
    primary:"Die Hauptgruppe enthält vier Startwerte je virtuellem Profil. Spätere Entwürfe kannten bereits die ersten Ergebnisse dieser Gruppe.",
    transfer:"Das Hovorka-Modell prüft die Übertragbarkeit bei anderer Wirkungsdynamik. Jedes Profil hat zwei Startwerte.",
    validation:"In dieser Gruppe war die Kombination die vorab gewählte Variante. Jeder Fall verwendet ein anderes Hovorka-Profil.",
    coordination:"Hier steht das Mahlzeitengedächtnis im Mittelpunkt. Die acht Profile waren von der Auswahl getrennt.",
    offset:"Jedes der vier Hovorka-Profile beginnt einmal mit niedrigerer und einmal mit höherer nomineller Vorgabe. Der Wechselfilter stand vorab im Mittelpunkt.",
    dynamic:"Der erste Entwurf bleibt gleich. Trio nutzt zwei Formeln für die dynamische Empfindlichkeit und eine simulierte Vorgeschichte der Tagesmengen. Bei Mehrbedarf und täglicher Prüfung hat der erste Entwurf fünf Änderungen, Trio je nach Formel sechs oder vier. Mit Autosens waren es acht."
  };
  const titles = {
    adapt:"Erster Entwurf", combined:"Kombination", memory:"Mahlzeitengedächtnis", regime:"Wechselfilter",
    regimeMemory:"Filter mit Gedächtnis", pool:"Gewichtete Prognosen", onlineBand:"Lernende Grenzen",
    logarithmic:"Trio logarithmisch", sigmoid:"Trio sigmoid"
  };
  const ideas = {
    adapt:"Der Regler schätzt Bedarf und Unsicherheit aus der jüngsten Wirkungsgeschichte. Seine Entscheidungslogik unterscheidet sich grundlegend von der des Originals.",
    combined:"Eine reversible Schätzung kann zurückgenommen werden. Eine zweite Komponente passt die Prognose an bereits beobachtete Fehler an.",
    memory:"Frühere Mahlzeiten geben Hinweise auf die spätere Reaktion. Dadurch ändert sich auch, wie der Regler gemeldete Mahlzeiten im Modell berücksichtigt.",
    regime:"Der Filter vergleicht mögliche Erklärungen für Abweichungen. Dazu zählen Messfehler, kurze Störungen und dauerhafte Veränderungen.",
    regimeMemory:"Hier bestimmen die geschätzte Dauer des Wechsels und das Mahlzeitengedächtnis gemeinsam die virtuellen Entscheidungen.",
    pool:"Fünf Modelle sagen die nächste Stunde voraus. Erst wenn die Beobachtungen eingetroffen sind, werden die Gewichte anhand der Fehler aktualisiert.",
    onlineBand:"Der Regler lernt die untere und obere Grenze seiner Vorhersage getrennt. Auch eine genauere Prognose kann zu schlechteren Glukoseverläufen führen.",
    logarithmic:"Trio berücksichtigt die bisherige simulierte Gesamtmenge mit seiner logarithmischen Variante der dynamischen Empfindlichkeit.",
    sigmoid:"Trio verwendet die S-förmige Variante seiner dynamischen Empfindlichkeit. Die zugrunde liegenden virtuellen Situationen sind dieselben wie im Hauptvergleich."
  };
  const first = {primary:"adapt", transfer:"adapt", validation:"combined", coordination:"memory", offset:"regime", dynamic:"logarithmic"};
  const reports = {adapt:"Analysis",combined:"TA04",memory:"TA07",regime:"TA10/Reference",
    regimeMemory:"TA10/Reference",pool:"TA21",onlineBand:"TA22",logarithmic:"TA02",sigmoid:"TA02"};
  let plan = choose("gruppe", available, "primary");
  const isVariant = () => plan === "dynamic";
  const method = row => isVariant() ? row.right : row.left;
  const keys = () => TrioComparisons[plan].map(method);
  let arm = choose("variante",keys(),first[plan]);
  const field = $("#otherPlan"), event = $("#otherEvent"), care = $("#otherChecks"), signal = $("#otherSignal");
  field.innerHTML = options(available,plan,names);
  event.innerHTML = options(scenarios,choose("lage",scenarios,"down"));
  care.innerHTML = options(["standard","fixed"],choose("manuell",["standard","fixed"],"standard"));
  signal.innerHTML = options(["sensor","model"],choose("messung",["sensor","model"],"sensor"),{
    sensor:"Sensor",model:"Modell"
  });
  const result = row => row.data[event.value+"-"+care.value];
  const metric = key => (signal.value === "model" ? "plasma_" : "") + key;
  const direction = (n,k) => n === 0 ? "" : (k === "tir" ? n > 0 : n < 0) ? "gain" : "loss";
  const eventTotal = (n,row) => Math.round(n*row.pairs);
  const eventCell = (key,row) => result(row)[key].slice(0,2).map(n => eventTotal(n,row)).join(" / ");
  const fixed = () => care.value === "fixed";
  const current = () => TrioComparisons[plan].find(r=>method(r) === arm);
  const save = () => storeState({gruppe:plan,variante:arm,lage:event.value,manuell:care.value,messung:signal.value});

  function focus() {
    const row = current(), values = result(row);
    $$("#methodLines [data-method]").forEach(b=>{
      const chosen = b.dataset.method === arm;
      b.setAttribute("aria-pressed",chosen);
      b.closest("tr").classList.toggle("chosen",chosen);
    });
    const [passed, supported] = row.passes;
    const label = isVariant() ? "Erster Entwurf im Vergleich mit "+titles[arm] : titles[arm]+" im Vergleich mit Trio";
    $("#methodFocus").innerHTML = `<div class="method-facts">
      <div><h4>${label}</h4><p>${ideas[arm]}</p></div>
      <dl>
        <div><dt>Erfüllte Bedingungen</dt><dd>${passed} / 14</dd></div>
        <div><dt>Mit Einzelintervall erfüllt</dt><dd>${supported} / 14</dd></div>
        <div><dt>Simulierte Rettungen</dt><dd>${eventCell("rescues",row)}</dd></div>
      </dl></div>
      <details class="fold estimates">
        <summary><span>Messwerte und Unsicherheit</span><i aria-hidden="true"></i></summary>
        <table>
          <caption class="sr-only">Zeitanteile von Entwurf und Referenz und Intervall der Differenz</caption>
          <thead><tr><th scope="col">Bereich</th><th scope="col">Entwurf / Trio</th><th scope="col">95-%-Intervall für Δ</th></tr></thead>
          <tbody>${["tir","tbr70","tbr54"].map(key => {
            const [a,b,,lo,hi] = values[metric(key)];
            return `<tr><th scope="row">${key === "tir" ? "Im Ziel" : labelFor[key]}</th>
              <td>${decimal(a,3)} % / ${decimal(b,3)} %</td><td>${delta(lo)} bis ${delta(hi)}</td></tr>`;
          }).join("")}</tbody>
        </table>
        <p>Jeweils 10.000 gepaarte Ziehungen auf Ebene der virtuellen Profile. Nur ${row.subjects} Profile sind enthalten. Die Intervalle beziehen sich auf die einzelne Differenz in Prozentpunkten.</p>
        <p><a data-doc="Results/${reports[arm]}/README.md">Verfahren und Befunde ↗</a>
        <a data-doc="Results/${row.source}">Ausgangstabelle ↗</a></p>
      </details>`;
    updateLinks();
  }
  function draw() {
    const row = current();
    $("#otherNote").textContent = notes[plan]+" "+row.pairs+" Paare je Zeile. "+
      (isVariant() ? "Differenz zwischen erstem Entwurf und der genannten Trio-Variante." : "Differenz zwischen Entwurf und Trio 1.1.0.")+
      " Ereignisse in der Reihenfolge Entwurf / Trio. Eine Zeile auswählen, um Einzelheiten zu sehen.";
    $("#methodLines").innerHTML = `<table>
      <caption class="sr-only">${names[plan]} · ${labelFor[event.value]} · ${labelFor[care.value]} · ${signal.value === "model" ? "Modell" : "Sensor"}</caption>
      <thead><tr><th scope="col">${isVariant()?"Referenz":"Verfahren"}</th><th scope="col">Δ im Ziel</th><th scope="col">Δ unter 70</th><th scope="col">Δ unter 54</th><th scope="col">Änderungen</th></tr></thead>
      <tbody>${TrioComparisons[plan].map(r => {
        const cells = result(r);
        return `<tr><th scope="row"><button type="button" aria-controls="methodFocus" data-method="${method(r)}">${titles[method(r)]}</button></th>
          ${["tir","tbr70","tbr54"].map(k => `<td class="${direction(cells[metric(k)][2],k)}">${delta(cells[metric(k)][2])}</td>`).join("")}
          <td>${fixed()?"–":eventCell("edits",r)}</td></tr>`;
      }).join("")}</tbody>
      </table>`;
    focus();
  }
  $("#methodLines").addEventListener("click", e => {
    const b = e.target.closest("tbody tr")?.querySelector("[data-method]");
    if (b) { arm = b.dataset.method; focus(); save(); }
  });
  [field,event,care,signal].forEach(control => control.addEventListener("change",()=>{
    if (plan !== field.value) { plan = field.value; arm = first[plan]; }
    draw();
    save();
  }));
  draw();
})();
