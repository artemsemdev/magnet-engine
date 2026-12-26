"""Every part of the test rig: three wheels with their nozzles, the shaft, the magnetic brake. Sizes stand at the top; change them here and run build_rig.py.
A  copy of the published printed cross-flow wheel (Jurnal Polimesin 22-6, 2024). Nozzle outline traced from its figure 3, about 0.5 mm accurate; the width of its inlet cone is not published, a straight widening is assumed
B  the same wheel diameter with a thick water sheet wrapped 90 degrees around it (innovations/crossflow_nozzle.md)
C  Turgo wheel with one round jet (innovations/turgo.md), 30 mm in place of 32 mm so that it fits the printer
Nothing has been printed or tested."""
from riglib import *

# ------------------------------------------------------------ sizes
D_SH = 12.; BORE = 12.15; BOARD = 18.; ZJ = 75.                                 # shaft; hole for it; plywood; middle of the water of A and B in front of the board
BR_OD, BR_W, SEAT = 28., 8., 28.1                                               # ball bearing 6001-2RS
EARS = [(-75, 5), (-75, -55), (75, -55), (75, 5)]                               # M6 rods that carry the housings of A and B
A = dict(R1=50., R2=32.5, b1=30., b2=90., N=18, t=3., tip=1.2, W=80., back=5., front=6., side=1., gap=1., cheek=6., wall=5.)
B = dict(R1=50., R2=34., b1=33., b2=90., N=24, t=1.5, tip=.9, W=25., back=4., front=6., side=1., gap=.5, cheek=6., wall=8., S=22.5, lip=1.)
C = dict(d=30., R=90., N=11, al=20., b=57., b2=12., x0=.5, t=3.5, edge=1.2, H=50., h=48., rear=72., free=61., ring=3.5)
C["b1"] = deg(math.atan2(sin(C["al"]), cos(C["al"]) - C["x0"])); C["rho"] = C["h"] / (cos(C["b1"]) + cos(C["b2"])); C["front"] = C["rear"] + 49.   # entry angle and radius of the blade; plane where the water enters
PIPE_OD, PIPE_IN, TAP_Z, INLET = 75., 69., 73., 82.                             # drain pipe DN 75; bore of our nozzles at the pressure tap; place of the tap; end of the straight part
DISC_R, DISC_T, LEVER = 100., 4., 110.                                          # brake disc; distance from the shaft to the scale
MAG_D, MAG_H, MAG_R, MAG_N, FLOOR, AIR, PITCH = 25., 7., 80., 6, 1.4, 2., 27.    # magnets of version 1: radius of their circle, number per side, plastic in front of them, air to the disc, spacing
W_COL, W_ARM, CAL_T = 101., 112., 18.                                           # places on the shaft, measured backward from the back of the board; thickness of a magnet holder
W_CAL = W_ARM + 14; W_DISC = W_CAL + CAL_T + AIR; W_OUT = W_DISC + DISC_T + AIR; L_SHAFT, SHAFT_REAR = 360., 188.
BEHIND = lambda w: T(z=-BOARD - w) * RX(180)                                    # the z axis of the part points backward, its z = 0 lies at w; its y axis points down

# ------------------------------------------------------------ shared shapes
def clamp(z0, L, screws, slit_from=None):
    """Clamping hub for the shaft: returns (body, cutters). M5 screws across a slit, nut trap on one side."""
    body = cyl(15, z0, z0 + L).fuse(box(0, 26, -11, 11, z0, z0 + L)); c = [box(4, 27, -.8, .8, z0 if slit_from is None else slit_from, z0 + L + 1)]
    for z in screws: c += [rod(2.75, (19.5, -12, z), (0, 1, 0), 24), prism_y([(19.5 + 4.1 / math.cos(math.pi / 6) * sin(60 * i), z + 4.1 / math.cos(math.pi / 6) * cos(60 * i)) for i in range(6)], -12, -6.5)]
    return body, c
