/* رفتار مشترک صفحات مقاله‌ای: نوار پیشرفت، فهرست خودکار، حالت شب، دکمه چسبان */
(function () {
  "use strict";
  var d = document, root = d.documentElement;

  /* --- نوار پیشرفت مطالعه --- */
  var bar = d.querySelector(".rbar");
  if (bar) {
    var upd = function () {
      var m = root.scrollHeight - root.clientHeight;
      bar.style.setProperty("--p", m > 0 ? Math.min(1, root.scrollTop / m).toFixed(4) : 0);
    };
    addEventListener("scroll", upd, { passive: true });
    addEventListener("resize", upd);
    upd();
  }

  /* --- کلید روشن/تاریک --- */
  var tb = d.getElementById("themeBtn");
  if (tb) tb.addEventListener("click", function () {
    var dark = root.getAttribute("data-theme") === "dark";
    if (dark) root.removeAttribute("data-theme"); else root.setAttribute("data-theme", "dark");
    try { localStorage.setItem("hb-theme", dark ? "light" : "dark"); } catch (e) {}
  });

  /* --- فهرست محتوا از تیترهای H2 --- */
  var toc = d.getElementById("toc"), art = d.querySelector(".art");
  if (toc && art) {
    var ol = toc.querySelector("ol"), n = 0;
    Array.prototype.forEach.call(art.querySelectorAll("h2"), function (h) {
      if (!h.id) h.id = "b" + (++n);
      var li = d.createElement("li"), a = d.createElement("a");
      a.href = "#" + h.id;
      a.textContent = h.textContent.replace(/^\s*\d+[\.\)]\s*/, "").slice(0, 66);
      li.appendChild(a); ol.appendChild(li);
    });
    if (n > 2) toc.hidden = false;
  }

  /* --- دکمه چسبان موبایل: بعد از اولین CTA ظاهر می‌شود --- */
  var sticky = d.getElementById("ctaSticky"), first = d.querySelector(".calc-cta");
  if (sticky && first && "IntersectionObserver" in window) {
    new IntersectionObserver(function (en) {
      sticky.classList.toggle("show", en[0].boundingClientRect.top < 0);
    }, { threshold: 0 }).observe(first);
  }
})();
