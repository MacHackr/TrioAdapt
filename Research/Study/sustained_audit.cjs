"use strict";
// Independent count check using only TA-23, TA-25b and five additional completed worlds.
// Run from the repository root with node Research/Study/sustained_audit.cjs.
const fs = require("node:fs");
const zlib = require("node:zlib");
const root = "Research/Results/";
function need(value, message) {
  if (!value) throw new Error(message);
}
function parse(text) {
  need(!text.includes('"'), "This audit only handles the unquoted study exports");
  const [header,...lines] = text.trimEnd().split(/\r?\n/);
  const fields = header.split(",");
  need(new Set(fields).size === fields.length, "Repeated column");
  return lines.map(line => {
    const cells = line.split(",");
    need(cells.length === fields.length, "Invalid record");
    return Object.fromEntries(fields.map((f,i) => [f,cells[i]]));
  });
}
function read(name) {
  return parse(fs.readFileSync(root+name, "utf8"));
}
function integer(s) {
  need(/^-?\d+$/.test(s) && Number.isSafeInteger(Number(s)), "Expected integer");
  return Number(s);
}
function bounds(row, key, value) {
  need(integer(row[key+"_lower"]) <= value && value <= integer(row[key+"_upper"]), "Old bound violated");
}
const histories = new Map();
const rawTicks = new Map();
function load(key) {
  if (histories.has(key)) return histories.get(key);
  // One complete new action sequence per unresolved arm and scenario suffices here.
  const stem = key === "trio-9-4104-up" ? "13_2_72_1" : "11_2_72_1";
  const path = root+"TA25c/exports/extra-"+key+"-standard-2304-nominal-"+stem+".csv.gz";
  const ticks = parse(zlib.gunzipSync(fs.readFileSync(path)).toString("utf8"));
  need(ticks.length === 2304 && ticks.every((r,i) => integer(r.step) === i), "Changed time base");
  const days = [];
  let previous = 10;
  for (let day=0; day<5; ++day) {
    const start = 576 + day*288;
    const readings = ticks.slice(start,start+288).map(r => integer(r.cgm));
    need(readings.length === 288 && readings.every(x=>x>0), "Incomplete day");
    const tick = ticks[start+288];
    const current = Math.round(10*Number(tick.scale));
    const jump = current-previous;
    need([0,1,-1].includes(jump) && (jump === 0 || tick.review === (jump>0?"up":"down")), "Unknown edit");
    previous = current;
    days.push({
      observed: jump === 1 ? "U" : jump === -1 ? "D" : ".",
      low: readings.filter(x => x<70).length,
      very: readings.filter(x => x<54).length,
      high: readings.filter(x => x>180).length
    });
  }
  rawTicks.set(key,ticks);
  histories.set(key,days);
  return days;
}
function resolve(row, side) {
  const lower = integer(row[side+"_lower"]);
  const upper = integer(row[side+"_upper"]);
  if (lower === upper) return lower;
  const [low,very,high,limit] = row.rule.split("_").map(integer);
  const key = [side==="left"?"adapt":"trio",row.subject,row.seed,row.scenario].join("-");
  let last = -2, current = 10, pattern = "", edits = 0;
  for (const [i,day] of load(key).entries()) {
    // At every daily boundary, equality of all earlier edits is required
    // before this particular trajectory can be used again.
    const action = day.low>=low || day.very>=very ? -1 : day.high>=high && day.low<=limit ? 1 : 0;
    const next = current+action;
    const change = action && i-last>=2 && next>=7 && next<=13;
    const result = change ? (action<0?"D":"U") : ".";
    need(result === day.observed, "Divergent feedback for "+key+" "+row.rule+" at day "+(i+1));
    if (change) {
      current = next;
      last = i;
      ++edits;
    }
    pattern += result;
  }
  need(pattern.startsWith(row[side+"_actions"]), "Known action prefix changed");
  bounds(row,side,edits);
  return edits;
}
function audit() {
  const cells = read("TA23/primary-trio-cases.csv");
  const groups = read("TA25b/primary-trio-groups.csv").filter(r=>r.window==="sustained");
  const rules = new Set(groups.map(r=>r.rule));
  need(groups.length===81 && rules.size===81 && cells.length===12960, "Incomplete grid");
  const totals = new Map();
  let unresolved=0, fewer=0, additional=0, open=0;
  const distribution = {};
  for (const group of groups) {
    const limits = group.rule.split("_").map(integer);
    need(limits.length===4 && limits.every((v,i)=>Math.abs(v-[12,3,73,2][i])<=1), "Changed grid");
    const [stable,up,down] = ["stable","up","down"].map(event=>{
      const records=cells.filter(r=>r.rule===group.rule && r.scenario===event);
      const cases=new Set();
      let delta=0;
      for (const row of records) {
        const name = row.subject+"/"+row.seed;
        need(row.group==="primary" && row.arm==="adapt" && row.reference==="trio" &&
             integer(row.subject)>=3 && integer(row.subject)<=10 && integer(row.seed)>=4101 &&
             integer(row.seed)<=4104 && !cases.has(name), "Wrong pair");
        cases.add(name);
        for (const side of ["left","right"]) {
          if (row[side+"_lower"] !== row[side+"_upper"]) ++unresolved;
          delta += (side==="left" ? 1 : -1)*resolve(row,side);
        }
      }
      need(cases.size===32, "Missing pair");
      bounds(group,event,delta);
      return delta;
    });
    const direct = Math.max(up,down);
    const extra = direct-stable;
    const joint = Math.max(direct, extra);
    for (const [key,x] of Object.entries({direct,extra,joint})) bounds(group,key,x);
    const wasOpen = group.joint_result==="undetermined";
    need(wasOpen || group.joint_result===(joint<0?"guaranteed":"excluded"), "Old conclusion violated");
    open += Number(wasOpen);
    fewer += Number(direct<0);
    additional += Number(joint<0);
    const label=[stable,up,down].join("/");
    distribution[label] = (distribution[label] || 0)+1;
    totals.set(group.rule, {stable, up, down, direct, extra, joint});
  }
  need(histories.size===5 && unresolved===135 && open===18, "Unexpected number of unknown cells");
  need(totals.get("12_3_73_2").up===-3 && totals.get("12_3_73_2").down===-3, "Missing original");
  return {resolved:unresolved,previouslyOpen:open,worlds:histories.size,fewer,additional,distribution};
}
console.log(JSON.stringify(audit()));