def blade_pts(g, n=16):
    """Outline of one cross-flow blade at the top of a wheel that turns counterclockwise: circular arc from the rim to the inner edge, thin at the rim, round inside."""
    R1, R2 = g["R1"], g["R2"]; rb = (R1 ** 2 - R2 ** 2) / (2 * (R1 * cos(g["b1"]) - R2 * cos(g["b2"]))); cx, cy = rb * sin(g["b1"]), R1 - rb * cos(g["b1"]); a0 = math.atan2(R1 - cy, -cx); lo, hi = a0, a0 + 2.2
    for _ in range(60): m = (lo + hi) / 2; lo, hi = (m, hi) if math.hypot(cx + rb * math.cos(m), cy + rb * math.sin(m)) > R2 else (lo, m)
    a1, L, Rr = lo, [], []
    for i in range(-2, n + 1):                                                  # two steps beyond the rim, the rim circle cuts them off
        u = i / n; a = a0 + (a1 - a0) * u; h = (g["tip"] + (g["t"] - g["tip"]) * min(1., max(0., u) / .3)) / 2 + g.get("grow", 0.); c, s = math.cos(a), math.sin(a); L.append((cx + (rb + h) * c, cy + (rb + h) * s)); Rr.append((cx + (rb - h) * c, cy + (rb - h) * s))
    c, s, h = math.cos(a1), math.sin(a1), g["t"] / 2 + g.get("grow", 0.); e = (cx + rb * c, cy + rb * s)
    end = [(e[0] + h * (c * math.cos(q) - s * math.sin(q)), e[1] + h * (s * math.cos(q) + c * math.sin(q))) for q in (math.pi / 4, math.pi / 2, 3 * math.pi / 4)]
    return L + end + Rr[::-1]
def blades(g, z0, z1, grow=0.):
    b = inter(prism(blade_pts(dict(g, grow=grow)), z0, z1), cyl(g["R1"], z0 - 1, z1 + 1)); return [b.moved(RZ(360 / g["N"] * k)) for k in range(g["N"])]
def wheel_body(g, tab): return cut(fuse(cyl(g["R1"], 0, g["back"]), *blades(g, g["back"], g["back"] + g["W"] + tab)), cyl(BORE / 2, -1, g["back"] + 1))
def front_disc(g, tab):
    """Lies on the bed with the face toward the blades; the clamping hub points up."""
    hub, c = clamp(g["front"], 18., [g["front"] + 12.5]); return cut(fuse(cyl(g["R1"], 0, g["front"]), hub), cyl(BORE / 2, -1, 99), *c, *blades(g, -1, tab + .3, .12))
def inlet():
    """First 82 mm of every nozzle, axis z, pipe end at z = 0: fits the socket of a DN 75 drain pipe; pressure tap toward +y. Returns (body, cutters)."""
    b = fuse(cyl(PIPE_OD / 2, 1.5, INLET), cone(PIPE_OD / 2 - 1.5, PIPE_OD / 2, 0, 1.5), prism_x([(30, 57.5), (PIPE_OD / 2, 57.5), (47, 67), (47, INLET), (30, INLET)], -10, 10))
    return b, [cyl(PIPE_IN / 2, -1, INLET), rod(4.4, (0, 48, TAP_Z), (0, -1, 0), 11), rod(2., (0, 48, TAP_Z), (0, -1, 0), 16)]
def standoff(L): return cut(cyl(8, 0, L), cyl(3.3, -1, L + 1))
def ear_plate(z1): return rbox(-87, 87, -67, 17, 10, 0, z1)
def through(pts, r=2.75): return [cyl(r, -90, 200, *p) for p in pts]
HUB_HOLE = 31.                                                                  # radius of the opening in the covers: the lug of the clamping hub reaches 28.3 mm
EAR_R = 3.75                                                                    # holes for the M6 rods with 0.75 mm of play: the gap to the wheel is set with feeler strips, then the nuts are tightened

