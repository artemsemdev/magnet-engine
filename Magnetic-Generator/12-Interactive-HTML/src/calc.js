/* Two small models of the page, without any access to the document.
   energy(): what flows where at this moment. Loss model of 05-Simulations/anker_house.py.
   yearly(): energy per year from the table of simulated cases, straight lines in between. */
(function (root) {
  'use strict';
  // s: { sun, water, cut, level 0..100, need W }   m: constants from the project files
  function energy(s, m) {
    const backup = Math.min(s.need, m.backup_w), floor = s.cut ? m.empty : m.reserve, low = s.level <= 100 * floor, full = s.level >= 100, awake = !s.cut || !low || s.sun || s.water; // with mains the battery stops at the reserve, in a power cut it goes down to "empty". The valves have their own buffer battery, so the water runs without the Anker
    let ask = !awake ? 0 : s.cut ? backup : Math.min(s.need, m.pac), S = s.sun ? m.sun_w : 0, G = s.water ? m.gen_w * m.tracker : 0, why = s.water ? '' : 'dry'; const flat = s.cut && low && S + G < m.inv * ask + m.on_w; if (flat) ask = 0; const dc = ask > 0 ? m.inv * ask + m.on_w : 0; // flat: too little for the loads, so the power goes into the battery first
    if (full && G > 0 && dc < G) { G = 0; why = 'full'; } // nothing takes the power: the voltage rises and the controller closes the valves
    if (full) S = Math.min(S, Math.max(0, dc - G));
    const sur = S + G - dc; let ac = ask, batt = 0; if (sur >= 0) batt = full ? 0 : Math.min(sur, m.pch); else if (low) ac = Math.max(0, (S + G - m.on_w) / m.inv); else batt = sur; // batt > 0: charging
    if (sur > 0 && !full && batt < sur) S -= sur - batt; if (ac < 5) ac = 0; const served = s.cut ? ac : backup, left = s.cut ? Math.min(s.level / 100 - floor, .9) : s.level / 100 - floor; // a full battery counts as 90 % as in outage() of anker_house.py
    return { sun: s.sun, water: s.water, cut: s.cut, level: s.level, full, low, awake, flat, open: G > 0, why, solar: S, gen: G > 0 ? m.gen_w : 0, ac, batt, backup: served, rest: s.cut ? 0 : s.need - backup, mains: s.cut ? 0 : Math.max(0, s.need - ac), off: s.cut ? s.need - served : 0, hours: batt < 0 ? m.cap * Math.max(0, left) * m.eta / -batt : null, fill: batt > 0 ? m.cap * (1 - s.level / 100) / (batt * m.eta) : null };
  }
  const between = (A, x) => { let i = 0; while (i < A.length - 2 && x > A[i + 1]) i++; const t = Math.min(1, Math.max(0, (x - A[i]) / (A[i + 1] - A[i]))); return [i, t]; }, mix = (a, b, t) => Array.isArray(a) ? a.map((v, k) => v + (b[k] - v) * t) : a + (b - a) * t;
  function lookup(g, mod, gens, w, kwh) {
    const [k, u] = between(g.kwh, kwh), at = (q, i, f) => mix(g.cases[`${mod}-${q}-${q ? g.watt[i] : 0}-${g.kwh[k]}`][f], g.cases[`${mod}-${q}-${q ? g.watt[i] : 0}-${g.kwh[k + 1]}`][f], u), r = {};
    const [i, t] = gens ? between(g.watt, w) : [0, 0]; for (const f of ['kwh', 'lo', 'hi', 'mon']) r[f] = gens ? mix(at(gens, i, f), at(gens, i + 1, f), t) : at(0, 0, f); return r;
  }
  function site(m, drop, water, gens) { // power of one generator at this drop when the water is shared
    const X = m.sites.map(s => s.drop), [i, t] = between(X, drop), per = mix(m.sites[i].w_per_ls, m.sites[i + 1].w_per_ls, t), max = Math.min(m.gen_max, mix(m.sites[i].max_w, m.sites[i + 1].max_w, t)), use = gens ? Math.min(water / gens, max / per) : 0, w = use * per, ok = gens > 0 && w >= m.grid.watt[0]; return { w: ok ? w : 0, use: ok ? use * gens : 0, max, need: max / per, ok, wind: m.sites.find(s => s.drop >= drop - 1e-9) || m.sites[m.sites.length - 1] };
  }
  function yearly(x, m) {
    const q = site(m, x.drop, x.water, x.gens), n = q.ok ? x.gens : 0, all = lookup(m.grid, x.modules, n, q.w, x.kwh), base = lookup(m.grid, x.modules, 0, 0, x.kwh), c1 = m.cost.stage1[x.modules], c2 = m.cost.gens[x.gens], add = all.kwh - base.kwh, years = (c, e) => e > 0 ? c / e : Infinity;
    return { site: q, running: n, kwh: all.kwh, lo: all.lo, hi: all.hi, base: base.kwh, add, share: all.kwh / x.kwh, save: all.kwh * x.price, mon: all.mon, monBase: base.mon, need: m.grid.need.map(v => v * x.kwh), cost: c1 + c2, cost1: c1, cost2: c2, back1: years(c1, base.kwh * x.price), back2: x.gens ? years(c2, add * x.price - m.cost.spare * x.gens) : null, back: years(c1 + c2, all.kwh * x.price - m.cost.spare * x.gens) };
  }
  root.Calc = { energy, yearly, site, lookup };
})(typeof window === 'undefined' ? globalThis : window);
