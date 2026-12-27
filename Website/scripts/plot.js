"use strict";

function trialPlot(pair, day, view, minute, learner, tick) {
  const plot = $("#trialGraph"), slider = $("#trialTick");
  const width = Math.round(plot.getBoundingClientRect().width);
  if (!width) return () => {};
  const small = width < 510;
  const h = small ? 226 : 294;
  const [start, end] = TrialPair.interval(day);
  const model = view === "model", factor = view === "factor";
  const values = pair.map(item => model ? item.model : factor ? item.relative : item.cgm);
  const top = 14, bottom = h - 33, left = model ? 65 : factor ? 49 : 34, right = small ? 16 : 21;
  const round = value => Math.round(value*100) / 100;
  const x = t => round(left + (t-start)/(end-start)*(width - left - right));
  const all = values.flatMap(row => row.slice(start,end)).filter(z => z !== null);
  const upper = model ? 3.5 : factor ? Math.max(20,Math.ceil(Math.max(...all)/10)*10) :
    Math.max(240,Math.ceil(Math.max(...all)/40)*40);
  const lower = model ? -.5 : factor ? Math.min(-20,Math.floor(Math.min(...all)/10)*10) : 30;
  const y = v => round(bottom - (v-lower)/(upper-lower)*(bottom-top));
  const levels = ["< 54","54–<70","70–180","> 180"];
  const code = level => model ? levels[level] : factor ? delta(level,1)+" %" : level === null ? "Lücke" : decimal(level);
  function stroke(row) {
    let line = "", last = null;
    const step = model || factor;
    for (let i = start; i < end; i++) {
      const current = row[i];
      if (current == null) {
        if (last != null && !step && (i === start+1 || row[i-2] == null)) line += "h0.1";
        last = null;
        continue;
      }
      if (last == null) line += `M${x(i)} ${y(current)}`;
      else if (!step) line += `L${x(i)} ${y(current)}`;
      else if (current !== last) line += `H${x(i)}V${y(current)}`;
      last = current;
    }
    if (last != null && step) line += `H${x(end)}`;
    if (last != null && !step && row[end-2] == null) line += "h0.1";
    return line;
  }
  function rect(l, r, high, low, fill) {
    return `<rect x="${x(l)}" width="${round(x(r)-x(l))}" y="${y(high)}" height="${round(y(low)-y(high))}" fill="${fill}"/>`;
  }
  function gaps() {
    if (model || factor) return "";
    let markup = "";
    for (let i = start; i < end; i++) if (values[0][i] == null) {
      const from = i;
      while (i+1 < end && values[0][i+1] == null) i++;
      markup += rect(from, i+1, upper, lower, "url(#hole)");
    }
    return markup;
  }
  const ticks = model ? [0,1,2,3] : factor ? [lower, Math.ceil(lower/20)*10, 0, Math.floor(upper/20)*10, upper] :
    [70, 120, 180, ...[240,300,360].filter(v => v < upper - 35), upper];
  const horizontal = ticks.map(v => `<path class="grid" d="M${left} ${y(v)}H${x(end)}"/>
    <text class="axis" x="${left-9}" y="${y(v)+4}" text-anchor="end">${model ? levels[v].replace("<","&lt;") : factor ? delta(v,0)+" %" : v}</text>`).join("");
  const count = day ? (small ? 4 : 8) : 6;
  const vertical = Array.from({length:count+1}, (_,i) => {
    const index = start + i*(end-start)/count;
    const label = day ? timeOf(minute+index*5) : i === count ? "" : (small ? "T " : "Tag ") + (i+1);
    const anchor = day ? (i === count ? "end" : i === 0 ? "start" : "middle") : "middle";
    const place = day ? x(index) : x(index+TrialPair.daySize/2);
    return `<path class="grid grid-v" d="M${x(index)} ${top}V${bottom}"/>
      <text class="axis" x="${place}" y="${h-8}" text-anchor="${anchor}">${label}</text>`;
  }).join("");
  plot.setAttribute("viewBox", `0 0 ${width} ${h}`);
  plot.innerHTML = `<defs>
      <pattern id="hole" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(42)">
        <rect width="7" height="7" fill="#f3f4ee"/><path d="M0 0V7" stroke="#afbfbb" stroke-width="2"/>
      </pattern>
    </defs>
    ${factor ? "" : rect(start,end,model?2.5:180,model?1.5:70,"#e1f3eb")+rect(start,end,model?1.5:70,lower,"#f9ebe3")}
    ${gaps()}${horizontal}${vertical}
    <path d="${stroke(values[0])}" class="curve line-a"/>
    <path d="${stroke(values[1])}" class="curve line-b"/>
    <g id="trialCursor">
      <path d="M0 5V${bottom}" stroke="#11353d" stroke-width="1.25" opacity=".8"/>
      <rect x="-7" y="2" width="14" height="6" rx="3" fill="#11353d"/>
      <circle r="6.2" fill="var(--adapt)" stroke="white" stroke-width="2"/>
      <circle r="4.3" fill="var(--trio)" stroke="white" stroke-width="1.5"/>
    </g>`;
  slider.min = start;
  slider.max = end-1;
  slider.value = Math.max(start, Math.min(end-1,tick));
  slider.style.left = (left-12)+"px";
  slider.style.width = (x(end-1)-left+24)+"px";
  const cursor = $("#trialCursor"), dots = $$("#trialCursor circle");
  function inspect() {
    const index = +slider.value;
    const labels = values.map(series => code(series[index]));
    const clock = `Tag ${Math.floor(index/TrialPair.daySize)+1} · ${timeOf(minute+index*5)}`;
    cursor.setAttribute("transform",`translate(${x(index)} 0)`);
    dots.forEach((dot,i) => {
      const v = values[i][index];
      dot.style.display = v == null ? "none" : "";
      if (v != null) dot.setAttribute("cy", y(v));
    });
    $("#tickClock").textContent = clock;
    $("#leftValue").textContent = labels[0];
    $("#rightValue").textContent = labels[1];
    slider.setAttribute("aria-valuetext",`${clock}. ${learner} ${labels[0]}, Trio ${labels[1]}${factor ? "" : " mg/dl"}`);
  }
  inspect();
  return inspect;
}
