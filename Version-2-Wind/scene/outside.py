"""Shots outside for shots.py: field (day), storm, winter. Uses wind_system.blend."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix, noise as N3
import wind_lib as W
from wind_lib import K, A, ease, mix, clamp, HUB, MX, MY
S = bpy.context.scene; O = bpy.data.objects; u = lambda f, p, q: clamp((f - p) / (q - p))
GR = S["mast"][2]
def pose(yaw, spin, fold): O["head"].rotation_euler[2] = math.radians(yaw); O["rotor"].rotation_euler[0] = -math.radians(spin); O["tail"].rotation_euler[2] = -math.radians(fold)
def wind_from(a): O["mast_place"].rotation_euler[2] = math.radians(a)
def free(x, y): return not (-5.6 < x < -1.0 and -1.05 < y < 3.9) and not (-.35 < x < 4.6 and -.2 < y < 3.7) and math.hypot(x - MX, y - MY) > .45 and not (abs(x + 6.) < .1 and y > 5) and (y < 22 or (x * 7.13 + y * 3.77) % 1. > (y - 22) / 26)
class Drops:
    """Rain: thin streaks that fall through a box in front of the camera."""
    def __init__(s, n, center, size, v, length, width, seed=2):
        r = np.random.default_rng(seed); s.p = r.uniform(0, 1, (n, 3)); s.size, s.v = np.array(size, float), np.array(v, float); s.c = np.array(center, float) - s.size / 2; s.L = s.v / np.linalg.norm(s.v) * length * r.uniform(.6, 1.3, (n, 1)); side = np.cross(s.v, np.array(S.camera.matrix_world.to_3x3() @ Vector((0, 0, -1)))); s.w = side / np.linalg.norm(side) * width; s.n = n
        me = s.me = bpy.data.meshes.new("rain"); me.vertices.add(n * 4); me.loops.add(n * 4); me.loops.foreach_set("vertex_index", np.arange(n * 4)); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(n) * 4); m = A.new("Rain", "#c7d3dc", 0, .3); b = A.bsdf(m); K.sockets(b, "Alpha").default_value = .42; K.sockets(b, "Emission Color").default_value = K.srgb("#aebdca"); s.b = b; m.surface_render_method = "BLENDED"; me.materials.append(m); o = O.new("rain", me); S.collection.objects.link(o); o.visible_shadow = False; s.at(0, 1.)
    def at(s, t, share):
        q = s.c + ((s.p + s.v * t / s.size) % 1.) * s.size; near = np.linalg.norm(q + s.L / 2 - np.array(S.camera.matrix_world.translation), axis=1) < 2.4; a, b = q - s.w, q + s.w; V = np.stack([a, b, b + s.L, a + s.L], 1); V[near] = s.c - np.array([0, 0, 500.]); V[int(s.n * share):] = s.c - np.array([0, 0, 500.]); s.me.vertices.foreach_set("co", V.ravel()); s.me.update()
def bolt(p0, p1, seed=4):
    """One lightning: a zigzag line with branches."""
    rng = np.random.default_rng(seed); bm = bmesh.new()
    def line(a, b, w, depth):
        P = [a, b]
        for k in range(6): P = [q for i, (c, d) in enumerate(zip(P, P[1:])) for q in (c, (c + d) / 2 + Vector(rng.normal(0, 1, 3)) * (d - c).length * .13)] + [P[-1]]
        cam = S.camera.matrix_world.translation
        for i, (c, d) in enumerate(zip(P, P[1:])):
            s = (d - c).cross(c - cam).normalized() * w * (1 - .6 * i / len(P)); bm.faces.new([bm.verts.new(q) for q in (c - s, c + s, d + s, d - s)])
            if depth and rng.random() < .10: line(c, c + Vector((rng.normal(0, .5), rng.normal(0, .5), -rng.uniform(.3, .8))) * (p1 - p0).length * .35, w * .45, depth - 1)
    line(p0, p1, .75, 2); me = bpy.data.meshes.new("lightning"); bm.to_mesh(me); bm.free(); m = A.new("Lightning", "#ffffff", 0, 1.); b = A.bsdf(m); K.sockets(b, "Emission Color").default_value = K.srgb("#dfe8ff"); K.sockets(b, "Emission Strength").default_value = 26.; me.materials.append(m); o = O.new("lightning", me); S.collection.objects.link(o); o.visible_shadow = False; return o
def snow_cover():
    """Snow on modules, roof, box and concrete blocks; it lies on every upper face of these parts."""
    m = A.new("Snow", "#f1f4f7", 0, .75); nt, b, k = W.nodes(m); f = A.noise(nt, 9., 6); A.bump(nt, b, f, .35, .02); K.sockets(b, "Subsurface Weight").default_value = 0.
    def heap(name, M, x0, x1, y0, y1, z, h, seed, gap=0.):
        """soft slab on a rectangle in the plane of M; gap: part of the upper edge without snow"""
        nx, ny = max(8, int((x1 - x0) / .035)), max(6, int((y1 - y0) / .035)); bm = bmesh.new(); V = {}
        for i in range(nx + 1):
            for j in range(ny + 1):
                x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny; e = min(x - x0, x1 - x, y - y0, (y1 - y) - gap * (.5 + 1.5 * (N3.noise(Vector((x * 2.2, seed, 0))) + .5))); t = clamp(e / .06); H = h * math.sqrt(max(0., 1 - (1 - t) ** 2)) * (1 + .25 * N3.noise(Vector((x * 3, y * 3, seed)))) if e > 0 else -.004; V[i, j] = bm.verts.new((x, y, z + H))
        [bm.faces.new((V[i, j], V[i + 1, j], V[i + 1, j + 1], V[i, j + 1])) for i in range(nx) for j in range(ny)]; me = A.finish(bm, name, "Snow", 3.); o = O.new(name, me); bpy.data.collections["Site"].objects.link(o); o.matrix_world = M
    bpy.context.view_layer.update()
    for i in range(1, 5): o = O[f"module_{i}_cells"]; B = [Vector(c) for c in o.bound_box]; lo, hi = [min(c[a] for c in B) for a in range(3)], [max(c[a] for c in B) for a in range(3)]; heap(f"snow_module_{i}", o.matrix_world.copy(), lo[0] - .01, hi[0] + .01, lo[1] - .02, hi[1], hi[2] + .002, .055, i * 3.7, .10)
    for n, h in (("roof", .10), ("wind_box_roof", .05), ("yaw_hood", .025), ("wall_left_cut", .04), *[(f"guy_block_{k}", .05) for k in range(1, 5)], ("mast_foundation", .04)):
        o = O.get(n)
        if not o: continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bm.normal_update(); bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.normal.z < .5], context="FACES"); me = bpy.data.meshes.new("snow_" + n); bm.to_mesh(me); bm.free()
        if not len(me.polygons): continue
        me.materials.append(m); q = O.new("snow_" + n, me); bpy.data.collections["Site"].objects.link(q); d = q.modifiers.new("t", "SOLIDIFY"); d.thickness = h; d.offset = 1.; e = q.modifiers.new("b", "BEVEL"); e.width = h * .45; e.segments = 3
    [A.show(o, False) for o in O if o.get("part") == "ballast" or o.name in ("Gravel bed", "wind_conduit") or o.name.startswith("conduit_modules")]; W.snowy(1.)

def setup(shot, n):
    S.frame_set(0); cam = S.camera; keyed = [(O["head"], "rotation_euler"), (O["rotor"], "rotation_euler"), (O["tail"], "rotation_euler"), (cam, "location"), (cam, "rotation_quaternion")]; [A.show(o, True) for o in O if o.get("part") == "lid"]
    if shot == "field":
        W.grass(23000, (-13, 7, -14, 5), 3, free=free); W.grass(9000, (-18, 5, 5, 48), 4, (.10, .20), free, 5); wind_from(-115); W.weather("day"); W.sun(36, -30, 1.05)
        def state(f):
            x = (f - 1) / (n - 1); pose(13 + 2.5 * math.sin(f * .045), 9.5 * f, 0); [setattr(q.outputs[0], "default_value", f * .035) for m in bpy.data.materials if m.node_tree and (q := m.node_tree.nodes.get("time"))]; W.clouds(.0016 * f, .0032 * f + 2.); e = ease(x); W.eye((mix(-5.2, -2.2, e), mix(-24.5, -21.5, e), mix(1.7, 2.5, e)), mix(86.4, 88.6, e), mix(2.9, 2.4, e), 60)
        return state, keyed, 0., 3
    if shot == "winter":
        wind_from(-105); snow_cover(); W.weather("winter"); [setattr(q, "data", bpy.data.meshes["tree_%d" % (int(q.data.name[5]) - 3)]) for q in O if q.get("part") == "tree" and q.data.name[5] in "456"]; W.sun(12, -62, 3.0, (1., .90, .76), 1.0); [A.show(q, False) for q in O if q.get("part") == "tree" and q.location.length < 215 and 100 < math.degrees(math.atan2(q.location.y + 20, q.location.x - 6)) < 165]; W.snowy(1.); [setattr(m.node_tree.nodes["snow"].outputs[0], "default_value", .62) for m in bpy.data.materials if m.name == "Leaves"]
        def state(f):
            x = (f - 1) / (n - 1); pose(13 + 2 * math.sin(f * .04), 9.5 * f, 0); W.clouds(.0012 * f + 8.6, .0024 * f + 3.4); e = ease(x); W.eye((mix(7.2, 5.6, e), mix(-21.5, -19.5, e), mix(1.8, 2.2, e)), mix(119.6, 118.2, e), 2.5, 60)
        return state, keyed, .35, 3
    # storm: wind from the northwest, the camera floats beside the machine
    WA = 149.; wind_from(WA); hub = Vector((MX, MY, GR + HUB)); q = math.radians(WA - 33); C = hub + 6.9 * Vector((math.cos(q), math.sin(q), 0)) + Vector((0, 0, -.15)); W.eye(C, WA - 33 + 180, -3, 30); bpy.context.view_layer.update(); w = math.radians(WA + 180); rain = Drops(2600, C + 5.2 * Vector((math.cos(q + math.pi), math.sin(q + math.pi), 0)), (11, 11, 9), (7.5 * math.cos(w), 7.5 * math.sin(w), -9.), .30, .0016)
    far = lambda az, d, z: C + Vector((d * math.cos(math.radians(az)), d * math.sin(math.radians(az)), z)); B0 = WA - 33 + 180 + 19; L = bolt(far(B0 + 3, 420, 150), far(B0, 420, -6)); A.lights(150., 60.); O["Room light"].data.color = (1., .70, .40); T1, T2 = 68, 138
    # speed in degrees per frame: fast in the wind, slower when turned away, stops with the brake at frame 186 to 225
    sp = [mix(27., 19., ease(u(f, T1, T2))) * (1 - ease(u(f, 186, 226))) for f in range(-5, n + 8)]; cum = np.cumsum(sp); end = cum[-1]; off = 47 - end % 120
    FL = {3: .55, 4: 1., 5: .45, 6: .9, 7: .55, 8: .3, 9: .18, 10: .08}
    def state(f):
        k = ease(u(f, T1, T2)); yaw = 14 + 3 * math.sin(f * .12) * (1 - k) + 70 * k + 4 * math.exp(-((f - T2 - 6) / 10.) ** 2) * k + 1.5 * k * math.sin(f * .05); fold = 104 * ease(u(f, T1 + 2, T2 + 4)) + 2.5 * k * math.sin(f * .05 + 1); pose(yaw, cum[int(f) + 5] + off, fold); calm = ease(u(f, 226, n)); fl = FL.get(f, 0.); W.weather("storm", 1. + .35 * calm + 1.9 * fl, mix(.95, .80, calm)); W.clouds(-.013 * f, .010 * f, .004 * f); W.sun(38, 168, mix(.55, .75, calm) + 1.1 * fl, (.74, .86, 1.), 12.); A.show(L, f in FL and fl > .25); rain.at(f / 30, 1 - .72 * calm); e = ease(f / n); sh = .012 * math.sin(f * .9) * (1 - calm) * .25; p = math.radians(WA - 33 - 4 * e); W.eye(hub + (6.9 - .5 * e) * Vector((math.cos(p), math.sin(p), 0)) + Vector((0, 0, -.15 + sh)), WA - 33 - 4 * e + 180, -3.2, 30, (-.115, 0))
    return state, keyed, .45, 5