# ------------------------------------------------------------ shaft, bearings, brake
@part("shaft", "Shaft 12 mm h6, 360 mm", "stainless steel", "One shaft for all three wheels", inst=[I(T(z=-BOARD - SHAFT_REAR))], moves=True)
def shaft(): return cyl(D_SH / 2, 0, L_SHAFT)
@part("ball_bearing_6001", "Ball bearing 6001-2RS", "bearing steel", "Two for the shaft, two for the brake arm", inst=[I(BEHIND(w)) for w in (0, 92, W_ARM, W_ARM + 16)])
def ball_bearing(): return ring(BR_OD / 2, D_SH / 2, 0, BR_W)
@part("shaft_collar", "Shaft collar 12 mm, DIN 705", "steel", "Hold the shaft in place", inst=[I(BEHIND(-11)), I(BEHIND(W_COL))], moves=True)
def shaft_collar(): return ring(11, D_SH / 2, 0, 10)
@part("board", "Plywood 1,000 x 800 x 18 mm, film-faced", "plywood", "Carries everything: water in front, brake behind", inst=[I(T())])
def board(): return cut(box(-300, 700, -350, 450, -BOARD, 0), cyl(16, -BOARD - 1, 1), *[cyl(3.3, -BOARD - 1, 1, *p) for p in EARS + [(x, y) for x in (-38, 38) for y in (-38, 38)]])
@part("bearing_block", "Bearing block", "PETG", "Holds the two bearings of the shaft behind the board", inst=[I(BEHIND(0))], prnt=PR("Flange on the bed", 6, 40, notes="Bearings must slide in with hand pressure; if tight, sand the seats"))
def bearing_block():
    b = fuse(rbox(-50, 50, -50, 50, 8, 0, 10), cyl(23, 0, 100), *[prism_y([(18, 9), (49, 9), (18, 55)], -4, 4).moved(RZ(45 + 90 * k)) for k in range(4)])
    return cut(b, cyl(11, -1, 101), cyl(SEAT / 2, -1, BR_W + .1), cone(SEAT / 2 - 1, 11, BR_W + .1, BR_W + 2.2), cyl(SEAT / 2, 92, 101), rod(3, (0, 0, 50), (0, 1, 0), 40), *[cyl(3.3, -1, 11, x, y) for x in (-38, 38) for y in (-38, 38)])
@part("brake_arm", "Brake arm", "PETG", "Hangs freely on the shaft; the brake turns it, the kitchen scale holds it at 110 mm", inst=[I(BEHIND(W_ARM))], prnt=PR("Flat, bearing boss up", 6, 50, notes="The long straight edge carries the spirit level: sand off any blobs"))
def brake_arm():                                                                # y points down in the assembly
    b = fuse(rbox(-122, 122, -20, 10, 4, 0, 14), rbox(-17, 17, -20, 176, 4, 0, 14), cyl(20, 0, 24))
    return cut(b, cyl(11, -1, 25), cyl(SEAT / 2, -1, BR_W + .1), cone(SEAT / 2 - 1, 11, BR_W + .1, BR_W + 2.2), cyl(SEAT / 2, 16, 25), box(-3.3, 3.3, 59, 164, -1, 15), cyl(3.3, -1, 15, 0, 59), cyl(3.3, -1, 15, 0, 164), *[rod(3.1, (s * LEVER, -25, 7), (0, 1, 0), 60) for s in (-1, 1)])
MAGS = [90 + deg(PITCH / MAG_R) * (i - (MAG_N - 1) / 2) for i in range(MAG_N)]; JOIN = [(-62, 117), (62, 117)]; MIDDLE = (0, 117); INNER = (0, 59)
def caliper(inner):
    """Lies on the bed with the face toward the disc. The magnets go in from behind and pull themselves against the 1.4 mm floor."""
    c = [cyl(MAG_D / 2 + .15, FLOOR, CAL_T + 1, *pol(MAG_R, a)) for a in MAGS] + through(JOIN + [MIDDLE], 3.3)
    if inner: c += [cyl(3.3, -1, 30, *INNER), hexa(10.3, -1, 5.5, *INNER)]
    return cut(rbox(-78, 78, 36, 127, 6, 0, CAL_T), *c)
