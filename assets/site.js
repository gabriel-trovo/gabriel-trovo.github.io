(function () {
  "use strict";

  // Filter results by kind. Sections with nothing left to show are hidden too.
  var tabs = document.querySelectorAll(".tabs button");
  var groups = document.querySelectorAll(".group");
  var extras = document.querySelectorAll(".paa, .note");

  function apply(filter) {
    tabs.forEach(function (tab) {
      tab.setAttribute("aria-pressed", String(tab.dataset.filter === filter));
    });
    groups.forEach(function (group) {
      group.hidden = filter !== "all" && group.dataset.group !== filter;
    });
    extras.forEach(function (node) {
      node.hidden = filter === "code" && node.classList.contains("note");
    });
  }

  tabs.forEach(function (tab) {
    tab.addEventListener("click", function () {
      apply(tab.dataset.filter);
    });
  });

  // Type the query once on load. Skipped when the visitor prefers reduced motion.
  var typed = document.querySelector("[data-typed]");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (typed && !reduce) {
    var full = typed.textContent;
    var index = 0;
    typed.textContent = "";
    (function step() {
      index += 1;
      typed.textContent = full.slice(0, index);
      if (index < full.length) window.setTimeout(step, 26);
    })();
  }
})();
