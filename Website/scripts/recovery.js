"use strict";

(function recoveryClock() {
  const {pairs, clocks} = window.TrioRecovery;
  const source = $("#recoveryChoice"), slider = $("#recoveryHour");
  const events = ["up","down","pulseUp","pulseDown"];
  const arms = ["adapt","trio"];
  const names = {adapt:"TrioAdapt", trio:"Trio 1.1.0"};
  const duration = event => event.startsWith("pulse") ? 120 : 144;
  const initial = choose("nachwirkung", events, "pulseDown");
  let limit = choose("abstand", ["5","10","20"], "10");
  const readHour = Number(pageState.get("naehe"));
  source.innerHTML = options(events, initial);
  slider.max = duration(initial);
  slider.value = Number.isInteger(readHour) && readHour >= 6 && readHour <= +slider.max ? readHour : 24;
  if (location.hash === "#annaeherung" || pageState.has("nachwirkung")) $("#annaeherung").open = true;

  function show(save) {
    const event = source.value, hours = duration(event);
    const group = clocks[event][limit];
    const pulse = hours === 120;
    slider.max = hours;
    const h = +slider.value, stop = 12*h;
    if (save) storeState({nachwirkung:event,abstand:limit,naehe:h});
    $("#recoveryOrigin").textContent = pulse ? "Zeit seit Ende der 24-stündigen Änderung" : "Zeit seit Beginn der Änderung";
    $("#recoveryMark").textContent = h+" h";
    $("#recoveryEnd").textContent = hours+" h";
    slider.setAttribute("aria-valuetext", h+" Stunden");
    const states = arm => group[arm].map(([first, last]) =>
      last !== null && last <= stop ? "settled" : first !== null && first <= stop ? "once" : "");
    const means = arms.map(arm => group[arm].reduce((s,[,time])=>s+(time ?? hours*12),0)/(12*pairs.length));
    $("#recoveryRead").innerHTML = arms.map(arm => {
      const current = states(arm);
      const n = value => current.filter(x => x === value).length;
      return `<article class="recovery-arm ${arm}">
        <div><h4>${names[arm]}</h4><strong>${n("settled")} von 32</strong></div>
        <div class="recovery-cells" aria-hidden="true">${current.map(cls=>`<i class="${cls}"></i>`).join("")}</div>
        <p>${n("settled")} durchgehend · ${n("once")} zeitweise · ${n("")} noch nie</p>
        </article>`;
    }).join("");
    const [lo,hi] = group.bounds;
    const signs = group.adapt.map(([,a],i) =>
      Math.sign((a ?? hours*12) - (group.trio[i][1] ?? hours*12)));
    const count = sign => signs.filter(value => value === sign).length;
    const durationFigures = arms.map((arm,i) => {
      const missing = group[arm].filter(([,tick]) => tick === null).length;
      return `<div><dt>${names[arm]}</dt><dd>${decimal(means[i],2)} h</dd>
        <dd>${missing} am Ende noch offen</dd></div>`;
    }).join("");
    $("#recoveryMean").innerHTML = `<h4>Mittlere Zeit bis zur durchgehenden Annäherung</h4>
      <dl>${durationFigures}<div><dt>TrioAdapt minus Trio</dt><dd>${delta(means[0]-means[1],2)} h</dd>
        <dd>${delta(lo,2)} bis ${delta(hi,2)} h</dd></div></dl>
      <p>TrioAdapt hat in <b>${count(-1)}</b> Paaren die kürzere Zeit, in <b>${count(0)}</b> die gleiche und in <b>${count(1)}</b> die längere. Auch zwei am Ende offene Verläufe zählen hier als gleich.</p>`;
    $("#recoveryMethod").textContent = `Diese Mittelwerte gelten für die gesamten ${hours} Stunden, unabhängig vom Schieberegler. Fälle ohne Annäherung zählen mit ${hours} Stunden. Waren alle Fenster gültig, zählt die Zeit als null. Der normale Vergleichsabstand beträgt 10 mg/dl. 5 und 20 mg/dl sind Gegenproben.`;
  }
  selectGroup($("#recoveryLimit"),"limit",limit,value => {limit = value; show(true);});
  source.addEventListener("change", () => show(true));
  slider.addEventListener("input", () => show(true));
  show(false);
})();
