/* Open Privacy Protocol home page: reveal-on-scroll, headline rotator, a console that replays real
   OPP Engine verdicts (assets/demo.json), count-up stats, the rules matrix and a quiet node field.
   Everything respects prefers-reduced-motion and the page reads fully without JavaScript. */
(function () {
  "use strict";
  var root = document.querySelector(".opp-home");
  if (!root) return;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Reveal on scroll ---------- */
  var els = root.querySelectorAll(".opp-reveal");
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -4% 0px", threshold: 0 });
    els.forEach(function (el) { io.observe(el); });
    // Fallback: anything at or above the fold is shown even if an observer callback is missed.
    var sweep = function () {
      var h = window.innerHeight;
      els.forEach(function (el) { if (!el.classList.contains("is-in") && el.getBoundingClientRect().top < h) el.classList.add("is-in"); });
    };
    window.addEventListener("scroll", function () { requestAnimationFrame(sweep); }, { passive: true });
    setTimeout(sweep, 1200);
  } else {
    els.forEach(function (el) { el.classList.add("is-in"); });
  }

  /* ---------- Headline rotator: words rise in, one by one ---------- */
  var rot = root.querySelector(".opp-rotator__word");
  if (rot && !reduce) {
    var words = rot.getAttribute("data-words").split("|"), wi = 0;
    var render = function (text) {
      rot.textContent = "";
      text.split(" ").forEach(function (w, i) {
        var s = document.createElement("span");
        s.className = "opp-word"; s.style.animationDelay = (i * 70) + "ms";
        s.textContent = w; rot.appendChild(s); rot.appendChild(document.createTextNode(" "));
      });
    };
    render(words[0]);
    setInterval(function () {
      rot.classList.add("is-out");
      setTimeout(function () { wi = (wi + 1) % words.length; rot.classList.remove("is-out"); render(words[wi]); }, 380);
    }, 3800);
  }

  /* ---------- Count-up stats ---------- */
  root.querySelectorAll("[data-count]").forEach(function (el) {
    var target = +el.getAttribute("data-count");
    if (reduce) return;
    el.textContent = "0";
    var ob = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) return; ob.disconnect();
      var t0 = performance.now(), d = 1100;
      (function tick(t) {
        var p = Math.min(1, (t - t0) / d), e = 1 - Math.pow(1 - p, 3);
        el.textContent = String(Math.round(target * e));
        if (p < 1) requestAnimationFrame(tick);
      })(t0);
    }, { threshold: 0.6 });
    ob.observe(el);
  });

  /* ---------- Console: replay real verdicts ---------- */
  var con = root.querySelector(".opp-console");
  var ACTION_RANK = ["allow", "generalize", "pseudonymize", "redact", "review", "block"];
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function highlight(text, findings) {
    var spans = findings.filter(function (f) { return f.start != null && f.end != null; })
      .sort(function (a, b) { return a.start - b.start; });
    var out = "", pos = 0;
    spans.forEach(function (f) {
      if (f.start < pos) return;
      out += esc(text.slice(pos, f.start)) + '<mark data-a="' + f.action + '">' + esc(text.slice(f.start, f.end)) + "</mark>";
      pos = f.end;
    });
    return out + esc(text.slice(pos));
  }
  if (con) {
    var tEl = con.querySelector(".opp-console__text"), fEl = con.querySelector(".opp-console__findings"),
      vEl = con.querySelector(".opp-verdict-pill"), sEl = con.querySelector(".opp-console__safetext"),
      dEl = con.querySelector(".opp-console__dest"), dots = con.querySelector(".opp-console__dots"),
      mEl = con.querySelector(".opp-console__mode"), pEl = con.querySelector(".opp-console__purpose"),
      oEl = con.querySelector(".opp-console__obl"), cap = con.querySelector(".opp-console__title");
    fetch(root.getAttribute("data-demo")).then(function (r) { return r.json(); }).then(function (cases) {
      dots.innerHTML = cases.map(function () { return "<i></i>"; }).join("");
      var ci = 0;
      function play() {
        var c = cases[ci];
        [].forEach.call(dots.children, function (d, i) { d.classList.toggle("on", i === ci); });
        con.classList.remove("is-done");
        var dest = c.destination;
        dEl.textContent = dest.id ? dest.id + " (" + dest.category + ")" : dest.category;
        if (mEl) mEl.textContent = (dest.mode ? dest.mode + " \u00b7 " : "") + dest.mechanism + " \u00b7 " + dest.assurance;
        if (pEl) pEl.textContent = c.purpose ? c.purpose.id + " \u00b7 " + c.purpose.status : "-";
        if (oEl) oEl.textContent = "";
        if (cap && c.title) cap.textContent = c.title + (c.stage && c.stage !== "input" ? " (stage: " + c.stage + ")" : ""); fEl.innerHTML = ""; vEl.textContent = " "; vEl.removeAttribute("data-a");
        sEl.textContent = ""; tEl.textContent = "";
        var i = 0, speed = reduce ? 0 : 18;
        (function type() {
          if (reduce) i = c.text.length; else i++;
          tEl.textContent = c.text.slice(0, i);
          if (i < c.text.length) return setTimeout(type, speed);
          tEl.innerHTML = highlight(c.text, c.findings);
          var shown = c.findings.slice().sort(function (a, b) { return ACTION_RANK.indexOf(b.action) - ACTION_RANK.indexOf(a.action); });
          if (!shown.length) fEl.innerHTML = '<div class="opp-finding opp-finding--none">no findings</div>';
          shown.forEach(function (f, k) {
            setTimeout(function () {
              var row = document.createElement("div");
              row.className = "opp-finding";
              row.innerHTML = '<span class="opp-finding__class">' + esc(f.class) + '</span><span class="opp-finding__why">' + esc(f.reason) +
                '</span><span class="opp-tag" data-a="' + f.action + '">' + f.action + "</span>";
              fEl.appendChild(row);
            }, reduce ? 0 : 260 * (k + 1));
          });
          setTimeout(function () {
            vEl.textContent = c.verdict; vEl.setAttribute("data-a", c.verdict);
            sEl.textContent = c.safe_content == null ? "null (do not send)" : c.safe_content;
            if (oEl) {
              if (c.obligations && c.obligations.length) oEl.innerHTML = c.obligations.map(function (o) { return "<i>" + esc(o) + "</i>"; }).join("");
              else oEl.textContent = "-";
            }
            con.classList.add("is-done");
            ci = (ci + 1) % cases.length;
            setTimeout(play, reduce ? 7000 : 5200);
          }, reduce ? 0 : 260 * (shown.length + 1) + 200);
        })();
      }
      play();
    }).catch(function () { con.classList.add("is-done"); });
  }

  /* ---------- Rules matrix ---------- */
  var note = root.querySelector(".opp-matrix-note__text");
  var explain = {
    allow: "Shared as is.",
    review: "Held for a person to approve before it is shared.",
    block: "Not shared at all.",
    handling: "Resolves to the class's own handling: for example personal.email pseudonymizes, special.health blocks."
  };
  root.querySelectorAll(".opp-matrix td").forEach(function (td) {
    td.tabIndex = 0;
    var show = function () {
      var tr = td.parentElement, sens = tr.querySelector("th").textContent,
        dest = td.closest("table").querySelectorAll("thead th")[td.cellIndex].textContent, a = td.getAttribute("data-a");
      root.querySelectorAll(".opp-matrix td").forEach(function (x) { x.classList.toggle("is-dim", x !== td); });
      note.innerHTML = "<b>" + sens + "</b> content going to <b>" + dest + "</b>: <code>" + a + "</code>. " + explain[a];
      root.querySelectorAll(".opp-scale li").forEach(function (li) {
        li.classList.toggle("on", li.getAttribute("data-a") === a || (a === "handling" && ["generalize", "pseudonymize", "redact", "block"].indexOf(li.getAttribute("data-a")) >= 0));
      });
    };
    td.addEventListener("mouseenter", show); td.addEventListener("focus", show);
  });
  var mt = root.querySelector(".opp-matrix");
  if (mt) mt.addEventListener("mouseleave", function () { root.querySelectorAll(".opp-matrix td").forEach(function (x) { x.classList.remove("is-dim"); }); });

  /* ---------- Code tabs ---------- */
  root.querySelectorAll(".opp-tabs").forEach(function (box) {
    var btns = box.querySelectorAll("[data-tab]"), panes = box.querySelectorAll("[data-pane]");
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        btns.forEach(function (x) { x.setAttribute("aria-selected", String(x === b)); });
        panes.forEach(function (p) { p.hidden = p.getAttribute("data-pane") !== b.getAttribute("data-tab"); });
      });
    });
  });

  /* ---------- Quiet node field behind the hero and CTA ---------- */
  root.querySelectorAll(".opp-hero__field").forEach(function (cv) {
    var ctx = cv.getContext("2d"), dpr = Math.min(2, window.devicePixelRatio || 1), W, H, pts = [], raf, visible = true;
    function size() {
      var r = cv.parentElement.getBoundingClientRect(); W = r.width; H = r.height;
      cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + "px"; cv.style.height = H + "px";
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var n = Math.round(Math.min(70, W * H / 16000)); pts = [];
      for (var i = 0; i < n; i++) pts.push({ x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - .5) * .18, vy: (Math.random() - .5) * .18, p: Math.random() < .14 });
    }
    function frame() {
      ctx.clearRect(0, 0, W, H);
      for (var i = 0; i < pts.length; i++) {
        var a = pts[i];
        if (!reduce) { a.x += a.vx; a.y += a.vy; if (a.x < 0 || a.x > W) a.vx *= -1; if (a.y < 0 || a.y > H) a.vy *= -1; }
        for (var j = i + 1; j < pts.length; j++) {
          var b = pts[j], dx = a.x - b.x, dy = a.y - b.y, d = dx * dx + dy * dy;
          if (d < 15000) { ctx.strokeStyle = "rgba(137,100,244," + (0.16 * (1 - d / 15000)) + ")"; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke(); }
        }
      }
      for (var k = 0; k < pts.length; k++) {
        var q = pts[k];
        ctx.fillStyle = q.p ? "rgba(131,211,255,.75)" : "rgba(245,247,255,.28)";
        ctx.beginPath(); ctx.arc(q.x, q.y, q.p ? 2 : 1.3, 0, 6.283); ctx.fill();
      }
      if (!reduce && visible) raf = requestAnimationFrame(frame);
    }
    size(); frame();
    window.addEventListener("resize", function () { cancelAnimationFrame(raf); size(); frame(); });
    new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible && !reduce) { cancelAnimationFrame(raf); frame(); } }).observe(cv);
  });
})();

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

