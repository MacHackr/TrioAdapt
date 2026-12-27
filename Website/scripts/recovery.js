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

  const pane = $("#annaeherung");
  const pairChoice = $("#windowPair"), endHour = $("#windowTime"), graph = $("#windowGraph");
  const status = $("#windowStatus"), figure = $("#windowPlot");
  const {size, threshold} = RecoveryWindows;
  const colors = ["#006a59","#a94225"];
  let generation = 0, selected = "", tracks = null;
  pairChoice.innerHTML = options(pairs,choose("zeitpaar",pairs,"009/4104"),
    Object.fromEntries(pairs.map(p=>[p,p.replace("/"," / ")])));

  function elapsed(tick) {
    if (tick === null) return "Offen";
    const m = 5*tick;
    return Math.floor(m/60)+" h"+(m%60 ? " "+m%60+" min" : "");
  }

  function drawTracks() {
    if (!tracks || !pane.open || figure.hidden) return;
    const w = Math.round(graph.getBoundingClientRect().width);
    if (!w) return;
    const small = w < 520, left=28, right=w-12, pitch=small ? 135 : 156;
    const height=2*pitch+20, region=pitch-50;
    const h=Number(slider.value), tick=h*12-size;
    const x=t=>left+(right-left)*t/(tracks[0].counts.length-1);
    const step = w < 437 ? 48 : 24;
    const hours = duration(source.value);
    const times = [6];
    for (let t=step;t<=hours;t+=step) times.push(t);
    if (times.at(-1)!==hours) {
      if (x(12*hours-size) - x(12*times.at(-1)-size) < 60) times.pop();
      times.push(hours);
    }
    if (times.length>2 && x(12*times[1]-size) - x(0) < 42) times.splice(1,1);
    const axis = lines => lines.map(t=>{
      const px=x(12*t-size);
      const anchor=t===6?"start":t===hours?"end":"middle";
      return `<text x="${px}" y="${height-4}" text-anchor="${anchor}">${t} h</text>`;
    }).join("");
    const rows = tracks.map(({counts},i)=>{
      const y=n=>i*pitch+30+region*(1-n/size);
      const steps=counts.map((n,t)=>x(t).toFixed(2)+","+y(n).toFixed(2)).join(" ");
      const label = [0,threshold,size].map(n=>
        `<text x="${left-6}" text-anchor="end" y="${y(n)+4}">${n}</text>`).join("");
      return `<text x="${left}" y="${i*pitch+15}" fill="${colors[i]}" font-weight="680" font-size="15">${names[arms[i]]}</text>
        <rect x="${left}" y="${y(size)}" width="${right-left}" height="${region}" fill="#fdfefa" rx="3"/>
        <rect x="${left}" y="${y(size)}" width="${right-left}" height="${y(threshold)-y(size)}" fill="#d0e7dc"/>
        ${label}<path d="M${left} ${y(threshold)}H${right}" stroke="#567368" stroke-dasharray="4 3"/>
        <polyline fill="none" stroke="${colors[i]}" stroke-linejoin="round" stroke-width="1.8" points="${steps}"/>
        <line x1="${x(tick)}" y1="${y(size)-4}" x2="${x(tick)}" y2="${y(0)+4}" stroke="#12353e" stroke-width="1.5"/>
        <circle cx="${x(tick)}" cy="${y(counts[tick])}" r="5" stroke="white" fill="${colors[i]}" stroke-width="1.5"/>`;
    }).join("");
    graph.setAttribute("viewBox",`0 0 ${w} ${height}`);
    graph.innerHTML = rows+axis(times);
    $("#windowPicked").textContent=h+" h";
    $("#windowDescription").textContent = source.value.startsWith("pulse") ?
      "Stunden seit Ende der Änderung. Grün hinterlegt sind 58 oder mehr passende Messungen." :
      "Stunden seit Beginn der Änderung. Grün hinterlegt sind 58 oder mehr passende Messungen.";
    $("#windowValues").innerHTML=tracks.map((row,i)=>{
      const hits = row.counts[tick];
      return `<div class="window-result">
        <h4>${names[arms[i]]}</h4>
        <strong class="${hits >= threshold ? "gain" : "loss"}">${hits} von 72</strong>
        <p>${hits >= threshold ? "Nah genug" : "Zu großer Abstand"} nach ${h} h</p>
        <dl><div><dt>Erstmals nah</dt><dd>${elapsed(row.first)}</dd></div>
        <div><dt>Bis zum Ende nah ab</dt><dd>${elapsed(row.permanent)}</dd></div></dl>
        </div>`;
    }).join("");
  }

  async function requestPlot() {
    if (!pane.open) return;
    const id=pairChoice.value, event=source.value, cap=Number(limit);
    const signature=[id,event,cap].join(" ");
    if (signature===selected) { drawTracks(); return; }
    const token=++generation;
    selected=signature;
    tracks=null;
    status.hidden=false;
    status.textContent="Die Messfenster werden berechnet.";
    figure.hidden=true;
    figure.setAttribute("aria-busy","true");
    try {
      const curves=window.curves_primary.cases[id];
      const [a,b]=await Promise.all([event,"stable"].map(key=>TrialPair.decode(curves[key+"-fixed"])));
      if (token!==generation) return;
      const k=pairs.indexOf(id);
      tracks=arms.map((arm,i)=>RecoveryWindows.count(a[i].cgm,b[i].cgm,event,cap,clocks[event][cap][arm][k]));
      status.hidden=true;
      figure.hidden=false;
      drawTracks();
    } catch (e) {
      if (token!==generation) return;
      selected="";
      tracks=null;
      figure.hidden=true;
      status.hidden=false;
      status.textContent=typeof DecompressionStream==="undefined" ?
        "Die einzelnen Messfenster benötigen einen Browser mit GZIP-Unterstützung." :
        "Die Messfenster stimmen nicht mit den gespeicherten Zeiten überein. Die Detailansicht bleibt geschlossen.";
      if (typeof DecompressionStream!=="undefined") console.error(e);
    } finally {
      if (token===generation) figure.setAttribute("aria-busy","false");
    }
  }
  pane.addEventListener("toggle",requestPlot);
  pairChoice.addEventListener("change",()=>show(true));
  endHour.addEventListener("input",()=>{slider.value=endHour.value;show(true);});
  watchSize(graph,drawTracks);

  function show(save) {
    const event = source.value, hours = duration(event);
    const group = clocks[event][limit];
    const pulse = hours === 120;
    slider.max = hours;
    const h = +slider.value, stop = 12*h;
    endHour.max = hours;
    endHour.value = h;
    endHour.setAttribute("aria-valuetext", h+" Stunden");
    if (save) storeState({nachwirkung:event,abstand:limit,naehe:h,zeitpaar:pairChoice.value});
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
        <div class="recovery-cells" aria-hidden="true">${current.map((cls,k)=>`<i class="${cls}${pairs[k]===pairChoice.value?" picked":""}"></i>`).join("")}</div>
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
    requestPlot();
    $("#recoveryMethod").textContent = `Diese Mittelwerte gelten für die gesamten ${hours} Stunden, unabhängig vom Schieberegler. Fälle ohne Annäherung zählen mit ${hours} Stunden. Waren alle Fenster gültig, zählt die Zeit als null. Der normale Vergleichsabstand beträgt 10 mg/dl. 5 und 20 mg/dl sind Gegenproben.`;
  }
  selectGroup($("#recoveryLimit"),"limit",limit,value => {limit = value; show(true);});
  source.addEventListener("change", () => show(true));
  slider.addEventListener("input", () => show(true));
  show(false);
})();
