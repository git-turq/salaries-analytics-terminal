// flowmap.js — NBA Salary-Production Tool v0.0.3
// Ported from docs/design/mockups_R3/index.html second <script> block.

var SVGNS = "http://www.w3.org/2000/svg";
var GV = { "Draft": "draft", "NBA": "nba", "Free Agency": "fa", "Else": "other" };

var fmtP = function(p) { return (p === null || p === undefined) ? "\u2014" : Math.round(p).toLocaleString("en-US"); };
var fmtPct = function(p) {
  if (p > 0 && p < 0.05) return "<0.1%";
  if (p >= -0.05 && p < 0) return ">-0.1%";
  return p.toFixed(1) + "%";
};
var esc = function(s) { return String(s).replace(/[&<>"]/g, function(c) { return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;" })[c]; }); };

var bandW = function(p, maxP, min, span) { return (!p ? 0 : p < 0 ? min : min + span * Math.min(1, p / maxP)); };

var state = { viewSig: null, open: {}, more: {}, focus: null };
var nodes = [], bands = [];
var world = null, bandsSvg = null, backBtn = null, wrap = null;
var _view = null, _branding = null, _names = "full", _per1mMode = false;
var reduce = false;

function identify(c) {
  if (c._more) return { type: "more", k: c._more };
  if (c._fewer) return { type: "fewer" };
  var label = c.label;
  var byFull = _branding.by_full;
  var teams = _branding.teams;
  var confs = _branding.conferences;
  if (byFull[label]) { var id = byFull[label], t = teams[id]; return { type: "team", id: id, t: t, strong: t.strong, tint: t.tint, logo: t.logo }; }
  var lg = _branding.leagues && _branding.leagues[label];
  if (lg) return { type: "league", lg: lg, strong: lg.color, tint: lg.color, logo: lg.logo };
  if (confs[label]) return { type: "conf", strong: confs[label].color, tint: confs[label].color, logo: confs[label].logo };
  return { type: "plain" };
}

function kidsFor(g) {
  var all = g.children;
  if (state.focus === g.key) return all;
  if (state.more[g.key]) return all.concat([{ key: g.key + ":fewer", _fewer: true, label: "Show fewer" }]);
  var topN = _view.params.top_n;
  if (all.length <= topN + 1) return all;
  var rest = all.slice(topN);
  var sumProd = rest.reduce(function(a, c) { return a + (c.production || 0); }, 0);
  var more = {
    key: g.key + ":more", _more: rest.length, label: "+" + rest.length + " more",
    production: sumProd,
    pct: _view.team.production ? sumProd / _view.team.production * 100 : 0
  };
  if (_per1mMode) {
    var sumSalProd = rest.reduce(function(a, c) { return a + (c.per_1m !== null && c.per_1m !== undefined ? c.per_1m * (c.salary || 0) / 1e6 : 0); }, 0);
    var sumSal = rest.reduce(function(a, c) { return a + (c.salary || 0); }, 0);
    more.per_1m = sumSal > 0 ? sumSalProd / (sumSal / 1e6) : null;
  }
  return all.slice(0, topN).concat([more]);
}

function nums(d) {
  if (_per1mMode) {
    var p1m = d.per_1m;
    var first = p1m !== null && p1m !== undefined ? p1m.toFixed(1) + "/$1M" : "";
    var num1 = '<span class="pts">' + first + "</span>";
    var teamRate = _view.team.per_1m;
    var ratio = p1m !== null && p1m !== undefined && teamRate !== null && teamRate > 0 ? p1m / teamRate : null;
    var num2 = "";
    if (ratio !== null) {
      var cls = ratio >= 1 ? " above" : " below";
      num2 = '<span class="pct' + cls + '">' + ratio.toFixed(1) + "\u00D7 team</span>";
    }
    return '<div class="nums">' + num1 + num2 + "</div>";
  }
  var none = d.production === null || d.production === undefined, neg = d.production < 0;
  var unit = _view.params.unit;
  var pts = '<span class="pts' + (neg ? " neg" : "") + '">' + (none ? "" : fmtP(d.production) + " " + unit) + "</span>";
  var pct = !none && d.pct !== null && d.pct !== undefined ? '<span class="pct' + (neg ? " neg" : "") + '">' + fmtPct(d.pct) + "</span>" : "";
  return '<div class="nums">' + pts + pct + "</div>";
}