@part("caliper_inner", "Magnet holder, arm side", "PETG", "Six magnets in front of the disc; slides on the arm to set the load", inst=[I(BEHIND(W_CAL + CAL_T) * RY(180))], prnt=PR("Face toward the disc on the bed", 5, 50, notes="Floor under the magnets 1.4 mm"))
def caliper_inner(): return caliper(True)
@part("caliper_outer", "Magnet holder, outer side", "PETG", "Six magnets behind the disc", inst=[I(BEHIND(W_OUT))], prnt=PR("Face toward the disc on the bed", 5, 50, notes="Floor under the magnets 1.4 mm"))
def caliper_outer(): return caliper(False)
@part("caliper_spacer", "Spacer bar", "PETG", "Keeps the two magnet holders 8 mm apart", inst=[I(BEHIND(W_CAL + CAL_T))], prnt=PR("Flat", 5, 100))
def caliper_spacer(): return cut(rbox(-78, 78, 107, 127, 5, 0, DISC_T + 2 * AIR), *through(JOIN + [MIDDLE], 3.3))
@part("magnet_25x7", "Magnet 25 x 7 mm, N42", "NdFeB", "The same magnets as in the generator of version 1; neighbors alternate, opposite magnets attract each other", inst=[I(BEHIND(w) * T(*pol(MAG_R, a))) for w in (W_CAL + CAL_T - FLOOR - MAG_H, W_OUT + FLOOR) for a in MAGS])
def magnet(): return cyl(MAG_D / 2, 0, MAG_H)
HUB_BOLTS = [(s * 15.6, t * 15.6) for s in (-1, 1) for t in (-1, 1)]
@part("brake_disc", "Aluminum disc 200 x 4 mm, EN AW-6082", "aluminum", "Brake disc: the magnets induce currents in it, nothing touches", inst=[I(BEHIND(W_DISC))], moves=True)
def brake_disc(): return cut(cyl(DISC_R, 0, DISC_T), cyl(6.2, -1, 9), *[cyl(2.75, -1, 9, *p) for p in HUB_BOLTS])
@part("brake_hub", "Hub of the brake disc", "PETG", "Clamps the disc to the shaft; also the drilling template for the disc", inst=[I(BEHIND(W_DISC + DISC_T))], prnt=PR("Flange on the bed", 6, 60), moves=True)
def brake_hub():
    hub, c = clamp(8, 28, [18, 29]); return cut(fuse(cyl(30, 0, 8), hub), cyl(BORE / 2, -1, 99), *c, *[cyl(2.75, -1, 9, *p) for p in HUB_BOLTS])
@part("disc_spacer", "Spacer tube", "PETG", "Between the brake arm and the disc", inst=[I(BEHIND(W_ARM + 24))], prnt=PR("Standing", 5, 100, 3), moves=True)
def disc_spacer(): return ring(8.5, 6.15, 0, W_DISC - W_ARM - 24)