// Separate reconstruction of all fourteen primary outcomes. Rebuild daily
// glucose counts from the released primary tables before looking up edits.
const primaryMetrics = ["tir","tbr70","tbr54"];
const originalRule = "12_3_73_2";
const events = ["up","down","stable"];
function keyOf(row) {
  return [row.arm,row.subject,row.seed,row.scenario].join("-");
}
function count(percent, denominator) {
  const ticks=Number(percent)*denominator/100;
  need(percent!=="" && ticks>=0 && ticks<=denominator && Math.abs(ticks-Math.round(ticks))<1e-8,
       "Not a whole count");
  return Math.round(ticks);
}
function recorded(row) {
  need(row.option==="nominal" && Number(row.coverage)===100, "Incomplete sensor record");
  const days=Array.from({length:6},(_,i)=>primaryMetrics.map(m=>count(row["d"+(i+1)+"_"+m],288)));
  const total=primaryMetrics.map(m=>count(row[m],1728));
  need(total.every((n,i)=>n===days.reduce((a,d)=>a+d[i],0)), "Days do not sum to six-day total");
  return {days,total,edits:integer(row.edits)};
}
function actions(days,rule) {
  const [lo,very,high,limit]=rule.split("_").map(integer);
  let result="";
  for (const [t,l,v] of days.slice(0,5)) {
    need(v<=l && t+l<=288,"Inconsistent day");
    // There are only five decision days and at most three actions with a
    // two-day cooldown. Starting in the middle, no fourth action can occur.
    result += /[UD]$/.test(result) ? "." : l>=lo || v>=very ? "D" : 288-t-l>=high && l<=limit ? "U" : ".";
  }
  return result;
}
function simulated(key) {
  const daily=histories.get(key);
  need(daily, "Missing a newly simulated path");
  const ticks=rawTicks.get(key);
  const days=Array.from({length:6},(_,i)=>{
    const seq=ticks.slice(576+i*288,576+(i+1)*288).map(r=>integer(r.cgm));
    need(seq.length===288 && seq.every(n=>n>0), "Sensor gap");
    return [seq.filter(n=>n>=70 && n<=180).length,seq.filter(n=>n<70).length,seq.filter(n=>n<54).length];
  });
  const total=primaryMetrics.map((_,i)=>days.reduce((n,d)=>n+d[i],0));
  const pattern=daily.map(d=>d.observed).join("");
  return {days,total,pattern,edits:pattern.replaceAll(".","").length};
}
function primaryWorlds() {
  const worlds=new Map(), samples=new Map();
  for (const row of [...read("TA01/primary-trio.csv"),...read("TA01/primary-adapt-ablation.csv")]) {
    if (row.arm==="ablation" || !events.includes(row.scenario)) continue;
    need(["trio","adapt"].includes(row.arm) && ["fixed","standard"].includes(row.policy), "Unexpected arm");
    const id=keyOf(row), twin=[row.subject,row.seed,row.scenario].join("/");
    need(/^[0-9a-f]{64}$/.test(row.stimuli) && (!samples.has(twin)||samples.get(twin)===row.stimuli), "Changed stimulus");
    samples.set(twin,row.stimuli);
    if (!worlds.has(id)) worlds.set(id,{});
    const options=worlds.get(id);
    need(!options[row.policy],"Repeated row");
    const rec=recorded(row);
    rec.pattern=row.policy==="fixed" ? "....." : actions(rec.days,originalRule);
    need(rec.edits===rec.pattern.replaceAll(".","").length,"Wrong edit count");
    options[row.policy]=rec;
  }
  need(worlds.size===192 && samples.size===96,"Not all arms and profiles");
  for (const [id,options] of worlds) {
    need(options.standard && options.fixed,"Missing matched arm");
    if (histories.has(id)) options.alternative=simulated(id);
    const candidates=Object.values(options);
    for (const a of candidates) for (const b of candidates) {
      for (let d=0;d<6;++d) {
        need(a.days[d].every((v,k)=>v===b.days[d][k]), "Changed glucose before an edit");
        if (a.pattern[d]!==b.pattern[d]) break;
      }
    }
  }
  return worlds;
}
function auditTimes() {
  const worlds=primaryWorlds();
  const rules=read("TA25b/primary-trio-groups.csv").filter(r=>r.window==="sustained");
  const previous=read("TA23/primary-trio-cases.csv").filter(r=>events.includes(r.scenario));
  const report={};
  for (const {rule} of rules) {
    const sums={}, coverage=new Set();
    for (const item of previous.filter(v=>v.rule===rule)) {
      for (const side of ["left","right"]) {
        const arm=side==="left"?"adapt":"trio";
        const id=keyOf({...item,arm});
        need(!coverage.has(id) && worlds.has(id), "Wrong sensor cohort");
        coverage.add(id);
        const candidates=worlds.get(id);
        const matching=Object.values(candidates).filter(w=>actions(w.days,rule)===w.pattern);
        const chosen=matching[0];
        need(chosen && matching.every(w=>w.pattern===chosen.pattern && w.total.every((v,k)=>v===chosen.total[k])),
             "No unique closed-loop history");
        need(chosen.pattern.startsWith(item[side+"_actions"]), "Known daily action changed");
        bounds(item, side, chosen.edits);
        for (const [mode,world] of [["fixed",candidates.fixed],["daily",chosen]]) {
          const label=mode+"_"+item.scenario;
          const sign=side==="left"?1:-1;
          const current = (sums[label] ??= [0,0,0,0]);
          [...world.total,world.edits].forEach((value,k)=>current[k]+=sign*value);
        }
      }
    }
    need(coverage.size===192,"Wrong group size");
    const tests={};
    for (const direction of ["up","down"]) {
      for (const mode of ["fixed","daily"]) {
        const prefix=mode+"_"+direction;
        const [target,low,very,edits]=sums[prefix];
        tests[prefix+"_target_min"]=Number(target>=0);
        tests[prefix+"_low70_min"]=Number(low<=0);
        tests[prefix+"_low54_min"]=Number(very<=0);
        if (mode==="daily") tests[prefix+"_edits"]=Number(edits<0);
      }
    }
    const total=Object.values(tests).reduce((a,b)=>a+b,0);
    report[rule]={total,tests,sums};
  }
  need(report[originalRule].total===12 && report[originalRule].sums.daily_down[0]===-82,"Changed main result");
  return report;
}
const checks=auditTimes();
const distribution={};
for (const record of Object.values(checks)) distribution[record.total]=(distribution[record.total]||0)+1;
console.log(JSON.stringify({rules:Object.keys(checks).length,conditions:distribution}));

