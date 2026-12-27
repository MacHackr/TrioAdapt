"use strict";

(function metabolicModels() {
  const section = $("#modellvergleich");
  const groups = ["primary","transfer"].map(key =>
    TrioComparisons[key].find(row => row.left === "adapt" && row.right === "trio"));
  const names = ["Hauptgruppe","Zweites Modell"];
  const event = $("#modelEvent"), policy = $("#modelPolicy");
  const keys = ["modellbedarf","modellregel","modellkanal"];
  const policies = ["standard","fixed"];
  let stream = choose(keys[2],["sensor","plasma"],"sensor");
  event.innerHTML = options(scenarios,choose(keys[0],scenarios,"down"));
  policy.innerHTML = options(policies,choose(keys[1],policies,"standard"));
  if (location.hash === "#modellvergleich" || keys.some(k => pageState.has(k))) section.open = true;

  function draw() {
    const data = groups.map(group => group.data[event.value + "-" + policy.value]);
    const pairs = (i,key) => data[i][key].slice(0,2).map(v => decimal(Math.round(v*groups[i].pairs))).join(" / ");
    const times = ["tir","tbr70","tbr54"].map(key => {
      const field = stream === "sensor" ? key : "plasma_" + key;
      // The comparisons store percentage points over six complete days.
      const values = data.map(record => record[field].slice(2,5).map(v => v*86.4));
      const limit = Math.max(1,...values.flat().map(Math.abs));
      const x = v => 50 + 47*v/limit;
      return `<div class="forest">
        <h4>${labelFor[key]}${key === "tir" ? "" : " mg/dl"}</h4>
        ${values.map(([mean,lo,hi],i) => {
          const color = mean === 0 ? "" : (key === "tir" ? mean>0 : mean<0) ? "gain" : "loss";
          return `<div class="forest-row">
            <span>${names[i]}</span>
            <div class="forest-bar ${color}" aria-hidden="true">
              <i style="left:${x(lo)}%;width:${x(hi)-x(lo)}%"></i>
              <b style="left:${x(mean)}%"></b>
            </div>
            <span><b class="${color}">${delta(mean,2)} min</b><small>${delta(lo,2)} bis ${delta(hi,2)}</small></span>
          </div>`;
        }).join("")}
      </div>`;
    });
    $("#modelIntervals").innerHTML = `<h4 class="forest-title">${stream === "sensor" ? "Sensor" : "Modellplasma"} · Differenz zu Trio 1.1.0</h4>
      ${times.join("")}
      <table class="forest-counts">
        <caption>Ereignisse · Erster Entwurf / Trio 1.1.0</caption>
        <thead><tr><th scope="col">Gruppe</th><th scope="col">Änderungen</th><th scope="col">Rettungen</th></tr></thead>
        <tbody>${groups.map((group,i) =>
          `<tr><th scope="row">${names[i]}<small>${group.pairs} Paare</small></th>
          <td>${policy.value === "fixed" ? "–" : pairs(i,"edits")}</td><td>${pairs(i,"rescues")}</td></tr>`).join("")}</tbody>
      </table>`;
  }
  function change() {
    storeState({modellbedarf:event.value, modellregel:policy.value, modellkanal:stream});
    draw();
  }
  selectGroup(section,"stream",stream,value => {stream = value; change();});
  event.addEventListener("change",change);
  policy.addEventListener("change",change);
  draw();
})();