/* ---------- Inside the file: a guided tour that lights up each part ---------- */
(function () {
  var tour = document.querySelector(".h-tour");
  if (!tour) return;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var tabs = [].slice.call(tour.querySelectorAll(".h-tour__list button"));
  var files = [].slice.call(tour.querySelectorAll(".h-tour__file"));
  var names = [].slice.call(tour.querySelectorAll(".h-tour__tabs button"));
  var i = 0, timer = null, paused = false;
  function show(k) {
    i = k;
    var b = tabs[k].getAttribute("data-b"), f = b === "registry" ? "registry" : "model";
    tabs.forEach(function (t, j) { t.setAttribute("aria-selected", j === k ? "true" : "false"); });
    files.forEach(function (el) { el.classList.toggle("on", el.getAttribute("data-f") === f); });
    names.forEach(function (el) { el.classList.toggle("on", el.getAttribute("data-f") === f); });
    var pre = tour.querySelector('.h-tour__file[data-f="' + f + '"]');
    pre.querySelectorAll(".cb").forEach(function (c) { c.classList.toggle("lit", c.getAttribute("data-b") === b); });
    var lit = pre.querySelector('.cb.lit');
    if (lit) pre.scrollTo({ top: Math.max(0, lit.offsetTop - 24), behavior: reduce ? "auto" : "smooth" });
  }
  function next() { if (!paused) show((i + 1) % tabs.length); }
  tabs.forEach(function (t, k) {
    t.addEventListener("click", function () { paused = true; show(k); });
  });
  names.forEach(function (n) {
    n.addEventListener("click", function () {
      paused = true;
      var f = n.getAttribute("data-f");
      var k = tabs.findIndex(function (t) { return (t.getAttribute("data-b") === "registry") === (f === "registry"); });
      show(k);
    });
  });
  tour.addEventListener("mouseenter", function () { paused = true; });
  tour.addEventListener("mouseleave", function () { paused = false; });
  show(0);
  if (!reduce) timer = setInterval(next, 3800);
})();

