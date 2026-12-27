"use strict";

(function tour() {
  const box = $("#phoneView"), intro = $("#tourExplain");
  const name = choose("bereich",["case","group","devices"],"case");
  const summary = {
    case: ["Ein Fall, zwei Messgrößen",
      "Im mittleren Tab der vorhandenen Trio-App lassen sich Fälle auswählen, mit dem Original vergleichen und lokal erneut berechnen. Ein Beispiel ist Profil 202 mit sinkendem Bedarf.",
      "Beim Sensor wirkt die neue Kombination günstiger. Im simulierten Blutplasma liegt sie dagegen länger im niedrigen Bereich. Beide Messgrößen sind in der App getrennt abrufbar."],
    group: ["Wie oft gelingt es?",
      "Die Gruppenansicht prüft den ersten Entwurf bei vier Startwerten je Profil, fünf Bedarfsverläufen und zwei Prüfweisen. Das ergibt 320 gepaarte Vergleiche. Aus der Gruppe lässt sich der einzelne Fall öffnen.",
      "Der Rechenkern von Trio 1.1.0 bleibt unverändert. Ein Versuchsadapter liefert die simulierte Zeit und Vorgeschichte. Die App und der Versuch auf der Kommandozeile verwenden dieselbe Swift-Logik."],
    devices: ["Ein Signalweg ohne Abgabe",
      "Die bestehenden Sensor- und Pumpenadapter von Trio dienen der Zeitprüfung. Eine passende Sensormeldung eröffnet eine Statusabfrage. Jede gültige Antwort darf genau einen virtuellen Schritt freigeben.",
      "Verspätete oder doppelte Antworten dürfen keine weitere Entscheidung auslösen. Beispiele für die untersuchten Treiber sind G7SensorKit, LibreTransmitter, DanaKit und OmnipodKit. Ihre Funkstrecken sind noch ungeprüft."]
  };
  const measure = (title, first, second, ceiling, unit) => `<div class="mini-pair">
    <strong>${title}</strong>
    ${[first,second].map((n,k) => `<div class="mini-flow ${k ? "b" : "a"}">
      <div><i style="width:${n/ceiling*100}%"></i></div><b>${n}${unit}</b></div>`).join("")}</div>`;
  const colors = left => `<div class="mini-key"><span class="a">${left}</span><span class="b">Trio 1.1.0</span></div>`;
  const sample = typeof DecompressionStream === "undefined" ? null :
    TrialPair.decode(window.curves_validation.cases["202/9101"]["down-standard"]).catch(()=>null);
  let page;
  async function render(value) {
    page = value;
    const [title,first,second] = summary[value];
    intro.innerHTML = `<h3>${title}</h3><p>${first}</p><p>${second}</p>`;
    if (value === "case") {
      const pair = await sample;
      if (page !== value) return;
      if (!pair) {
        box.innerHTML = "<p>Einzelfalldaten erfordern einen Browser mit GZIP-Unterstützung.</p>";
        return;
      }
      const totals = signal => TrialPair.summarize(pair,0,signal).rows[1].total;
      box.innerHTML = `<span>202 / 9101 · Sechs Tage</span>
        <h4>Zeit unter 70 mg/dl</h4>${colors("Kombination")}
        ${measure("Sensor",...totals("sensor"),300," min")}
        ${measure("Modellplasma",...totals("model"),300," min")}`;
    } else if (value === "group") {
      const inputs = TrioReport.edits;
      box.innerHTML = `<span>Hauptgruppe · 320 Paare</span>
        <h4>Profiländerungen</h4>${colors("TrioAdapt")}
        ${measure("Dauerhaft +25 %",inputs.up.on,inputs.up.trio,10,"")}
        ${measure("Dauerhaft −25 %",inputs.down.on,inputs.down.trio,10,"")}`;
    } else {
      box.innerHTML = `<span>Lokale Signalprüfung</span>
        <h4>Weg einer Meldung</h4><ol class="mini-chain">
          <li>Sensorwert prüfen</li><li>Pumpenstatus abfragen</li>
          <li>Antwort zuordnen</li><li>Virtuellen Schritt zählen</li>
        </ol><p>Keine Gerätedaten auf dieser Website.</p>`;
    }
  }
  selectGroup($("#phoneControls"),"panel",name,next=>{ render(next); storeState({bereich:next}); });
  render(name);
})();
