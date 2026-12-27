"use strict";

(function chapters() {
  const bar = $("#chapters");
  const links = $$("#chapterLinks a");
  const picker = $("#chapterChoice");
  const sections = links.map(link => $(link.hash));
  const progress = $("#chapters > i");
  const root = document.documentElement;
  for (const link of links) picker.add(new Option(link.textContent, link.hash));
  let pending = false;
  function refresh() {
    pending = false;
    const top = sections[0].getBoundingClientRect().top;
    const visible = top <= 68 && window.innerHeight > 350;
    bar.hidden = !visible;
    if (!visible) return;
    const end = Math.max(1,root.scrollHeight - window.innerHeight);
    const start = scrollY + top - 68;
    const fraction = Math.min(1,Math.max(0,(scrollY-start)/Math.max(1,end-start)));
    progress.style.transform = "scaleX(" + fraction + ")";
    let index = 0;
    for (let i=1; i<sections.length; ++i) {
      if (sections[i].getBoundingClientRect().top <= 114) index = i;
    }
    if (end-scrollY < 2) index = sections.length-1;
    links.forEach((link,i) => {
      if (i === index) link.setAttribute("aria-current","location");
      else link.removeAttribute("aria-current");
    });
    if (picker.value !== links[index].hash) picker.value = links[index].hash;
  }
  function schedule() {
    if (!pending) {
      pending = true;
      requestAnimationFrame(refresh);
    }
  }
  picker.addEventListener("change", () => {
    const target = sections[links.findIndex(link => link.hash === picker.value)];
    if (target) {
      if (location.hash === picker.value) target.scrollIntoView();
      else location.hash = picker.value;
    }
  });
  window.addEventListener("scroll", schedule, {passive:true});
  window.addEventListener("resize",schedule);
  const observer = new ResizeObserver(schedule);
  observer.observe($("#content"));
  observer.observe($("#start"));
  refresh();
})();