# ------------------------------------------------------------ A: copy of the published wheel. Frame of the nozzle: s along the pipe axis (30 degrees up), t across it, both from the shaft
zA = ZJ - A["W"] / 2; zA0 = zA - A["back"] - A["side"]; zA1 = zA + A["W"] + A["front"] + A["side"]; TILT = 30.; R_A = A["R1"] + A["gap"]; T0 = 46.3; D_IN = 37.5; S_END = 247.
TRACE = [(31, 41.5, 51.75), (40, 40.0, 52.6), (50, 38.9, 53.8), (60, 37.9, 54.9), (70, 36.8, 55.9), (80, 35.1, 57.6), (90, 33.1, 59.8), (100, 30.9, 61.9), (108, 28.8, 63.8), (115, T0 - D_IN / 2 + .15, T0 + D_IN / 2 - .15)]      # s, lower and upper edge of the water in the published drawing
BLOCK_A = [(12, 64), (88, 64), (88, 24), (12, 24)]; TIES_A = [(25, 58.7), (72, 29)]                                    # solid part of the nozzle between the housing walls; its two bolts
st = lambda s, t: (s * cos(TILT) - t * sin(TILT), s * sin(TILT) + t * cos(TILT)); BOSS_A = [pol(62, 155), pol(62, 218), pol(62, 340), (-40, -92), (40, -92)]
wA = lambda s: D_IN - .3 + (A["W"] - D_IN + .3) * min(1., (115 - s) / 84)
def tip_a(): return prism([(31.02, 41.5), (31.02, 51.75), (25, 51.3), (18, 51.1), (-1, 51.05), (-1, 30), (31.02, 30)], -A["W"] / 2, A["W"] / 2)
def duct_a():
    """The water from the pipe to the wheel, frame (s, t, z - 75)."""
    n = len(TRACE) - 1; z1 = S_END - 114.8; round_ = revolve([(0, INLET)] + smooth(PIPE_IN / 2, D_IN / 2, INLET, 122) + [(D_IN / 2, z1), (0, z1)]).moved(IN_A)
    return [loft([rrect(s, lo, up, -wA(s) / 2, wA(s) / 2, D_IN / 2 * (i / n) ** 1.5 + .3) for i, (s, lo, up) in enumerate(TRACE)]), round_, tip_a()]
IN_A = frame((S_END, T0, 0), (-1, 0, 0), (0, 0, 1))
@part("A_nozzle", "Nozzle A", "PETG", "Copy of the published nozzle: 37.5 mm round to 80 mm wide", inst=[I(T(z=ZJ) * RZ(TILT), "A")], prnt=PR("Standing on the pipe end", 5, 20, 5, notes="235 mm tall: slow outer walls; sand the inside as far as a finger reaches"), print_loc=RY(90))
def a_nozzle():
    z0, z1 = zA0 + .2 - ZJ, zA1 - .2 - ZJ; i, c = inlet(); r = PIPE_OD / 2
    b = fuse(prism(BLOCK_A, z0, z1), loft([rrect(87.9, 24, 64, z0, z1, .5), rrect(128, T0 - r + .2, T0 + r - .2, -r + .2, r - .2, 40)]), Solid.makeCylinder(r, S_END - INLET - 127, Vec(127, T0, 0), Vec(1, 0, 0)), i.moved(IN_A))
    return cut(b, cyl(R_A, -90, 90), *duct_a(), *[x.moved(IN_A) for x in c], *through(TIES_A))
@part("A_body", "Housing A", "PETG", "Closed housing as in the publication, 1 mm around the wheel, outlet 57 mm wide", inst=[I(T(z=zA0 - A["cheek"]), "A")], prnt=PR("Back wall on the bed", 4, 25))
def a_body():
    k, h, w = A["cheek"], zA1 - zA0, A["wall"]; keep = prism([st(*p) for p in BLOCK_A], 0, k); room = prism([st(s, t) for s, t in [(11.7, 72), (100, 72), (100, 23.7), (11.7, 23.7)]], k, k + h + 1)
    walls = fuse(cyl(R_A + w, k - .5, k + h), box(-28.35 - w, 28.35 + w, -100, -30, k - .5, k + h), *[cyl(7, 0, k + h, *p) for p in BOSS_A]); walls = cut(walls, cyl(R_A, k, k + h + 1), box(-28.35, 28.35, -101, -30, k, k + h + 1), room)
    return cut(fuse(cyl(66, 0, k), ear_plate(k), box(-46, 46, -100, 0, 0, k), keep, walls), cyl(10, -1, k + 1), *through(EARS, EAR_R), *through(BOSS_A + [st(*p) for p in TIES_A]), tip_a().moved(T(z=ZJ - zA0 + k) * RZ(TILT)))
@part("A_cover", "Cover A", "PETG", "Closes housing A; the opening leaves room for the hub", inst=[I(T(z=zA1), "A")], prnt=PR("Flat", 4, 30, notes="Clear PETG shows the water"))
def a_cover():
    k = A["cheek"]; return cut(fuse(cyl(66, 0, k), box(-46, 46, -100, 0, 0, k), prism([st(*p) for p in BLOCK_A], 0, k)), cyl(HUB_HOLE, -1, k + 1), *through(BOSS_A + [st(*q) for q in TIES_A]))
