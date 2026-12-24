/* 3D view of the whole system: house, batteries, mast and boxes from scene/wind_system.glb, the machine from the CAD, ropes, meadow and the cable outside drawn here. Units: meters, y up. */
(function (root) {
  'use strict';
  const T = root.THREE, D2R = Math.PI / 180, dir = (az, el) => new T.Vector3(Math.cos(az * D2R) * Math.cos(el * D2R), Math.sin(el * D2R), -Math.sin(az * D2R) * Math.cos(el * D2R)); // azimuth: 0 = east, counterclockwise from above
  const VIEW = { system: dir(-109, 15), wind: dir(-118, 9), box: dir(-104, 10), house: dir(-104, 11) }, KIND = { wind: 0x3f97ee, heat: 0xe76624, house: 0x35b266, mains: 0x9a76dc };
  const FLOW = { big: [.5, 1.0, .85], mid: [.36, .62, .5], small: [.24, .42, .4] }, SIZE = n => FLOW[/^(generator|line)$/.test(n) ? 'big' : /^(backup_\d|converter|input|dump)$/.test(n) ? 'small' : 'mid']; // length of an arrow, distance between two arrows in m, speed in m/s
  const SLOW = 14;      // the rotor is drawn 14 times slower than it turns
  function glb(buf) { // the few features of glTF that this file uses
    const v = new DataView(buf), n = v.getUint32(12, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, n))), bin = 28 + n, S = { VEC2: 2, VEC3: 3, SCALAR: 1 }, C = { 5126: Float32Array, 5125: Uint32Array, 5123: Uint16Array };
    const acc = i => { const a = J.accessors[i], b = J.bufferViews[a.bufferView]; return new T.BufferAttribute(new C[a.componentType](buf, bin + (b.byteOffset || 0), a.count * S[a.type]), S[a.type]); };
    return { J, geo: i => J.meshes[i].primitives.map(p => { const g = new T.BufferGeometry(); g.setAttribute('position', acc(p.attributes.POSITION)); g.setAttribute('normal', acc(p.attributes.NORMAL)); g.setIndex(acc(p.indices)); g.computeBoundingBox(); return [g, J.materials[p.material]]; }) };
  }

  class SystemView {
    // cfg: devices [[id, pattern]], labels [[anchor, text, device]], anchors, paths, inside (routes), foot, wind, hub, guy, eyes, box, gland, heater, tube from scene_data.py. geo, bytes: the machine, as for Viewer
    constructor(host, buf, cfg, geo, bytes) {
      Object.assign(this, { host, cfg, sel: null, dirty: true, t: 0, nodes: [], mats: {}, state: null, yaw: 0, tail: 0, theta: .35, onselect: () => {}, onview: () => {} }); this.quiet = root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches;
      const r = this.r = new T.WebGLRenderer({ antialias: true, alpha: true }), el = r.domElement; r.setPixelRatio(Math.min(2, root.devicePixelRatio || 1)); r.toneMapping = T.NeutralToneMapping; r.toneMappingExposure = 1.05; r.shadowMap.enabled = true; r.shadowMap.autoUpdate = false;
      el.tabIndex = 0; el.setAttribute('role', 'img'); el.setAttribute('aria-label', '3D model of the wind generator on its mast, the connection box and the house with the batteries. Drag to turn, pinch or scroll to zoom, click a part for details.'); host.appendChild(el);
      const s = this.scene = new T.Scene(), pm = new T.PMREMGenerator(r); s.environment = pm.fromScene(new T.RoomEnvironment(), .04).texture; pm.dispose();
      const sun = this.sun = new T.DirectionalLight(0xfff1dc, 2.4); this.sky = new T.HemisphereLight(0xcfe0f0, 0x4a4a40, .5); sun.position.set(-12, 18, 12); sun.target.position.set(-2, 2, -5); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -13, right: 13, top: 13, bottom: -13, near: 1, far: 60 }); sun.shadow.bias = -.0004; sun.shadow.normalBias = .025;
      this.lamp = new T.PointLight(0xffd9a0, 0, 5, 1.6); s.add(this.sky, sun, sun.target, this.lamp);
      this.cam = new T.PerspectiveCamera(30, 1, .05, 300); this.ctl = new T.OrbitControls(this.cam, el); Object.assign(this.ctl, { enableDamping: true, dampingFactor: .12, minDistance: .5, maxDistance: 70, maxPolarAngle: 1.53, zoomSpeed: .8 }); this.ctl.addEventListener('change', () => { this.dirty = true; });
      for (const d of cfg.devices) d[2] = new RegExp(d[1]); this.house(glb(buf)); this.site(); this.machine(geo, bytes); this.arrange(); this.flows(); this.tags(); this.pick(); this.resize(); this.view('system', true);
    }
    mat(src, state) { // one material for each name and state
      const k = src.name + '|' + state; if (this.mats[k]) return this.mats[k]; const p = src.pbrMetallicRoughness || {}, f = p.baseColorFactor || [.6, .6, .6, 1], m = new T.MeshStandardMaterial({ metalness: p.metallicFactor === undefined ? 1 : p.metallicFactor, roughness: p.roughnessFactor === undefined ? 1 : p.roughnessFactor }); if (src.hex !== undefined) m.color.setHex(src.hex); else m.color.setRGB(f[0], f[1], f[2]);
      if (src.name === 'Solar cells') m.color.setHex(0x0c1a33); if (src.alphaMode === 'BLEND') { m.transparent = true; m.opacity = Math.max(.06, f[3]); m.depthWrite = false; }
      const G = { sel: [0x8a6d10, 1], on: [0x35b266, 1], shut: [0xc03a30, .8], hot: [0xe0501a, .9], warm: [0xffc36b, 1.2], light: [0xdfe9ee, .8], dark: [0, 0] }[state]; if (G) { m.emissive.setHex(G[0]); m.emissiveIntensity = G[1]; if (state === 'on' || state === 'shut' || state === 'dark') m.color.multiplyScalar(.35); } return this.mats[k] = m;
    }
    device(key) { const d = this.cfg.devices.find(q => q[2].test(key)); return d ? d[0] : null; }
    house({ J, geo }) {
      const add = (i, up, top) => {
        const n = J.nodes[i], x = n.extras || {}, o = new T.Group(); o.name = n.name; if (n.translation) o.position.fromArray(n.translation); if (n.rotation) o.quaternion.fromArray(n.rotation); if (n.scale) o.scale.fromArray(n.scale); up.add(o);
        if (n.mesh !== undefined) for (const [g, mt] of geo(n.mesh)) { const m = new T.Mesh(g, this.mat(mt, '')); m.castShadow = mt.alphaMode !== 'BLEND'; m.receiveShadow = true; o.add(m); this.nodes.push({ m, mt, x, top, name: n.name, dev: this.device(`${top}|${x.part || ''}|${n.name}`) }); if (x.part === 'module_cells') this.grid(m); }
        for (const c of n.children || []) add(c, o, top || (n.name === 'Energy system' ? '' : n.name));
      };
      const start = J.scenes[J.scene || 0]; for (const i of start.nodes) for (const c of J.nodes[i].children) add(c, this.scene, J.nodes[c].name); this.anchors = {}; for (const [k, p] of Object.entries(this.cfg.anchors)) this.anchors[k] = new T.Vector3(...p);
    }
    own(geo, mt, name, top, p) { // a part drawn here
      const m = new T.Mesh(geo, this.mat(mt, '')); if (p) m.position.copy(p); m.castShadow = top !== 'Site'; m.receiveShadow = true; this.scene.add(m); this.nodes.push({ m, mt, x: {}, top, name, dev: this.device(`${top}||${name}`) }); return m;
    }
    site() { // meadow, ropes and the cable to the house
      const M = (name, hex, metal, rough) => ({ name, hex, pbrMetallicRoughness: { metallicFactor: metal, roughnessFactor: rough } }), v = (x, y, z) => new T.Vector3(x, y, z), C = this.cfg, F = v(C.foot[0], 0, C.foot[1]), P3 = L => L.map(p => v(...p));
      this.own(new T.BoxGeometry(16.6, .5, 18.6), M('Meadow', 0x3f5726, 0, .95), 'ground', 'Site', v(-1.7, -.262, -6.4)).castShadow = false;
      const seg = []; for (const p of C.eyes) seg.push(F.x, C.guy, F.z, ...p); const lg = new T.LineSegmentsGeometry(); lg.setPositions(seg); this.ropes = new T.LineSegments2(lg, new T.LineMaterial({ color: 0xb9c0c4, linewidth: 1.5 })); this.scene.add(this.ropes);
      const path = (P, r) => { const k = new T.CurvePath(); let a = P[0]; for (let i = 1; i < P.length - 1; i++) { const u = P[i].clone().sub(P[i - 1]), w = P[i + 1].clone().sub(P[i]), e = Math.min(r, u.length() * .45, w.length() * .45), p0 = P[i].clone().addScaledVector(u.normalize(), -e), p1 = P[i].clone().addScaledVector(w.normalize(), e); k.add(new T.LineCurve3(a, p0)); k.add(new T.QuadraticBezierCurve3(p0, P[i], p1)); a = p1; } k.add(new T.LineCurve3(a, P[P.length - 1])); return k; }, points = k => k.getSpacedPoints(Math.max(8, Math.ceil(k.getLength() * 5))).map(p => p.toArray());
      const y = .035, G = v(...C.gland), I = C.inside, R = this.route = {}, out = [G, v(G.x, y, G.z), v(-.75, y, -5.2), v(-.75, y, -2.93), v(-.36, y, -2.93), v(-.36, .2, -2.93), v(-.1, .2, -2.93)], k = path(out, .12);
      this.own(new T.TubeGeometry(k, Math.min(220, Math.ceil(k.getLength() * 14)), .02, 10), M('Outdoor cable', 0x191b1c, 0, .7), 'house_cable', 'Buffer battery'); R.line = points(path([...out, ...P3(I.line)], .1)); R.converter = points(path(P3(I.converter), .05)); R.input = points(path(P3(I.input), .05));
      const B = v(...C.box), h = this.hubAt = v(F.x, C.hub, F.z), f = B.clone().sub(F).setY(0).normalize(), o = C.tube / 2 + .05, H = v(...C.heater), at = (p, d, up) => p.clone().addScaledVector(f, d).setY(up); // f: from the mast to the box
      R.generator = points(path([at(h, o, h.y - .35), at(F, o, .14), at(B, -.02, .14), at(B, -.02, B.y - .25)], .1)); R.dump = points(path([at(B, .2, B.y - .22), at(B, .2, H.y - .08), at(H, .08, H.y + .02)], .06)); this.anchors.hub = v(h.x, h.y + 1.35, h.z);
    }
    machine(geo, bytes) { // the same joints as in viewer.js: head turns about z, rotor about its shaft, tail about its hinge
      const g = () => { const o = new T.Group(); o.matrixAutoUpdate = false; return o; }, R = this.mroot = g(), A = this.joint = { mast: g(), head: g(), tail: g(), shaft: g(), rotor: g(), turning: g() }, cache = {}; R.matrix.makeTranslation(this.hubAt.x, this.hubAt.y, this.hubAt.z).multiply(new T.Matrix4().makeRotationY(this.cfg.wind * D2R)).multiply(new T.Matrix4().set(1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1)).scale(new T.Vector3(.001, .001, .001));
      R.add(A.mast, A.turning); A.turning.add(A.head, A.tail, A.shaft); A.shaft.add(A.rotor); A.shaft.matrix.fromArray(geo.shaft); this.scene.add(R); this.hinge = { p: new T.Vector3(...geo.tail.point), a: new T.Vector3(...geo.tail.axis).normalize() }; this.sense = geo.sense; this.mm = [];
      for (const p of geo.parts) {
        if (p.kind === 'magnet' || p.kind === 'coil' || p.kind === 'spar' || (p.kind === 'fastener' && p.mass_g < 25)) continue; // hidden or too small to see from here
        const q = p.mesh, gm = cache[q.p] = cache[q.p] || root.Viewer.decode(q, bytes), [, c, m, ro] = root.Viewer.look(p.id), key = [c, m, ro].join(), clear = p.id === 'stator_resin'; let mt = this.mm.find(x => x.key === key && !clear); if (!mt) { mt = { key, m: new T.MeshStandardMaterial({ color: c, metalness: m, roughness: ro, side: T.DoubleSide }) }; this.mm.push(mt); }
        const im = new T.InstancedMesh(gm, mt.m, p.inst.length); p.inst.forEach((o, i) => im.setMatrixAt(i, new T.Matrix4().fromArray(o.m))); im.frustumCulled = false; im.castShadow = true; im.receiveShadow = true; A[p.group].add(im); (this.mparts = this.mparts || []).push(im);
      }
      this.pose();
    }
    pose() { const J = this.joint, M = J.tail.matrix, R = new T.Matrix4(), { p, a } = this.hinge; J.turning.matrix.makeRotationZ(this.yaw * D2R); M.makeTranslation(p.x, p.y, p.z).multiply(R.makeRotationAxis(a, -this.tail * D2R)).multiply(R.makeTranslation(-p.x, -p.y, -p.z)); J.rotor.matrix.makeRotationZ(this.theta); this.mroot.updateMatrixWorld(true); }
    arrange() { // boxes of all parts, walls that hide the room, what every view shows
      this.scene.updateMatrixWorld(true); const v = () => new T.Vector3(), room = new T.Box3(); this.walls = []; for (const q of this.nodes) { q.box = new T.Box3().setFromObject(q.m); if (q.x.ghost) { room.union(q.box); this.walls.push(q); } }
      const c = room.getCenter(v()); for (const w of this.walls) { w.c = w.box.getCenter(v()); const p = w.c.clone().sub(c), z = w.box.getSize(v()); w.out = z.x < z.z ? new T.Vector3(Math.sign(p.x), 0, 0) : new T.Vector3(0, 0, Math.sign(p.z)); }
      const has = re => this.nodes.filter(q => re.test(`${q.top}|${q.x.part || ''}|${q.name}`)), H = this.hubAt, ball = (r, y0, y1) => ({ box: new T.Box3(new T.Vector3(H.x - r, H.y + y0, H.z - r), new T.Vector3(H.x + r, H.y + y1, H.z + r)) });
      this.sets = { system: [...has(/^(?!Site\|)/), ball(1.2, -1.2, 1.25)], wind: [ball(1.35, -1.35, 1.3)], box: has(/^(Connection box|Dump load)\|.*\|(wind_box|heater|box_post)/), house: [...has(/^(Battery|Loads|Buffer battery|Converter)\||smart_meter$|electricity_meter$|energy_socket|house_socket/), { box: new T.Box3(new T.Vector3(-.05, .1, -3), new T.Vector3(.1, .3, -2.4)) }] }; const L = this.nodes.find(q => q.name === 'lamp_shade'); L.box.getCenter(this.lamp.position); this.r.shadowMap.needsUpdate = true;
    }
    grid(m) { // 6 x 18 half cells, thin lines on both faces of the pane
      if (!this.lines) { const b = m.geometry.boundingBox, lo = b.min.toArray(), hi = b.max.toArray(), sz = hi.map((h, i) => h - lo[i]), ax = [0, 1, 2].sort((a, c) => sz[c] - sz[a]), P = [], seg = (a, n) => { for (let k = 1; k < n; k++) for (const f of [lo, hi]) for (const e of [lo, hi]) { const p = [0, 0, 0], o = ax[0] === a ? ax[1] : ax[0]; p[a] = lo[a] + sz[a] * k / n; p[o] = e[o]; p[ax[2]] = f[ax[2]] + (f === hi ? 1 : -1) * .0006; P.push(...p); } }; seg(ax[0], 18); seg(ax[1], 6); const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); this.lines = [g, new T.LineBasicMaterial({ color: 0x5a6b80, transparent: true, opacity: .55 })]; }
      m.add(new T.LineSegments(...this.lines));
    }
    flows() { // arrows that run along the routes, and arrows of the wind around the rotor
      const pr = [[0, -.5], [.13, -.5], [.13, .04], [.3, .04], [.01, .5]].map(p => new T.Vector2(...p)), arrow = this.arrow = new T.LatheGeometry(pr, 14); arrow.computeVertexNormals(); this.flow = {};
      for (const [name, pts] of Object.entries({ ...this.cfg.paths, ...this.route })) {
        const P = pts.map(p => new T.Vector3(...p)), L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + P[i].distanceTo(P[i - 1])); const len = L[L.length - 1], [size, pitch, speed] = SIZE(name), n = Math.max(1, Math.round(len / pitch)), kind = this.route[name] ? (name === 'dump' ? 'heat' : 'wind') : name === 'mains' ? 'mains' : 'house';
        const g = new T.Group(), m = new T.InstancedMesh(arrow, null, n), l = new T.LineSegmentsGeometry(), seg = []; for (let i = 1; i < P.length; i++) seg.push(...P[i - 1].toArray(), ...P[i].toArray()); l.setPositions(seg); const line = new T.LineSegments2(l, null); m.frustumCulled = false; g.add(m, line); g.visible = false; this.scene.add(g); this.flow[name] = { g, m, line, P, L, len, size, speed, n, dir: 1 }; this.color(name, kind);
      }
      const d = this.blow = dir(this.cfg.wind, 0).negate(), side = new T.Vector3(-d.z, 0, d.x), H = this.hubAt; this.lanes = []; for (const a of [-1.75, -.6, .6, 1.75]) for (const b of [-1.15, 0, 1.15]) this.lanes.push({ o: H.clone().addScaledVector(side, a).add(new T.Vector3(0, b, 0)), s: (this.lanes.length * .618) % 1 });
      this.gust = new T.InstancedMesh(new T.LatheGeometry([[0, -.5], [.035, -.5], [.035, .2], [.11, .2], [.005, .5]].map(p => new T.Vector2(...p)), 12), new T.MeshBasicMaterial({ color: 0xcfe8ff, transparent: true, opacity: .8 }), this.lanes.length); this.gust.frustumCulled = false; this.scene.add(this.gust); this.wt = 0;
    }
    color(name, kind) { const f = this.flow[name], K = this.fm = this.fm || {}; if (!K[kind]) { const c = KIND[kind]; K[kind] = [new T.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: .55, roughness: .5 }), new T.LineMaterial({ color: c, linewidth: 2.5, transparent: true, opacity: .55 })]; } [f.m.material, f.line.material] = K[kind]; f.kind = kind; }
    move() {
      const p = new T.Vector3(), d = new T.Vector3(), q = new T.Quaternion(), up = new T.Vector3(0, 1, 0), s = new T.Vector3(), M = new T.Matrix4();
      for (const f of Object.values(this.flow)) { if (!f.g.visible) continue; const ed = Math.max(f.size * .7 / f.len, .02); for (let i = 0; i < f.n; i++) { let u = ((i + .5) / f.n + f.dir * f.speed * this.t / f.len) % 1; if (u < 0) u += 1; const x = u * f.len; let k = 1; while (k < f.L.length - 1 && f.L[k] < x) k++; d.subVectors(f.P[k], f.P[k - 1]).normalize(); p.copy(f.P[k - 1]).addScaledVector(d, x - f.L[k - 1]); if (f.dir < 0) d.negate(); q.setFromUnitVectors(up, d); s.setScalar(Math.min(f.size, .034 * p.distanceTo(this.cam.position)) * Math.min(1, Math.min(u, 1 - u) / ed + .02)); f.m.setMatrixAt(i, M.compose(p, q, s)); } f.m.instanceMatrix.needsUpdate = true; }
      const e = this.state, w = e ? e.wind : 0; this.gust.visible = w > .2; if (!this.gust.visible) return; q.setFromUnitVectors(up, this.blow); const far = 7; this.lanes.forEach((l, i) => { const u = (l.s + this.wt / far) % 1; p.copy(l.o).addScaledVector(this.blow, (u - .5) * far); s.setScalar(Math.min(.75 + .035 * w, .055 * p.distanceTo(this.cam.position)) * Math.min(1, Math.min(u, 1 - u) * 6)); this.gust.setMatrixAt(i, M.compose(p, q, s)); }); this.gust.instanceMatrix.needsUpdate = true;
    }
    // e: result of energy() in calc.js
    set(e) {
      this.state = e; const on = (n, v, kind, way) => { const f = this.flow[n]; f.g.visible = v; f.dir = way || 1; if (kind && f.kind !== kind) this.color(n, kind); }, grid = !e.cut, own = e.ac > 0, k = own ? 'house' : 'mains', some = e.backup > 0;
      on('generator', e.gen > 1); on('dump', e.dump > 1); on('line', e.gen - e.dump > 1); on('converter', e.conv > 1); on('input', e.conv > 1); for (const n of ['backup', 'backup_2', 'backup_3']) on(n, some, k); on('to_meter', grid && e.ac > e.backup, 'house'); on('house_circuits', grid && e.need > e.backup, e.ac > e.backup ? 'house' : 'mains'); on('mains', grid && e.mains > 0);
      const storm = Math.min(1, Math.max(0, (e.wind - 12) / 10)); this.sun.intensity = 2.4 - 1.5 * storm; this.sun.color.setHex(storm > .5 ? 0xd5dfec : 0xfff1dc); this.sky.intensity = .5 - .12 * storm; this.scene.environmentIntensity = .55 - .2 * storm; this.lamp.intensity = some ? 1.2 : 0; this.paint();
    }
    paint() { // small lamps, displays, the heater and the selected part
      const e = this.state || {}; for (const q of this.nodes) { const n = q.name; let s = ''; if (n === 'battery_light_bar') s = 'on'; else if (n === 'lamp_shade') s = e.backup > 0 ? 'warm' : ''; else if (/^(router_light|refrigerator_display$)/.test(n)) s = e.backup > 0 ? 'on' : 'dark'; else if (/^(meter_display|smart_meter_light)$/.test(n)) s = e.cut ? 'dark' : 'light'; else if (n === 'wind_box_lamp') s = 'on'; else if (/^heater_/.test(n)) s = e.dump > 1 ? 'hot' : ''; if (this.sel && q.dev === this.sel) s = 'sel'; q.m.material = this.mat(q.mt, s); }
      for (const x of this.mm) x.m.emissive.setHex(this.sel === 'generator' ? 0x4a3c0c : 0); this.dirty = true;
    }
    tags() { const b = document.createElement('div'); b.className = 'tags'; this.host.appendChild(b); this.tag = this.cfg.labels.map(([a, t, dev, minor]) => { if (!this.anchors[a]) throw new Error('no anchor ' + a); const e = document.createElement('button'); e.type = 'button'; e.textContent = t; e.dataset.dev = dev; e.onclick = () => this.select(dev); b.appendChild(e); return { e, a, dev, minor, p: this.anchors[a] }; }); }
    label(dev, t) { const q = this.tag.find(g => g.dev === dev); if (q && q.e.textContent !== t) { q.e.textContent = t; q.w = 0; this.dirty = true; } }
    place() { // labels at their anchors, pushed apart when they overlap
      const W = this.host.clientWidth, H = this.host.clientHeight, v = new T.Vector3(), up = this.name === 'system' ? 14 : 10, A = []; for (const q of this.tag) { if (!q.w) { q.w = q.e.offsetWidth; q.h = q.e.offsetHeight; } v.copy(q.p).project(this.cam); const x = (v.x + 1) / 2 * W, y = (1 - v.y) / 2 * H, ok = v.z < 1 && x > 0 && x < W && y > 0 && y < H && !(q.minor && W < 520 && this.name === 'system'); q.e.style.visibility = ok ? 'visible' : 'hidden'; if (ok) A.push({ q, x: Math.max(4, Math.min(W - q.w - 4, x - q.w / 2)), y: Math.max(4, y - q.h - up) }); }
      A.sort((a, b) => a.y - b.y); for (let i = 1; i < A.length; i++) for (let j = 0; j < i; j++) { const a = A[j], b = A[i]; if (b.x < a.x + a.q.w + 4 && a.x < b.x + b.q.w + 4 && b.y < a.y + a.q.h + 3 && a.y < b.y + b.q.h + 3) { b.y = a.y + a.q.h + 3; j = -1; } } for (const a of A) a.q.e.style.transform = `translate(${a.x.toFixed(1)}px,${Math.min(H - a.q.h - 4, a.y).toFixed(1)}px)`;
    }
    pick() {
      const el = this.r.domElement, ray = new T.Raycaster(); let dn = null; el.addEventListener('pointerdown', e => { dn = [e.clientX, e.clientY]; });
      el.addEventListener('pointerup', e => { if (!dn || Math.hypot(e.clientX - dn[0], e.clientY - dn[1]) > 5) return; const b = el.getBoundingClientRect(); ray.setFromCamera(new T.Vector2((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2), this.cam); this.select(this.hit(ray)); });
      el.addEventListener('keydown', e => { const k = { ArrowLeft: [-.12, 0], ArrowRight: [.12, 0], ArrowUp: [0, -.1], ArrowDown: [0, .1] }[e.key]; if (!k) return; e.preventDefault(); const o = this.cam.position.clone().sub(this.ctl.target), s = new T.Spherical().setFromVector3(o); s.theta += k[0]; s.phi = Math.min(1.53, Math.max(.04, s.phi + k[1])); this.cam.position.copy(this.ctl.target).add(o.setFromSpherical(s)); this.dirty = true; });
    }
    hit(ray) { const by = new Map(this.nodes.map(q => [q.m, q])), seen = o => { for (; o; o = o.parent) if (!o.visible) return false; return true; }, h = ray.intersectObjects([...this.nodes.filter(q => !q.m.material.transparent && seen(q.m)).map(q => q.m), ...this.mparts], false)[0]; return h ? (by.has(h.object) ? by.get(h.object).dev : 'generator') : null; }
    select(dev) { this.sel = dev; this.paint(); for (const q of this.tag) q.e.setAttribute('aria-pressed', q.dev === dev); this.onselect(dev); }
    view(name, now) { // distance at which every object of the view fits into the free area
      this.name = name; this.onview(name); const H = this.host.clientHeight || 600, W = this.host.clientWidth || 800, top = name === 'system' ? Math.min(34, H * .1) : 22, bot = Math.min(58, H * .16), d = VIEW[name].clone().normalize(), rt = new T.Vector3().crossVectors(new T.Vector3(0, 1, 0), d).normalize(), up = new T.Vector3().crossVectors(d, rt), tv = Math.tan(this.cam.fov * D2R / 2), uv = tv * (H - top - bot) / H, uh = tv * W / H * .97, p = new T.Vector3(); let L = -1e9, R = -1e9, U = -1e9, B = -1e9;
      for (const { box: q } of this.sets[name]) for (let c = 0; c < 8; c++) { p.set(c & 1 ? q.max.x : q.min.x, c & 2 ? q.max.y : q.min.y, c & 4 ? q.max.z : q.min.z); const x = p.dot(rt), y = p.dot(up), z = p.dot(d); R = Math.max(R, z + x / uh); L = Math.max(L, z - x / uh); U = Math.max(U, z + y / uv); B = Math.max(B, z - y / uv); }
      const D = Math.max((R + L) / 2, (U + B) / 2), mid = this.sets[name].reduce((b, q) => b.union(q.box), new T.Box3()).getCenter(new T.Vector3()).dot(d), dist = (D - mid) * (name === 'box' ? 1.35 : 1.02), c = new T.Vector3().addScaledVector(rt, uh * (R - L) / 2).addScaledVector(up, uv * (U - B) / 2 + (top - bot) / H * tv * dist).addScaledVector(d, mid), to = c.clone().addScaledVector(d, dist);
      if (now || this.quiet) { this.cam.position.copy(to); this.ctl.target.copy(c); this.anim = null; } else this.anim = { t: 0, p0: this.cam.position.clone(), p1: to, c0: this.ctl.target.clone(), c1: c }; this.dirty = true;
    }
    resize() { const w = this.host.clientWidth, h = this.host.clientHeight; if (!w || !h) return; this.r.setSize(w, h, false); const old = this.cam.aspect; this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); for (const f of Object.values(this.flow || {})) f.line.material.resolution.set(w, h); if (this.ropes) this.ropes.material.resolution.set(w, h); for (const q of this.tag || []) q.w = 0; if (this.sets && Math.abs(old - w / h) > .02) this.view(this.name || 'system', true); this.dirty = true; }
    frame(dt) {
      const cw = this.host.clientWidth, ch = this.host.clientHeight; if (cw !== this.cw || ch !== this.ch) { this.cw = cw; this.ch = ch; this.resize(); }
      const e = this.state || {}, turns = !this.quiet && (e.wind > .2 || Object.values(this.flow).some(f => f.g.visible)); if (this.anim) { const a = this.anim; a.t = Math.min(1, a.t + dt / .7); const k = a.t < .5 ? 4 * a.t ** 3 : 1 - (-2 * a.t + 2) ** 3 / 2; this.cam.position.lerpVectors(a.p0, a.p1, k); this.ctl.target.lerpVectors(a.c0, a.c1, k); if (a.t >= 1) this.anim = null; this.dirty = true; }
      const dy = (e.yaw || 0) - this.yaw, dq = (e.tail || 0) - this.tail, swing = Math.abs(dy) + Math.abs(dq) > .05; if (swing) { const k = this.quiet ? 1 : Math.min(1, dt * 2.2); this.yaw += dy * k; this.tail += dq * k; this.dirty = true; }
      this.ctl.update(dt); if (!this.dirty && !turns) return; if (turns) { this.t += dt; this.wt += dt * (.4 + .3 * e.wind); this.theta += this.sense * (e.rpm || 0) * Math.PI / 30 / SLOW * dt; } if (swing || turns || this.dirty) this.pose(); this.move(); if (swing || (turns && (this.tick = (this.tick || 0) + 1) % 4 === 0)) this.r.shadowMap.needsUpdate = true;
      const p = new T.Vector3(), near = Math.max(.02, this.cam.position.distanceTo(this.ctl.target) * .04); if (Math.abs(near / this.cam.near - 1) > .05) { this.cam.near = near; this.cam.updateProjectionMatrix(); }
      for (const w of this.walls) w.m.visible = p.copy(this.cam.position).sub(w.c).dot(w.out) < 0; this.r.render(this.scene, this.cam); this.place(); this.frames = (this.frames || 0) + 1; this.dirty = false; // a wall between the camera and the room is not drawn
    }
  }
  SystemView.SLOW = SLOW; root.SystemView = SystemView;
})(window);
