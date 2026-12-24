/* 3D view of the wind generator. Needs THREE (vendor bundle) and the GEO object made by build.py. Millimeters.
   Frames: root (z up, x into the wind) > mast | yaw > head, tail | shaft (z = shaft axis) > coils, rotor */
(function (root) {
  'use strict';
  const T = root.THREE, D2R = Math.PI / 180, SHOWN_MAX = 100 * D2R; // the rotor is drawn at 100 degrees a second at most, so that the eye can follow it
  const LOOK = [ // surface by part, first match wins: color, metal, roughness. The same colors as in the film
    [/^blade_segment_5/, 0xf2560d, 0, .45], [/^blade_segment/, 0xc3c8cb, 0, .45], [/^(generator_cover|hub_dome|yaw_hood|vane_saddle|angle_cap|boom_cap|cable_(grip|foot|grommet)|mast_ring)/, 0x3a4045, 0, .55], [/^(magnet_holder|spar_ring|jack_plate)/, 0x8f979c, 0, .55], [/^stator_carrier/, 0x5b6268, 0, .6],
    [/^stator_resin/, 0xe6dcb4, 0, .25], [/^coil/, 0xc67a42, .75, .38], [/^magnet$/, 0xc6cacb, .85, .28], [/^(rotor_disc|stator_plate)/, 0xb9bec2, .85, .36], [/^wheel_hub/, 0x6d7276, .7, .5], [/^tail_vane/, 0xdfe2e3, .05, .4], [/^(tail_boom|vane_angle)/, 0xd5d9dc, .85, .34], [/^spar_/, 0x25282b, .2, .35],
    [/^blade_pin/, 0xdfe6cf, 0, .5], [/^(rubber|generator_cable)/, 0x26292b, 0, .85], [/^yaw_bush/, 0xd9d28a, 0, .5], [/^(yaw_washer|hinge_bush)/, 0xececea, 0, .5], [/./, 0xa9b0b5, .85, .4]
  ];
  const POLE = { N: new T.Color('#d8483f'), S: new T.Color('#3d7ddb') }, PHASE = { A: new T.Color('#338ced'), B: new T.Color('#e76624'), C: new T.Color('#00a888') };
  const VIEWS = { // what is visible, how far apart, from where (x into the wind, y to the right, z up)
    complete: { show: () => true, dir: [1, -.95, .32] },
    exploded: { show: () => true, explode: 1, dir: [.62, -1, .3] },
    blades: { show: p => /^(blade|spar|hubplate)$/.test(p.kind), fan: 1, dir: [1, -.42, .12] },
    generator: { show: p => /^(magnet|coil|disc|holder|stator|hub|mount)$/.test(p.kind), cut: 0, dir: [.75, -1, .32] },
    magnets: { show: p => /^(magnet|coil)$/.test(p.kind), explode: .42, currents: true, dir: [1, -.8, .3] },
    storm: { show: () => true, storm: true, dir: [.95, -.7, .5] }
  };

  function decode(q, bytes) { // packed mesh of geometry.py -> three.js
    const P = new Uint16Array(bytes, q.p, q.nv * 3), f = new Float32Array(q.nv * 3), g = new T.BufferGeometry(); for (let i = 0; i < f.length; i++) f[i] = q.lo[i % 3] + P[i] * q.sc[i % 3];
    g.setAttribute('position', new T.BufferAttribute(f, 3)); g.setAttribute('normal', new T.BufferAttribute(new Int8Array(bytes, q.n, q.nv * 3), 3, true)); g.setIndex(new T.BufferAttribute(q.wide ? new Uint32Array(bytes, q.i, q.ni) : new Uint16Array(bytes, q.i, q.ni), 1)); g.computeBoundingBox(); return g;
  }
  const look = id => LOOK.find(q => q[0].test(id));

  class Viewer {
    constructor(host, geo, bytes, storm) {
      this.host = host; this.geo = geo; this.storm = storm; this.items = []; this.sel = null; this.theta = .35; this.w = 0; this.cur = [0, 0, 0]; this.run = [0, 0, 0]; this.dirty = true; this.onselect = this.onchange = () => {};
      this.state = { explode: 0, fan: 0, cut: null, covers: true, poles: true, currents: false, clear: false, auto: false, storm: false }; this.yaw = this.tail = 0;
      this.quiet = root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches;
      const r = this.r = new T.WebGLRenderer({ antialias: true, alpha: true }), c = r.domElement; r.setPixelRatio(Math.min(2, root.devicePixelRatio || 1)); r.toneMapping = T.NeutralToneMapping; r.toneMappingExposure = 1.05; r.localClippingEnabled = true;
      c.tabIndex = 0; c.setAttribute('role', 'img'); c.setAttribute('aria-label', '3D model of the wind generator. Drag to turn, pinch or scroll to zoom, click a part for details.'); host.appendChild(c);
      const s = this.scene = new T.Scene(), pm = new T.PMREMGenerator(r); s.environment = pm.fromScene(new T.RoomEnvironment(), .04).texture; s.environmentIntensity = .7; pm.dispose();
      const key = new T.DirectionalLight(0xffffff, 1.7), rim = new T.DirectionalLight(0xbcd2ff, .7); key.position.set(700, 1200, 900); rim.position.set(-900, 400, -700); s.add(key, rim);
      this.cam = new T.PerspectiveCamera(30, 1, 20, 40000); this.ctl = new T.OrbitControls(this.cam, c); Object.assign(this.ctl, { enableDamping: true, dampingFactor: .12, minDistance: 200, maxDistance: 14000, autoRotateSpeed: .9, zoomSpeed: .8 }); this.ctl.addEventListener('change', () => { this.dirty = true; });
      this.cutter = new T.Plane(); this.uPole = { value: 1 }; this.uCut = { value: 0 };
      this.frames(); this.build(bytes); this.arrows(); this.pick(); this.resize(); this.preset('complete', true);
    }
    frames() {
      const G = this.geo, g = () => { const o = new T.Group(); o.matrixAutoUpdate = false; return o; };
      this.root = g(); this.root.matrix.set(1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1);            // z up to y up
      this.group = { mast: g(), head: g(), tail: g(), shaft: g(), rotor: g() }; this.turning = g(); this.root.add(this.group.mast, this.turning); this.turning.add(this.group.head, this.group.tail, this.group.shaft); this.group.shaft.add(this.group.rotor);
      this.group.shaft.matrix.fromArray(G.shaft); this.scene.add(this.root); this.hinge = { p: new T.Vector3(...G.tail.point), a: new T.Vector3(...G.tail.axis).normalize() };
    }
    pose() { // yaw of the head, travel of the tail, turn of the rotor
      const R = new T.Matrix4(), M = this.group.tail.matrix, { p, a } = this.hinge; this.turning.matrix.makeRotationZ(this.yaw * D2R);
      M.makeTranslation(p.x, p.y, p.z).multiply(R.makeRotationAxis(a, -this.tail * D2R)).multiply(R.makeTranslation(-p.x, -p.y, -p.z)); this.group.rotor.matrix.makeRotationZ(this.theta); this.root.updateMatrixWorld(true);
    }
    material(p) {
      const [, c, m, ro] = look(p.id), clear = p.id === 'stator_resin', mag = p.kind === 'magnet', U = this;
      const mt = new T.MeshStandardMaterial({ color: c, metalness: m, roughness: ro, side: T.DoubleSide, transparent: clear, opacity: clear ? .22 : 1, depthWrite: !clear });
      mt.onBeforeCompile = sh => { // cut faces get a flat color; magnets a red north and a blue south half
        sh.uniforms.uPole = U.uPole; sh.uniforms.uCut = U.uCut;
        if (mag) { sh.uniforms.uN = { value: POLE.N }; sh.uniforms.uS = { value: POLE.S }; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float side;attribute float pole;varying float vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = side*pole;'); }
        sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uPole;uniform float uCut;' + (mag ? 'uniform vec3 uN;uniform vec3 uS;varying float vP;' : ''))
          .replace('#include <color_fragment>', '#include <color_fragment>\n' + (mag ? 'if(uPole>.5) diffuseColor.rgb = vP>0. ? uN : uS;' : '')).replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n' + (mag ? 'if(uPole>.5) metalnessFactor=.05;' : ''))
          .replace('#include <opaque_fragment>', 'if(uCut>.5 && !gl_FrontFacing){ outgoingLight = diffuseColor.rgb*.5 + .03; diffuseColor.a = max(diffuseColor.a, .9); }\n#include <opaque_fragment>');
      }; mt.customProgramCacheKey = () => (mag ? 'mag' : 'std'); return mt;
    }
    build(bytes) {
      const cache = {};
      for (const p of this.geo.parts) {
        const q = p.mesh; let g = cache[q.p];
        if (!g) g = cache[q.p] = decode(q, bytes);
        if (p.kind === 'magnet') { // side = +1 on the half that looks at the coils
          const f = g.attributes.position, s = new Float32Array(q.nv), mid = q.lo[2] + q.sc[2] * 65535 / 2; for (let i = 0; i < q.nv; i++) s[i] = f.getZ(i) >= mid ? 1 : -1; g.setAttribute('side', new T.BufferAttribute(s, 1)); g.setAttribute('pole', new T.InstancedBufferAttribute(new Float32Array(p.inst.map(o => o.pole)), 1));
        }
        const it = { p, base: p.inst.map(i => new T.Matrix4().fromArray(i.m)), ex: p.inst.map(i => new T.Vector3(...i.ex)), fan: p.inst.map(i => this.fanOf(p, i)) }, m = it.mesh = new T.InstancedMesh(g, this.material(p), p.inst.length);
        m.frustumCulled = false; m.userData.item = it; if (p.kind === 'coil') p.inst.forEach((_, i) => m.setColorAt(i, new T.Color(1, 1, 1))); this.group[p.group].add(m); this.items.push(it);
      }
      this.coil = this.items.find(i => i.p.kind === 'coil'); this.place();
    }
    fanOf(p, i) { // view "blades": the segments of the first blade slide outward, so that the carbon tubes can be seen
      const k = /^blade_segment_(\d)/.exec(p.id); if (!k || i.blade !== 1) return null; const m = i.m, v = new T.Vector3(m[8], m[9], m[10]); return v.multiplyScalar((+k[1] - 1) * 95 + 60);
    }
    place() {
      const M = new T.Matrix4(), { explode: e, fan } = this.state;
      for (const it of this.items) { it.base.forEach((b, i) => { M.copy(b); const x = it.ex[i], f = it.fan[i]; for (const [k, a] of [[12, 'x'], [13, 'y'], [14, 'z']]) M.elements[k] += x[a] * e + (f ? f[a] * fan : 0); it.mesh.setMatrixAt(i, M); }); it.mesh.instanceMatrix.needsUpdate = true; it.mesh.boundingSphere = null; } this.dirty = true;
    }
    arrows() { // current in the coils: small arrows on both faces, and the arrow of the wind
      const P = this.geo.coil_path, L = [0]; P.forEach((a, i) => { const b = P[(i + 1) % P.length]; L.push(L[i] + Math.hypot(b[0] - a[0], b[1] - a[1])); }); let ar = 0; P.forEach((a, i) => { const b = P[(i + 1) % P.length]; ar += a[0] * b[1] - b[0] * a[1]; });
      this.path = { P, L, len: L[P.length], ccw: Math.sign(ar), mid: [0, 1].map(k => P.reduce((q, p) => q + p[k], 0) / P.length) }; this.perCoil = 8;
      this.tips = new T.InstancedMesh(new T.ConeGeometry(4, 13, 12).rotateZ(-Math.PI / 2), new T.MeshBasicMaterial({ color: 0xffffff }), this.coil.base.length * this.perCoil * 2); this.tips.frustumCulled = false; for (let i = 0; i < this.tips.count; i++) this.tips.setColorAt(i, PHASE.A); this.group.shaft.add(this.tips);
      const g = this.wind = new T.Group(), m = new T.MeshBasicMaterial({ color: 0x8fc0f7 }), sh = new T.Mesh(new T.CylinderGeometry(13, 13, 420, 16).rotateZ(Math.PI / 2), m), hd = new T.Mesh(new T.ConeGeometry(42, 120, 24).rotateZ(Math.PI / 2), m); hd.position.x = -265; g.add(sh, hd); g.position.set(1050, 0, 560); this.root.add(g);
      // coils and magnets as drawn: the flux of the magnets as one wave around the ring
      const n = this.geo.poles / 2, mag = this.items.find(i => i.p.kind === 'magnet'); let re = 0, im = 0; mag.base.forEach((b, k) => { const e = b.elements; if (e[10] < 0) return; const a = Math.atan2(e[13], e[12]), p = mag.p.inst[k].pole; re += p * Math.cos(n * a); im -= p * Math.sin(n * a); }); const l = Math.hypot(re, im); this.flux = { n, re: re / l, im: im / l };
    }
    phases() { // voltage of the three phases for the drawn position, -1..1. Only the basic wave: the real current is less round
      const F = this.flux, out = [0, 0, 0], N = [0, 0, 0], c = this.path.mid; this.coil.p.inst.forEach((o, i) => { const e = this.coil.base[i].elements, a = Math.atan2(e[1] * c[0] + e[5] * c[1] + e[13], e[0] * c[0] + e[4] * c[1] + e[12]), x = F.n * (a - this.theta), k = 'ABC'.indexOf(o.phase); out[k] -= this.geo.sense * (F.re * Math.sin(x) + F.im * Math.cos(x)); N[k]++; }); return out.map((v, k) => v / N[k]);
    }
    currentArrows() {
      const P = this.path, C = this.coil, z = [this.geo.coil_z[0] - 2.5, this.geo.coil_z[1] + 2.5], e = this.state.explode, m = new T.Matrix4(), q = new T.Quaternion(), s = new T.Vector3(), v = new T.Vector3(), ax = new T.Vector3(0, 0, 1), col = new T.Color(), white = new T.Color(1, 1, 1); let k = 0;
      C.p.inst.forEach((o, i) => { const ph = 'ABC'.indexOf(o.phase), I = this.cur[ph], a = Math.min(1, Math.abs(I)), up = C.base[i].elements[10] > 0 ? 1 : -1;
        for (const zz of z) for (let j = 0; j < this.perCoil; j++) { const u = ((j / this.perCoil * P.len + this.run[ph] * up) % P.len + P.len) % P.len; let h = 0; while (P.L[h + 1] < u) h++; const A = P.P[h], B = P.P[(h + 1) % P.P.length], t = (u - P.L[h]) / (P.L[h + 1] - P.L[h]); let an = Math.atan2(B[1] - A[1], B[0] - A[0]); if (I * P.ccw * up < 0) an += Math.PI;
          q.setFromAxisAngle(ax, an); s.setScalar(a < .03 ? .001 : .3 + .8 * a); m.compose(v.set(A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1]), zz), q, s); m.premultiply(C.base[i]); m.elements[12] += C.ex[i].x * e; m.elements[13] += C.ex[i].y * e; m.elements[14] += C.ex[i].z * e; this.tips.setMatrixAt(k, m); this.tips.setColorAt(k++, col.copy(PHASE[o.phase]).lerp(white, .6)); } });
      this.tips.instanceMatrix.needsUpdate = true; this.tips.instanceColor.needsUpdate = true;
    }
    tint() {
      const on = this.state.currents, m = this.coil.mesh, mt = m.material, c = new T.Color(); mt.color.set(on ? 0xffffff : 0xc67a42); mt.metalness = on ? .1 : .75; mt.roughness = on ? .6 : .38;
      this.coil.p.inst.forEach((o, i) => { c.set(1, 1, 1); if (on) c.copy(PHASE[o.phase]).multiplyScalar(.5 + .7 * Math.min(1, Math.abs(this.cur['ABC'.indexOf(o.phase)]))); m.setColorAt(i, c); }); m.instanceColor.needsUpdate = true;
    }
    apply() {
      const s = this.state, on = s.cut !== null, y = new T.Vector3(0, 1, 0), o = new T.Vector3(...this.geo.shaft.slice(12, 15)); // the cut takes away the side of the machine that looks at the camera
      this.cutter.setFromNormalAndCoplanarPoint(y, o.addScaledVector(y, -(s.cut || 0))); this.pose(); this.cutter.applyMatrix4(this.root.matrix); this.uCut.value = on ? 1 : 0;
      for (const it of this.items) { const p = it.p, mt = it.mesh.material, see = s.clear && p.kind === 'blade'; it.mesh.visible = it.on && !(p.kind === 'cover' && !s.covers); mt.clippingPlanes = on ? [this.cutter] : []; mt.emissive.setHex(this.sel === p.id ? 0x7a6414 : 0); if (p.kind === 'blade' && mt.transparent !== see) { mt.transparent = see; mt.opacity = see ? .28 : 1; mt.depthWrite = !see; mt.needsUpdate = true; } it.mesh.renderOrder = mt.transparent ? 5 : 0; }
      this.uPole.value = s.poles ? 1 : 0; this.tips.visible = s.currents && this.w > 0 && this.coil.mesh.visible; this.wind.visible = s.storm || this.name === 'complete'; this.ctl.autoRotate = s.auto; this.tint(); this.dirty = true; this.onchange();
    }
    set(k, v) { this.state[k] = v; if (k === 'explode' || k === 'fan') this.place(); if (k === 'currents' && v) { const st = this.state; st.covers = false; if (!st.explode && st.cut === null) { this.state.explode = .42; this.place(); } } if (k === 'explode' && v > .01 && this.state.storm) { this.state.storm = false; this.goto = [0, 0]; } this.apply(); }
    show(id) { for (const i of this.items) if (i.p.id === id) { i.on = true; if (i.p.kind === 'cover') this.state.covers = true; } this.select(id); }
    select(id) { this.sel = id; this.apply(); }
    preset(name, now) {
      const v = VIEWS[name]; this.name = name; Object.assign(this.state, { explode: v.explode || 0, fan: v.fan || 0, cut: v.cut === undefined ? null : v.cut, covers: true, poles: true, currents: !!v.currents, clear: false, storm: !!v.storm }); for (const i of this.items) i.on = v.show(i.p);
      if (name === 'blades') this.theta = 0; const to = v.storm ? [this.storm.yaw, this.storm.tail] : [0, 0]; if (now || this.quiet) { [this.yaw, this.tail] = to; this.goto = null; } else this.goto = to; this.place(); this.apply(); this.fit(v.dir, now, to);
    }
    fit(dir, now, to) { // smallest distance at which every visible part fits into the free area between the rows of buttons
      const [y0, t0] = [this.yaw, this.tail]; if (to) [this.yaw, this.tail] = to; this.pose();
      const v = new T.Vector3(), m = new T.Matrix4(), d = new T.Vector3(dir[0], dir[2], -dir[1]).normalize(), rt = new T.Vector3().crossVectors(new T.Vector3(0, 1, 0), d).normalize(), up = new T.Vector3().crossVectors(d, rt), H = this.host.clientHeight || 600, W = this.host.clientWidth || 800;
      const top = Math.min(48, H * .1), bot = Math.min(66, H * .17), tv = Math.tan(this.cam.fov * D2R / 2), uv = tv * (H - top - bot) / H, uh = tv * W / H * .95; let L = -1e9, R = -1e9, U = -1e9, B = -1e9, n0 = 1e9, n1 = -1e9; const spin = this.state.fan === 0 && !this.state.storm;
      for (const it of this.items) if (it.on) { const q = it.mesh.geometry.boundingBox, par = it.mesh.parent.matrixWorld; for (let i = 0; i < it.mesh.count; i++) { it.mesh.getMatrixAt(i, m); m.premultiply(par); for (let c = 0; c < 8; c++) { v.set(c & 1 ? q.max.x : q.min.x, c & 2 ? q.max.y : q.min.y, c & 4 ? q.max.z : q.min.z).applyMatrix4(m); if (this.state.cut !== null) { const o = this.cutter.distanceToPoint(v); if (o < 0) v.addScaledVector(this.cutter.normal, -o); } const x = v.dot(rt), y = v.dot(up), z = v.dot(d); R = Math.max(R, z + x / uh); L = Math.max(L, z - x / uh); U = Math.max(U, z + y / uv); B = Math.max(B, z - y / uv); n0 = Math.min(n0, z); n1 = Math.max(n1, z); } } }
      if (spin && this.items.some(i => i.on && i.p.kind === 'blade')) for (let k = 0; k < 24; k++) { const a = k * Math.PI / 12, e = this.state.explode * 1000; v.set(1205 * Math.cos(a), 1205 * Math.sin(a), 60 + e).applyMatrix4(this.group.shaft.matrixWorld); const x = v.dot(rt), y = v.dot(up), z = v.dot(d); R = Math.max(R, z + x / uh); L = Math.max(L, z - x / uh); U = Math.max(U, z + y / uv); B = Math.max(B, z - y / uv); } // room for the whole circle of the blade tips
      if (this.wind.visible) for (const a of [720, 1265]) { v.set(a, 0, 560).applyMatrix4(this.root.matrix); const x = v.dot(rt), y = v.dot(up), z = v.dot(d); R = Math.max(R, z + x / uh); L = Math.max(L, z - x / uh); U = Math.max(U, z + y / uv); B = Math.max(B, z - y / uv); }
      [this.yaw, this.tail] = [y0, t0]; this.pose(); if (R < -1e8) return;
      const near = (n0 + n1) / 2, D = (Math.max((R + L) / 2, (U + B) / 2) - near) * 1.01, c = new T.Vector3().addScaledVector(rt, uh * (R - L) / 2).addScaledVector(up, uv * (U - B) / 2 + (top - bot) / H * tv * D).addScaledVector(d, near), end = c.clone().addScaledVector(d, D); this.last = dir;
      if (now || this.quiet) { this.cam.position.copy(end); this.ctl.target.copy(c); this.anim = null; } else this.anim = { t: 0, p0: this.cam.position.clone(), p1: end, c0: this.ctl.target.clone(), c1: c }; this.dirty = true;
    }
    pick() {
      const ray = new T.Raycaster(), el = this.r.domElement; let dn = null; el.addEventListener('pointerdown', e => { dn = [e.clientX, e.clientY]; });
      el.addEventListener('pointerup', e => { if (!dn || Math.hypot(e.clientX - dn[0], e.clientY - dn[1]) > 5) return; const b = el.getBoundingClientRect(); ray.setFromCamera(new T.Vector2((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2), this.cam); this.onselect(this.hit(ray)); });
      el.addEventListener('keydown', e => { const k = { ArrowLeft: [-.12, 0], ArrowRight: [.12, 0], ArrowUp: [0, -.1], ArrowDown: [0, .1] }[e.key]; if (!k) return; e.preventDefault(); const o = this.cam.position.clone().sub(this.ctl.target), s = new T.Spherical().setFromVector3(o); s.theta += k[0]; s.phi = Math.min(3.1, Math.max(.04, s.phi + k[1])); this.cam.position.copy(this.ctl.target).add(o.setFromSpherical(s)); this.dirty = true; });
    }
    hit(ray) { const h = ray.intersectObjects(this.items.filter(i => i.mesh.visible).map(i => i.mesh), false).filter(x => this.state.cut === null || this.cutter.distanceToPoint(x.point) >= 0), s = h.find(x => !x.object.material.transparent) || h[0]; return s ? s.object.userData.item.p.id : null; }
    resize() { const w = this.host.clientWidth, h = this.host.clientHeight; if (!w || !h) return; this.r.setSize(w, h, false); const old = this.cam.aspect; this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); if (this.last && (Math.abs(old - w / h) > .02 || this.hh !== h)) this.fit(this.last, true, this.goto); this.hh = h; this.dirty = true; }
    frame(dt, w) { // called for every picture. w: speed of the shaft in rad/s
      const cw = this.host.clientWidth, ch = this.host.clientHeight; if (cw !== this.cw || ch !== this.ch) { this.cw = cw; this.ch = ch; this.resize(); }
      if (this.state.storm) w = Math.min(w, this.storm.rpm * Math.PI / 30); const om = Math.min(w, SHOWN_MAX), still = this.state.fan > 0 || this.quiet, moving = om > 1e-3 && !still; if ((w > 0) !== (this.w > 0)) { this.w = w; this.apply(); } this.w = w; this.slow = moving ? w / om : 1; let pose = false;
      if (moving) { this.theta += this.geo.sense * om * dt; pose = true; }
      if (this.goto) { const k = Math.min(1, dt * 3.2), [a, b] = this.goto; this.yaw += (a - this.yaw) * k; this.tail += (b - this.tail) * k; if (Math.abs(a - this.yaw) + Math.abs(b - this.tail) < .1) { [this.yaw, this.tail] = this.goto; this.goto = null; } pose = true; }
      if (this.state.currents) { this.cur = moving ? this.phases() : [0, 0, 0]; for (let i = 0; i < 3; i++) this.run[i] += this.cur[i] * this.path.ccw * 45 * dt; if (moving || this.dirty) { this.currentArrows(); this.tint(); } }
      if (pose) { this.pose(); this.dirty = true; }
      if (this.anim) { const a = this.anim; a.t = Math.min(1, a.t + dt / .7); const k = a.t < .5 ? 4 * a.t ** 3 : 1 - (-2 * a.t + 2) ** 3 / 2; this.cam.position.lerpVectors(a.p0, a.p1, k); this.ctl.target.lerpVectors(a.c0, a.c1, k); if (a.t >= 1) this.anim = null; this.dirty = true; }
      this.ctl.update(dt); if (this.dirty || this.state.auto) { this.r.render(this.scene, this.cam); this.frames_ = (this.frames_ || 0) + 1; this.dirty = false; }
    }
  }
  Object.assign(Viewer, { decode, look }); root.Viewer = Viewer;
})(window);
