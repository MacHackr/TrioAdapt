"use strict";

(function exploreThresholds() {
  const cases = window.TrioRules;
  const original = "12_3_73_2";
  const label = ["Unter 70 · mindestens", "Unter 54 · mindestens", "Über 180 · mindestens", "Unter 70 · höchstens"];
  const initial = choose("regel", Object.keys(cases), original);
  let reading = choose("regelmessung", ["sensor","model"], "sensor");
  if (location.hash === "#regeln" || pageState.has("regel")) $("#regeln").open = true;

  const fields = original.split("_").map((part,i) => {
    const field = document.createElement("label");
    const count = document.createElement("select");
    const start = Number(part);
    field.textContent = label[i];
    for (const n of [start-1,start,start+1]) {
      count.add(new Option(String(n)+(n === start ? " · Basis" : ""),String(n)));
    }
    count.value = initial.split("_")[i];
    count.addEventListener("change", () => render(true));
    field.append(count);
    $("#gridInputs").append(field);
    return count;
  });

  function render(save) {
    const id = fields.map(item => item.value).join("_");
    const data = cases[id];
    if (save) storeState({regel:id, regelmessung:reading});
    const difference = pair => pair[0]-pair[1];
    const net = key => difference(data.values[key].edits);
    const change = key => net(key)-net("stable");
    const items = [["target_min","Im Ziel"],["low70_min","Unter 70"],["low54_min","Unter 54"]];
    const prefix = reading === "sensor" ? "" : "plasma_";
    const columns = items.map(([,text]) => `<th scope="col">${text}<small>· min</small></th>`).join("");
    const rows = scenarios.map(name => {
      const row = data.values[name];
      const minutes = items.map(([key,title]) => {
        const d = difference(row[prefix+key])/32;
        const good = key === "target_min" ? d > 0 : d < 0;
        return `<td class="${d === 0 ? "" : good ? "gain" : "loss"}" data-col="${title} · min">${delta(d,2)}</td>`;
      }).join("");
      return `<tr data-shift="${name}"><th scope="row">${labelFor[name]}</th>
        <td data-col="Änderungen">${row.edits.join(" / ")}</td>
        ${minutes}<td data-col="Rettungen">${row.rescues.join(" / ")}</td></tr>`;
    }).join("");
    $("#ruleScore").textContent = data.total + " von 14 Bedingungen";
    $("#gridResult").innerHTML = `<table aria-label="Tägliche Prüfung · ${reading === "sensor" ? "Sensor" : "Modell"}">
      <thead><tr><th scope="col">Bedarf</th><th scope="col">Änderungen</th>${columns}<th scope="col">Rettungen</th></tr></thead>
      <tbody>${rows}</tbody></table>
      <p class="grid-delta">Bei konstantem Bedarf spart TrioAdapt <b>${-net("stable")} Änderungen</b>.
        Nach Abzug dieses Vorteils beträgt die Differenz bei dauerhaftem Mehrbedarf
        <b>${delta(change("up"),0)}</b> und bei dauerhaftem Minderbedarf <b>${delta(change("down"),0)}</b>.
        Ein Minus bedeutet eine zusätzliche Einsparung.</p>`;
  }
  $("#resetRule").addEventListener("click", () => {
    original.split("_").forEach((value,i) => { fields[i].value = value; });
    render(true);
  });
  selectGroup($("#gridSignal"), "reading", reading, key => { reading = key; render(true); });
  render(false);
})();
