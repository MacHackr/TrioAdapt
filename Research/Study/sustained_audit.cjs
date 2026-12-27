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
