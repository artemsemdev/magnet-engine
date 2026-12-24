/* 3D view of the magnet generator. Needs THREE (vendor bundle) and the GEO object made by build.py. Model frame: z = shaft axis, millimeters. */
(function (root) {
  'use strict';
  const T = root.THREE, D2R = Math.PI / 180, DISPLAY_MAX = 80 * D2R; // the rotor is drawn at 80 deg/s at most, so that the eye can follow it
  const LOOK = { // surface by material text, first match wins
    magnet: [0xc6cacb, .85, .28], copper: [0xc67a42, .75, .38], rubber: [0x3b4043, 0, .95], polycarb: [0xbfd4dc, 0, .1], plywood: [0xb08d62, 0, .8], petg: [0x8fa09a, 0, .7], asa: [0x7f8a90, 0, .72], mixed: [0x46534c, .1, .6], tpu: [0x50585c, 0, .9], epoxy: [0x8a8f7a, 0, .5],
    brass: [0xc8a95a, .8, .35], alum: [0xc3c8ca, .8, .4], steel: [0xaeb6ba, .85, .36], stainless: [0xbfc6c9, .85, .32], iron: [0x7c8387, .7, .5], glass: [0xbfd4dc, 0, .1], other: [0x7b8386, .1, .6]
  };
  const lookFor = p => { const s = (p.category === 'magnet' ? 'magnet ' : '') + (p.category === 'coil' ? 'copper ' : '') + p.material.toLowerCase(); for (const k in LOOK) if (s.includes(k) || (k === 'magnet' && s.includes('ndfeb'))) return LOOK[k]; return LOOK.other; };
  const TINT = { rotor: 0x4b5357, stator: 0x6d777b, housing: 0x9aa4a8, electronics: 0x87918f }; // printed plastic: one gray per function
  const POLE = { N: new T.Color('#d8483f'), S: new T.Color('#3d7ddb') }, PHASE = { A: new T.Color('#338ced'), B: new T.Color('#e76624'), C: new T.Color('#00a888') };

  class Viewer {
    constructor(host, geo, field, bytes) {
      this.host = host; this.geo = geo; this.field = field; this.state = { housing: true, explode: 0, poles: true, field: false, currents: false, direction: false, auto: false, axis: 'off', cut: 0 }; this.vis = {}; this.sel = null; this.theta = 0; this.flow = 0; this.cur = [0, 0, 0]; this.dirty = true; this.w = 0; this.onselect = () => {}; this.onchange = () => {};
      this.quiet = root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches;
      const r = this.r = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: false }); r.setPixelRatio(Math.min(2, root.devicePixelRatio || 1)); r.toneMapping = T.NeutralToneMapping; r.toneMappingExposure = 1.05; r.localClippingEnabled = true; r.domElement.className = 'gl'; r.domElement.tabIndex = 0; r.domElement.setAttribute('role', 'img'); r.domElement.setAttribute('aria-label', '3D model of the magnet generator. Drag to turn, pinch or scroll to zoom, click a part for details.'); host.appendChild(r.domElement);
      const s = this.scene = new T.Scene(), pm = new T.PMREMGenerator(r); s.environment = pm.fromScene(new T.RoomEnvironment(), .04).texture; s.environmentIntensity = .75; pm.dispose();
      const key = new T.DirectionalLight(0xffffff, 1.5); key.position.set(300, 600, 500); s.add(key); const rim = new T.DirectionalLight(0xbcd2ff, .7); rim.position.set(-500, 200, -400); s.add(rim);
      this.cam = new T.PerspectiveCamera(32, 1, 5, 12000); this.ctl = new T.OrbitControls(this.cam, r.domElement); Object.assign(this.ctl, { enableDamping: true, dampingFactor: .12, minDistance: 90, maxDistance: 4000, autoRotateSpeed: .9, zoomSpeed: .8 }); this.ctl.addEventListener('change', () => { this.dirty = true; });
      this.root = new T.Group(); this.fixed = new T.Group(); this.rotor = new T.Group(); this.root.add(this.fixed, this.rotor); s.add(this.root);
      this.plane = new T.Plane(new T.Vector3(-1, 0, 0), 0); this.items = []; this.uPole = { value: 1 }; this.uCut = { value: 0 };
      this.build(bytes); this.overlays(); this.pick(); this.orient(); this.resize(); this.preset('assembled', true);
    }
    material(p) {
      let [c, m, ro] = lookFor(p); if (/asa/i.test(p.material) && TINT[p.category]) c = TINT[p.category]; const clear = /polycarb|glass/i.test(p.material), mt = new T.MeshStandardMaterial({ color: c, metalness: m, roughness: ro, side: T.DoubleSide, transparent: clear, opacity: clear ? .25 : 1 }); mt.userData = { base: mt.opacity, clear: mt.opacity < 1 }; if (mt.opacity < 1) mt.depthWrite = false;
      const mag = p.category === 'magnet', U = this;
      mt.onBeforeCompile = sh => { // cut faces are filled with a flat color; magnets get a red north and a blue south half
        sh.uniforms.uPole = U.uPole; sh.uniforms.uCut = U.uCut;
        if (mag) { sh.uniforms.uN = { value: POLE.N }; sh.uniforms.uS = { value: POLE.S }; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float side;attribute float pole;varying float vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = side*pole;'); }
        sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uPole;uniform float uCut;' + (mag ? 'uniform vec3 uN;uniform vec3 uS;varying float vP;' : '')).replace('#include <color_fragment>', '#include <color_fragment>\n' + (mag ? 'if(uPole>.5) diffuseColor.rgb = vP>0. ? uN : uS;' : ''))
          .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n' + (mag ? 'if(uPole>.5) metalnessFactor=.05;' : '')).replace('#include <opaque_fragment>', 'if(uCut>.5 && !gl_FrontFacing){ outgoingLight = diffuseColor.rgb*.5 + .03; diffuseColor.a = max(diffuseColor.a, .9); }\n#include <opaque_fragment>');
      }; mt.customProgramCacheKey = () => (mag ? 'mag' : 'std'); return mt;
    }
    build(bytes) {
      const cache = {};
      for (const p of this.geo.parts) {
        const first = cache[p.mesh.p], own = first && p.category === 'magnet', shared = own ? null : first, g = shared || new T.BufferGeometry(), /* magnets carry their own pole data, so they never share a geometry */ q = p.mesh, P = new Uint16Array(bytes, q.p, q.nv * 3), f = new Float32Array(shared ? 0 : q.nv * 3); for (let i = 0; i < f.length; i++) f[i] = q.lo[i % 3] + P[i] * q.sc[i % 3];
        if (!shared) { cache[q.p] = g; g.setAttribute('position', new T.BufferAttribute(f, 3)); g.setAttribute('normal', new T.BufferAttribute(new Int8Array(bytes, q.n, q.nv * 3), 3, true)); g.setIndex(new T.BufferAttribute(q.wide ? new Uint32Array(bytes, q.i, q.ni) : new Uint16Array(bytes, q.i, q.ni), 1)); }
        const n = p.inst.length, mt = this.material(p), it = { p, base: p.inst.map(i => new T.Matrix4().fromArray(i.m)), ex: p.inst.map(i => new T.Vector3(...i.ex)) };
        if (p.category === 'magnet') { // side: +1 on the half of the magnet that points along its own axis
          const s = new Float32Array(q.nv), ax = 2, mid = q.lo[ax] + q.sc[ax] * 65535 / 2; for (let i = 0; i < q.nv; i++) s[i] = f[i * 3 + ax] >= mid ? 1 : -1; g.setAttribute('side', new T.BufferAttribute(s, 1));
          g.setAttribute('pole', new T.InstancedBufferAttribute(new Float32Array(p.inst.map((o, k) => { const e = it.base[k].elements; return (o.pole || 1) * Math.sign(e[ax * 4 + 2] || 1); })), 1)); // pole = +1: north faces +z of the machine
        }
        const m = it.mesh = new T.InstancedMesh(g, mt, n); m.frustumCulled = false; m.userData.id = p.id; if (p.category === 'coil') for (let i = 0; i < n; i++) m.setColorAt(i, new T.Color(1, 1, 1)); (p.spin ? this.rotor : this.fixed).add(m); this.items.push(it); this.vis[p.id] = true;
      }
      this.place();
    }
    place() { // instance matrices from base placement plus exploded offset
      const M = new T.Matrix4(), e = this.state.explode;
      for (const it of this.items) { it.base.forEach((b, i) => { M.copy(b); const x = it.ex[i]; M.elements[12] += x.x * e; M.elements[13] += x.y * e; M.elements[14] += x.z * e; it.mesh.setMatrixAt(i, M); }); it.mesh.instanceMatrix.needsUpdate = true; it.mesh.boundingSphere = null; } this.dirty = true;
    }
    has(id) { return this.items.find(i => i.p.id === id); }
    overlays() {
      const F = this.field, G = this.geo;
      // field lines, repeated around the ring; the south poles get the same traces with the direction reversed
      const pos = [], col = [], tip = [], c0 = new T.Color('#2a5f78'), c1 = new T.Color('#d9f3ff'), c = new T.Color(), pitch = 2 * Math.PI / F.poles, rot = (x, y, a) => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)];
      for (let k = 0; k < F.poles; k++) for (const [li, l] of F.lines.entries()) { const n = l.b.length, a = k * pitch, q = i => { const [x, y] = rot(l.p[3 * i], l.p[3 * i + 1], a); return [x, y, l.p[3 * i + 2]]; };
        for (let i = 0; i < n - 1; i++) { pos.push(...q(i), ...q(i + 1)); for (const b of [l.b[i], l.b[i + 1]]) { c.copy(c0).lerp(c1, Math.min(1, b / F.bmax)); col.push(c.r, c.g, c.b); } }
        if (li % 4 === 0) { const i = Math.floor(n * .5), A = q(i), B = q(Math.min(n - 1, i + 1)), s = k % 2 ? -1 : 1; tip.push([A, [s * (B[0] - A[0]), s * (B[1] - A[1]), s * (B[2] - A[2])]]); } }
      const lg = new T.LineSegmentsGeometry(); lg.setPositions(pos); lg.setColors(col); this.fieldLines = new T.LineSegments2(lg, new T.LineMaterial({ linewidth: 1.6, vertexColors: true, transparent: true, opacity: .85 })); this.fieldLines.frustumCulled = false;
      const steel = []; for (let k = 0; k < F.poles; k++) for (const z of [1, -1]) for (const dr of [-6, 0, 6]) { const N = 8; for (let i = 0; i < N; i++) { const z0 = z * (F.steel_z + F.steel_t / 2), at = j => { const u = j / N, a = (k + u) * pitch, r = F.r + dr; return [r * Math.cos(a), r * Math.sin(a), z0]; }; steel.push(...at(i), ...at(i + 1)); } }
      const sg = new T.BufferGeometry(); sg.setAttribute('position', new T.Float32BufferAttribute(steel, 3)); this.steelLines = new T.LineSegments(sg, new T.LineBasicMaterial({ color: 0x6f8791, transparent: true, opacity: .55 }));
      const cone = new T.ConeGeometry(1, 3.6, 10).rotateX(Math.PI / 2), up = new T.Vector3(0, 0, 1), v = new T.Vector3(), Q = new T.Quaternion(), one = new T.Vector3(1, 1, 1), m4 = new T.Matrix4(); this.fieldTips = new T.InstancedMesh(cone, new T.MeshBasicMaterial({ color: 0xd9f3ff }), tip.length); this.fieldTips.frustumCulled = false;
      tip.forEach(([a, d], i) => { v.set(...d).normalize(); Q.setFromUnitVectors(up, v); this.fieldTips.setMatrixAt(i, m4.compose(new T.Vector3(...a), Q, one)); }); this.fieldGroup = new T.Group(); this.fieldGroup.add(this.fieldLines, this.steelLines, this.fieldTips); this.rotor.add(this.fieldGroup);
      // coil current arrows on both faces of every coil
      const pth = G.coil_path, L = [0]; for (let i = 0; i < pth.length; i++) { const a = pth[i], b = pth[(i + 1) % pth.length]; L.push(L[i] + Math.hypot(b[0] - a[0], b[1] - a[1])); } this.path = { pts: pth, L, len: L[L.length - 1] };
      let ar = 0; for (let i = 0; i < pth.length; i++) { const a = pth[i], b = pth[(i + 1) % pth.length]; ar += a[0] * b[1] - b[0] * a[1]; } this.path.ccw = ar > 0 ? 1 : -1; this.path.mid = [0, 1].map(k => pth.reduce((q, p) => q + p[k], 0) / pth.length);
      const co = this.items.find(i => i.p.category === 'coil'); this.coil = co; this.perCoil = 7; this.arrows = new T.InstancedMesh(new T.ConeGeometry(3, 9, 12).rotateZ(-Math.PI / 2), new T.MeshBasicMaterial({ color: 0xffffff }), co ? co.p.inst.length * this.perCoil * 2 : 1); this.arrows.frustumCulled = false; if (co) for (let i = 0; i < this.arrows.count; i++) this.arrows.setColorAt(i, PHASE.A); this.fixed.add(this.arrows);
      // rotation direction: arc with arrow head around the upper bearing
      const dg = new T.Group(), dm = new T.MeshBasicMaterial({ color: 0xf0f2ee }), arc = new T.Mesh(new T.TorusGeometry(74, 1.8, 10, 90, 1.5 * Math.PI), dm), hd = new T.Mesh(new T.ConeGeometry(6.5, 18, 20), dm); hd.position.set(0, -74, 0); hd.rotation.z = -Math.PI / 2; dg.add(arc, hd); this.dir = new T.Group(); this.dir.add(dg); this.fixed.add(this.dir);
    }
    pick() {
      const ray = new T.Raycaster(), el = this.r.domElement; let dn = null; el.addEventListener('pointerdown', e => { dn = [e.clientX, e.clientY]; });
      el.addEventListener('pointerup', e => { if (!dn || Math.hypot(e.clientX - dn[0], e.clientY - dn[1]) > 5) return; const b = el.getBoundingClientRect(), x = (e.clientX - b.left) / b.width * 2 - 1, y = 1 - (e.clientY - b.top) / b.height * 2; ray.setFromCamera(new T.Vector2(x, y), this.cam); this.onselect(this.hit(ray)); });
      el.addEventListener('keydown', e => { const k = { ArrowLeft: [-.12, 0], ArrowRight: [.12, 0], ArrowUp: [0, -.1], ArrowDown: [0, .1] }[e.key]; if (k) { e.preventDefault(); this.orbit(...k); } });
    }
    hit(ray) { const w = this.plane, hs = ray.intersectObjects(this.items.filter(i => i.mesh.visible).map(i => i.mesh), false).filter(h => this.state.axis === 'off' || w.distanceToPoint(h.point) >= 0); const solid = hs.find(h => !h.object.material.transparent) || hs[0]; return solid ? solid.object.userData.id : null; }
    orbit(da, dp) { const o = this.cam.position.clone().sub(this.ctl.target), s = new T.Spherical().setFromVector3(o); s.theta += da; s.phi = Math.min(3.1, Math.max(.04, s.phi + dp)); this.cam.position.copy(this.ctl.target).add(o.setFromSpherical(s)); this.dirty = true; }
    orient() { this.root.matrixAutoUpdate = false; this.root.matrix.fromArray(this.geo.m); this.root.updateMatrixWorld(true); this.setCut(); }
    setCut() { // section plane: removes the side its direction points to. s.cut: distance from the shaft axis or stator mid plane in mm
      const s = this.state, on = s.axis !== 'off', n = new T.Vector3(...this.geo.cut[on ? s.axis : 'x']); this.plane.setFromNormalAndCoplanarPoint(n.clone().negate(), n.clone().multiplyScalar(s.cut)); this.plane.applyMatrix4(this.root.matrix); this.uCut.value = on ? 1 : 0; const pl = on ? [this.plane] : []; for (const i of this.items) i.mesh.material.clippingPlanes = pl;
      this.dirty = true; }
    apply() {
      const s = this.state; for (const it of this.items) { const p = it.p, mt = it.mesh.material; it.mesh.visible = this.vis[p.id] && !(p.category === 'housing' && !s.housing) && !(s.field && s.axis === 'off' && (p.base === 'disc_steel' || p.base === 'stator_carrier')); /* these would hide the field lines */ mt.emissive.setHex(this.sel && this.sel === p.base ? 0x6a5a1a : 0); it.mesh.renderOrder = mt.userData.clear ? 5 : 0; }
      this.uPole.value = s.poles ? 1 : 0; this.fieldGroup.visible = s.field && this.items.some(i => i.p.category === 'magnet' && i.mesh.visible); this.arrows.visible = s.currents && this.w > 0 && this.coil.mesh.visible; this.dir.visible = s.direction && this.w > 0; this.ctl.autoRotate = s.auto; this.dir.position.z = 62 + 120 * s.explode; this.dir.scale.y = this.sense; this.tint(); this.setCut(); this.dirty = true; this.onchange();
    }
    set(k, v) { const s = this.state; s[k] = v; if (k === 'field' && v && s.explode > .01) { s.explode = 0; this.place(); } if ((k === 'field' || k === 'currents') && v) s.housing = false; /* both lie inside */ if (k === 'explode' && v > .01) s.field = false; /* the field lines are computed for the closed machine */ if (k === 'explode') this.place(); this.apply(); }
    show(base) { for (const i of this.items) if (i.p.base === base) { this.vis[i.p.id] = true; if (i.p.category === 'housing') this.state.housing = true; } this.select(base); }
    select(base) { this.sel = base; this.apply(); }
    preset(name, now) {
      const s = this.state, core = ['rotor', 'magnet', 'coil', 'stator']; Object.assign(s, { housing: true, axis: 'off', cut: 0, field: false, currents: false, direction: false, poles: true }); let ex = 0, dir = [.75, .5, 1], pad = 1.04, f = () => true;
      if (name === 'core') { f = p => !p.drive && (core.includes(p.category) || p.id === 'shaft'); ex = .75; dir = [.8, .5, 1]; }
      else if (name === 'section') { s.axis = 'x'; dir = [1, .25, .35]; }
      else if (name === 'exploded') { ex = 1; dir = [1, .3, .8]; }
      else if (name === 'stator') { f = p => p.category === 'coil' || p.category === 'stator'; s.currents = true; dir = [.35, 1.1, .75]; }
      else if (name === 'magnets') { f = p => p.category === 'magnet'; s.field = true; dir = [.5, .5, 1]; }
      else if (name === 'water') { f = p => p.drive && p.category !== 'housing' || p.id === 'shaft'; dir = [.7, -.35, 1]; }
      for (const i of this.items) this.vis[i.p.id] = f(i.p); this.name = name; s.explode = ex; this.orient(); this.place(); this.apply(); this.fit(dir, pad, now);
    }
    fit(dir, pad = 1.04, now) { // smallest distance at which every visible part fits into the free area between the overlay rows
      const v = new T.Vector3(), m = new T.Matrix4(), d = new T.Vector3(...dir).normalize(), rt = new T.Vector3().crossVectors(new T.Vector3(0, 1, 0), d).normalize(), up = new T.Vector3().crossVectors(d, rt), H = this.host.clientHeight || 600, W = this.host.clientWidth || 800, [t0, b0] = this.margin || [56, 100];
      const top = Math.min(t0, H * .16), bot = Math.min(b0, H * .24), tv = Math.tan(this.cam.fov * D2R / 2), uv = tv * (H - top - bot) / H, uh = tv * W / H * .96; let L = -1e9, R = -1e9, U = -1e9, B = -1e9; this.root.updateMatrixWorld(true);
      for (const it of this.items) if (it.mesh.visible) { const g = it.mesh.geometry; if (!g.boundingBox) g.computeBoundingBox(); const q = g.boundingBox; for (let i = 0; i < it.mesh.count; i++) { it.mesh.getMatrixAt(i, m); m.premultiply(this.root.matrix); for (let c = 0; c < 8; c++) { v.set(c & 1 ? q.max.x : q.min.x, c & 2 ? q.max.y : q.min.y, c & 4 ? q.max.z : q.min.z).applyMatrix4(m); if (this.state.axis !== 'off') { const o = this.plane.distanceToPoint(v); if (o < 0) v.addScaledVector(this.plane.normal, -o); } const x = v.dot(rt), y = v.dot(up), z = v.dot(d); R = Math.max(R, z + x / uh); L = Math.max(L, z - x / uh); U = Math.max(U, z + y / uv); B = Math.max(B, z - y / uv); } } }
      if (R < -1e8) return; const cx = uh * (R - L) / 2, cy = uv * (U - B) / 2, dist = Math.max((R + L) / 2, (U + B) / 2), near = v.set(0, 0, 0).applyMatrix4(this.root.matrix).dot(d), D = (dist - near) * pad, shift = (top - bot) / H * tv * D; // the free area is not centered: move the target
      const c = new T.Vector3().addScaledVector(rt, cx).addScaledVector(up, cy + shift).addScaledVector(d, near), to = c.clone().addScaledVector(d, D); this.view = [dir, pad]; if (now || this.quiet) { this.cam.position.copy(to); this.ctl.target.copy(c); this.anim = null; } else this.anim = { t: 0, p0: this.cam.position.clone(), p1: to, c0: this.ctl.target.clone(), c1: c }; this.dirty = true;
    }
    resize() { const w = this.host.clientWidth, h = this.host.clientHeight; if (!w || !h) return; this.r.setSize(w, h, false); const old = this.cam.aspect; this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); this.fieldLines && this.fieldLines.material.resolution.set(w, h); if (this.view && (Math.abs(old - w / h) > .02 || this.hh !== h)) this.fit(this.view[0], this.view[1], true); this.hh = h; this.dirty = true; }
    tint() { const on = this.state.currents; if (!this.coil) return; const cm = this.coil.mesh.material; if (cm.userData.on !== on) { cm.userData.on = on; cm.color.set(on ? 0xffffff : LOOK.copper[0]); cm.metalness = on ? .1 : LOOK.copper[1]; cm.roughness = on ? .6 : LOOK.copper[2]; } const c = new T.Color(), m = this.coil.mesh; this.coil.p.inst.forEach((o, i) => { const a = Math.min(1, Math.abs(this.cur['ABC'.indexOf(o.phase)])); c.set(1, 1, 1); if (on) c.copy(PHASE[o.phase]).multiplyScalar(.55 + .75 * a); m.setColorAt(i, c); }); m.instanceColor.needsUpdate = true; }
    arrowsAt() {
      const P = this.path, m = new T.Matrix4(), z = this.geo.coil_top + 2.2, zm = this.geo.coil_mid, e = this.state.explode, N = this.perCoil, C = this.coil, s = new T.Vector3(), q = new T.Quaternion(), ax = new T.Vector3(0, 0, 1), v = new T.Vector3(); let k = 0; const col = new T.Color();
      C.p.inst.forEach((o, i) => { const ph = 'ABC'.indexOf(o.phase), cur = this.cur[ph], a = Math.min(1, Math.abs(cur)), off = this.arrowPos[ph];
        for (const side of [1, -1]) for (let j = 0; j < N; j++) { let u = ((j / N * P.len + off) % P.len + P.len) % P.len, h = 0; while (P.L[h + 1] < u) h++; const A = P.pts[h], B = P.pts[(h + 1) % P.pts.length], t = (u - P.L[h]) / (P.L[h + 1] - P.L[h]); let an = Math.atan2(B[1] - A[1], B[0] - A[0]); if (cur * P.ccw < 0) an += Math.PI; q.setFromAxisAngle(ax, an); s.setScalar(.25 + .75 * a); if (a < .03) s.setScalar(.001); m.compose(v.set(A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1]), zm + side * z), q, s); m.premultiply(C.base[i]); m.elements[12] += C.ex[i].x * e; m.elements[13] += C.ex[i].y * e; m.elements[14] += C.ex[i].z * e; this.arrows.setMatrixAt(k, m); this.arrows.setColorAt(k, col.copy(PHASE[o.phase]).lerp(new T.Color(1, 1, 1), .55)); k++; } });
      this.arrows.instanceMatrix.needsUpdate = true; this.arrows.instanceColor.needsUpdate = true;
    }
    get sense() { return this.geo.sense; }
    fluxPhasor() { // the magnets as drawn: sum of pole x e^(-i n angle); n pole pairs. The flux through a coil at angle a is Re(F e^(i n (a - theta)))
      const n = this.field.poles / 2, m = this.items.find(i => i.p.category === 'magnet'), F = [0, 0]; m.base.forEach((b, k) => { const e = b.elements, a = Math.atan2(e[13], e[12]), p = m.p.inst[k].pole; F[0] += p * Math.cos(n * a); F[1] -= p * Math.sin(n * a); }); const l = Math.hypot(...F); return this.F = { n, re: F[0] / l, im: F[1] / l };
    }
    phases() { // voltage of the three phases from the drawn magnets and coils, -1..1, positive = counterclockwise seen from above. Only the basic wave: the real current is less round
      const F = this.F || this.fluxPhasor(), out = [0, 0, 0], N = [0, 0, 0]; this.coil.p.inst.forEach((o, i) => { const e = this.coil.base[i].elements, c = this.path.mid, a = Math.atan2(e[1] * c[0] + e[5] * c[1] + e[13], e[0] * c[0] + e[4] * c[1] + e[12]), x = F.n * (a - this.theta), k = 'ABC'.indexOf(o.phase); out[k] -= this.sense * (F.re * Math.sin(x) + F.im * Math.cos(x)); N[k]++; }); return out.map((v, k) => v / N[k]);
    }
    // called every animation frame. w: speed of the shaft in rad/s
    frame(dt, w) {
      const cw = this.host.clientWidth, ch = this.host.clientHeight; if (cw !== this.cw || ch !== this.ch) { this.cw = cw; this.ch = ch; this.resize(); } // no ResizeObserver: WebKit reports an error with it
      const om = Math.min(w, DISPLAY_MAX), moving = om > 1e-3; if ((w > 0) !== (this.w > 0)) { this.w = w; this.apply(); } this.w = w; this.slow = moving ? w / om : 1; if (moving) { this.theta = (this.theta + this.sense * om * dt) % (2 * Math.PI * 1100); this.rotor.rotation.z = this.theta; }
      if (this.state.currents) { this.arrowPos = this.arrowPos || [0, 0, 0]; const c = moving ? this.phases() : [0, 0, 0]; this.cur = c; for (let i = 0; i < 3; i++) this.arrowPos[i] += c[i] * this.path.ccw * 34 * dt; if (moving || this.dirty) { this.arrowsAt(); this.tint(); } }
      if (this.anim) { const a = this.anim; a.t = Math.min(1, a.t + dt / .7); const k = a.t < .5 ? 4 * a.t ** 3 : 1 - (-2 * a.t + 2) ** 3 / 2; this.cam.position.lerpVectors(a.p0, a.p1, k); this.ctl.target.lerpVectors(a.c0, a.c1, k); if (a.t >= 1) this.anim = null; this.dirty = true; }
      this.ctl.update(dt); if (this.dirty || moving || this.state.auto) { this.r.render(this.scene, this.cam); this.frames = (this.frames || 0) + 1; this.dirty = false; }
    }
  }
  root.Viewer = Viewer;
})(window);
