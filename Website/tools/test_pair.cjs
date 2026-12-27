"use strict";
// Node >= 20. Compare the exact browser computations against all archived
// contingency tables. No dependencies, network requests or evaluation of user data.
const {strict: assert} = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const T = require("../scripts/pair.js");
global.window = globalThis;
const root = path.join(__dirname, "..");
const all = ["primary","validation","coordination","offset","transfer","stress","cadence"];
const chosen = process.argv.slice(2);
const terms = ["target", "low70", "low54"];

function read(plan) {
  const csv = fs.readFileSync(path.join(root,"../Research/Results/TA24",plan+"-pairs.csv"),"utf8").trim();
  assert.ok(!csv.includes('"'));
  const [header, ...lines] = csv.split(/\r?\n/);
  const fields = header.split(",");
  const rows = new Map();
  for (const line of lines) {
    const values = line.split(",");
    assert.equal(values.length, fields.length);
    const row = Object.fromEntries(fields.map((f,k) => [f, values[k]]));
    const key = [row.subject.padStart(3,"0")+"/"+row.seed, row.scenario+"-"+row.policy, row.signal, row.day].join(":");
    assert.ok(!rows.has(key));
    rows.set(key,row);
  }
  return rows;
}

async function testPlan(plan) {
  assert.ok(all.includes(plan));
  require(path.join(root,"data",plan+".js"));
  const records = window["curves_"+plan], rows = read(plan);
  assert.equal(records.plan, plan);
  assert.equal(rows.size, 14*records.pairs);
  let count = 0;
  for (const [profile, items] of Object.entries(records.cases)) {
    for (const [event, code] of Object.entries(items)) {
      const pair = await T.decode(code);
      const minute = records.start[profile];
      assert.ok(Number.isInteger(minute) && minute >= 0 && minute < 1440);
      for (const signal of ["sensor", "model"]) {
        for (let d = 0; d <= 6; d++) {
          const key = [profile,event,signal,d].join(":");
          const row = rows.get(key);
          assert.equal(row.arm,records.arm);
          const data = T.summarize(pair,d,signal);
          assert.equal(data.observed,+row.observed_min);
          assert.equal(data.missing,+row.missing_min);
          data.table.slice(0,16).forEach((value,i) =>
            assert.equal(value,+row["m"+Math.floor(i/4)+(i%4)+"_min"],key));
          terms.forEach((name, index) => {
            const r = data.rows[index];
            assert.equal(r.net,+row[name+"_net_min"],key);
            assert.equal(r.both,+row[name+"_both_min"],key);
            assert.equal(r.only[0],+row[name+"_learner_only_min"],key);
            assert.equal(r.only[1],+row[name+"_trio_only_min"],key);
          });
          rows.delete(key);
        }
      }
      if (!count || event === "gap-fixed") {
        for (const day of [0,2]) {
          const csv = T.csv(pair,day,minute,plan,profile,event,records.arm);
          const [head,...lines] = csv.trim().split("\r\n");
          assert.equal(head.split(",").length,15);
          const [start,end] = T.interval(day);
          assert.equal(lines.length, 2*(end-start));
          lines.forEach((line,i) => {
            const fields = line.split(","), arm = pair[i%2];
            const index = Math.floor(i/2)+start;
            assert.equal(fields.length, 15);
            assert.equal(+fields[7],index);
            assert.equal(fields[9],String(arm.cgm[index] ?? ""));
            assert.equal(+fields[11],arm.factors[index]);
            assert.equal(+fields[13],+arm.edits.includes(index));
            assert.equal(fields[14],arm.sha256);
          });
        }
      }
      count++;
    }
  }
  assert.equal(rows.size,0);
  assert.equal(count,records.pairs);
  console.log(plan, count, "pairs,", count*14,"tables verified");
  return count;
}

(async () => {
  assert.deepEqual([null,39,53,54,69,70,180,181,400].map(T.zone), [null,0,0,1,1,2,2,3,3]);
  assert.throws(() => T.interval(-1));
  assert.throws(() => T.interval(7));
  await assert.rejects(T.decode("Invalid..."));
  let total = 0;
  for (const plan of (chosen.length ? chosen : all)) total += await testPlan(plan);
  if (!chosen.length) assert.equal(total,1016);
  console.log(total, "pairs checked");
})().catch(error => { console.error(error); process.exitCode = 1; });
