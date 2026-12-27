"use strict";

// A tick in a study file covers the next five minutes. Index zero is the
// beginning of the experimental phase, after the two-day run-in.
const TrialPair = (() => {
  const ticks = 1728, daySize = 288;
  const zone = n => n == null ? null : n < 54 ? 0 : n < 70 ? 1 : n <= 180 ? 2 : 3;
  const tests = [n => n === 2, n => n < 2, n => n === 0, n => n === 3];

  function expand(points, valid) {
    const values = Array(ticks);
    if (!points.length || points[0][0] !== 0) throw new Error("Missing first block");
    points.forEach(([start, value], i) => {
      const end = points[i+1]?.[0] ?? ticks;
      if (!Number.isInteger(start) || start < 0 || start >= end || end > ticks || !valid(value)) {
        throw new Error("Invalid block");
      }
      values.fill(value, start, end);
    });
    return values;
  }

  function unpack(item) {
    if (item.cgm.length !== ticks || !(item.preFactor > 0) ||
        !item.cgm.every(n => n === null || (Number.isInteger(n) && n >= 39 && n <= 400))) {
      throw new Error("Invalid series");
    }
    const model = expand(item.changes, n => Number.isInteger(n) && n >= 0 && n < 4);
    const factors = expand(item.factors, n => Number.isFinite(n) && n > 0);
    return {...item, model, factors, sensor: item.cgm.map(zone),
            relative: factors.map(n => (n / item.preFactor - 1) * 100)};
  }

  async function decode(code) {
    const bytes = Uint8Array.from(atob(code), c => c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
    const pair = (await new Response(stream).json()).map(unpack);
    if (pair.length !== 2 || !pair[0].cgm.every((n, i) => (n == null) === (pair[1].cgm[i] == null))) {
      throw new Error("Mismatched sensor gaps");
    }
    return pair;
  }

  function interval(day) {
    if (!Number.isInteger(day) || day < 0 || day > 6) throw new RangeError("Unknown day");
    return day ? [(day-1)*daySize, day*daySize] : [0, ticks];
  }

  function summarize(pair, day, signal) {
    if (!["sensor","model"].includes(signal)) throw new Error("Unknown signal");
    const [start, end] = interval(day);
    const table = Array(17).fill(0);
    for (let i = start; i < end; i++) {
      const left = pair[0][signal][i], right = pair[1][signal][i];
      table[left == null ? 16 : right*4 + left] += 5;
    }
    const rows = tests.map(test => {
      let both = 0, a = 0, b = 0;
      for (let k = 0; k < 16; k++) {
        const x = test(k % 4), y = test(Math.floor(k/4));
        if (x && y) both += table[k];
        else if (x) a += table[k];
        else if (y) b += table[k];
      }
      return {both, only: [a,b], total: [a+both,b+both], net: a-b};
    });
    return {rows, table, missing: table[16], observed: (end-start)*5 - table[16]};
  }

  function csv(pair, day, minute, plan, key, event, learner) {
    const [start, end] = interval(day);
    const lines = ["plan,profile,seed,scenario,policy,arm,day,tick_since_change,clock,cgm_mg_dl,model_band,factor,previous_day_factor_median,profile_changed,source_sha256"];
    for (let i = start; i < end; i++) {
      pair.forEach((value,k) => {
        const band = ["below54","54toBelow70","70to180","above180"][value.model[i]];
        const clock = [Math.floor((minute+5*i)/60)%24,(minute+5*i)%60].map(n => String(n).padStart(2,"0")).join(":");
        lines.push([plan, ...key.split("/"), ...event.split("-"), k ? "trio" : learner,
          Math.floor(i/daySize)+1, i, clock, value.cgm[i] ?? "", band, value.factors[i],
          value.preFactor, +value.edits.includes(i), value.sha256].join(","));
      });
    }
    return lines.join("\r\n") + "\r\n";
  }
  return {zone, decode, summarize, interval, csv, daySize, ticks, tests};
})();
if (typeof module !== "undefined" && module.exports) module.exports = TrialPair;
