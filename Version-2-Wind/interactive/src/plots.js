/* Lines, dots and wind rose, in the style of charts.js. Every line chart has a pointer line, keyboard access and a table view. */
(function (root) {
  'use strict';
  const { num, el, ht } = root.Charts;
  const lerp = (P, x) => { // value of a line at x, null outside
    if (x < P[0][0] - 1e-9 || x > P[P.length - 1][0] + 1e-9) return null;
    let i = 1; while (i < P.length - 1 && P[i][0] < x) i++;
    const [a, b] = [P[i - 1], P[i]]; return a[1] + (b[1] - a[1]) * Math.min(1, Math.max(0, (x - a[0]) / (b[0] - a[0] || 1)));
  };

  class Plot {
    /* o: title, note, x {label, unit, min, max, ticks, digits}, y {label, unit, min, max, ticks, digits}, height, band {from, to, text},
       series [{name, color, points [[x, y, name]], line, dots, dash, width, label [x, y, anchor]}] */
    constructor(host, o) {
      this.host = host; this.o = o; host.classList.add('chart');
      const head = ht('div', 'chart-head', host); ht('h4', '', head, o.title);
      const b = ht('button', 'link', head, 'Table'); b.type = 'button'; b.setAttribute('aria-pressed', 'false');
      b.onclick = () => { this.tab = !this.tab; b.textContent = this.tab ? 'Chart' : 'Table'; b.setAttribute('aria-pressed', !!this.tab); this.draw(); };
      if (o.note) ht('p', 'chart-note', host, o.note);
      if (o.series.length > 1) { const lg = ht('div', 'legend', host); for (const s of o.series) { const k = ht('span', 'key', lg), i = ht('i', s.line ? (s.dash ? 'dash' : '') : 'dot', k); i.style.setProperty('--c', s.color); ht('span', '', k, s.name); } }
      this.box = ht('div', 'plot', host); this.table = ht('div', 'chart-table scroll', host); this.tip = ht('div', 'tip', this.box); this.tip.hidden = true;
      addEventListener('resize', () => { const w = Math.round(this.box.clientWidth); if (w && w !== this.w) this.draw(); }); this.draw();
    }
    rows() { // table: one row for each x (lines) or for each dot
      const o = this.o, t = document.createElement('table'), hd = t.createTHead().insertRow(), body = t.createTBody(), xu = o.x.unit ? `, ${o.x.unit}` : '';
      if (o.series.every(s => s.points.every(p => p[2]))) {
        ['', o.x.label.split(':')[0] + xu, o.y.label + (o.y.unit ? `, ${o.y.unit}` : '')].forEach(h => ht('th', '', hd, h));
        for (const s of o.series) for (const p of s.points) { const r = body.insertRow(); ht('th', '', r, p[2]); r.insertCell().textContent = num(p[0], o.x.digits); r.insertCell().textContent = num(p[1], o.y.digits); }
        return t;
      }
      ht('th', '', hd, o.x.label + xu); for (const s of o.series) ht('th', '', hd, s.name + (o.y.unit ? `, ${o.y.unit}` : ''));
      const X = o.x.ticks; for (const x of X) { const V = o.series.map(s => s.line ? lerp(s.points, x) : (s.points.find(p => Math.abs(p[0] - x) < 1e-6) || [0, null])[1]); if (V.every(v => v === null)) continue; const r = body.insertRow(); ht('th', '', r, num(x, o.x.digits)); V.forEach(v => { r.insertCell().textContent = v === null ? '–' : num(v, o.y.digits); }); }
      return t;
    }
    draw() {
      const o = this.o, { x, y } = o; this.box.hidden = !!this.tab; this.table.hidden = !this.tab; if (this.tab) { this.table.replaceChildren(this.rows()); return; }
      const W = this.w = Math.round(this.box.clientWidth), H = o.height || 280; if (!W) return; if (this.svg) this.svg.remove();
      const L = 12 + 7.2 * Math.max(...y.ticks.map(v => num(v, y.digits).length)), R = 14, T = 24, B = 42, X = v => L + (v - x.min) / (x.max - x.min) * (W - L - R), Y = v => T + (y.max - v) / (y.max - y.min) * (H - T - B);
      const g = this.svg = el('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: 'img', tabindex: 0, 'aria-label': `${o.title}. ${o.note || ''}` }); this.box.prepend(g);
      if (o.band) { el('rect', { x: X(o.band.from), y: T, width: X(o.band.to) - X(o.band.from), height: H - T - B, fill: '#fff', opacity: .05 }, g); el('text', { x: (X(o.band.from) + X(o.band.to)) / 2, y: T + 15, class: 'lb', 'text-anchor': 'middle' }, g, o.band.text); }
      for (const v of y.ticks) { el('line', { x1: L, x2: W - R, y1: Y(v), y2: Y(v), class: v === y.min ? 'axis' : 'grid' }, g); el('text', { x: L - 7, y: Y(v) + 4, class: 'tk', 'text-anchor': 'end' }, g, num(v, y.digits)); }
      let last = -1e9; for (const v of x.ticks) { const t = num(v, x.tick === undefined ? x.digits : x.tick); if (X(v) - last < 9 + 7 * t.length) continue; last = X(v); el('text', { x: X(v), y: H - B + 18, class: 'tk', 'text-anchor': 'middle' }, g, t); }
      el('text', { x: 2, y: 12, class: 'lb' }, g, y.label + (y.unit ? `, ${y.unit}` : '')); el('text', { x: W - R, y: H - 5, class: 'lb', 'text-anchor': 'end' }, g, (W < 460 ? x.label.split(':')[0] : x.label) + (x.unit ? `, ${x.unit}` : ''));
      this.cross = el('line', { y1: T, y2: H - B, stroke: '#a9b0ae', 'stroke-width': 1, visibility: 'hidden' }, g);
      for (const s of o.series) {
        if (s.line) el('polyline', { points: s.points.filter(p => p[0] >= x.min && p[0] <= x.max).map(p => `${X(p[0]).toFixed(1)},${Y(Math.min(y.max, p[1])).toFixed(1)}`).join(' '), fill: 'none', stroke: s.color, 'stroke-width': s.width || 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', ...(s.dash ? { 'stroke-dasharray': '6 5' } : {}) }, g);
        if (s.dots || !s.line) for (const p of s.points) el('circle', { cx: X(p[0]), cy: Y(p[1]), r: s.r || 4.5, fill: s.color, stroke: '#15181a', 'stroke-width': 2 }, g);
        if (s.label && W > 420) el('text', { x: X(s.label[0]), y: Y(s.label[1]), class: 'nm', 'text-anchor': s.label[2] || 'start' }, g, s.label[3] || s.name);
      }
      const dots = o.series.flatMap(s => s.line ? [] : s.points.map(p => ({ s, p }))), snap = o.x.snap || 0;
      const show = (px, py) => {
        this.tip.replaceChildren(); const line = o.series.filter(s => s.line);
        if (line.length) {
          let v = Math.max(x.min, Math.min(x.max, x.min + (px - L) / (W - L - R) * (x.max - x.min))); if (snap) v = Math.round(v / snap) * snap; this.at = v;
          const q = line.map(s => [s, lerp(s.points, v)]).filter(a => a[1] !== null); if (!q.length) return off(); ht('div', 'tip-x', this.tip, `${num(v, o.x.tip === undefined ? 1 : o.x.tip)}${x.unit ? ' ' + x.unit : ''}`);
          for (const [s, a] of q) this.row(s, `${num(a, y.digits)} ${y.unit}`, s.name); const near = dots.filter(d => Math.abs(d.p[0] - v) < (x.max - x.min) * .012 + 1e-9); for (const d of near) this.row(d.s, `${num(d.p[1], y.digits)} ${y.unit}`, d.p[2] || d.s.name);
          this.cross.setAttribute('x1', X(v)); this.cross.setAttribute('x2', X(v)); this.cross.setAttribute('visibility', 'visible'); this.put(X(v), 8, W, H);
        } else {
          const d = dots.map(d => [Math.hypot(X(d.p[0]) - px, Y(d.p[1]) - py), d]).sort((a, b) => a[0] - b[0])[0]; if (d[0] > 40) return off(); this.pick = dots.indexOf(d[1]); const { s, p } = d[1];
          ht('div', 'tip-x', this.tip, p[2] || s.name); this.row(s, `${num(p[1], y.digits)} ${y.unit}`, ''); ht('div', 'tip-x', this.tip, `${x.label.split(':')[0]} ${num(p[0], x.digits)}`); this.put(X(p[0]), Y(p[1]) - 30, W, H);
        }
      }, off = () => { this.tip.hidden = true; this.at = this.pick = undefined; this.cross.setAttribute('visibility', 'hidden'); };
      const move = e => { const b = g.getBoundingClientRect(); show(e.clientX - b.left, e.clientY - b.top); }; g.addEventListener('pointermove', move); g.addEventListener('pointerdown', move); g.addEventListener('pointerleave', off); g.addEventListener('blur', off);
      g.addEventListener('keydown', e => {
        const k = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (e.key === 'Escape') return off(); if (!k) return; e.preventDefault();
        if (o.series.some(s => s.line)) { const st = snap || (x.max - x.min) / 20; show(X((this.at === undefined ? x.min - k * st * (k < 0 ? 0 : 1) : this.at) + k * st), 0); } else { const i = ((this.pick === undefined ? (k > 0 ? -1 : 0) : this.pick) + k + dots.length) % dots.length; show(X(dots[i].p[0]), Y(dots[i].p[1])); }
      });
    }
    row(s, value, name) { const r = ht('div', 'tip-r', this.tip); ht('i', '', r).style.background = s.color; ht('b', '', r, value); ht('span', '', r, name); }
    put(px, py, W, H) { this.tip.hidden = false; const w = this.tip.offsetWidth, h = this.tip.offsetHeight; this.tip.style.left = Math.max(0, Math.min(W - w, px > W / 2 ? px - w - 14 : px + 14)) + 'px'; this.tip.style.top = Math.max(0, Math.min(H - h - 4, py)) + 'px'; }
  }

  // wind rose: 12 sectors, share of the time (gray) and of the energy (blue)
  function rose(host, time, energy, title) {
    const S = 216, c = S / 2, R = 78, top = Math.max(30, 10 * Math.ceil(Math.max(...time, ...energy) / 10)), g = el('svg', { viewBox: `0 0 ${S} ${S}`, role: 'img', 'aria-label': title, class: 'rose' }), P = (a, r) => [c + r * Math.sin(a), c - r * Math.cos(a)];
    for (let v = 10; v <= top; v += 10) el('circle', { cx: c, cy: c, r: R * v / top, class: 'grid', fill: 'none' }, g);
    for (const [k, t] of [[0, 'N'], [1, 'E'], [2, 'S'], [3, 'W']]) { const a = k * Math.PI / 2, [x, y] = P(a, R + 13), [u, v] = P(a, R); el('line', { x1: c, y1: c, x2: u, y2: v, class: 'grid' }, g); el('text', { x, y: y + 5, class: 'tk', 'text-anchor': 'middle' }, g, t); }
    const wedge = (i, share, w, fill) => { const a = i * Math.PI / 6, r = R * share / top, h = w * Math.PI / 360, [x0, y0] = P(a - h, r), [x1, y1] = P(a + h, r); el('path', { d: `M${c},${c}L${x0.toFixed(1)},${y0.toFixed(1)}A${r.toFixed(1)},${r.toFixed(1)} 0 0 1 ${x1.toFixed(1)},${y1.toFixed(1)}Z`, fill }, g); };
    time.forEach((v, i) => wedge(i, v, 28, '#5a6367')); energy.forEach((v, i) => wedge(i, v, 15, '#3f97ee'));
    const [x, y] = P(Math.PI / 4, R); el('text', { x: x + 3, y: y - 1, class: 'tk' }, g, `${top} %`); host.replaceChildren(g);
  }
  Object.assign(root.Charts, { Plot, rose, lerp });
})(window);