@part("A_wheel", "Wheel A", "PETG", "Copy of the published wheel: 100 mm, 80 mm wide, 18 blades of 3 mm", inst=[I(T(z=zA - A["back"]), "A")], prnt=PR("Disc on the bed", 5, 100, 3, notes="Take off blobs, keep the outer edges thin"), moves=True)
def a_wheel(): return wheel_body(A, 2.5)
@part("A_front_disc", "Front disc A", "PETG", "Glued onto the blades, clamps the wheel to the shaft", inst=[I(T(z=zA + A["W"]), "A")], prnt=PR("Blade side on the bed", 5, 100), moves=True)
def a_front(): return front_disc(A, 2.5)
@part("A_standoff", "Distance tube A", "PETG", "Housing A stands 23 mm in front of the board", inst=[I(T(*p, 0), "A") for p in EARS], prnt=PR("Standing", 5, 100, 3))
def a_standoff(): return standoff(zA0 - A["cheek"])

# ------------------------------------------------------------ B: thick sheet, wrapped 90 degrees
zB = ZJ - B["W"] / 2; zB0 = zB - B["back"] - B["side"]; zB1 = zB + B["W"] + B["front"] + B["side"]; R_B = B["R1"] + B["gap"]; X_IN, Y0, Y1 = 75., 32., 92.; YP = (Y0 + Y1) / 2; L_AD = 175.      # the flat channel starts 60 mm high; height of the pipe; length of the adapter
R_OUT = R_B + B["lip"] + B["S"]; wrap = lambda psi: R_B + (R_OUT - R_B) * (1 - (psi - 90) / 90)              # outer nozzle wall: distance from the shaft at the angle psi
SPIRAL = [pol(wrap(p), p) for p in range(90, 181, 5)]; UPPER = hermite((0, R_OUT), (R_OUT - R_B) / (math.pi / 2) / R_OUT, (X_IN, Y1), 0); LOWER = hermite((4, R_B + B["lip"]), 0, (X_IN, Y0), 0)
WATER_B = SPIRAL[::-1] + UPPER[1:] + LOWER[::-1] + [(4, 40), (-40, 0)]          # the last two points lie inside the wheel circle
OUTER_B = [pol(wrap(p) + B["wall"], p) for p in range(180, 89, -5)] + [(x, y + B["wall"]) for x, y in UPPER[2:-3]] + [(X_IN - 5, 112), (98, 112), (98, 12), (60, 12), (45, 23), (30, 30), (-40, 0)]
SLEEVE = [(X_IN, 22), (X_IN, 102), (99, 102), (99, 22)]; TIES_B = [(87, 27), (87, 97)]; BOSS_B = [pol(wrap(p) + 9, p) for p in (172, 138, 106)] + [(45, 101), (62, 20)]
@part("B_body", "Housing B with nozzle", "PETG", "Water sheet 22.5 mm thick, wrapped around a quarter of the wheel", inst=[I(T(z=zB0 - B["cheek"]), "B")], prnt=PR("Back wall on the bed", 5, 30, notes="Sand the channel smooth; the edge at the wheel must stay sharp"))
def b_body():
    k, h, pad = B["cheek"], zB1 - zB0, zB - zB0; b = cut(fuse(prism(OUTER_B, 0, k + h), *[cyl(7, 0, k + h, *p) for p in BOSS_B]), cyl(R_B, k, k + h + 1), prism(WATER_B, k + pad, k + h + 1), prism(SLEEVE, k, k + h + 1))
    return cut(fuse(b, cyl(58, 0, k), ear_plate(k)), cyl(10, -1, k + 1), *through(EARS, EAR_R), *through(BOSS_B + TIES_B))