function build() {
  var v = _view;
  nodes = []; bands = [];
  var G = { w: 188, h: 58, x: 350 };
  var C = { w: 188, h: 56, x: 610, dy: 64 };
  var all = v.inflow.concat(v.outflow);
  var maxP = Math.max(1, Math.max.apply(null, all.map(function(g) { return Math.abs(g.production || 0); })));
  var maxC = Math.max(1, Math.max.apply(null, all.flatMap(function(g) { return g.children.map(function(c) { return Math.abs(c.production || 0); }); })));
  var sideSum = [v.inflow, v.outflow].map(function(gs) { return gs.reduce(function(a, g) { return a + (bandW(g.production, maxP, 18, 30) || 1) + 6; }, 0); });
  var hubMinHeight = Number.isFinite(v.team.top_three_share_pct) ? 182 : 160;
  var hub = { id: "hub", kind: "hub", x: 0, y: 0, w: 300, h: Math.max(hubMinHeight, Math.max.apply(null, sideSum) + 30) };
  nodes.push(hub);

  [["in", v.inflow], ["out", v.outflow]].forEach(function(sideInfo) {
    var side = sideInfo[0], groups = sideInfo[1];
    var sgn = side === "in" ? -1 : 1;
    if (state.focus && state.focus.indexOf(side + ":") !== 0) return;
    var shown = state.focus ? groups.filter(function(g) { return g.key === state.focus; }) : groups;
    if (_per1mMode) shown = shown.filter(function(g) { return (g.salary || 0) >= _view.params.salary_floor && g.per_1m !== null && g.per_1m !== undefined; });
    var gn = shown.map(function(g) {
      return { id: g.key, kind: "group", side: side, g: g, gv: GV[g.label], w: G.w, h: G.h, x: sgn * G.x,
               open: (state.focus === g.key || state.open[side] === g.key) && g.children.length > 0 };
    });
    var gap = 46, total = gn.length * G.h + gap * (gn.length - 1);
    gn.forEach(function(n, i) { n.y = -total / 2 + G.h / 2 + i * (G.h + gap); nodes.push(n); });

    var ws = gn.map(function(n) { return bandW(n.g.production, maxP, 18, 30); });
    var py = -ws.reduce(function(a, w) { return a + (w || 1) + 6; }, -6) / 2;
    gn.forEach(function(n, i) {
      var w = ws[i], slot = py + (w || 1) / 2; py += (w || 1) + 6;
      bands.push({ a: side === "in" ? n.id : "hub", b: side === "in" ? "hub" : n.id,
                   aSlot: side === "in" ? 0 : slot, bSlot: side === "in" ? slot : 0, w: w, p: n.g.production, gv: n.gv });
    });

    var og = gn.find(function(n) { return n.open; });
    if (!og) return;
    var kids;
    if (_per1mMode) {
      var rateable = og.g.children.filter(function(c) {
        return (c.salary || 0) >= _view.params.salary_floor && c.per_1m !== null && c.per_1m !== undefined;
      });
      var rateableSum = rateable.reduce(function(a, c) { return a + (c.production || 0); }, 0);
      kids = kidsFor(Object.assign({}, og.g, { children: rateable, production: rateableSum }));
    } else {
      kids = kidsFor(og.g);
    }
    if (kids.length === 0) {
      var idx = nodes.indexOf(og);
      if (idx >= 0) nodes.splice(idx, 1);
      bands = bands.filter(function(b) { return b.a !== og.id && b.b !== og.id; });
      return;
    }
    var cols = kids.length > 8 ? 2 : 1, rows = Math.ceil(kids.length / cols);
    kids.forEach(function(c, i) {
      var col = Math.floor(i / rows), row = i % rows;
      var cn = { id: c.key, kind: "tile", side: side, c: c, gkey: og.g.key, who: identify(c), w: C.w, h: C.h,
                 x: sgn * (C.x + col * (C.w + 18)), y: og.y + (row - (rows - 1) / 2) * C.dy };
      nodes.push(cn);
      bands.push({ spoke: true, outer: col > 0, a: side === "in" ? cn.id : og.id, b: side === "in" ? og.id : cn.id, aSlot: 0, bSlot: 0,
                   w: c.production > 0 ? 1.5 + 6 * Math.min(1, c.production / maxC) : 1.2, p: c.production, gv: og.gv });
    });
  });
  render();
}

