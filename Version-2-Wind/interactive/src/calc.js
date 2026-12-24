/* The calculations of the page: what flows now, and what a year brings. No drawing here. */
(function (root) {
  'use strict';
  const at = (X, Y, x) => { if (x <= X[0]) return Y[0]; const n = X.length - 1; if (x >= X[n]) return Y[n]; let i = 1; while (X[i] < x) i++; return Y[i - 1] + (Y[i] - Y[i - 1]) * (x - X[i - 1]) / (X[i] - X[i - 1]); };

  // s: wind m/s, full (all batteries full), cut (power cut), brake (closed by hand or controller), need (W the house takes now). m: constants of the page
  function energy(s, m) {
    const C = m.curve, F = m.furl, w = s.wind, e = { ...s };
    e.gen = s.brake ? 0 : at(C.wind, C.power, w); e.rpm = s.brake ? at(m.brake.wind, m.brake.rpm, w) : at(C.wind, C.rpm, w); e.thrust = at(C.wind, C.thrust, w);
    e.yaw = at(F.wind, F.yaw, w); e.tail = at(F.wind, F.tail, w); if (w < C.start) e.gen = 0;
    e.backup = Math.min(s.need, m.backup_w); const ask = s.cut ? e.backup : s.need; e.ac = Math.min(ask, m.pac); const draw = e.ac > 0 ? m.inv * e.ac + m.on_w : 0;     // W that the Anker takes from its inputs and its battery
    const could = Math.max(0, Math.min(e.gen * m.buffer, m.limit / m.conv) * m.conv - (e.gen > 0 ? m.own : 0));      // W that the converter can pass on
    e.conv = s.full ? Math.min(could, draw) : could; e.dump = s.full && could > 0 ? e.gen * (1 - e.conv / could) : 0; if (e.dump < 1) e.dump = 0;
    e.batt = e.conv - draw; e.mains = s.cut ? 0 : s.need - e.ac; e.off = s.cut ? s.need - e.ac : 0;      // batt > 0: the Anker charges
    return e;
  }

  // x: wind (mean over open land at the hub), ground (key), price, cost. m: table and constants
  function yearly(x, m) {
    const w = x.wind * m.ground[x.ground], T = m.table, X = [0, ...T.map(t => t.wind)], gain = at(X, [0, ...T.map(t => t.gain)], w), months = T[0].months.map((_, k) => Math.max(0, at(X, [0, ...T.map(t => t.months[k])], w)));
    const save = gain * x.price, net = save - m.upkeep; return { wind: w, gain, months, save, net, back: net > 0 ? x.cost / net : Infinity, cls: w >= m.limits[1] ? 2 : w >= m.limits[0] ? 1 : 0 };
  }
  const years = y => y > 200 ? 'never' : y > 60 ? 'more than 60 years' : `${Math.round(y)} years`;
  root.Calc = { at, energy, yearly, years };
})(window);
