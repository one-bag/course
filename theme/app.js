/* ONE-BAG 2026, the behaviour of the course site.
 *
 * Light and dark, the menu, the search, the strip that knows which session is
 * on, and what makes a practical guide pleasant to work from: your folder in
 * every command, a copy button on every block, and a tick on every step that
 * this browser remembers. Nothing here is needed to read a page: with scripts
 * off, every page is still all there.
 */
(function () {
  "use strict";
  var OB = window.OB || {sessions: [], search: []};
  var root = document.body.dataset.root || "./";
  var pageKey = document.body.dataset.page || location.pathname;
  var html = document.documentElement;
  // a reader who asked the system for less motion gets none from this file
  var calm = !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches);
  var $ = function (sel, el) { return (el || document).querySelector(sel); };
  var $$ = function (sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); };

  function store(key, value) {
    try {
      if (value === undefined) return localStorage.getItem(key);
      if (value === null) localStorage.removeItem(key); else localStorage.setItem(key, value);
      return true;
    } catch (e) { return null; }
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }
  function icon(name) {
    var paths = {
      check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
      close: '<path d="M6 6l12 12M18 6L6 18"/>'
    };
    return '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + paths[name] + "</svg>";
  }

  // ------------------------------------------------------------ theme ---
  var toggle = $(".theme-toggle");
  function syncTheme() {
    if (toggle) toggle.setAttribute("aria-label", html.dataset.theme === "dark" ? "Switch to the light theme" : "Switch to the dark theme");
  }
  if (toggle) toggle.addEventListener("click", function () {
    var next = html.dataset.theme === "dark" ? "light" : "dark";
    html.dataset.theme = next;
    store("ob-theme", next);
    syncTheme();
  });
  syncTheme();

  // ------------------------------------------------------------- menu ---
  var menu = $("#menu"), menuBtn = $(".menu-open");
  function setMenu(open) {
    if (!menu) return;
    menu.hidden = !open;
    document.body.classList.toggle("menu-is-open", open);
    menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) { var here = $('[aria-current="page"]', menu) || $("a", menu); if (here) here.focus(); }
  }
  if (menuBtn) menuBtn.addEventListener("click", function () { setMenu(menu.hidden); });
  var menuClose = $(".menu-close");
  if (menuClose) menuClose.addEventListener("click", function () { setMenu(false); menuBtn.focus(); });

  // ------------------------------------------------------ copy buttons ---
  function copyText(text, done) {
    function fallback() {
      var ta = document.createElement("textarea");
      ta.value = text; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.top = "-1000px";
      document.body.appendChild(ta); ta.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      document.body.removeChild(ta);
      return ok;
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(fallback()); });
    } else { done(fallback()); }
  }
  function wireCopy(button, getText) {
    button.addEventListener("click", function () {
      copyText(getText(), function (ok) {
        button.textContent = ok ? "Copied" : "Select and copy";
        button.classList.toggle("done", ok);
        setTimeout(function () { button.textContent = "Copy"; button.classList.remove("done"); }, 1800);
      });
    });
  }
  // a block of a guide: only the commands are copied, never the $ or the # lines
  $$(".codeblock").forEach(function (block) {
    var button = $("button.copy", block);
    if (!button) return;
    wireCopy(button, function () {
      var cmds = $$(".cmd", block).map(function (c) { return c.textContent; });
      return cmds.length ? cmds.join("\n") : $("pre", block).textContent;
    });
  });
  // a block of a page written in Markdown
  $$(".prose .highlight").forEach(function (block) {
    var code = $("code", block);
    if (!code || block.classList.contains("language-text")) return;
    var b = document.createElement("button");
    b.type = "button"; b.className = "copy"; b.textContent = "Copy";
    b.setAttribute("aria-label", "Copy this block");
    wireCopy(b, function () {
      // the lines that are only a comment are for reading, not for the terminal
      var lines = code.innerText.replace(/\n$/, "").split("\n");
      var cmds = lines.filter(function (l) { return !/^\s*#/.test(l); });
      return (cmds.length ? cmds : lines).join("\n");
    });
    block.appendChild(b);
  });

  // ------------------------------------------------------- your folder ---
  // Every your-folder inside a command or a path becomes the name typed in
  // the box, and the Copy buttons copy that. A bare your-folder in the text
  // is the placeholder itself and stays. The name is kept in this browser,
  // so every guide opens with it.
  (function () {
    var TOKEN = document.body.dataset.folderToken || "your-folder", KEY = "onebag-folder";
    var saved = store(KEY) || "";
    if (!/^[A-Za-z0-9_-]+$/.test(saved)) saved = "";
    var marks = [];
    $$(".prose code").forEach(function (code) {
      if (code.textContent === TOKEN) return;
      var walker = document.createTreeWalker(code, NodeFilter.SHOW_TEXT, null), nodes = [];
      while (walker.nextNode()) nodes.push(walker.currentNode);
      nodes.forEach(function (node) {
        var parts = node.nodeValue.split(TOKEN);
        if (parts.length < 2) return;
        var frag = document.createDocumentFragment();
        parts.forEach(function (part, i) {
          if (i) {
            var span = document.createElement("span");
            span.className = "folder"; span.textContent = TOKEN;
            frag.appendChild(span); marks.push(span);
          }
          if (part) frag.appendChild(document.createTextNode(part));
        });
        node.parentNode.replaceChild(frag, node);
      });
    });
    function apply(name) {
      marks.forEach(function (span) { span.textContent = name || TOKEN; span.classList.toggle("mine", !!name); });
    }
    apply(saved);
    var field = $("#folder-name"), note = $("#folder-note");
    if (!field || !note || !marks.length) return;
    var NOTES = {
      empty: "Type the name on the trainers' list. Every command on this page will use it, where it says " + TOKEN + ".",
      set: "Every command on this page now uses it, and this browser remembers it for the other guides.",
      setOnce: "Every command on this page now uses it, until the page is closed.",
      bad: "Only letters, digits, - and _. The commands keep the last name that worked."
    };
    function say(state) {
      if (note.textContent !== NOTES[state]) note.textContent = NOTES[state];
      if (state === "bad") field.setAttribute("aria-invalid", "true"); else field.removeAttribute("aria-invalid");
    }
    field.value = saved;
    say(saved ? "set" : "empty");
    field.addEventListener("input", function () {
      var name = field.value.trim();
      if (name && !/^[A-Za-z0-9_-]+$/.test(name)) { say("bad"); return; }
      apply(name);
      var kept = store(KEY, name || null);
      say(name ? (kept ? "set" : "setOnce") : "empty");
    });
    field.parentNode.hidden = false;
  })();

  // ------------------------------------------------------- your files ---
  // The example a guide works with (a run, a file name) becomes, in every
  // command of the page, the name typed in its box. The text around and the
  // outputs shown keep the example. Each box starts with the example, and its
  // Default button, or an empty box, goes back to it. The name is kept in this
  // browser for the session, so every part of a practical opens with it.
  (function () {
    var fields = $$(".me--files input[data-token]");
    if (!fields.length) return;
    var NAME = /^[A-Za-z0-9._-]+$/;
    var note = $("#input-note"), NOTE = note ? note.innerHTML : "";
    var BAD = "Only letters, digits, dots, - and _. The commands keep the last name that worked.";
    var codes = $$(".prose .highlight").filter(function (b) {
      return !b.classList.contains("language-text");
    }).map(function (b) { return $("code", b); }).filter(Boolean);
    var bad = {}, shown = "";
    function say() {
      var any = Object.keys(bad).some(function (k) { return bad[k]; });
      if (!note || shown === (any ? "bad" : "ok")) return;
      shown = any ? "bad" : "ok";
      if (any) note.textContent = BAD; else note.innerHTML = NOTE;
    }
    fields.forEach(function (field) {
      var token = field.dataset.token, key = "onebag-input:" + field.dataset.key, marks = [];
      codes.forEach(function (code) {
        var walker = document.createTreeWalker(code, NodeFilter.SHOW_TEXT, null), nodes = [];
        while (walker.nextNode()) nodes.push(walker.currentNode);
        nodes.forEach(function (node) {
          if (node.parentNode.closest(".folder, .sample")) return;
          var parts = node.nodeValue.split(token);
          if (parts.length < 2) return;
          var frag = document.createDocumentFragment();
          parts.forEach(function (part, i) {
            if (i) {
              var span = document.createElement("span");
              span.className = "sample"; span.textContent = token;
              frag.appendChild(span); marks.push(span);
            }
            if (part) frag.appendChild(document.createTextNode(part));
          });
          node.parentNode.replaceChild(frag, node);
        });
      });
      function apply(name) {
        var mine = !!name && name !== token;
        marks.forEach(function (span) { span.textContent = mine ? name : token; span.classList.toggle("mine", mine); });
      }
      var reset = $('.me__reset[data-for="' + field.id + '"]');
      function ready() { if (reset) reset.disabled = field.value.trim() === token; }
      var saved = store(key) || "";
      if (!NAME.test(saved)) saved = "";
      field.value = saved || token;
      apply(saved);
      ready();
      field.addEventListener("focus", function () { field.select(); });
      field.addEventListener("input", function () {
        var name = field.value.trim();
        bad[key] = !!name && !NAME.test(name);
        if (bad[key]) field.setAttribute("aria-invalid", "true"); else field.removeAttribute("aria-invalid");
        say();
        ready();
        if (bad[key]) return;
        apply(name);
        store(key, name && name !== token ? name : null);
      });
      field.addEventListener("blur", function () {
        if (!field.value.trim()) { field.value = token; ready(); }
      });
      if (reset) reset.addEventListener("click", function () {
        field.value = token;
        bad[key] = false;
        field.removeAttribute("aria-invalid");
        say();
        apply("");
        store(key, null);
        ready();
        field.focus();
      });
    });
  })();

  // ------------------------------------------- the side list of a page ---
  var rail = $("#rail");
  // the steps of a guide, and in a practical written by a trainer each part with commands to run
  var steps = $$(".prose .step-title[id], .prose .step-md[id]");
  var doneKey = "ob-steps:" + pageKey, done = {};
  try { (JSON.parse(store(doneKey) || "[]") || []).forEach(function (id) { done[id] = true; }); } catch (e) { done = {}; }

  function paintProgress() {
    if (!steps.length) return;
    var n = steps.filter(function (h) { return done[h.id]; }).length;
    var box = $(".rail__progress"), mini = $(".rail__mini");
    if (box) {
      box.hidden = false;
      $("i", box).style.width = Math.round(100 * n / steps.length) + "%";
      $(".rail__count", box).textContent = n + " of " + steps.length + " steps done";
    }
    if (mini) mini.textContent = n ? n + "/" + steps.length : "";
    $$(".rail__steps a, .rail__step").forEach(function (a) { a.classList.toggle("is-done", !!done[a.getAttribute("href").slice(1)]); });
    var card = $(".done-card");
    if (card) card.hidden = n < steps.length;
  }
  steps.forEach(function (h) {
    var b = document.createElement("button");
    b.type = "button"; b.className = "step-tick";
    function paint() {
      b.setAttribute("aria-pressed", done[h.id] ? "true" : "false");
      b.innerHTML = icon("check") + '<span class="step-tick__t">' + (done[h.id] ? "Done" : "Mark as done") + "</span>";
      b.setAttribute("aria-label", (done[h.id] ? "Done: " : "Mark as done: ") +
        (h.dataset.step || "step " + h.id.replace("step-", "").replace("-", ".")));
    }
    b.addEventListener("click", function () {
      if (done[h.id]) delete done[h.id]; else done[h.id] = true;
      store(doneKey, JSON.stringify(Object.keys(done)));
      paint(); paintProgress();
    });
    paint();
    h.appendChild(b);
  });
  if (steps.length) {
    var last = $$(".prose .gsec--exercise").pop();
    if (last) {
      var card = document.createElement("div");
      card.className = "done-card"; card.hidden = true;
      var bag = $(".foot__bag");
      card.innerHTML = (bag ? bag.outerHTML.replace("foot__bag", "") : "") +
        "<p><strong>Every step is done.</strong>Read the wrap-up below, and copy your work to your laptop before the course ends.</p>";
      last.appendChild(card);
      if ($(".bag", card)) wakeBag($(".bag", card));
    }
    paintProgress();
  }

  if (rail) {
    var links = {}, railToggle = $(".rail__toggle", rail), where = $(".rail__where", rail);
    var idleLabel = where ? where.textContent : "";
    $$("a", rail).forEach(function (a) { links[a.getAttribute("href").slice(1)] = a; });
    // the places the list can point at, in the order of the page
    var targets = $$(".prose section[id], .prose h2[id], .prose h3[id]").filter(function (el) { return links[el.id]; });
    var current = null;
    // "2. Small pan-genomes", "2.3 Count the families": a line of the list in words
    function labelOf(a) {
      var n = $(".rail__n", a), sn = $(".rail__sn", a);
      var text = $$("span", a).filter(function (x) { return x !== n && x !== sn; })
        .map(function (x) { return x.textContent; }).join(" ").replace(/\s+/g, " ").trim();
      return (n ? n.textContent + ". " : sn ? sn.textContent + " " : "") + text;
    }
    function mark(id) {
      var a = id ? links[id] : null;
      if (a === current) return;
      $$("[aria-current]", rail).forEach(function (x) { x.removeAttribute("aria-current"); });
      current = a || null;
      $$(".rail__i.is-open", rail).forEach(function (li) { li.classList.remove("is-open"); });
      if (!current) { if (where) where.textContent = idleLabel; return; }
      current.setAttribute("aria-current", "true");
      var item = current.closest(".rail__i");
      if (item) {
        if ($(".rail__steps", item)) item.classList.add("is-open");
        var top = $("a", item);
        if (top !== current) top.setAttribute("aria-current", "true");
      }
      if (where) where.textContent = labelOf(current);
      // keep the marked line in view inside the list, when the list scrolls
      if (rail.scrollHeight > rail.clientHeight + 4) {
        var r = current.getBoundingClientRect(), box = rail.getBoundingClientRect();
        if (r.top < box.top + 40 || r.bottom > box.bottom - 40) rail.scrollTop += r.top - box.top - box.height / 2;
      }
    }
    function inView() {
      var doc = document.documentElement, y = window.pageYOffset || doc.scrollTop;
      if (y > 0 && y + window.innerHeight >= doc.scrollHeight - 2 && targets.length) return targets[targets.length - 1].id;
      var line = Math.min(window.innerHeight * 0.3, 240), id = null;
      targets.forEach(function (el) { if (el.getBoundingClientRect().top <= line) id = el.id; });
      return id;
    }
    var ticking = false;
    function onScroll() {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () { ticking = false; mark(inView()); });
    }
    window.addEventListener("scroll", onScroll, {passive: true});
    window.addEventListener("resize", onScroll);
    mark(inView());
    if (railToggle) railToggle.addEventListener("click", function () {
      var open = !rail.classList.contains("is-open");
      rail.classList.toggle("is-open", open);
      railToggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    rail.addEventListener("click", function (e) {
      if (e.target.closest("a")) { rail.classList.remove("is-open"); if (railToggle) railToggle.setAttribute("aria-expanded", "false"); }
    });
  }

  // ------------------------------------------------- pictures, enlarged ---
  $$(".shot__open").forEach(function (a) {
    a.addEventListener("click", function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      var img = $("img", a);
      var box = document.createElement("div");
      box.className = "zoom"; box.setAttribute("role", "dialog"); box.setAttribute("aria-label", "The picture, enlarged");
      box.innerHTML = '<img src="' + esc(a.getAttribute("href")) + '" alt="' + esc(img ? img.alt : "") + '">' +
        '<button class="tb zoom__close" type="button">' + icon("close") + "Close</button>";
      function close() { box.remove(); document.removeEventListener("keydown", onKey); a.focus(); }
      function onKey(ev) { if (ev.key === "Escape") close(); }
      box.addEventListener("click", close);
      document.addEventListener("keydown", onKey);
      document.body.appendChild(box);
      $("button", box).focus();
    });
  });

  // ------------------------------------------------- the tables of strains ---
  // Show one set of strains, or only the rows that hold what is typed.
  $$("[data-strains]").forEach(function (box) {
    var rows = $$("tbody tr", box), find = $("input", box), count = $(".strains__count", box);
    var picks = $$(".pick", box), set = "";
    function show() {
      var q = (find ? find.value : "").trim().toLowerCase(), n = 0;
      rows.forEach(function (tr) {
        var ok = (!set || tr.dataset.set === set) && (!q || tr.textContent.toLowerCase().indexOf(q) > -1);
        tr.hidden = !ok;
        if (ok) n++;
      });
      count.textContent = n === rows.length ? n + " strains" : n + " of " + rows.length + " strains";
    }
    picks.forEach(function (b) {
      b.addEventListener("click", function () {
        set = b.dataset.set;
        picks.forEach(function (p) {
          p.classList.toggle("is-on", p === b);
          p.setAttribute("aria-pressed", p === b ? "true" : "false");
        });
        show();
      });
    });
    if (find) find.addEventListener("input", show);
  });

  // ----------------------------------------------------------- the bag ---
  // Press the bag and it jumps, with a wink. On the home page its eyes follow
  // the pointer. Nothing moves for a reader who asked for no motion.
  function wakeBag(bag) {
    if (calm || bag.classList.contains("bag--live")) return;
    bag.classList.add("bag--live");
    bag.addEventListener("click", function () {
      bag.classList.remove("is-hop");
      void bag.getBoundingClientRect();   // start the jump again from its first frame
      bag.classList.add("is-hop");
    });
    bag.addEventListener("animationend", function (e) {
      if (e.animationName === "bag-hop") bag.classList.remove("is-hop");
    });
  }
  $$(".bag").forEach(wakeBag);
  var look = $(".hero__bag .bag__look");
  if (look && !calm && window.matchMedia && matchMedia("(hover: hover)").matches) {
    var seen = null, frame = null;
    document.addEventListener("pointermove", function (e) {
      seen = e;
      if (frame) return;
      frame = requestAnimationFrame(function () {
        frame = null;
        var r = look.ownerSVGElement.getBoundingClientRect();
        var dx = seen.clientX - (r.left + r.width / 2), dy = seen.clientY - (r.top + r.height * 0.68);
        var far = Math.sqrt(dx * dx + dy * dy) || 1, reach = Math.min(1, far / 200) * 2.4;
        look.classList.add("is-watching");
        look.style.transform = "translate(" + (dx / far * reach).toFixed(2) + "px," + (dy / far * reach).toFixed(2) + "px)";
      });
    }, {passive: true});
    document.addEventListener("pointerleave", function () { look.classList.remove("is-watching"); look.style.transform = ""; });
  }

  // ------------------------------------------------- slides and notes ---
  // A deck in the page. Slides: one at a time, with the arrow keys, a click on
  // either side, a swipe, or the strip of small ones. Notes: pages to scroll.
  // Both can fill the window. The place you were at is kept for the visit.
  var wideDeck = null;
  function keep(key, value) {
    try {
      if (value === undefined) return sessionStorage.getItem(key);
      sessionStorage.setItem(key, value);
    } catch (e) { return null; }
  }
  function arrow(d) { return '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="' + d + '"/></svg>'; }
  var ARROWS = {prev: "M14.5 6l-6 6 6 6", next: "M9.5 6l6 6-6 6",
                wide: "M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5", small: "M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5"};
  function button(cls, label, path, text) {
    var b = document.createElement("button");
    b.type = "button"; b.className = cls; b.setAttribute("aria-label", label);
    b.innerHTML = arrow(path) + (text ? "<span>" + esc(text) + "</span>" : "");
    return b;
  }
  function setWide(deck, on) {
    if (on && wideDeck && wideDeck !== deck) setWide(wideDeck, false);
    deck.classList.toggle("is-wide", on);
    html.classList.toggle("has-wide", on);
    wideDeck = on ? deck : null;
    var b = $(".deck__wide", deck);
    b.innerHTML = arrow(on ? ARROWS.small : ARROWS.wide) + "<span>" + (on ? "Close" : "Full screen") + "</span>";
    b.setAttribute("aria-pressed", on ? "true" : "false");
    try {   // the real full screen where the browser allows it; the page-wide view is there either way
      if (on && deck.requestFullscreen) deck.requestFullscreen().catch(function () {});
      if (!on && document.fullscreenElement) document.exitFullscreen().catch(function () {});
    } catch (e) {}
    if (deck.obShow) deck.obShow();
    if (!on) deck.scrollIntoView({block: "nearest"});
  }
  document.addEventListener("fullscreenchange", function () {
    if (!document.fullscreenElement && wideDeck) setWide(wideDeck, false);
  });

  function slideDeck(deck) {
    var links = $$(".deck__list a", deck), n = links.length;
    if (!n) return;
    var id = deck.dataset.deck, key = "ob-deck:" + pageKey + ":" + id, at = 0;
    var stage = document.createElement("div");
    stage.className = "deck__stage"; stage.tabIndex = 0;
    stage.setAttribute("role", "group"); stage.setAttribute("aria-roledescription", "slide");
    var img = document.createElement("img");
    img.className = "deck__img"; img.decoding = "async"; img.draggable = false;
    var sidePrev = button("deck__side deck__side--prev", "Previous slide", ARROWS.prev);
    var sideNext = button("deck__side deck__side--next", "Next slide", ARROWS.next);
    sidePrev.tabIndex = -1; sideNext.tabIndex = -1;
    stage.appendChild(img); stage.appendChild(sidePrev); stage.appendChild(sideNext);
    [sidePrev, sideNext].forEach(function (b) { b.innerHTML = "<span>" + b.innerHTML + "</span>"; });

    var bar = document.createElement("div"); bar.className = "deck__bar";
    var prev = button("deck__btn", "Previous slide", ARROWS.prev);
    var next = button("deck__btn", "Next slide", ARROWS.next);
    var count = document.createElement("output"); count.className = "deck__count"; count.setAttribute("aria-live", "polite");
    var title = document.createElement("p"); title.className = "deck__title";
    var wide = button("deck__btn deck__wide", "Full screen", ARROWS.wide, "Full screen");
    bar.appendChild(prev); bar.appendChild(count); bar.appendChild(next); bar.appendChild(title); bar.appendChild(wide);
    var list = $(".deck__list", deck);
    deck.insertBefore(stage, list); deck.insertBefore(bar, list);
    deck.classList.add("is-live");

    function show(i, quiet) {
      at = Math.max(0, Math.min(n - 1, i));
      var a = links[at];
      img.src = a.href; img.alt = a.getAttribute("aria-label");
      stage.setAttribute("aria-label", "Slide " + (at + 1) + " of " + n);
      count.textContent = (at + 1) + " / " + n;
      title.textContent = a.dataset.t || "";
      prev.disabled = sidePrev.disabled = at === 0;
      next.disabled = sideNext.disabled = at === n - 1;
      links.forEach(function (l, k) { if (k === at) l.setAttribute("aria-current", "true"); else l.removeAttribute("aria-current"); });
      // bring the small one into view inside the strip, without moving the page
      var li = a.parentNode;
      list.scrollLeft = li.offsetLeft - list.offsetLeft - (list.clientWidth - li.offsetWidth) / 2;
      if (links[at + 1]) { var ahead = new Image(); ahead.src = links[at + 1].href; }
      if (!quiet) keep(key, String(at));
    }
    deck.obShow = function () { show(at, true); };
    deck.obGo = function (i) { show(i); };
    prev.addEventListener("click", function () { show(at - 1); });
    next.addEventListener("click", function () { show(at + 1); });
    sidePrev.addEventListener("click", function () { show(at - 1); stage.focus({preventScroll: true}); });
    sideNext.addEventListener("click", function () { show(at + 1); stage.focus({preventScroll: true}); });
    wide.addEventListener("click", function () { setWide(deck, !deck.classList.contains("is-wide")); stage.focus({preventScroll: true}); });
    links.forEach(function (a, k) {
      a.addEventListener("click", function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey) return;   // a new tab still gets the picture
        e.preventDefault(); show(k);
      });
    });
    deck.addEventListener("keydown", function (e) {
      if (e.altKey || e.metaKey || e.ctrlKey) return;
      var k = e.key, to = null;
      if (k === "ArrowRight" || k === "PageDown") to = at + 1;
      else if (k === "ArrowLeft" || k === "PageUp") to = at - 1;
      else if (k === "Home") to = 0;
      else if (k === "End") to = n - 1;
      else if (k === " " && e.target === stage) to = at + (e.shiftKey ? -1 : 1);
      else if ((k === "f" || k === "F") && e.target.tagName !== "INPUT") { e.preventDefault(); setWide(deck, !deck.classList.contains("is-wide")); return; }
      if (to === null) return;
      e.preventDefault(); show(to);
    });
    var x0 = null;
    stage.addEventListener("pointerdown", function (e) { x0 = e.pointerType === "touch" ? e.clientX : null; });
    stage.addEventListener("pointerup", function (e) {
      if (x0 === null) return;
      var dx = e.clientX - x0; x0 = null;
      if (Math.abs(dx) > 44) show(at + (dx < 0 ? 1 : -1));
    });
    show(+(keep(key) || 0), true);
  }

  function pageDeck(deck) {
    var box = $(".deck__scroll", deck), pages = $$("img", box), n = pages.length;
    if (!n) return;
    var bar = document.createElement("div"); bar.className = "deck__bar";
    var count = document.createElement("output"); count.className = "deck__count";
    var wide = button("deck__btn deck__wide", "Full screen", ARROWS.wide, "Full screen");
    bar.appendChild(count); bar.appendChild(wide);
    deck.insertBefore(bar, box);
    deck.classList.add("is-live");
    function where() {
      var mid = box.scrollTop + box.clientHeight / 3, at = 0;
      pages.forEach(function (p, k) { if (p.offsetTop - box.offsetTop <= mid) at = k; });
      count.textContent = "Page " + (at + 1) + " of " + n;
    }
    var tick = null;
    box.addEventListener("scroll", function () { if (tick) return; tick = setTimeout(function () { tick = null; where(); }, 80); });
    deck.obShow = where;
    deck.obGo = function (i) { var p = pages[Math.max(0, Math.min(n - 1, i))]; box.scrollTop = p.offsetTop - box.offsetTop; where(); };
    wide.addEventListener("click", function () { setWide(deck, !deck.classList.contains("is-wide")); box.focus({preventScroll: true}); });
    deck.addEventListener("keydown", function (e) {
      if ((e.key === "f" || e.key === "F") && !e.altKey && !e.metaKey && !e.ctrlKey) { e.preventDefault(); setWide(deck, !deck.classList.contains("is-wide")); }
    });
    where();
  }

  $$(".deck--slides").forEach(slideDeck);
  $$(".deck--pages").forEach(pageDeck);
  // a link to one slide or one page, from the search or from anywhere: #slides-n12
  function openHash() {
    var m = /^#(.+)-n(\d+)$/.exec(location.hash);
    if (!m) return;
    var deck = $('.deck[data-deck="' + m[1].replace(/[^\w-]/g, "") + '"]');
    if (!deck || !deck.obGo) return;
    deck.obGo(+m[2] - 1);
    deck.scrollIntoView({block: "start"});
  }
  window.addEventListener("hashchange", openHash);
  openHash();
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && wideDeck) { e.stopPropagation(); setWide(wideDeck, false); }
  }, true);

  // -------------------------------------------------------- task lists ---
  // Participants can tick their own boxes; the ticks stay in this browser.
  // On the trainers' pages a box is ticked by editing the page.
  if (!document.body.classList.contains("is-trainers")) {
    var boxes = $$(".prose .task-list-item input[type=checkbox]");
    boxes.forEach(function (box, i) {
      var key = "ob-tick:" + pageKey + ":" + i;
      box.disabled = false;
      box.setAttribute("aria-label", box.parentElement.textContent.trim().slice(0, 80));
      if (store(key) === "1") box.checked = true;
      box.closest("li").classList.toggle("is-done", box.checked);
      box.addEventListener("change", function () {
        store(key, box.checked ? "1" : null);
        box.closest("li").classList.toggle("is-done", box.checked);
      });
    });
    var firstList = boxes.length && boxes[0].closest("ul");
    if (firstList) {
      var tnote = document.createElement("p");
      tnote.className = "ticks-note";
      tnote.textContent = "Tick the boxes as you go. Your ticks are kept in this browser only.";
      firstList.insertAdjacentElement("afterend", tnote);
    }
  }

  // ------------------------------------------------------------ search ---
  var dlg = $("#search"), input = $("#search-input"), list = $("#search-results");
  var active = 0;
  function openSearch() {
    if (!dlg) return;
    setMenu(false);
    dlg.hidden = false;
    input.value = ""; render([]); input.focus();
  }
  function closeSearch() { if (dlg) dlg.hidden = true; }
  function stem(t) { // "adapters" finds "adapter", "trimming" finds "trim"
    if (t.length > 5) t = t.replace(/(ings?|ed|es|s)$/, "");
    if (t.length > 4) t = t.replace(/(ing|s)$/, "");
    return t;
  }
  function terms(q) { return q.toLowerCase().split(/\s+/).filter(function (t) { return t.length > 1; }).map(stem); }
  function hilite(text, ts) {
    var out = esc(text);
    ts.forEach(function (t) { out = out.replace(new RegExp("(" + t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "ig"), "<mark>$1</mark>"); });
    return out;
  }
  function snippet(x, ts) {
    var low = x.toLowerCase(), at = -1;
    ts.forEach(function (t) { var i = low.indexOf(t); if (i >= 0 && (at < 0 || i < at)) at = i; });
    if (at < 0) return x.slice(0, 140);
    var from = Math.max(0, at - 50);
    return (from ? "..." : "") + x.slice(from, from + 160) + (from + 160 < x.length ? "..." : "");
  }
  function search(q) {
    var ts = terms(q);
    if (!ts.length) return [];
    var scored = [];
    OB.search.forEach(function (d) {
      var t = d.t.toLowerCase(), s = d.s.toLowerCase(), x = d.x.toLowerCase(), score = 0;
      for (var i = 0; i < ts.length; i++) {
        var hit = 0;
        if (t.indexOf(ts[i]) >= 0) hit += 10;
        if (s.indexOf(ts[i]) >= 0) hit += 3;
        if (x.indexOf(ts[i]) >= 0) hit += 1 + Math.min(3, x.split(ts[i]).length - 2);
        if (!hit) return;
        score += hit;
      }
      if (d.u.indexOf("#") < 0) score += 0.5;
      if (d.r) score -= 6;   // the trainers' pages come last
      scored.push({d: d, score: score});
    });
    scored.sort(function (a, b) { return b.score - a.score; });
    return scored.slice(0, 12).map(function (r) { return r.d; });
  }
  function render(rs) {
    active = 0;
    var ts = terms(input.value);
    if (!rs.length) {
      list.innerHTML = ts.length ? '<li class="empty">Nothing found. Try a tool name, a file name or a day.</li>' : "";
      return;
    }
    list.innerHTML = rs.map(function (d, i) {
      return '<li><a href="' + esc(root + d.u) + '"' + (i === 0 ? ' class="is-active"' : "") + '>' +
        '<span class="r-s">' + esc(d.s) + '</span><span class="r-t">' + hilite(d.t, ts) + "</span>" +
        '<span class="r-x">' + hilite(snippet(d.x, ts), ts) + "</span></a></li>";
    }).join("");
  }
  function move(by) {
    var as = $$("a", list);
    if (!as.length) return;
    as[active].classList.remove("is-active");
    active = (active + by + as.length) % as.length;
    as[active].classList.add("is-active");
    as[active].scrollIntoView({block: "nearest"});
  }
  if (dlg) {
    $(".search-open").addEventListener("click", openSearch);
    input.addEventListener("input", function () { render(search(input.value)); });
    input.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") { e.preventDefault(); move(1); }
      else if (e.key === "ArrowUp") { e.preventDefault(); move(-1); }
      else if (e.key === "Enter") { var a = $$("a", list)[active]; if (a) { location.href = a.href; closeSearch(); } }
    });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) closeSearch(); });
    list.addEventListener("click", function (e) { if (e.target.closest("a")) closeSearch(); });
  }
  document.addEventListener("keydown", function (e) {
    var typing = /INPUT|TEXTAREA|SELECT/.test((e.target || {}).tagName || "");
    if (e.key === "Escape") { closeSearch(); setMenu(false); }
    else if ((e.key === "/" || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k")) && !typing) { e.preventDefault(); openSearch(); }
  });

  // --------------------------------------------------------------- now ---
  // Which session is on, from the times on the session pages. Add
  // ?now=2026-12-16T11:40 to the address to see the site as it will be then.
  function nowDate() {
    var m = location.search.match(/[?&]now=([^&]+)/);
    if (m) { var d = new Date(decodeURIComponent(m[1]) + (/[+-]\d\d:\d\d$|Z$/.test(m[1]) ? "" : OB.offset)); if (!isNaN(d)) return d; }
    return new Date();
  }
  function hhmm(iso) { return iso.slice(11, 16); }
  function name(s) { return s.kind.charAt(0).toUpperCase() + s.kind.slice(1) + " " + s.n + ": " + s.title; }
  function link(s) { return '<a href="' + esc(root + s.url) + '">' + esc(name(s)) + "</a>"; }
  var sessions = (OB.sessions || []).map(function (s) { return Object.assign({}, s, {a: new Date(s.start), b: new Date(s.end)}); })
    .sort(function (x, y) { return x.a - y.a; });

  function state(now) {
    if (!sessions.length) return null;
    var first = sessions[0], last = sessions[sessions.length - 1];
    if (now < first.a) return {phase: "before", next: first};
    if (now > last.b) return {phase: "after"};
    for (var i = 0; i < sessions.length; i++) {
      var s = sessions[i];
      if (now >= s.a && now <= s.b) return {phase: "on", cur: s, next: sessions[i + 1]};
      if (now < s.a) {
        var sameDay = s.start.slice(0, 10) === (sessions[i - 1] || {}).start.slice(0, 10);
        return {phase: sameDay ? "break" : "night", next: s, prev: sessions[i - 1]};
      }
    }
    return null;
  }
  function renderNow() {
    var now = nowDate(), st = state(now), box = $("#now"), pill = $("#nowpill");
    if (!st) return;
    // today, in the top bar and on the home page (the date in Valencia)
    var local = new Date(now.getTime() + (parseInt(OB.offset, 10) || 0) * 36e5).toISOString().slice(0, 10);
    $$("[data-day]").forEach(function (el) { el.classList.toggle("is-today", el.dataset.day === local); });
    $$("[data-session]").forEach(function (el) {
      var target = el.classList.contains("tl") ? $(".card", el) : el;
      if (target) target.classList.toggle("is-now", st.phase === "on" && el.dataset.session === st.cur.id);
    });
    if (box) {
      var h = "";
      if (st.phase === "before") {
        var ms = st.next.a - now, d = Math.floor(ms / 864e5), hr = Math.floor(ms / 36e5) % 24, mi = Math.floor(ms / 6e4) % 60;
        h = '<span class="now__label">Starts in</span>' +
          '<span class="now__count"><span>' + d + "<small>days</small></span><span>" + hr + "<small>hours</small></span><span>" + mi + "<small>min</small></span></span>" +
          '<span class="now__text"><strong>First: ' + link(st.next) + "</strong>Monday at " + hhmm(st.next.start) +
          '. Before that, read <a href="' + esc(root + OB.start) + '">Start here</a>.</span>';
      } else if (st.phase === "on") {
        var f = (now - st.cur.a) / (st.cur.b - st.cur.a);
        var left = Math.max(0, Math.round((st.cur.b - now) / 6e4));
        h = '<span class="now__label"><span class="pulse"></span>Now</span><span class="now__text"><strong>' + link(st.cur) + "</strong>" +
          hhmm(st.cur.start) + " to " + hhmm(st.cur.end) + ", " + left + " minutes left" +
          (st.next ? ". Next: " + link(st.next) + " at " + hhmm(st.next.start) : "") + ".</span>" +
          '<span class="now__bar" role="progressbar" aria-label="How far this session is" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + Math.round(f * 100) + '"><i style="width:' + Math.round(f * 100) + '%"></i></span>';
      } else if (st.phase === "break") {
        var lunch = hhmm(st.prev.end) === "13:00";
        h = '<span class="now__label">' + (lunch ? "Lunch" : "Coffee") + '</span><span class="now__text"><strong>Back at ' + hhmm(st.next.start) +
          " with " + link(st.next) + "</strong>" + (lunch ? "Lunch is on site." : "A good moment to ask a trainer about your own data.") + "</span>";
      } else if (st.phase === "night") {
        h = '<span class="now__label">Next</span><span class="now__text"><strong>' + link(st.next) + "</strong>" +
          "At " + hhmm(st.next.start) + " on the next day of the course.</span>";
      } else {
        h = '<span class="now__label">Finished</span><span class="now__text"><strong>The course has finished. Thank you for coming.</strong>Every page stays online, so you can come back to any session.</span>';
      }
      box.innerHTML = h; box.hidden = false;
    }
    if (pill && (st.phase === "on" || st.phase === "break")) {
      var s = st.phase === "on" ? st.cur : st.next;
      pill.href = root + s.url;
      pill.innerHTML = (st.phase === "on" ? '<span class="pulse" aria-hidden="true"></span>Now: ' : "Next, " + hhmm(s.start) + ": ") + esc(s.title);
      pill.hidden = false;
    } else if (pill) { pill.hidden = true; }
  }
  renderNow();
  setInterval(renderNow, 30000);
})();
