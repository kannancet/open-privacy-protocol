/* Open Privacy Protocol home page: reveal on scroll, counters and the checkpoint animation.
   The checkpoint replays illustrative checks: a message, what OPP finds in it, and the decision. */
(function () {
  var root = document.querySelector(".opp-home");
  if (!root) return;
  document.body.classList.add("opp-is-home");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Reveal on scroll ---------- */
  var els = [].slice.call(root.querySelectorAll(".h-reveal"));
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    els.forEach(function (el) { io.observe(el); });
  } else {
    els.forEach(function (el) { el.classList.add("is-in"); });
  }

  /* ---------- Counters ---------- */
  root.querySelectorAll("[data-count]").forEach(function (el) {
    var target = parseInt(el.getAttribute("data-count"), 10);
    if (reduce || !("IntersectionObserver" in window) || !target) return;
    el.textContent = "0";
    var ob = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) return;
      ob.disconnect();
      var t0 = performance.now();
      (function tick(t) {
        var p = Math.min(1, (t - t0) / 1200);
        el.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
        if (p < 1) requestAnimationFrame(tick);
      })(t0);
    }, { threshold: 0.6 });
    ob.observe(el);
  });

  /* ---------- Checkpoint ---------- */
  var CASES = [
    { dest: "AI assistant", text: "Draft a reply to ana.patel@grepture.com about her overdue invoice.",
      finds: [{ t: "ana.patel@grepture.com", label: "Email address", k: "mid" }],
      verdict: "mask", say: "Masked, then sent", safe: "Draft a reply to <i>&lt;EMAIL_1&gt;</i> about her overdue invoice." },
    { dest: "AI assistant", text: "Summarise the session notes for coachee CE-482913: burnout, on sick leave.",
      finds: [{ t: "CE-482913", label: "Coachee ID (yours)", k: "stop" }, { t: "burnout, on sick leave", label: "Health data", k: "stop" }],
      verdict: "block", say: "Blocked", safe: "Health data is restricted for external AI (GDPR Art. 9). Nothing was sent." },
    { dest: "AI assistant", text: "Write a friendly welcome message for new team members.",
      finds: [], verdict: "allow", say: "Allowed", safe: "Nothing private found. Sent as written." },
    { dest: "Public website", text: "Post our Q3 revenue and the Falcon acquisition plan to the blog.",
      finds: [{ t: "Q3 revenue", label: "Revenue (confidential)", k: "stop" }, { t: "Falcon", label: "Codename (yours)", k: "stop" }],
      verdict: "block", say: "Blocked", safe: "Confidential company plans may not be published." }
  ];
  var chk = root.querySelector(".h-check");
  if (chk) {
    var msg = chk.querySelector(".h-check__msg"), txt = chk.querySelector(".h-check__text"), finds = chk.querySelector(".h-check__finds"),
      verdict = chk.querySelector(".h-check__verdict"), safe = chk.querySelector(".h-check__safe"), dest = chk.querySelector(".h-check__dest"),
      dots = chk.querySelector(".h-check__dots");
    dots.innerHTML = CASES.map(function () { return "<i></i>"; }).join("");
    var esc = function (s) { return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
    var ci = 0;
    var wait = function (ms) { return new Promise(function (r) { setTimeout(r, reduce ? 0 : ms); }); };
    var play = function () {
      var c = CASES[ci];
      [].forEach.call(dots.children, function (d, i) { d.classList.toggle("on", i === ci); });
      chk.removeAttribute("data-v"); chk.classList.remove("is-scanning");
      msg.classList.remove("is-sent"); finds.innerHTML = ""; verdict.className = "h-check__verdict"; verdict.textContent = ""; safe.innerHTML = "";
      dest.textContent = c.dest; txt.textContent = "";
      var i = 0;
      return new Promise(function (done) {
        (function type() {
          i = reduce ? c.text.length : i + 1;
          txt.textContent = c.text.slice(0, i);
          if (i < c.text.length) return setTimeout(type, 22);
          done();
        })();
      }).then(function () { return wait(400); }).then(function () {
        chk.classList.add("is-scanning");
        return wait(1000);
      }).then(function () {
        var html = esc(c.text);
        c.finds.forEach(function (f) { html = html.replace(esc(f.t), '<mark class="' + f.k + '">' + esc(f.t) + "</mark>"); });
        txt.innerHTML = html;
        c.finds.forEach(function (f, k) {
          setTimeout(function () { var li = document.createElement("li"); li.className = f.k; li.textContent = f.label; finds.appendChild(li); }, reduce ? 0 : 250 * k);
        });
        if (!c.finds.length) { var li = document.createElement("li"); li.className = "ok"; li.textContent = "Nothing private"; finds.appendChild(li); }
        return wait(300 + 250 * c.finds.length);
      }).then(function () {
        chk.classList.remove("is-scanning");
        chk.setAttribute("data-v", c.verdict);
        msg.classList.add("is-sent");
        verdict.textContent = c.say; verdict.classList.add(c.verdict, "is-on");
        safe.innerHTML = c.safe;
        return wait(3600);
      }).then(function () {
        ci = (ci + 1) % CASES.length;
        if (!reduce) play();
      });
    };
    play();
  }
})();