@part("B_cover", "Cover B", "PETG", "Closes the nozzle; its raised part makes the channel 25 mm wide", inst=[I(T(z=zB1), "B")], prnt=PR("Outer face on the bed", 5, 30, notes="Clear PETG shows the water"), print_loc=RY(180))
def b_cover():
    k, pad = B["cheek"], zB1 - zB - B["W"]; q = .2; lift = prism([pol(wrap(p) - q, p) for p in range(180, 89, -5)] + [(min(x, X_IN - q), y - q) for x, y in UPPER[1:]] + [(min(x, X_IN - q), y + q) for x, y in LOWER[::-1]] + [(4, 40), (-40, 0)], -pad, .5)
    return cut(fuse(prism(OUTER_B, 0, k), cyl(58, 0, k), *[cyl(7, 0, k, *q) for q in BOSS_B], cut(lift, cyl(R_B + .2, -20, 20))), cyl(HUB_HOLE, -20, 20), *through(BOSS_B + TIES_B))
@part("B_adapter", "Pipe adapter B", "PETG", "From the round pipe to the flat channel 60 x 25 mm", inst=[I(T(X_IN + .2, YP, ZJ), "B")], prnt=PR("Standing on the pipe end", 5, 25, 5), print_loc=RY(90))
def b_adapter():
    z0, z1 = zB0 + .2 - ZJ, zB1 - .2 - ZJ; i, c = inlet(); M = frame((L_AD, 0, 0), (-1, 0, 0), (0, 0, 1)); e = L_AD - INLET; r, ro, n = PIPE_IN / 2 - .15, PIPE_OD / 2, 10
    b = fuse(box(0, 22.5, -39.8, 39.8, z0, z1), loft([rrect(22.4, -39.8, 39.8, z0, z1, .5), rrect(60, .2 - ro, ro - .2, .2 - ro, ro - .2, 40)]), Solid.makeCylinder(ro, e - 59, Vec(59, 0, 0), Vec(1, 0, 0)), i.moved(M)); W = []
    for j in range(n + 1): v = j / n; q = 3 * v * v - 2 * v ** 3; W.append(rrect(8 + (e - 7.8) * v, -(30 + (r - 30) * q), 30 + (r - 30) * q, -(12.5 + (r - 12.5) * q), 12.5 + (r - 12.5) * q, .4 + r * v ** 1.2))
    return cut(b, box(-1, 8.01, -30, 30, -12.5, 12.5), loft(W), *[x.moved(M) for x in c], *through([(x - X_IN - .2, y - YP) for x, y in TIES_B]))
@part("B_wheel", "Wheel B", "PETG", "100 mm, 25 mm wide, 24 blades of 1.5 mm", inst=[I(T(z=zB - B["back"]), "B")], prnt=PR("Disc on the bed", 5, 100, 3, notes="Blades are three to four lines thick: line width 0.4 to 0.45 mm"), moves=True)
def b_wheel(): return wheel_body(B, 2.)
@part("B_front_disc", "Front disc B", "PETG", "Glued onto the blades, clamps the wheel to the shaft", inst=[I(T(z=zB + B["W"]), "B")], prnt=PR("Blade side on the bed", 5, 100), moves=True)
def b_front(): return front_disc(B, 2.)
@part("B_standoff", "Distance tube B", "PETG", "Housing B stands 51.5 mm in front of the board", inst=[I(T(*p, 0), "B") for p in EARS], prnt=PR("Standing", 5, 100, 3))
def b_standoff(): return standoff(zB0 - B["cheek"])

# ------------------------------------------------------------ C: Turgo wheel, turns clockwise, the jet hits its lowest point
R_IN, R_TIP = C["R"] - C["b"] / 2, C["R"] + C["b"] / 2; R_SLOT = R_IN - 8; SPIN = [360 / C["N"] * k for k in range(C["N"])]
def blade_c(grow=0., n=36):
    """Profile: x in the direction of motion, z = 49 at the entry edge, z = 1 at the exit edge. The water runs on the hollow side, a circular arc."""
    q, b1, i, o = C["rho"], C["b1"], [], []
    for k in range(n + 1):
        u = k / n; p = rad(b1) + u * (math.pi - rad(b1 + C["b2"])); t = C["edge"] + (C["t"] - C["edge"]) * math.sqrt(max(0., math.sin(math.pi * u)))
        for r, l in ((q - grow, i), (q + t + grow, o)): l.append((r * math.sin(p) - q * sin(b1), 49 - q * cos(b1) + r * math.cos(p)))
    return i + o[::-1]