function render() {
  var v = _view, T = _branding.teams[v.team.team_id];
  world.querySelectorAll(".node, .mag, .ghost, .gdot, .sidehint, .hubnote").forEach(function(e) { e.remove(); });
  backBtn.classList.toggle("hidden", !state.focus);
  bandsSvg.innerHTML = "";
  var byId = {};
  nodes.forEach(function(n) {
    byId[n.id] = n;
    var el = document.createElement("div");
    el.className = "node " + n.kind;
    if (n.kind === "hub") {
      var total = fmtP(v.team.production);
      if (_per1mMode) {
        total = Number.isFinite(v.team.per_1m) ? v.team.per_1m.toFixed(1) : fmtP(null);
      }
      var unit = _per1mMode ? "per $1M \u00B7 team rate" : v.params.unit_long;
      el.innerHTML = '<div class="flex items-center gap-3.5"><img class="h-16 w-16 object-contain" src="' + esc(T.logo) + '" alt="' + esc(T.full) + ' logo">'
        + '<div>' + (_names === "full" ? '<div class="city">' + esc(T.city) + "</div>" : "") + '<div class="nm">' + esc(T.nick) + "</div></div></div>"
        + '<div class="total">' + total + '<span class="unit">' + esc(unit) + '</span></div>';
      var hasTopThreeShare = Number.isFinite(v.team.top_three_share_pct);
      if (hasTopThreeShare) {
        el.innerHTML += '<div class="nums"><span class="font-sans text-ink-2">Top 3 share of '
          + esc(v.params.unit_long) + '</span><span class="pts">' + esc(fmtPct(v.team.top_three_share_pct)) + '</span></div>';
      }
      if (v.team.top_players && v.team.top_players.length) {
        var topPlayersLabel = "Top players by " + v.params.unit_long;
        if (!hasTopThreeShare) {
          el.innerHTML += '<div class="text-[12px] text-ink-2">' + esc(topPlayersLabel) + '</div>';
        }
        el.innerHTML += '<ol class="mt-2 border-t border-line-2 py-1 text-[12px]" aria-label="' + esc(topPlayersLabel) + '">'
          + v.team.top_players.map(function(player) {
            return '<li class="flex justify-between gap-2"><span class="min-w-0">' + esc(player.name)
              + '</span><span class="shrink-0 whitespace-nowrap font-mono">'
              + fmtP(player.production) + ' ' + esc(v.params.unit) + '</span></li>';
          }).join("") + '</ol>';
      }
    } else if (n.kind === "group") {
      el.style.setProperty("--gfill", "var(--g-" + n.gv + ")");
      el.style.setProperty("--gband", "var(--g-" + n.gv + "-b)");
      el.innerHTML = '<div class="nm">' + (n.g.label === "Else" ? "Other" : esc(n.g.label)) + "</div>" + nums(n.g);
      if (n.g.children.length) {
        el.classList.add("click"); el.setAttribute("role", "button"); el.tabIndex = 0;
        el.onclick = function() {
          if (state.focus) { state.focus = null; build(); return; }   // same as Back (FIX_v0.0.3c)
          state.open[n.side] = state.open[n.side] === n.g.key ? null : n.g.key;
          if (!state.open[n.side]) state.focus = null;
          build();
        };
      }
      if (n.open) el.classList.add("open");
      if (n.open) { var d = document.createElement("div"); d.className = "gdot"; d.style.setProperty("--gband", "var(--g-" + n.gv + "-b)"); n.dot = d; world.appendChild(d); }
    } else {
      var w = n.who;
      if (w.type === "team" || w.type === "conf" || w.type === "league") {
        el.style.setProperty("--c-tint", w.tint);
        el.style.setProperty("--c-strong", w.strong);
        el.style.setProperty("--c-ink2", "color-mix(in srgb, " + w.strong + " 55%, #1C1C1C)");
      } else el.classList.add(w.type === "more" || w.type === "fewer" ? "more" : "plain");
      var name;
      if (w.type === "team") name = (_names === "full" ? '<div class="city">' + esc(w.t.city) + "</div>" : "") + '<div class="nm">' + esc(w.t.nick) + "</div>";
      else if (w.type === "league") name = (_names === "full" ? '<div class="city">' + esc(w.lg.country) + "</div>" : "") + '<div class="nm">' + esc(w.lg.short) + "</div>";
      else if (w.type === "more") name = '<div class="nm text-ink-2">+' + w.k + " more</div>";
      else if (w.type === "fewer") name = '<div class="nm text-ink-2">Show fewer</div>';
      else name = '<div class="nm">' + esc(n.c.label) + "</div>";
      el.innerHTML = (w.logo ? '<div class="flex items-center gap-2"><img class="logo" src="' + w.logo + '" alt=""><div class="min-w-0">' + name + "</div></div>" : name)
                   + (w.type === "fewer" ? '<div class="nums text-ink-3">back to top ' + _view.params.top_n + "</div>" : nums(n.c));
      if (w.type === "more" || w.type === "fewer") {
        el.classList.add("click"); el.setAttribute("role", "button"); el.tabIndex = 0;
        el.onclick = function() { if (w.type === "more") state.more[n.gkey] = true; else delete state.more[n.gkey]; build(); };
      }
    }
    el.style.width = n.w + "px";
    el.style.left = (n.x - n.w / 2) + "px";
    if (n.kind === "hub") {
      el.style.minHeight = n.h + "px";
    } else {
      el.style.height = n.h + "px";
    }
    n.el = el; world.appendChild(el);
    if (n.kind === "hub") {
      n.h = el.offsetHeight;
    }
    el.style.top = (n.y - n.h / 2) + "px";
    n.ph = Math.random() * 6.28; n.ph2 = Math.random() * 6.28; n.per = 5200 + Math.random() * 2600;
    n.amp = n.kind === "hub" ? 2 : 4; n.dx = 0; n.dy = 0; n.near = false; n.s = 1;
  });

  nodes.filter(function(n) { return n.kind === "group" && n.open; }).forEach(function(n) {
    if (!state.focus) {
      var mg = document.createElement("button"); mg.className = "mag"; mg.title = "Focus on this group"; mg.setAttribute("aria-label", "Focus on this group");
      mg.innerHTML = '<svg class="h-3 w-3" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5 14 14"/></svg>';
      mg.onclick = function(e) { e.stopPropagation(); state.focus = n.id; build(); };
      n.mag = mg; world.appendChild(mg);
    }
  });

  var hu = byId["hub"];
  if (hu && !_per1mMode && !state.focus && _view.params.outflow_basis === "For team" && _view.team.production > 0) {
    var lSum = _view.outflow.reduce(function(a, g) { return a + (g.production || 0); }, 0);
    var lPct = lSum / _view.team.production * 100;
    var kPct = 100 - lPct;
    var d = document.createElement("div"); d.className = "hubnote";
    d.innerHTML = '<span class="v">' + kPct.toFixed(1) + '%</span> <span class="lbl">kept</span> \u00B7 <span class="v">' + lPct.toFixed(1) + '%</span> <span class="lbl">left</span>';
    hu.note = d; world.appendChild(d);
  }

  ["in", "out"].forEach(function(side) {
    var gs = nodes.filter(function(n) { return n.kind === "group" && n.side === side; });
    if (!gs.length) return;
    var h = document.createElement("div"); h.className = "sidehint";
    h.textContent = side === "in" ? "came from" : "went to";
    h.style.left = gs[0].x + "px";
    h.style.top = Math.min.apply(null, gs.map(function(n) { return n.y - n.h / 2; })) - 34 + "px";
    world.appendChild(h);
  });

  bands.forEach(function(b) {
    b.A = byId[b.a]; b.B = byId[b.b];
    var path = document.createElementNS(SVGNS, "path");
    path.setAttribute("fill", "none");
    var neg = b.p < 0;
    if (!b.w) {
      path.setAttribute("stroke", "#D3D7DE"); path.setAttribute("stroke-width", "1.5"); path.setAttribute("stroke-dasharray", "4 4");
    } else {
      path.setAttribute("stroke", neg ? "#F0CFCB" : b.spoke ? "color-mix(in srgb, var(--g-" + b.gv + "-b) 80%, white)" : "var(--g-" + b.gv + "-b)");
      path.setAttribute("stroke-width", b.w);
      if (b.outer) path.setAttribute("stroke-opacity", "0.45");
    }
    bandsSvg.appendChild(path); b.path = path;
    if (!b.spoke && b.w) {
      var t = document.createElementNS(SVGNS, "text");
      t.setAttribute("text-anchor", "middle"); t.setAttribute("dominant-baseline", "central");
      t.setAttribute("font-family", "DM Mono, ui-monospace, monospace"); t.setAttribute("font-size", "11.5");
      t.setAttribute("fill", neg ? "#B9463F" : "#1C1C1C");
      t.textContent = fmtP(b.p) + " \u2192";
      bandsSvg.appendChild(t); b.text = t;
    }
  });
  fit();
}

