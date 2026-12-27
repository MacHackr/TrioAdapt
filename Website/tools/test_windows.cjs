"use strict";
// Compare all browser windows to direct enumeration and the archived TA-13 evidence.
const {strict: assert} = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
global.window = globalThis;
const sensor = require("../scripts/pair.js");
const W = require("../scripts/windows.js");
require("../data/primary.js");
require("../data/recovery.js");

function read(arm) {
  const key = arm === "adapt" ? "controllers" : "trio";
  const file = path.join(__dirname,"../../Research/Results/TA13/Measurements/primary-"+key+"-distances.csv");
  const input = fs.readFileSync(file,"utf8").trim();
  assert.ok(!input.includes('"'));
  const [header,...lines] = input.split(/\r?\n/);
  const fields = header.split(","), values = new Map();
  for (const line of lines) {
    const cells = line.split(",");
    assert.equal(fields.length,cells.length);
    const row = Object.fromEntries(fields.map((f,i)=>[f,cells[i]]));
    if (row.arm !== arm || row.level !== "cgm") continue;
    const id = [row.subject.padStart(3,"0")+"/"+row.seed,row.scenario,row.limit].join(":");
    assert.ok(!values.has(id));
    values.set(id,row);
  }
  assert.equal(values.size,384);
  return values;
}

async function test() {
  const reference = {adapt:read("adapt"),trio:read("trio")};
  let windows = 0, cases = 0;
  const {pairs,clocks} = TrioRecovery;
  assert.equal(pairs.length,32);
  assert.deepEqual(pairs,Object.keys(curves_primary.cases));
  for (const [k,pair] of pairs.entries()) {
    const traces = curves_primary.cases[pair];
    const stable = await sensor.decode(traces["stable-fixed"]);
    for (const event of ["up","down","pulseUp","pulseDown"]) {
      const shift = await sensor.decode(traces[event+"-fixed"]);
      const start = event.startsWith("pulse") ? 288 : 0;
      for (const limit of [5,10,20]) {
        for (const [index,arm] of ["adapt","trio"].entries()) {
          const key = [pair,event,limit].join(":");
          const proof = reference[arm].get(key);
          assert.ok(proof);
          reference[arm].delete(key);
          const saved = clocks[event][limit][arm][k];
          const a = shift[index].cgm, b = stable[index].cgm;
          const track = W.count(a,b,event,limit,saved);
          const expected = ["first_pass","permanent","relapse"].map(key=>proof[key]===""?null:+proof[key]);
          assert.deepEqual(saved,expected);
          assert.equal(track.misses,+proof.violations);
          assert.equal(track.counts.length,+proof.windows);
          for (let t=start+72; t<=a.length; t++) {
            let hits = 0;
            for (let i=t-72; i<t; i++) if (Math.abs(a[i]-b[i])<=limit) hits++;
            assert.equal(track.counts[t-start-72],hits);
            windows++;
          }
          cases++;
        }
      }
    }
  }
  assert.equal(reference.adapt.size+reference.trio.size,0);
  assert.equal(cases,768);
  assert.equal(windows,1161984);
  const constant = Array(1728).fill(100);
  assert.throws(()=>W.count(constant,constant,"up",10,[72,null,0]),/Mismatched/);
  assert.throws(()=>W.count(constant,[null,...constant.slice(1)],"up",10,[72,0,0]),/Missing/);
  assert.throws(()=>W.count(constant,constant,"stable",10,[72,0,0]),/invalid/);
  assert.equal(W.count(constant,constant,"up",10,[72,0,0]).counts[0],72);
  console.log(cases,"sensor clocks and",windows,"six-hour windows verified");
}
test().catch(error=>{console.error(error);process.exitCode=1;});