@part("C_blade", "Blade C", "PETG", "Eleven equal blades; the layers follow the water", inst=[I(T(z=C["rear"]) * RZ(180 + a), "C") for a in SPIN], prnt=PR("Standing on the root", 4, 100, 5, notes="Print one more as a spare; keep the entry edge thin"), print_loc=RX(90), moves=True)
def c_blade(): return inter(prism_y(blade_c(), R_SLOT + .3, R_TIP + 5), cyl(R_TIP, 0, C["H"]))
@part("C_hub", "Hub C", "PETG", "Eleven slots hold the blades, clamps the wheel to the shaft", inst=[I(T(z=C["rear"]), "C")], prnt=PR("Closed side on the bed", 5, 40), moves=True)
def c_hub():
    H = C["H"]; hub, c = clamp(9.5, H + 30 - 9.5, [H + 11, H + 23], slit_from=H - 4); s = prism_y(blade_c(.15), R_SLOT, R_IN + 5)
    return cut(fuse(cut(cyl(R_IN, 0, H), cyl(45, 10, H + 1)), hub), cyl(BORE / 2, -1, 99), *c, *[s.moved(RZ(180 + a)) for a in SPIN], *[cyl(3, -1, 11, *pol(41, 30 + 60 * k)) for k in range(6)])
@part("C_ring", "Outer ring C", "PETG", "Keeps the water on the blades and stiffens them; glued on", inst=[I(T(z=C["rear"]), "C")], prnt=PR("Lying flat", 5, 100, 3, notes="244 mm wide"), moves=True)
def c_ring(): return ring(R_TIP + .15 + C["ring"], R_TIP + .15, 0, C["H"])
UP = (cos(C["al"]), 0., sin(C["al"])); FRONT = (-sin(C["al"]), 0., cos(C["al"])); STRIKE = (0., -C["R"], C["front"]); MOUTH = tuple(a + C["free"] * b for a, b in zip(STRIKE, UP)); L_C = 160.
@part("C_nozzle", "Nozzle C, 30 mm", "PETG", "One round jet", inst=[I(frame([a + L_C * b for a, b in zip(MOUTH, UP)], [-a for a in UP], FRONT), "C")], prnt=PR("Standing on the pipe end", 5, 30, 5, notes="The mouth decides the water: measure its diameter in two directions"))
def c_nozzle():
    i, c = inlet(); r = C["d"] / 2; s = smooth(PIPE_IN / 2, r, INLET, 145); o = [(0, INLET), (PIPE_OD / 2, INLET), (PIPE_OD / 2, 88)] + [(max(a, r) + 4, z) for a, z in s if 96 < z < 144] + [(r + 3, 148), (r + 3, L_C), (0, L_C)]
    return cut(fuse(revolve(o), i), revolve([(0, INLET)] + s + [(r, L_C + 1), (0, L_C + 1)]), *c)
@part("C_aim_gauge", "Aiming gauge C", "PETG", "Sits in the nozzle mouth; when its slanted face lies flat on the blades, angle and distance are right", prnt=PR("Standing", 4, 20, 5), qty=1)
def c_aim_gauge():
    r = C["d"] / 2; half = Solid.makeBox(400, 400, 400, Vec(-200, -200, 0)).moved(Loc(cq.Plane(origin=(0, 0, 26 + C["free"]), normal=(sin(90 - C["al"]), 0, cos(90 - C["al"])))))
    return cut(fuse(cyl(r - .25, 0, 27), cyl(r + 2.5, 26, 140)), half)
