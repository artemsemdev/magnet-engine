/* Map of Germany on a 1 km grid. Click a place, choose a region or type a town. */
(function (root) {
  'use strict';
  const { ht } = root.Charts, hex = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
  const CLASS = ['#394145', '#2f6fb3', '#9ad0ff', '#a4493d', '#f0a21c'], RAMP = ['#1d3a57', '#24507c', '#2d69a3', '#3f86c9', '#62a5e4', '#93c6f5', '#cde6ff'];
  const MODES = {
    kind: { name: 'Strong enough?' },
    wind: { name: 'Mean wind', unit: 'm/s', steps: [2.5, 3, 3.5, 4, 4.5, 5.5] },
    gain: { name: 'Yearly gain', unit: 'kWh', steps: [100, 200, 300, 400, 500, 600] }
  };
  class MapView {
    constructor(host, D, buf) {
      const [w, h] = D.size, n = w * h, A = D.at; Object.assign(this, { host, D, w, h, mode: 'kind', sel: null, onselect: () => {} });
      this.gain = new Uint16Array(buf, A.gain, n); this.town = new Uint16Array(buf, A.town, n); this.wind = new Uint8Array(buf, A.wind, n); this.kind = new Uint8Array(buf, A.kind, n); this.region = new Uint8Array(buf, A.region, n);
      this.towns = new TextDecoder().decode(new Uint8Array(buf, A.names)).split('\n').map((s, i) => { const [name, district] = s.split('|'); return { id: i + 1, name, district }; });
      this.cv = ht('canvas', '', host); this.cv.setAttribute('role', 'img'); this.cv.setAttribute('aria-label', 'Map of Germany. The blue areas have enough wind. Use the search field or the list of regions to choose a place without a mouse.');
      this.tip = ht('div', 'tip', host); this.tip.hidden = true; this.base = document.createElement('canvas'); this.base.width = w; this.base.height = h; this.over = document.createElement('canvas'); this.over.width = w; this.over.height = h;
      const at = e => { const b = this.cv.getBoundingClientRect(); return this.cell((e.clientX - b.left) / b.width * w, (e.clientY - b.top) / b.height * h); };
      this.cv.addEventListener('click', e => { const c = at(e); if (c !== null) this.pick(c); });
      this.cv.addEventListener('pointermove', e => { if (e.pointerType === 'touch') return; const c = at(e); this.cv.style.cursor = c === null ? 'default' : 'crosshair'; this.tip.hidden = c === null; if (c === null) return; const p = this.place(c); this.tip.replaceChildren(); ht('b', '', this.tip, p.town.name); ht('div', 'tip-x', this.tip, `${p.wind.toFixed(1)} m/s, about ${Math.round(p.gain / 5) * 5} kWh a year`); const b = this.host.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top, tw = this.tip.offsetWidth; this.tip.style.left = (x + tw + 16 > b.width ? x - tw - 12 : x + 14) + 'px'; this.tip.style.top = Math.max(0, y - 46) + 'px'; });
      this.cv.addEventListener('pointerleave', () => { this.tip.hidden = true; }); addEventListener('resize', () => { if (this.cv.clientWidth !== this.cw) this.draw(); }); this.paint(); this.draw();
    }
    cell(x, y) { // nearest square of land within 6 km
      x = Math.floor(x); y = Math.floor(y); let best = null, d = 40; for (let j = -6; j <= 6; j++) for (let i = -6; i <= 6; i++) { const u = x + i, v = y + j; if (u < 0 || v < 0 || u >= this.w || v >= this.h) continue; const k = v * this.w + u; if (this.kind[k] !== 255 && i * i + j * j < d) { d = i * i + j * j; best = k; } } return best;
    }
    place(k) { const x = k % this.w + .5, y = Math.floor(k / this.w) + .5, r = this.region[k]; return { x, y, wind: this.wind[k] / 30, gain: this.gain[k], kind: this.kind[k], town: this.towns[this.town[k] - 1], region: r ? this.D.regions[r - 1] : null, station: this.near(x, y) }; }
    near(x, y) { let b = null, d = 1e9; for (const s of this.D.stations) { const q = Math.hypot(s.x - x, s.y - y); if (q < d) { d = q; b = s; } } return { ...b, km: d }; }
    pick(k) { const p = this.place(k); this.sel = { x: p.x, y: p.y }; this.outline(null); this.draw(); this.onselect({ type: 'point', ...p }); }
    pickRegion(i) { const r = this.D.regions[i]; this.sel = null; this.outline((_, k) => this.region[k] === i + 1); this.draw(); this.onselect({ type: 'region', region: r, station: this.near(r.x, r.y) }); }
    pickTown(id) { // middle values of the land of a town
      const W = [], G = [], K = [0, 0, 0, 0, 0], X = [], Y = []; this.town.forEach((t, k) => { if (t !== id) return; W.push(this.wind[k]); G.push(this.gain[k]); K[this.kind[k]]++; X.push(k % this.w); Y.push(Math.floor(k / this.w)); }); const mid = a => a.sort((p, q) => p - q)[a.length >> 1], x = mid(X) + .5, y = mid(Y) + .5, c = this.cell(x, y);
      this.sel = { x, y }; this.outline((_, k) => this.town[k] === id); this.draw(); const w = mid(W) / 30, kind = K.indexOf(Math.max(...K)); this.onselect({ type: 'town', x, y, wind: w, gain: mid(G), kind, km2: W.length, town: this.towns[id - 1], region: c !== null && this.region[c] ? this.D.regions[this.region[c] - 1] : null, station: this.near(x, y) });
    }
    find(q) { const f = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ß/g, 'ss'), k = f(q.trim()); if (k.length < 2) return []; const A = this.towns.filter(t => f(t.name).startsWith(k)), B = A.length < 8 ? this.towns.filter(t => !A.includes(t) && f(t.name).includes(k)) : []; const p = t => (f(t.name) === k ? 0 : f(t.name).replace(/[,/ ].*/, '') === k ? 1 : 2); return [...A.sort((a, b) => p(a) - p(b) || a.name.length - b.name.length), ...B].slice(0, 8); }
    setMode(m) { this.mode = m; this.paint(); this.draw(); }
    paint() { // one pixel for each square kilometer
      const g = this.base.getContext('2d'), I = g.createImageData(this.w, this.h), C = CLASS.map(hex), R = RAMP.map(hex), M = MODES[this.mode];
      for (let k = 0; k < this.kind.length; k++) { const t = this.kind[k]; if (t === 255) continue; let c; if (this.mode === 'kind') { c = C[t]; if (t === 3 && ((k % this.w) + Math.floor(k / this.w)) % 6 < 2) c = [214, 118, 100]; } else { const v = this.mode === 'wind' ? this.wind[k] / 30 : this.gain[k]; let i = 0; while (i < M.steps.length && v >= M.steps[i]) i++; c = R[i]; } I.data.set([c[0], c[1], c[2], 255], 4 * k); } g.putImageData(I, 0, 0);
    }
    outline(test) { const g = this.over.getContext('2d'), I = g.createImageData(this.w, this.h); if (test) { const on = new Uint8Array(this.w * this.h); for (let k = 0; k < on.length; k++) on[k] = test(null, k) ? 1 : 0; for (let k = 0; k < on.length; k++) { if (!on[k]) { let q = 0; for (const o of [1, -1, this.w, -this.w, this.w + 1, this.w - 1, -this.w + 1, -this.w - 1]) q |= on[k + o] || 0; if (q) I.data.set([255, 255, 255, 255], 4 * k); } } } g.putImageData(I, 0, 0); }
    draw() {
      const W = this.cw = this.cv.clientWidth, H = W * this.h / this.w, s = Math.min(3, Math.max(1, root.devicePixelRatio || 1)), g = this.cv.getContext('2d'), k = W / this.w; if (!W) return; this.cv.width = Math.round(W * s); this.cv.height = Math.round(H * s); g.scale(s, s); g.imageSmoothingEnabled = k * s < 1; g.imageSmoothingQuality = 'high'; g.drawImage(this.base, 0, 0, W, H);
      g.strokeStyle = 'rgba(21,24,26,.75)'; g.lineWidth = 1; g.lineJoin = 'round'; for (const L of this.D.lines) { g.beginPath(); L.forEach(([x, y], i) => i ? g.lineTo(x * k, y * k) : g.moveTo(x * k, y * k)); g.closePath(); g.stroke(); }
      g.imageSmoothingEnabled = true; g.drawImage(this.over, 0, 0, W, H); const F = Math.max(11, Math.min(14, W / 42)); g.textBaseline = 'middle'; g.lineJoin = 'round';
      for (const [n, x, y] of this.D.cities) { if (W < 420 && !/Hamburg|Berlin|Cologne|Munich|Stuttgart|Leipzig/.test(n)) continue; g.fillStyle = '#eceeea'; g.beginPath(); g.arc(x * k, y * k, 2.2, 0, 7); g.fill(); g.font = `600 ${F}px "Sofia Sans Semi Condensed",sans-serif`; g.strokeStyle = 'rgba(21,24,26,.8)'; g.lineWidth = 3; g.strokeText(n, x * k + 6, y * k); g.fillText(n, x * k + 6, y * k); }
      if (this.sel) { const x = this.sel.x * k, y = this.sel.y * k; g.fillStyle = '#eceeea'; g.strokeStyle = '#15181a'; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x - 4, y - 9, x - 9, y - 12, x - 9, y - 19); g.arc(x, y - 19, 9, Math.PI, 0); g.bezierCurveTo(x + 9, y - 12, x + 4, y - 9, x, y); g.fill(); g.stroke(); g.fillStyle = '#15181a'; g.beginPath(); g.arc(x, y - 19, 3.4, 0, 7); g.fill(); }
    }
    legend() { if (this.mode === 'kind') { const L = this.D.limits; return [[CLASS[2], `strong enough, ${L[1]} m/s and more`], [CLASS[1], `possible, ${L[0]} to ${L[1]} m/s`], [CLASS[4], 'good wind, only with the stronger mast'], [CLASS[0], 'too little wind'], [CLASS[3], 'too stormy for this machine']]; } const M = MODES[this.mode], S = M.steps; return RAMP.map((c, i) => [c, i === 0 ? `below ${S[0]}` : i === S.length ? `${S[i - 1]} and more ${M.unit}` : `${S[i - 1]} to ${S[i]}`]); }
  }
  MapView.MODES = MODES; root.MapView = MapView;
})(window);