function fit() {
  if (!wrap.clientWidth || !wrap.clientHeight) return;
  var x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  nodes.forEach(function(n) { x0 = Math.min(x0, n.x - n.w / 2); x1 = Math.max(x1, n.x + n.w / 2); y0 = Math.min(y0, n.y - n.h / 2); y1 = Math.max(y1, n.y + n.h / 2); });
  var half = Math.max(-x0, x1) + 16, halfY = Math.max(-y0, y1, 240) + 44;
  var W = wrap.clientWidth - 48, H = wrap.clientHeight - 16;
  if (state.focus) {
    var bw = x1 - x0 + 60, bh = y1 - y0 + 110, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2 - 18;
    var s = Math.min(W / bw, H / bh, 1.6);
    world.style.transform = "translate(" + (-cx * s) + "px, " + (-cy * s) + "px) scale(" + s + ")";
    return;
  }
  var s = Math.min(W / (2 * half), H / (2 * halfY), 1.3);
  world.style.transform = "scale(" + s + ")";
}

function frame(t) {
  if (wrap.parentElement.hidden) {
    requestAnimationFrame(frame);
    return;
  }
  try {
    nodes.forEach(function(n) {
      if (!reduce && !n.near) {
        n.dx = Math.sin(t / n.per * 6.28 + n.ph) * n.amp;
        n.dy = Math.cos(t / (n.per * 1.3) * 6.28 + n.ph2) * n.amp;
      }
      n.s += ((n.near ? 1.06 : 1) - n.s) * 0.2;
      n.el.style.transform = "translate(" + n.dx + "px, " + n.dy + "px) scale(" + n.s + ")";
      var sg = n.side === "in" ? -1 : 1, X = n.x + n.dx, Y = n.y + n.dy;
      if (n.mag) { n.mag.style.left = (X + sg * (n.w / 2 + 9) - 12) + "px"; n.mag.style.top = (Y - 38) + "px"; }
      if (n.ghost) { n.ghost.style.left = (X - 62) + "px"; n.ghost.style.top = (Y - n.h / 2 - 38) + "px"; }
      if (n.dot) { n.dot.style.left = (X + sg * (n.w / 2 + 9) - 5) + "px"; n.dot.style.top = Y + "px"; }
      if (n.note) { n.note.style.left = X + "px"; n.note.style.top = (Y + n.h / 2 + 14) + "px"; }
    });
    bands.forEach(function(b) {
      var A = b.A, B = b.B;
      var x1 = A.x + A.dx + A.w / 2, y1 = A.y + A.dy + b.aSlot, x2 = B.x + B.dx - B.w / 2, y2 = B.y + B.dy + b.bSlot;
      if (b.spoke) { if (A.kind === "group") x1 += 14; else x2 -= 14; }
      var L = b.spoke || !b.w ? 0 : 66;
      var leadAtEnd = B.kind === "hub";
      var cx1 = leadAtEnd ? x1 : x1 + L, cx2 = leadAtEnd ? x2 - L : x2, c = (cx2 - cx1) / 2;
      b.path.setAttribute("d", leadAtEnd
        ? "M" + x1 + "," + y1 + " C" + (cx1 + c) + "," + y1 + " " + (cx2 - c) + "," + y2 + " " + cx2 + "," + y2 + " L" + x2 + "," + y2
        : "M" + x1 + "," + y1 + " L" + cx1 + "," + y1 + " C" + (cx1 + c) + "," + y1 + " " + (cx2 - c) + "," + y2 + " " + x2 + "," + y2);
      if (b.text) b.text.setAttribute("transform", "translate(" + (leadAtEnd ? x2 - L / 2 : x1 + L / 2) + "," + ((leadAtEnd ? y2 : y1) + 0.5) + ")");
    });
    requestAnimationFrame(frame);
  } catch (e) {}
}

