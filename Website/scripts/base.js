"use strict";

const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
const docs = "https://github.com/MacHackr/TrioAdapt/blob/experimental/development/Research/";
const decimal = (n, places = 0) => new Intl.NumberFormat("de-DE", {
  minimumFractionDigits: places, maximumFractionDigits: places
}).format(n);
const delta = (n, places = 3) => (n > 0 ? "+" : n < 0 ? "−" : "") + decimal(Math.abs(n), places);
const timeOf = minutes => [Math.trunc(minutes / 60) % 24, minutes % 60].map(n => String(n).padStart(2, "0")).join(":");
const labelFor = {
  up: "Dauerhaft +25 %", down: "Dauerhaft −25 %", pulseUp: "24 h +25 %", pulseDown: "24 h −25 %", stable: "Konstant",
  standard: "Täglich geprüft", fixed: "Festes Profil", spaced: "Zwei Prüfungen",
  tir: "Im Zielbereich", tbr70: "Unter 70", tbr54: "Unter 54", tar180: "Über 180", edits: "Profiländerungen",
  rampUp: "In 3 Tagen auf +25 %", rampDown: "In 3 Tagen auf −25 %", briefUp: "6 h +25 %", briefDown: "6 h −25 %",
  reverse: "Von +25 % auf −25 %", gap: "4 h Messlücke pro Tag", bias: "2 Tage Messfehler nach oben", compression: "Druckartefakt",
  peripheral: "Veränderte Gewebewirkung", hepatic: "Veränderte Leberwirkung", unannounced: "Fehlende Mittagsmeldung",
  slowAbsorption: "Langsame Aufnahme", mildUp: "Dauerhaft +12 %", mildDown: "Dauerhaft −12 %",
  strongUp: "Dauerhaft +40 %", strongDown: "Dauerhaft −40 %"
};
const scenarios = ["up", "down", "pulseUp", "pulseDown", "stable"];
const pageState = new URLSearchParams(location.search);
const hasPageAddress = ["http:","https:","file:"].includes(location.protocol);
const choose = (key, valid, fallback) => valid.includes(pageState.get(key)) ? pageState.get(key) : fallback;
function storeState(values) {
  Object.entries(values).forEach(([key, value]) => pageState.set(key, value));
  // Embedded HTML can have a fixed base URI. Changing its search component
  // would turn an in-page link into a navigation away from the document.
  if (!hasPageAddress) return;
  const next = new URL(location.href);
  next.search = pageState.toString();
  try { history.replaceState(null, "", next); } catch { /* Local previews can disable the history API. */ }
}
function selectGroup(container, attr, selection, react) {
  const elements = [...container.querySelectorAll(`[data-${attr}]`)];
  const set = value => elements.forEach(el => el.setAttribute("aria-pressed", el.dataset[attr] === value));
  set(selection);
  for (const el of elements) {
    el.type = "button";
    el.addEventListener("click", () => { set(el.dataset[attr]); react(el.dataset[attr]); });
  }
  return set;
}
const options = (keys, current, labels = labelFor) => keys.map(k =>
  `<option value="${k}"${k === current ? " selected" : ""}>${labels[k] || k}</option>`
).join("");
const group = (keys, attr, label) =>
  `<div class="seg" role="group" aria-label="${label}">${keys.map(k =>
    `<button type="button" data-${attr}="${k}">${labelFor[k]}</button>`).join("")}</div>`;
const icon = name => `<svg class="ico" aria-hidden="true"><use href="#${name}"/></svg>`;
function updateLinks() {
  $$("[data-doc]").forEach(el => { el.href = docs + el.dataset.doc; });
  $$('a[href^="https://"]').forEach(el => { el.rel = "noopener noreferrer"; el.target = "_blank"; });
}
function watchSize(element, draw) {
  let previous = -1;
  const observer = new ResizeObserver(entries => {
    const next = Math.round(entries[0].contentRect.width);
    if (previous !== next && next > 0) { previous = next; draw(); }
  });
  observer.observe(element);
}
function download(name, text, mime = "text/csv;charset=utf-8") {
  const url = URL.createObjectURL(new Blob([text], {type: mime}));
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
}
function toggleNav(open) {
  $("#navBtn").setAttribute("aria-expanded", open);
  $("#nav").classList.toggle("expanded", open);
}
$("#navBtn").addEventListener("click", () => toggleNav($("#navBtn").getAttribute("aria-expanded") !== "true"));
document.addEventListener("click", e => { if (!$("#navBtn").contains(e.target)) toggleNav(false); });
document.addEventListener("keydown", e => {
  if (e.key === "Escape" && $("#nav").classList.contains("expanded")) {
    toggleNav(false);
    $("#navBtn").focus();
  }
});
updateLinks();
