"use strict";

(function controls() {
  const block = $("#learningBars");
  const series = TrioReport.edits;
  let scenario = choose("kontrolle",scenarios,"up");
  const names = {on:"Mit Lernen", off:"Ohne Nachlernen", trio:"Trio 1.1.0"};
  const keys = Object.keys(names);
  const ceiling = Math.max(...Object.values(series).flatMap(value => Object.values(value)));
  block.innerHTML = group(scenarios,"cause","Bedarf im Kontrollvergleich")+
    '<div id="barResults" aria-live="polite"></div>';
  function bars() {
    const values = series[scenario], constant = series.stable;
    const direct = values.on - values.trio;
    const stable = constant.on - constant.trio;
    const learning = values.on - values.off;
    const extra = direct - stable;
    const columns = keys.map(k =>
      `<div class="comparison-bar ${k}">
        <dt>${names[k]}</dt>
        <dd><div class="meter" aria-hidden="true"><i style="width:${values[k]/ceiling*100}%"></i></div><b>${values[k]}</b></dd>
        <dd class="base-count">${constant[k]}</dd>
      </div>`).join("");
    const meaning = {
      up: "Durch das Nachlernen gab es sechs Änderungen weniger als bei derselben Steuerung mit fester Schätzung.",
      down: "Durch das Nachlernen gab es sieben Änderungen weniger als bei derselben Steuerung mit fester Schätzung.",
      stable: "Die Abstände zwischen den Reglern entstehen zum Teil auch dann, wenn der Bedarf gleich bleibt.",
      pulseUp: "Nach dem kurzen Anstieg musste der lernende Regler häufiger nachstellen als beide Vergleichsverfahren.",
      pulseDown: "Nach dem kurzen Rückgang gab es zwei Änderungen weniger als bei Trio. Dieser Abstand ist kleiner als bei gleichbleibendem Bedarf."
    };
    const relative = extra === 0 ? "Der Abstand zu Trio ist genau so groß wie bei konstantem Bedarf." :
      `Der Abstand verschiebt sich um ${delta(extra,0)} im Vergleich zu konstantem Bedarf.`;
    $("#barResults").innerHTML = `<div class="bar-field">
      <div class="bar-head" aria-hidden="true"><span>Regler</span><span>${labelFor[scenario]}</span><span>Konstant</span></div>
      <dl class="bar-chart" aria-label="Anzahl der Änderungen im gewählten Szenario und bei konstantem Bedarf">${columns}</dl>
    </div>
    <div class="bar-text">
      <p>${meaning[scenario]} ${scenario === "stable" ? "Das ist der Bezug für die anderen vier Fälle." : relative}</p>
      <dl>
        <div><dt>Mit minus ohne Lernen</dt><dd>${delta(learning,0)}</dd></div>
        <div><dt>Mit Lernen minus Trio</dt><dd>${delta(direct,0)}</dd></div>
        <div><dt>Davon zusätzlich zum konstanten Abstand</dt><dd>${scenario === "stable" ? "–" : delta(extra,0)}</dd></div>
      </dl>
    </div>`;
  }
  selectGroup(block, "cause", scenario, value => {
    scenario = value;
    bars();
    storeState({kontrolle:scenario});
  });
  bars();
})();

(function appointments() {
  const input = $("#noticeMinutes"), values = Object.keys(TrioReport.reviews);
  const cases = ["all",...scenarios];
  let scenario = choose("termine",cases,"all");
  input.min = 0;
  input.max = values.length-1;
  input.step = 1;
  input.value = values.indexOf(choose("vorlauf",values,"15"));
  const filter = $("#noticeChoice");
  filter.innerHTML = options(cases,scenario,{...labelFor,all:"Alle fünf Szenarien"});
  function show() {
    const minutes = values[+input.value];
    const [a,b,x,y] = TrioReport.reviews[minutes][scenario];
    const maximum = scenario === "all" ? 800 : 160;
    const late = +minutes>=15;
    $("#noticeValue").textContent = minutes+" Minuten";
    input.setAttribute("aria-valuetext",`${minutes} Minuten Vorlauf`);
    $("#noticeContent").innerHTML = `<table>
      <caption class="sr-only">Mögliche Termine und ausgeführte Änderungen bei ${minutes} Minuten Vorlauf</caption>
      <thead><tr><th scope="col">Regler</th><th scope="col">Termine</th><th scope="col">Änderungen</th></tr></thead>
      <tbody>
        <tr><th scope="row" class="a">TrioAdapt</th><td>${a}</td><td>${x}</td></tr>
        <tr><th scope="row" class="b">Trio 1.1.0</th><td>${b}</td><td>${y}</td></tr>
        <tr><th scope="row">Differenz</th><td>${delta(a-b,0)}</td><td>${delta(x-y,0)}</td></tr>
      </tbody>
    </table>
    <p>${maximum} mögliche Termine. ${late ? "Bei mindestens 15 Minuten Vorlauf könnten noch drei sehr niedrige Werte eintreffen. Daher bleibt jeder freie Termin möglich. Eine Änderung blockiert den nächsten Tag." :
      +minutes === 0 ? "Im Prüfzeitpunkt liegen alle Messungen vor. Gezählt werden nur Termine, die zu einer Änderung führen." :
      "So kurz vor der Prüfung können die noch fehlenden Messungen oft nichts mehr an der Entscheidung ändern. Dann lässt sich ein Termin mit Sicherheit streichen, wenn keine Änderung mehr möglich ist."}</p>`;
    $("#noticePresets").querySelectorAll("button").forEach(button =>
      button.setAttribute("aria-pressed",button.dataset.lead === minutes));
  }
  const save = () => storeState({vorlauf:values[+input.value],termine:scenario});
  input.addEventListener("input",show);
  input.addEventListener("change",save);
  filter.addEventListener("change", () => { scenario = filter.value; show(); save(); });
  selectGroup($("#noticePresets"),"lead",values[+input.value],value => {
    input.value = values.indexOf(value);
    show();
    save();
  });
  show();
})();