for (const key of ["fixed_up","fixed_down","daily_up","daily_down","daily_stable"]) {
  const sums = Object.values(checks).map(row=>row.sums[key]);
  const bounds = sums[0].map((_,i)=>{
    const entries = sums.map(r=>r[i]);
    return [Math.min(...entries),Math.max(...entries)];
  });
  // Each pair gives the smallest and largest aggregate change across the 81 rules.
  console.log(JSON.stringify({key, targetTicks:bounds[0], lowTicks:bounds[1],
                              veryLowTicks:bounds[2], edits:bounds[3]}));
}

if (process.argv.includes("--compare")) {
  const criteria=read("TA25c/criteria.csv");
  const groups=read("TA25c/groups.csv");
  need(criteria.length===81 && groups.length===410, "Expected complete published report");
  const rows=new Map(groups.map(r=>[r.rule+"/"+r.scenario,r]));
  need(rows.size===410 && new Set(criteria.map(r=>r.rule)).size===81, "Duplicate summary");
  let comparisons=0, gates=0;
  for (const criterion of criteria) {
    const row=checks[criterion.rule];
    need(row && row.total===integer(criterion.total),"Wrong total");
    for (const [label, expected] of Object.entries(row.tests)) {
      need(integer(criterion[label])===expected, "Wrong individual criterion");
      ++gates;
    }
    for (const [label,sums] of Object.entries(row.sums)) {
      const [mode,scenario]=label.split("_");
      const source=rows.get((mode==="fixed" ? "fixed" : criterion.rule)+"/"+scenario);
      need(source && source.n==="32", "Missing scenario total");
      const quantities=["target_min","low70_min","low54_min","edits"];
      sums.forEach((value,i)=>{
        need(integer(source["delta_"+quantities[i]])===value*(i===3 ? 1 : 5), "Wrong group difference");
        ++comparisons;
      });
    }
  }
  need(gates===1134 && comparisons===1944, "Incomplete cross-check");
  console.log(JSON.stringify({gates,comparisons}));
}
