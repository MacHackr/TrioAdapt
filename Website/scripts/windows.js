"use strict";

// Reconstruct every rolling six-hour test from directly observed sensor pairs.
// The recovery analysis is a retrospective check, never an input to a controller.
const RecoveryWindows = (() => {
  const size = 72, threshold = 58;
  function count(active, constant, scenario, limit, saved) {
    if (!["up","down","pulseUp","pulseDown"].includes(scenario) || ![5,10,20].includes(limit) ||
        [active,constant].some(x => !Array.isArray(x) || x.length !== 1728 ||
        !x.every(v => Number.isInteger(v) && v >= 39 && v <= 400))) {
      throw new Error("Missing or invalid sensor clock");
    }
    const start = scenario.startsWith("pulse") ? 288 : 0;
    const matches = t => Math.abs(active[t] - constant[t]) <= limit ? 1 : 0;
    let good = 0, first = null, lastMiss = null, misses = 0;
    const counts = [];
    for (let i=start; i<active.length; i++) {
      const t = i-start+1;
      good += matches(i);
      if (t>size) good -= matches(i-size);
      if (t<size) continue;
      counts.push(good);
      if (good < threshold) {
        lastMiss = t;
        misses++;
      } else if (first === null) first = t;
    }
    const permanent = lastMiss === null ? 0 : lastMiss === active.length-start ? null : lastMiss+1;
    const relapse = Number(first !== null && lastMiss !== null && lastMiss > first);
    if (!Array.isArray(saved) || saved.length !== 3 ||
        ![first,permanent,relapse].every((v,k) => v === saved[k])) {
      throw new Error("Mismatched six-hour evidence");
    }
    return {counts, first, permanent, relapse, misses};
  }
  return {count, size, threshold};
})();
if (typeof module !== "undefined" && module.exports) module.exports = RecoveryWindows;