/* ---------- Compliance trace: field -> kind of data -> clauses -> decision ---------- */
(function () {
  var fig = document.querySelector(".h-trace");
  if (!fig) return;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var CASES = [
    { tab: "Health data", field: "sessions.notes", value: "“feels burnt out, on sick leave”", cls: "Health data", sens: "restricted",
      laws: [["GDPR", "Art. 9(1)"], ["GDPR", "Art. 4(15)"], ["UK GDPR", "Art. 9(1)"], ["CCPA", "1798.140(ae)(2)(B)"], ["LGPD", "Art. 5(II)"], ["PIPL", "Art. 28"],
             ["POPIA", "s. 26"], ["APPI", "Art. 2(3)"], ["FADP", "Art. 5(c)"], ["AU Privacy Act", "s. 6(1)"], ["VCDPA", "59.1-575"], ["Colorado CPA", "6-1-1303(24)"]],
      verdict: "Blocked", tone: "stop" },
    { tab: "Card number", field: "orders.card_number", value: "4827 •••• •••• 6381", cls: "Payment card data", sens: "restricted",
      laws: [["PCI DSS", "Primary account number"]], verdict: "Blocked", tone: "stop" },
    { tab: "Government ID", field: "employees.ssn", value: "436-••-••••", cls: "Government identifier", sens: "restricted",
      laws: [["HIPAA", "164.514(b)(2)(i)(G)"], ["HIPAA", "164.514(b)(2)(i)(K)"], ["CCPA", "1798.140(ae)(1)(A)"], ["NIST SP 800-122", "2.1"]],
      verdict: "Blocked", tone: "stop" },
    { tab: "Email", field: "customers.email", value: "ana.patel@grepture.com", cls: "Email address", sens: "confidential",
      laws: [["HIPAA", "164.514(b)(2)(i)(F)"], ["NIST SP 800-122", "2.1"]],
      verdict: "Replaced with a placeholder, then sent", tone: "mid" }
  ];
  var tabs = fig.querySelector(".h-trace__tabs");
  tabs.innerHTML = CASES.map(function (c, k) { return '<button type="button" role="tab" data-k="' + k + '">' + c.tab + "</button>"; }).join("");
  var q = function (s) { return fig.querySelector(s); };
  var ci = 0, paused = false, timers = [];
  function later(fn, ms) { timers.push(setTimeout(fn, reduce ? 0 : ms)); }
  function play(k) {
    timers.forEach(clearTimeout); timers = [];
    ci = k;
    var c = CASES[k];
    [].forEach.call(tabs.children, function (b, j) { b.setAttribute("aria-selected", j === k ? "true" : "false"); });
    fig.removeAttribute("data-step");
    q(".h-trace__field").textContent = c.field;
    q(".h-trace__value").textContent = c.value;
    q(".h-trace__class").textContent = c.cls;
    var sens = q(".h-trace__sens"); sens.textContent = c.sens; sens.className = "h-trace__sens " + (c.sens === "restricted" ? "stop" : "mid");
    var ul = q(".h-trace__laws"); ul.innerHTML = "";
    var v = q(".h-trace__verdict"); v.textContent = c.verdict; v.className = "h-trace__verdict " + c.tone;
    later(function () { fig.setAttribute("data-step", "1"); }, 50);
    later(function () { fig.setAttribute("data-step", "2"); }, 700);
    later(function () { fig.setAttribute("data-step", "3"); }, 1400);
    c.laws.forEach(function (l, j) {
      later(function () {
        var li = document.createElement("li");
        li.innerHTML = "<b>" + l[0] + "</b><span>" + l[1] + "</span>";
        ul.appendChild(li);
      }, 1500 + j * 140);
    });
    later(function () { fig.setAttribute("data-step", "4"); }, 1700 + c.laws.length * 140);
    later(function () { if (!paused) play((ci + 1) % CASES.length); }, 5200 + c.laws.length * 140);
  }
  tabs.addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    paused = true; play(parseInt(b.getAttribute("data-k"), 10));
  });
  fig.addEventListener("mouseleave", function () { if (paused) { paused = false; later(function () { play((ci + 1) % CASES.length); }, 3000); } });
  var started = false;
  var io = "IntersectionObserver" in window ? new IntersectionObserver(function (es) {
    if (es[0].isIntersecting && !started) { started = true; play(0); }
  }, { threshold: 0.3 }) : null;
  if (io) io.observe(fig); else play(0);
})();