function hoverHandler(e) {
  try {
    var test = function(el) { var r = el.getBoundingClientRect();
      return Math.hypot(Math.max(r.left - e.clientX, 0, e.clientX - r.right), Math.max(r.top - e.clientY, 0, e.clientY - r.bottom)) < 18; };
    nodes.forEach(function(n) {
      if (n.el && n.el.classList.contains("click")) { n.near = test(n.el); n.el.classList.toggle("near", n.near); }
      if (n.mag) n.mag.classList.toggle("near", test(n.mag));
      if (n.ghost) n.ghost.classList.toggle("near", test(n.ghost));
    });
  } catch (e) {}
}

window.dash_clientside = Object.assign({}, window.dash_clientside, {
  sat: {
    render_map: function(view, names, per1m, mapHidden, branding) {
      if (!view || !branding) return "";
      try {
        var T = branding.teams[view.team.team_id];
        if (!T) return "";
        var r = document.documentElement.style;
        r.setProperty("--t-strong", T.strong);
        r.setProperty("--t-tint", T.tint);
        if (mapHidden) return "";

        if (!world) {
          var fm = document.getElementById("flow-map");
          if (!fm) return "";
          wrap = fm;
          world = document.createElement("div");
          world.id = "world";
          world.className = "absolute left-1/2 top-1/2 origin-top-left";
          bandsSvg = document.createElementNS(SVGNS, "svg");
          bandsSvg.id = "bands";
          bandsSvg.setAttribute("class", "absolute left-0 top-0 overflow-visible");
          bandsSvg.style.overflow = "visible";
          bandsSvg.style.width = "1px"; bandsSvg.style.height = "1px";
          world.appendChild(bandsSvg);
          fm.appendChild(world);

          backBtn = document.createElement("button");
          backBtn.className = "tool absolute left-6 top-3.5 z-10 hidden";
          backBtn.innerHTML = '<svg class="h-3.5 w-3.5" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M10 3 5 8l5 5"/></svg>Back to full map';
          backBtn.onclick = function() { state.focus = null; build(); };
          fm.appendChild(backBtn);
        }

        var p = view.params;
        var viewSig = view.team.team_id + "|" + p.start + "|" + p.end + "|" + (p.separate_fa ? "1" : "0") + "|" + p.outflow_basis;

        if (state.viewSig !== viewSig) {
          state.viewSig = viewSig;
          state.more = {};
          state.focus = null;
          state.open = { in: null, out: null };   // start on the overview; the user opens groups (FIX_v0.0.3b)
        }

        _view = view;
        _branding = branding;
        _names = names;
        _per1mMode = per1m && per1m.indexOf("on") >= 0;

        build();

        if (!window.__satBound) {
          window.__satBound = true;
          if (window.matchMedia) { try { reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) {} }
          requestAnimationFrame(frame);
          wrap.addEventListener("mousemove", hoverHandler);
          wrap.addEventListener("mouseleave", function() {
            nodes.forEach(function(n) { n.near = false; if (n.el) n.el.classList.remove("near"); });
          });
          if (typeof ResizeObserver === "function") {
            new ResizeObserver(fit).observe(wrap);
          } else {
            window.addEventListener("resize", fit);
          }
        }
      } catch (e) {}
      return "";
    }
  }
});
