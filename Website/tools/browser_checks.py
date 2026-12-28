"""Headless local regression tests. No cloud preview, public listener or third-party site."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import csv
from functools import partial
import gzip
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import io
import json
from pathlib import Path
import shutil
import threading
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[1]
TIMEOUT = 180_000
VIEWPORTS = [320, 360, 375, 390, 430, 580, 600, 701, 768, 851, 900, 1024, 1101, 1280, 1440, 1920]


def check(value, *details):
    if not value:
        raise AssertionError(str(details))


class Local(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@contextmanager
def serve():
    each = partial(Local, directory=str(SITE))
    with ThreadingHTTPServer(("127.0.0.1", 0), each) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/index.html"
        finally:
            server.shutdown()
            worker.join()


def rendered(page):
    page.wait_for_selector("#traceLab[aria-busy=false] #traceOutput:not([hidden])")
    page.evaluate("""async () => {
        await document.fonts.ready;
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    }""")
    check(page.evaluate("""()=>document.fonts.check("700 30px DM")
        && document.fonts.check("italic 400 70px Source")
        && [...document.fonts].filter(f=>f.status==="loaded").length>=2"""), "Fonts")


def layouts(page):
    page.evaluate("document.querySelectorAll('details').forEach(e=>e.open=true)")
    page.wait_for_selector("#windowPlot[aria-busy=false]:visible")
    for width in VIEWPORTS:
        page.set_viewport_size(dict(width=width, height=847))
        rendered(page)
        value = page.evaluate("""() => {
            const d = document.documentElement;
            const crop = [...document.querySelectorAll("main,header,footer,.hero, .lab, .metric, .areas > div, .legend, .seg, table, .fold, .quick-notice, .comparison-bar, .method, .notice, .handset, .device-controls, .bench-tour")]
              .filter(e=>e.scrollWidth > e.clientWidth+2 && e.clientWidth)
              .map(e=>[e.id || e.className || e.tagName,e.scrollWidth,e.clientWidth]);
            const graphs = ["#speedGraph","#trialGraph","#windowGraph"].map(q=>{
              const svg = document.querySelector(q);
              return Math.abs(svg.getBoundingClientRect().width - svg.viewBox.baseVal.width)<1.1;
            });
            return [d.scrollWidth,d.clientWidth,crop,graphs];
        }""")
        print(width, value, flush=True)
        check(value == [width, width, [], [True, True, True]], "layout", width, value)
    page.evaluate("document.querySelectorAll('details').forEach(e=>e.open=false)")


def anchors(page):
    links = page.evaluate("""() => [
       [...document.querySelectorAll('[data-doc]')].map(e=>e.dataset.doc),
       [...document.querySelectorAll('a[href^="#"],use[href^="#"]')].map(e=>e.getAttribute("href").slice(1))
         .filter(id=>!document.getElementById(id)),
       document.querySelectorAll("[id]").length, new Set([...document.querySelectorAll("[id]")].map(e=>e.id)).size,
       [...document.links].filter(e=>!e.getAttribute("href")).length]""")
    check(not links[1] and links[2] == links[3] and not links[4], "anchors", links[1:])
    for dest in links[0]:
        check((SITE.parent / "Research" / dest).is_file(), "missing document", dest)
    print("Document and local links", len(links[0]), flush=True)


def cross_model(page):
    # The browser reads the small web projection. The expected values here
    # come separately from the paired v1.1.0 analysis files.
    records = []
    for group in ("primary", "transfer"):
        f = SITE.parent / "Research" / "Results" / "Analysis" / (group + "-vs-trio.csv")
        with f.open(encoding="utf-8") as file:
            records.append({(r["scenario"], r["policy"], r["metric"]): r for r in csv.DictReader(file)})
    fold = page.locator("#modellvergleich")
    fold.evaluate("e => e.open=true")
    seen = 0
    for event in ("up", "down", "pulseUp", "pulseDown", "stable"):
        page.locator("#modelEvent").select_option(event)
        for policy in ("fixed", "standard"):
            page.locator("#modelPolicy").select_option(policy)
            for channel in ("sensor", "plasma"):
                page.locator(f"[data-stream={channel}]").click()
                values = page.locator(".forest-row").evaluate_all(
                    """rows => rows.map(e => [e.querySelector('span b').innerText,
                                             e.querySelector('span small').innerText])""")
                check(len(values) == 6, "six model estimates")
                for i, (mean, interval) in enumerate(values):
                    metric = ("plasma_" if channel == "plasma" else "") + ("tir", "tbr70", "tbr54")[i//2]
                    src = records[i%2][event,policy,metric]
                    printed = [mean.removesuffix(" min"), *interval.split(" bis ")]
                    check(len(printed)==3, "point and interval", printed)
                    for text, key in zip(printed, ("difference", "lo", "hi")):
                        number = float(text.replace("−","-").replace(".","").replace(",","."))
                        check(abs(number - float(src[key])*6*1440/100) < .00501,
                              "model estimate", event, policy, channel, i, key, number)
                    seen += 1
                counts = page.locator(".forest-counts tbody td").all_text_contents()
                for i, src in enumerate(records):
                    for j, metric in enumerate(("edits","rescues")):
                        r = src[event,policy,metric]
                        expected = " / ".join(str(round(float(r[key])*int(r["n_pairs"]))) for key in ("left","right"))
                        if metric == "edits" and policy == "fixed":
                            expected = "–"
                        check(counts[2*i+j] == expected, "model total", event, policy, i, metric)
    check(seen == 120, "all model estimates")
    fold.evaluate("e => e.open=false")
    print("Both models, 120 estimates with intervals and 80 totals verified", flush=True)


def confirm_calendar(page):
    # Compare visible values on every schedule pairing against the source study tables.
    raw = SITE.parent/"Research/Results/TA05"
    available = {}
    for family, arm in (("reference", "trio"), ("predictive", "combined")):
        with (raw/f"cadence-{family}.csv").open() as stream:
            for r in csv.DictReader(stream):
                if r["left_arm"] == r["right_arm"] == arm:
                    for side in ("left", "right"):
                        key = arm, r["scenario"], r[side+"_policy"], r["metric"]
                        value = float(r[side])
                        available[key] = round(value*8) if r["metric"] in ("edits","rescues") else round(value*691.2)/8
    fold = page.locator("#kalender")
    fold.evaluate("e=>e.open=true")
    seen = 0
    for event in ("up","down","pulseUp","pulseDown","stable"):
        page.locator("#scheduleEvent").select_option(event)
        for left in ("spaced", "standard"):
            page.locator(f"[data-leftdays={left}]").click()
            for right in ("spaced", "standard"):
                page.locator(f"[data-rightdays={right}]").click()
                cells = page.locator("#scheduleOutput tbody td").all_text_contents()
                check(len(cells)==15, "missing calendar column")
                for i, metric in enumerate(("edits","tir","tbr70","tbr54","rescues")):
                    a = available["combined",event,left,metric]
                    b = available["trio",event,right,metric]
                    # Browser rounds ties away from zero at the second decimal.
                    for x, text in zip((a,b,a-b),cells[3*i:3*i+3]):
                        value = float(text.replace(".","").replace(",",".").replace("−","-"))
                        check(abs(value-x) <= .005001, "calendar",event,left,right,metric,text,x)
                        seen += 1
    fold.evaluate("e=>e.open=false")
    check(seen == 300, "schedule cases")
    print("All 20 calendar choices and 300 displayed fields verified", flush=True)


def phone_exports(page):
    """Compare actual UI downloads with fresh app-code results for the prespecified examples."""
    records = SITE.parent/"Research/Support/ReplayHarness/records"
    codes = ["below54", "54toBelow70", "70to180", "above180"]
    plans = page.locator("#studyChoice option").evaluate_all("options => options.map(o=>o.value)")
    check(len(plans) == len(set(plans)) and set(plans) == {p.stem for p in (SITE/"data").glob("*.js")}
          .intersection({"primary", "transfer", "stress", "validation", "cadence", "coordination", "offset"}),
          "selection differs from included curve groups", plans)
    verified = 0
    for plan in plans:
        fresh = json.loads(gzip.decompress((records/(plan+".json.gz")).read_bytes()))
        family, subject, seed = fresh["series"].split("-")
        key = subject.zfill(3)+"/"+seed
        scenario, policy = fresh["key"].split("-")
        for field, value in (("study", plan), ("case", key), ("event", scenario), ("action", policy)):
            picker = page.locator("#"+field+"Choice")
            if picker.input_value() != value:
                picker.select_option(value)
                rendered(page)
            check(picker.input_value() == value, "wrong case after selection", plan, field, value)
        page.locator("[data-view=sensor]").click()
        page.locator("[data-day='0']").click()
        with page.expect_download() as downloaded:
            page.locator("#export").click()
        records_csv = list(csv.DictReader(io.StringIO(downloaded.value.path().read_text())))
        check(len(records_csv) == 3456 and fresh["steps"] == list(range(12, 2305, 12)), "incomplete stream")
        changes = dict(fresh["changes"])
        band = None
        for tick, record in enumerate(records_csv[1::2]):
            band = changes.get(tick, band)
            sensor = fresh["cgm"][tick]
            check(record["arm"] == "trio" and record["plan"] == plan and
                  (record["profile"], record["seed"], record["scenario"], record["policy"]) ==
                  (subject.zfill(3), seed, scenario, policy), "wrong row", plan, tick)
            check(int(record["day"]) == tick//288+1 and int(record["tick_since_change"]) == tick
                  and record["cgm_mg_dl"] == ("" if sensor is None else str(sensor)) and band is not None
                  and record["model_band"] == codes[band] and float(record["factor"]) == fresh["factors"][tick]
                  and float(record["previous_day_factor_median"]) == fresh["preFactor"]
                  and int(record["profile_changed"]) == int(tick in fresh["edits"]),
                  "export differs from Swift result", plan, family, tick)
            verified += 1
        check(f' und {fresh["rescueCount"]}.' in page.locator("#periodOverlap").text_content(),
              "rescue total differs from app-code reconstruction", plan)
    print("Fresh Swift records matched", len(plans), "UI downloads and", verified, "five-minute rows", flush=True)


def outputs(page):
    def content(selector):
        return page.locator(selector).inner_text().strip()

    def figures():
        return page.locator("#speedValues strong").all_text_contents()

    def active(preset):
        page.locator(f"[data-preset='{preset}']").click()
        rendered(page)

    def totals():
        return [s.strip() for s in page.locator(".areas dd:first-of-type").all_text_contents()]

    check(figures() == ["28", "3"], "response", figures())
    page.locator("[data-clockmode=hold]").click()
    check(figures() == ["16", "0"] and "Ab 24 h" in content("#speedTime"), "held", figures())
    page.locator("#common").check()
    check(figures() == ["9", "0"], "accessible and held", figures())
    page.locator("#speedModel").select_option("transfer")
    check(figures() == ["2", "1"] and "von 13" in content("#speedValues"), "transfer held", figures())
    page.locator("#common").uncheck()
    check(figures() == ["4", "1"], "transfer all held", figures())
    page.locator("[data-dir=down]").click()
    check(figures() == ["13", "2"], "transfer down held", figures())
    page.locator("[data-clockmode=first]").click()
    check(figures() == ["15", "6"], "transfer down", figures())
    page.locator("#speedModel").select_option("primary")
    page.locator("[data-dir=up]").click()
    page.locator("#common").check()
    check(figures() == ["15", "3"] and "von 17" in content("#speedValues"), "common")
    page.locator("[data-dir=down]").click()
    check(figures() == ["29", "18"], "down", figures())
    hour = page.locator("#hour")
    hour.press("Home")
    check(figures() == ["0","0"], "initial")
    hour.press("End")
    check(hour.input_value() == "72", "last hour")
    page.locator("#speedToggle").click()
    check(page.locator("#speedExplanation").is_visible(), "explanation")
    check(page.locator("#criterionTable tbody tr").count() == 14, "criteria")
    cross_model(page)
    for policy in ("fixed","standard"):
        page.locator(f"[data-policy={policy}]").click()
        for choice, edits in zip(("up","down","pulseUp","pulseDown","stable"),
                               ((5,8),(6,9),(7,4),(2,4),(0,3)),strict=True):
            page.locator(f"[data-scenario={choice}]").click()
            found = page.locator(".metric:first-child .two > *").all_text_contents()
            check(found == (["–","–"] if policy == "fixed" else list(map(str, edits))), choice, found)
    for choice, counts, extra in [
        ("up", ["5","11","8"],"0"), ("down", ["6","13","9"],"0"),
        ("pulseUp", ["7","3","4"],"+6"), ("pulseDown", ["2","4","4"],"+1"),
        ("stable", ["0","1","3"],"–"),
    ]:
        page.locator(f"[data-cause={choice}]").click()
        check(page.locator(".comparison-bar b").all_text_contents() == counts and
              content(".bar-text dl div:last-child dd") == extra, "learning contrast", choice)
    for lead, first, second in [(10,"23","36"), (0,"20","28"), (15,"782","776")]:
        page.locator(f"[data-lead='{lead}']").click()
        numbers = page.locator("#noticeContent tbody td").all_text_contents()
        check(numbers[:4] == [first,"20",second,"28"], "lead",lead,numbers)
    page.locator("#noticeChoice").select_option("up")
    check(page.locator("#noticeContent tbody td").all_text_contents()[:4] ==
          ["155","5","153","8"], "up at 15 min")
    page.locator("#noticeMinutes").press("ArrowLeft")
    check(page.locator("#noticeContent tbody td").all_text_contents()[:4] ==
          ["7","5","8","8"], "up at 10 min")
    check(page.locator("#methodLines tbody tr").count() == 7, "primary alternatives")
    check(page.locator("#methodLines tr.chosen td").all_text_contents() ==
          ["−0,148","−0,288","−0,013","6 / 9"],"primary alternative row")
    for group, method, count in (("primary","adapt",12), ("validation","combined",10),
                                 ("coordination","memory",13), ("offset","regime",8)):
        page.locator("#otherPlan").select_option(group)
        check(page.locator("#methodLines tr.chosen button").get_attribute("data-method") == method,
              "preselected method",group)
        check(page.locator("#methodFocus dd").first.inner_text() == str(count)+" / 14", "gate",group)
    check(page.evaluate("""()=> {
      const results=Object.values(TrioComparisons).flat();
      return results.length===30 && results.every(r=>r.passes[0]<14 && r.passes[1]<14);
    }"""), "comparison headline")
    page.locator("#otherPlan").select_option("dynamic")
    check(page.locator("#methodLines tr.chosen td").all_text_contents() ==
          ["−0,192","−0,237","−0,022","6 / 10"],"logarithmic down")
    page.locator("#otherEvent").select_option("up")
    check(page.locator("#methodLines tr.chosen td").all_text_contents() ==
          ["+1,456","−0,049","0,000","5 / 6"],"logarithmic up")
    page.locator("[data-method=sigmoid]").click()
    check(page.locator("#methodLines tr.chosen td").all_text_contents() ==
          ["+1,036","−0,038","0,000","5 / 4"] and
          page.locator("#methodFocus dd").first.inner_text() == "11 / 14","sigmoid up")
    page.locator("#otherEvent").select_option("down")
    check(page.locator("#methodLines tr.chosen td").all_text_contents() ==
          ["−0,260","−0,248","−0,011","6 / 9"],"sigmoid down")
    page.locator("#otherPlan").select_option("offset")
    page.locator("[data-method=memory]").click()
    check(page.locator("#methodFocus dd").first.inner_text() == "13 / 14", "switch alternative")
    page.locator("#otherChecks").select_option("fixed")
    page.locator("#otherSignal").select_option("model")
    check(page.locator("#methodLines tr.chosen td").last.inner_text() == "–","fixed profile")
    assignments = page.locator("#auswahl")
    assignments.evaluate("e => e.open=true")
    n = page.locator("#assignNumber")
    counts = lambda: page.locator("#assignOut b").all_text_contents()
    check(counts() == ["5.529.503","0","0","0"], "no original",counts())
    n.press("ArrowLeft")
    check(counts() == ["5.092.521","64.631","64.631","0"], "one original",counts())
    n.press("Home")
    check(counts() == ["0","1","0","0"], "only original",counts())
    n.press("End")
    check("−45 Minuten" in content("#boundNet") and "−1,41" in content("#boundNet"), "daily bound")
    page.locator("[data-bound=fixed]").click()
    check("−365 Minuten" in content("#boundNet") and "−11,41" in content("#boundNet"), "fixed bound")
    check(page.locator("#assignHeld tbody tr").nth(1).locator("td").all_text_contents() ==
          ["12/12","0","−4","13/14"], "held-out totals")
    goal = page.locator("#boundGoal")
    for group in ("primary", "transfer"):
        page.locator(f"[data-choice={group}]").click()
        if group == "transfer":
            check(counts() == ["3.698.765","0","0","0"] and goal.input_value() == "up-tbr70",
                  "transfer default", counts(), goal.input_value())
            check("+115 Minuten" in content("#boundNet") and "+7,19" in content("#boundNet"),
                  "transfer daily bound")
            page.locator("[data-bound=fixed]").click()
            check("+135 Minuten" in content("#boundNet") and "+8,44" in content("#boundNet"),
                  "transfer bound")
            check(page.locator("#assignHeld tbody tr").nth(1).locator("td").all_text_contents() ==
                  ["12/12","0","−5","13/14"], "held-out transfer")
        limits = SITE.parent / "Research" / "Results" / "TA26" / (group + "-limits.csv")
        with limits.open(encoding="utf-8") as file:
            table = list(csv.DictReader(file))
        check(len(table) == 14, "number of bounds", group)
        for record in table:
            metric, policy = record["metric"], record["policy"]
            goal.select_option(record["scenario"] + "-" + metric)
            check(page.locator("#boundPolicies").is_visible() == (metric != "edits"),
                  "bound policy", metric)
            if metric != "edits":
                page.locator(f"[data-bound={policy}]").click()
            factor = 1 if metric == "edits" else 5
            text_num = lambda n: str(n).replace("−","-").replace(".","")
            expected = [int(value)*factor for label,value in record.items() if label.isdigit()]
            bars = [int(text_num(t)) for t in page.locator("#boundChart b").all_text_contents()]
            net = int(text_num(content("#boundNet b").split()[0]))
            check(len(bars) == 8 and bars == expected and net == sum(bars), "all eight bounds", record)
            check(("nicht erfüllen" in content("#boundNet")) == (record["feasible"] == "False"),
                  "correct direction", record)
    page.locator("[data-choice=primary]").click()
    assignments.evaluate("e => e.open=false")
    extra = page.locator("#belastung")
    extra.evaluate("e => e.open=true")
    challenge = page.locator("#challengeCase")
    check(challenge.input_value() == "lenient-down", "changed settings starting case")
    check(page.locator("#challengeResults dd").all_text_contents()[-2:] ==
          ["0 / 4","12 / 27"], "lenient setting and rescue totals")
    check("−0,123" in content("#challengeResults"), "lenient sensor")
    check(content("#challengeContext b") == "Weitere Schwellen · Dauerhaft −25 %", "full visible condition")
    page.locator("#challengeSignal [data-channel=plasma]").click()
    check("−0,058" in content("#challengeResults"), "lenient model")
    challenge.select_option("strict-up")
    check("+1,034" in content("#challengeResults") and
          page.locator("#challengeResults dd").all_text_contents()[-2:] ==
          ["4 / 7","0 / 1"], "strict up model")
    page.locator("#challengeSignal [data-channel=sensor]").click()
    check("+0,966" in content("#challengeResults") and
          page.locator("#challengeResults .challenge-dots i").count()==48, "strict sensor")
    extra.evaluate("e => e.open=false")
    confirm_calendar(page)
    rules = page.locator("#regeln")
    rules.evaluate("e => e.open=true")
    check(page.evaluate("""() => Object.keys(TrioRules).length===81 &&
        Object.values(TrioRules).every(r=>r.total===12 && r.windows.sustained.slice(0,3).join("")==="100"
            && r.windows.temporary.join("")==="0000")"""),"incomplete daily comparison")
    check(content("#ruleScore") == "12 von 14 Bedingungen", "changed gates")
    def daily_row(case):
        return page.locator("#gridResult [data-shift="+case+"] td").all_text_contents()
    check(daily_row("down")[:2] == ["6 / 9","−12,81"] and
          daily_row("pulseUp")[:2] == ["7 / 4","−7,50"], "default daily rule")
    page.locator("#gridInputs select").first.select_option("13")
    check(daily_row("up")[:2] == ["5 / 7","+95,16"] and
          page.locator(".grid-delta b").all_text_contents() == ["3 Änderungen","+1","−2"],
          "threshold-dependent counts and difference to stable")
    page.locator("#gridSignal [data-reading=model]").click()
    check(daily_row("up")[:2] == ["5 / 7","+92,50"],"model-only durations")
    page.locator("#resetRule").click()
    check(daily_row("up")[:2] == ["5 / 8","+104,84"], "rule reset")
    page.locator("#gridSignal [data-reading=sensor]").click()
    rules.evaluate("e => e.open=false")
    recovery = page.locator("#annaeherung")
    recovery.evaluate("e => e.open=true")
    marks = page.locator("#recoveryRead strong")
    means = page.locator("#recoveryMean dd:first-of-type")
    choice = page.locator("#recoveryChoice")
    hour = page.locator("#recoveryHour")
    check(choice.input_value() == "pulseDown" and hour.input_value() == "24" and
          marks.all_text_contents() == ["31 von 32"]*2, "recovery at one day")
    check(means.all_text_contents() == ["17,13 h","12,36 h","+4,77 h"],
          "return after temporary fall", means.all_text_contents())
    def snapshot_windows():
        page.wait_for_selector("#windowPlot[aria-busy=false]:visible")
        check(page.locator("#windowGraph polyline").count() == 2 and
              page.locator("#recoveryRead .picked").count() == 2, "both window curves")
        return (page.locator("#windowValues strong").all_text_contents(),
                page.locator("#windowValues dd").all_text_contents())

    check(snapshot_windows() == (["72 von 72","72 von 72"],
          ["14 h 15 min","37 h 40 min","20 h 40 min","20 h 40 min"]),
          "first and lasting windows can disagree")
    page.locator("#windowTime").press("Home")
    check(hour.input_value()=="6" and snapshot_windows()[0] == ["5 von 72"]*2, "same hour on both screens")
    hour.evaluate("el=>{el.value=24;el.dispatchEvent(new Event('input'))}")
    page.locator("#recoveryLimit [data-limit='5']").click()
    check(snapshot_windows()[0]==["36 von 72","72 von 72"], "changing the allowed distance")
    pair_choice = page.locator("#windowPair")
    pair_choice.select_option("004/4104")
    check(snapshot_windows()[1] == ["21 h 30 min","21 h 30 min","9 h","Offen"], "censored recovery")
    page.evaluate("""() => {
      const field = document.getElementById("windowPair")
      for (const id of ["003/4101","007/4102","008/4103","009/4104"]) {
        field.value=id
        field.dispatchEvent(new Event("change"))
      }
    }""")
    check(snapshot_windows()[1] == ["14 h 45 min","46 h 25 min","21 h 55 min","21 h 55 min"],
          "last pair selection wins")
    check(marks.all_text_contents() == ["23 von 32","16 von 32"] and
          means.all_text_contents()[:2] == ["22,53 h","45,20 h"], "strict recovery definition")
    check(page.locator("#recoveryMean p b").all_text_contents() == ["16","0","16"],
          "mean shift despite equally frequent shorter and longer times")
    hour.press("End")
    check(hour.input_value()=="120" and marks.all_text_contents() == ["32 von 32","29 von 32"],
          "open records after a temporary shift")
    page.locator("#recoveryLimit [data-limit='20']").click()
    choice.select_option("down")
    hour.press("End")
    check(hour.input_value()=="144" and marks.all_text_contents()==["18 von 32","9 von 32"],
          "open records at day six")
    page.locator("#recoveryLimit [data-limit='10']").click()
    hour.evaluate("el=>{el.value=24;el.dispatchEvent(new Event('input'))}")
    check(marks.all_text_contents()==["0 von 32"]*2 and
          page.locator("#recoveryRead .once").count()==25, "first and lasting agreement")
    recovery.evaluate("e => e.open=false")
    check(page.locator("#phoneView .mini-flow b").all_text_contents() ==
          ["215 min","240 min","275 min","145 min"], "device walk-through")
    page.locator("[data-panel=group]").click()
    check(page.locator("#phoneView .mini-flow b").all_text_contents() ==
          ["5","8","6","9"], "group example")
    page.locator("[data-panel=devices]").click()
    check(page.locator("#phoneView .mini-chain li").count() == 4 and
          "G7SensorKit" in content("#tourExplain"),"adapter timing")
    check(totals() == ["−235 min","−25 min","−30 min","+260 min"], "day after", totals())
    page.locator("#rueckkehrtest summary").click()
    def restore_row():
        return page.locator("#probeReadings tbody tr").first.locator("td").all_text_contents()
    check(restore_row() == ["1.050", "1.075", "1.285"], "estimator state, single case", restore_row())
    page.locator("[data-scopeprobe=all]").click()
    check("+33,59 min im Ziel" in content(".probe-main") and "+1,56 min unter 70" in content(".probe-main"),
          "mean return response", content(".probe-main"))
    page.locator("[data-windowprobe=all]").click()
    check("+33,44 min im Ziel" in content(".probe-main"), "five-day return")
    page.locator("[data-windowprobe=first]").click()
    page.locator("[data-scopeprobe=one]").click()
    page.locator("[data-view=model]").click()
    check(restore_row() == ["1.110", "1.115", "1.290"], "model estimate", restore_row())
    page.locator("[data-view=sensor]").click()
    page.locator("#rueckkehrtest summary").click()
    slider = page.locator("#trialTick")
    slider.press("Home")
    check(slider.input_value() == "288","first reading")
    slider.press("ArrowRight")
    check(slider.input_value() == "289" and "00:05" in content("#tickClock"),"keyboard")
    slider.press("End")
    check(slider.input_value() == "575","last reading")
    with page.expect_download() as downloaded:
        page.locator("#export").click()
    item = downloaded.value
    rows = list(csv.DictReader(io.StringIO(item.path().read_text())))
    check(len(rows) == 576 and rows[0]["arm"] == "adapt" and rows[-1]["arm"] == "trio"
          and rows[0]["clock"] == "00:00" and rows[-1]["clock"] == "23:55","export")
    active(1)
    check(page.locator("#rueckkehrtest").is_hidden(),"ineligible return comparison shown")
    check(totals()[1] == "−25 min" and "+130 min" in content(".disagreement"),"sensor-model reversal")
    page.locator("[data-view=model]").click()
    check(totals()[1] == "+130 min", "model total", totals())
    page.locator(".overlap summary").click()
    check(page.locator("#periodOverlap tbody tr").nth(1).locator("td").all_text_contents() ==
          ["125","150","20"],"same-clock overlap")
    page.locator("[data-view=factor]").click()
    check("%" in content("#leftValue") and totals()[1] == "−25 min", "factor baseline")
    active(2)
    check(totals()[:3] == ["−340 min","+195 min","+25 min"], "meal", totals())
    active(3)
    check(totals()[1] == "+320 min", "offset", totals())
    if page.locator("[data-preset='4']").count():
        active(4)
        check("240 min" in content("#periodTotals") and
              page.locator('#trialGraph rect[fill="url(#hole)"]').count() == 1, "missing data")
    if page.locator("#challengeCase option[value='stress-gap']").count():
        check(page.evaluate("""() => {
            const rows = window.TrioChallenges.stress;
            return rows.length === 16 && rows.every(({values:v})=>v.tbr70.left < v.tbr70.right)
              && rows.filter(({values:v})=>v.tir.left < v.tir.right).length === 12;
        }"""), "stress summary")
        extra.evaluate("e => e.open=true")
        check(page.locator("#stressBridge").is_hidden(), "unexpected curve for a settings experiment")
        for signal, scenario, view in (("plasma", "compression", "model"), ("sensor", "gap", "sensor")):
            challenge.select_option("stress-" + scenario)
            page.locator("#challengeSignal [data-channel=" + signal + "]").click()
            page.locator("#openStress").click()
            rendered(page)
            check(page.locator("#studyChoice").input_value() == "stress" and
                  page.locator("#caseChoice").input_value() == "003/5101" and
                  page.locator("#eventChoice").input_value() == scenario and
                  page.locator("[data-view=" + view + "]").get_attribute("aria-pressed") == "true" and
                  page.locator("[data-day='0']").get_attribute("aria-pressed") == "true" and
                  page.locator("#studyChoice").evaluate("e => document.activeElement===e"),
                  "group to individual case", scenario)
        extra.evaluate("e => e.open=false")
    phone_exports(page)
    # Change groups faster than the asynchronous decompression can finish.
    page.evaluate("""() => {
      const presets=[...document.querySelectorAll("[data-preset]")];
      [0,1,3,2,1,0].forEach(i=>presets[i].click());
    }""")
    rendered(page)
    check(totals()[0] == "−235 min" and page.locator("#caseChoice").input_value() == "009/4104","stale result")
    page.locator("#studyChoice").select_option("validation")
    rendered(page)
    page.locator("#caseChoice").select_option("202/9101")
    rendered(page)
    page.locator("#eventChoice").select_option("down")
    rendered(page)
    page.locator("#actionChoice").select_option("standard")
    rendered(page)
    page.locator("[data-day='0']").click()
    check(totals()[1] == "−25 min", "manual selection")
    slider.press("ArrowRight")
    current = slider.input_value()
    page.locator("#copyTrial").click()
    page.wait_for_function("document.querySelector('#copyStatus').textContent.length > 0")
    if page.url.startswith("http:"):
        page.reload()
        rendered(page)
        check(totals()[1] == "−25 min" and slider.input_value() == current, "deep link")
        check(page.locator('[data-scenario="stable"]').get_attribute("aria-pressed") == "true", "independent selections")
    else:
        check(page.url == "about:blank" and "keine eigene Adresse" in content("#copyStatus"),
              "embedded content cannot create a usable URL", page.url)
    page.evaluate("document.querySelector('#befund').scrollIntoView()")
    rendered(page)
    for section in ("befund","aufwand","verlauf","varianten","pruefstand","kontrolle","lernen"):
        page.locator('#chapterLinks a[href="#' + section + '"]').click()
        rendered(page)
        active = page.locator('#chapterLinks [aria-current="location"]').get_attribute("href")
        y = page.locator("#" + section).bounding_box()["y"]
        expected = page.locator("#" + section).evaluate("""e =>
            parseFloat(getComputedStyle(e).scrollMarginTop) +
            parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)""")
        bar = page.locator("#chapters").bounding_box()
        check(active == "#" + section and bar and bar["height"] <= y and abs(y-expected) < 1,
              "chapter", section, active, y, expected)
    print("Interactive controls, timing, intervals, CSV and race checks passed", flush=True)


def mobile(page):
    page.locator("#navBtn").tap()
    check(page.locator("#nav").is_visible(), "touch menu")
    page.keyboard.press("Escape")
    check(not page.locator("#nav").is_visible(), "dismiss menu")
    page.locator("#navBtn").tap()
    page.locator('#nav a[href="#verlauf"]').tap()
    check(not page.locator("#nav").is_visible(), "menu link")
    page.locator('[data-preset="1"]').tap()
    rendered(page)
    page.locator('[data-view="model"]').tap()
    check("+130 min" in page.locator(".areas").inner_text(),"mobile model switch")
    page.locator('[data-day="2"]').tap()
    box = page.locator("#trialTick").bounding_box()
    page.touchscreen.tap(box["x"]+box["width"]*.26, box["y"]+box["height"]*.6)
    tick = int(page.locator("#trialTick").input_value())
    check(330 < tick < 390, "touch time", tick)
    for width in (320,375,910):
        page.set_viewport_size(dict(width=width,height=864))
        page.locator("#chapterChoice").select_option("#varianten")
        rendered(page)
        check(page.locator("#chapterChoice").input_value() == "#varianten" and
              page.locator("#varianten").bounding_box()["y"] >= 52, "select section", width)
        check(page.evaluate("document.documentElement.scrollWidth === innerWidth"), "compact navigation", width)
        page.locator("#chapterChoice").select_option("#verlauf")
        rendered(page)
    page.set_viewport_size(dict(width=375,height=864))
    print("Touch navigation and chart", tick, flush=True)


def audit(page, script):
    page.evaluate("document.querySelectorAll('details').forEach(e=>e.open=true)")
    page.add_script_tag(path=str(script))
    problems = page.evaluate("""async () => {
        const {violations} = await axe.run(document,{runOnly:{type:"tag",
            values:["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]}});
        return violations.map(v=>[v.id,v.nodes.length,
            v.nodes.slice(0,8).map(n=>[n.target,n.failureSummary])]);
    }""")
    print("axe", json.dumps(problems, ensure_ascii=False),flush=True)
    check(not problems, "accessibility findings")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline",type=Path,help="Load a standalone HTML string under network isolation")
    parser.add_argument("--axe",type=Path,help="Path to a local axe.min.js for additional checks")
    parser.add_argument("--only", choices=["layouts","outputs","mobile","audit"])
    parser.add_argument("--browser",default=shutil.which("chromium"))
    args = parser.parse_args()
    if args.only == "audit" and not args.axe:
        parser.error("--only audit needs --axe")
    with serve() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.browser,headless=True,
              args=["--disable-dev-shm-usage","--disable-gpu","--disable-background-networking"])
        errors = []
        def block_remote(route):
            uri = urlsplit(route.request.url)
            if uri.scheme in ("blob","data") or (not args.offline and uri.netloc == urlsplit(url).netloc):
                route.continue_()
            else:
                errors.append(("unexpected request",uri.netloc))
                route.abort()
        for touch in (False,True):
            if (touch and args.only not in (None,"mobile","audit")) or (not touch and args.only == "mobile"):
                continue
            page = browser.new_page(viewport={"width":375 if touch else 1366,"height":864},has_touch=touch,
                                    is_mobile=touch,reduced_motion="reduce",accept_downloads=True)
            page.set_default_timeout(TIMEOUT)
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.route("**/*",block_remote)
            if args.offline:
                page.set_content(args.offline.read_text(),wait_until="load")
            else:
                page.goto(url,wait_until="load")
            rendered(page)
            anchors(page)
            if touch and args.only in (None,"mobile"):
                mobile(page)
            elif not touch:
                if args.only in (None,"layouts"):
                    layouts(page)
                if args.only in (None,"outputs"):
                    outputs(page)
            if args.axe and args.only in (None,"audit"):
                audit(page,args.axe)
            check(not errors,errors)
            page.close()
        browser.close()
        print("Browser checks passed",flush=True)


if __name__ == "__main__":
    main()
