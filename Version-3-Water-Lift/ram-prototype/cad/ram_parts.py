"""All parts of the ram module (CadQuery). Lengths in mm. Change sizes here, then run build_ram.py.
Coordinates: z = 0 upper face of the concrete block, z up; x = direction of the water, x = y = 0 middle of the valve chamber.
Evidence: sizes are a design [CALC]; nothing has been built or tested."""
import math, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "../test-rig/cad"))
import riglib
from riglib import *
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
RHO.update({"concrete": 2.35, "PVC-U": 1.40, "PP": .91, "rubber": 1.45, "POM": 1.41, "zinc-plated steel": 7.85, "iglidur": 1.46, "copper": 8.9, "PE foam": .03})

# ------------------------------------------------------------ main sizes
CH_R, CH_O, CH_D, BEVEL = 118.8, 125., 350., 30.                 # valve chamber: sewer pipe DN 250 (250 x 6.2), cast in; depth of the hole in the concrete, slope at its bottom
SLOPE, PO, PI = 22., 110., 96.8                                  # drive pipe PVC-U 110 x 6.6 (PN 16), slope of the site
ZW = -245.                                                       # pipe axis where it enters the chamber (x = -CH_R)
XR, RO, RI = -322., 100., 95.1                                   # riser under the delivery valve: 200 mm sewer pipe as lost form
BX0, BX1, BY, BZ = -490., 200., 200., -415.                      # concrete block
GAS = 5.                                                         # rubber under the plates
LID, LT, LB = 370., 15., 165.                                    # lid of the chamber: side, thickness of all plates, radius of its eight bolts M16
DPL, DB = 240., 92.                                              # plate of the delivery valve and top plate; bolts M12 at (+-92, +-92)
HOLE, DISC, DT, RUB = 63., 80., 12., 10.                         # waste valve: hole, disc, thickness of disc and of its two layers of rubber
DISD, DTD, RUBD = 75., 10., 5.                                   # delivery valve: disc, thickness of disc and rubber
NW, PW, SW = 4, 66., 15.                                         # waste valves: number, pitch radius, stroke
ND, PD, SD = 3, 47., 10.                                         # delivery valves
TO, TI, WT, WR = 14., 10., 4., 10.5                              # tube on the stem 14 x 2; thick washer 21 x 4 (DIN 7349 M8) that clamps disc and tube
BO, BL = 16., 20.                                                # plastic bush 14 / 16 x 20
Z0 = GAS; Z1 = GAS + LT                                          # lower and upper face of both plates
HUB0, HUB1, HUB_R = Z1 + 40, Z1 + 65, 17.                        # guide hub of the delivery valves
HW0, HW1 = Z1 + 40, Z1 + 105                                     # guide hub of the waste valves: 40 mm higher, so that two bushes hold the stem straight
VO, VI, VL = 193.7, 181.1, 600.                                  # air vessel: steel tube 193.7 x 6.3
zp = lambda x: ZW + (-CH_R - x) * math.tan(rad(SLOPE))           # height of the pipe axis
WASTE = [pol(PW, 45 + 90 * k) for k in range(NW)]; DELIV = [(XR + pol(PD, 60 + 120 * k)[0], pol(PD, 60 + 120 * k)[1]) for k in range(ND)]
LBOLT = [pol(LB, a + 90 * k) for k in range(4) for a in (27, 63)];      # not evenly spaced: so the rods clear the drive pipe
VBOLT = [(XR + a * DB, b * DB) for a in (-1, 1) for b in (-1, 1)]
GAP_M, SINK = 7., .6                                             # magnet to steel washer, set with the knob; the magnet sits 0.6 below the rim of the knob
MOUTH = -95.                                                     # end of the drive pipe inside the chamber: cut straight, it sticks out of the wall everywhere
W1, W3, GAPS = WASTE[0], WASTE[1:], (9., 8., 7.)                  # valve 1 carries the starter magnet, valves 2 to 4 the holding magnets: gaps in this order, never alike
RAISE = 6.                                                       # valve 1 stops on three rubber rings, its washer sits this much higher
START, GAP_S = HW1 + 24.5, 4.5                                   # back of the lower cup of the starter magnet, above the lock nut on rod 1; air between the two magnet sets when valve 1 is shut (2 m of drop)
CUPF, CUP = 17.4, 23.4; FACE = START + CUP + SW + GAP_S          # floor of the ring pocket and height of a cup with one layer of magnets; face of the upper magnets
BAR0, BAR1, POST = 244., 256., 280.                              # bar above the lid, upper end of its two posts
POSTS = [LBOLT[i] for i in (2, 7)]                               # they stand on two rods of the lid, one on each side of valve 1
BAR_AT = T(sum(p[0] for p in POSTS) / 2, sum(p[1] for p in POSTS) / 2) * RZ(-45)      # the bar lies across a corner of the lid, 15 mm beside valve 1
STEM, STEM1 = 220., 210.                                         # rods of the waste valves 2 to 4 and of valve 1
FOAM = 3.                                                        # soft foam around the pipe in the concrete

# ------------------------------------------------------------ concrete and lost forms
def along(r, x0, x1, extra=0):
    """Round bar along the pipe axis from x0 to x1."""
    c = cos(SLOPE); return rod(r, (x0, 0, zp(x0)), (c, 0, -sin(SLOPE)), (x1 - x0) / c + extra)
def tilt(z0, z1, r=400.):
    """Slab along the drive pipe below the riser, from z0 to z1 above the axis of the pipe."""
    return box(-r, r, -r, r, z0, z1).moved(T(XR, 0, zp(XR)) * RY(SLOPE))
COLLAR, CO, FLOOR = (-214., -170.), 62.5, 4.                     # collar on the drive pipe; thickness of the printed floor of the riser
AIR = 160.                                                       # the air tube comes out of the concrete here, beside the delivery plate
def foam(r): return [along(r + FOAM, BX0 - 60, COLLAR[0]), along(CO + (r > PO / 2 - 1) * FOAM, *COLLAR), along(r + FOAM, COLLAR[1], -CH_O + 45)]
def chamber(r, bevel, z, top=1.): return fuse(cyl(r, z + BEVEL, top), cone(r - bevel, r, z, z + BEVEL))
@part("block", "Concrete block C35/45, cast upside down", "concrete", "carries all forces", inst=[I(T(), "A")], tol=.4, ang=.3)
def _():
    b = box(BX0, BX1, -BY, BY, BZ, 0); b = cq.Workplane(obj=b).edges("|Z").chamfer(20).val(); up = cyl(RO, -320, 1, XR).cut(tilt(-300, -FLOOR))
    b = cut(b, chamber(CH_O, BEVEL, -CH_D), up, along(PO / 2, BX0 - 60, -CH_O + 12), cut(fuse(*foam(PO / 2)), cyl(RO, -400, 1, XR)), rod(4, (XR, RI, -30), (0, 1, 0), AIR - RI), cyl(4, -35, 1, XR, AIR))
    return cut(b, *[cyl(8, -285, 1, x, y) for x, y in LBOLT], *[cyl(6, -285, 1, x, y) for x, y in VBOLT], *[hexa(19, -38, 1).moved(T(x, y)) for x, y in VBOLT])
@part("collar", "Collar: 47 mm of a glue coupler 110, glued on the drive pipe, cast in", "PVC-U", "its two ends pass the push along the pipe on to the concrete", inst=[I(T(), "A")], tol=.3, ang=.25)
def _(): return cut(along(CO, *COLLAR), along(PO / 2, COLLAR[0] - 60, COLLAR[1] + 60))
@part("chamber_form", "Sewer pipe DN 250 (250 x 6.2), 320 mm: form of the chamber, stays in", "PVC-U", "smooth and tight chamber", inst=[I(T(), "A")], tol=.3, ang=.25)
def _(): return cut(ring(CH_O, CH_R, -CH_D + BEVEL, 0), along(PO / 2 + .5, -300, MOUTH + 30))
@part("chamber_cap", "Bottom of the chamber form with a slope of 30 mm", "PETG", "the slope takes a third of the stress out of the concrete", inst=[I(T(0, 0, -CH_D), "A")], tol=.2, ang=.2, prnt=PR("flat", walls=4, infill=40, notes="Stays in the concrete. No brim: it already fills a bed of 250 mm."))
def _():
    b, r, q = BEVEL, CH_O, CH_R - .4; p = [(0, 0), (r - b, 0), (r - 1.5, b - 1.5), (r - 1.5, b), (q, b), (q, b + 25), (q - 4, b + 25), (q - 4, b - 2), (r - b - 2, 4), (0, 4)]; s = cq.Workplane("XZ").polyline(p).close().revolve(360, (0, 0, 0), (0, 1, 0)).val(); return cut(s, along(PO / 2 + .5, -300, MOUTH + 30).moved(T(0, 0, CH_D)))
@part("riser", "Sewer pipe DN 200, cut at 22 degrees: form of the riser, stays in", "PVC-U", "leads the water up to the delivery valve", inst=[I(T(), "A")], tol=.3, ang=.25)
def _(): return cut(ring(RO, RI, -320, 0).moved(T(XR)), tilt(-300, 0), along(PO / 2 + .5, XR - 200, XR + 200), rod(4.2, (XR, RI - 5, -30), (0, 1, 0), 20))
def floor(sign):
    s = cut(fuse(cyl(RO - .5, -400, 0, XR).intersect(tilt(-FLOOR, 0)), cut(cyl(RI - .4, -400, 0, XR), cyl(RI - 3.4, -401, 1, XR)).intersect(tilt(-1, 22))), along(PO / 2 + .4, XR - 200, XR + 200)); return one(s.intersect(box(-600, 0, 0, 200, -500, 100) if sign > 0 else box(-600, 0, -200, 0, -500, 100)))
for q_, s_ in (("a", 1), ("b", -1)):
    part(f"riser_floor_{q_}", f"Floor of the riser beside the drive pipe, {'left' if s_ > 0 else 'right'}", "PETG", "closes the form between sewer pipe and drive pipe", inst=[I(T(), "A")], tol=.2, ang=.2, print_loc=RY(-SLOPE), prnt=PR("flat", walls=4, infill=40, notes="Glued in with silicone, stays in the concrete."))(lambda s_=s_: floor(s_))
@part("pipe_foam", "Soft foam tape 3 mm around drive pipe and collar", "PE foam", "keeps the pulses of the pipe away from the concrete", inst=[I(T(), "A")], tol=.3, ang=.25)
def _(): r = PO / 2; return cut(fuse(cut(along(r + FOAM, BX0, COLLAR[0]), along(r, BX0 - 60, 0)), cut(along(CO + FOAM, *COLLAR), along(CO, COLLAR[0] - 60, 0)), cut(along(r + FOAM, COLLAR[1], -CH_O + 45), along(r, BX0 - 60, 0))), cyl(RO, -400, 1, XR), chamber(CH_O, BEVEL, -CH_D))
STIRRUP, TIES = (-27., -190., -250., -310., -385.), (-40., -100., -330.)
@part("stirrup", "Closed ring of reinforcing steel 8 mm, 632 x 342 mm", "steel", "holds the block together even if the concrete cracks", inst=[I(T(0, 0, z), "A") for z in STIRRUP], tol=.3, ang=.4)
def _(): x0, x1, y = BX0 + 29, BX1 - 29, BY - 29; return fuse(*[rod(4, (x0, k * y, 0), (1, 0, 0), x1 - x0) for k in (-1, 1)], *[rod(4, (x, -y, 0), (0, 1, 0), 2 * y) for x in (x0, x1)])
@part("tie_bar", "Reinforcing steel 8 mm, 340 mm, between riser and chamber", "steel", "second line across the block", inst=[I(T(-173, 0, z), "A") for z in TIES], tol=.3, ang=.4)
def _(): return rod(4, (0, -BY + 30, 0), (0, 1, 0), 2 * BY - 60)
@part("drive_pipe", "Drive pipe PVC-U 110 x 6.6, PN 16, 5 m", "PVC-U", "the moving water in it is the hammer", inst=[I(T(), "A")], tol=.3, ang=.25)
def _():
    L0 = MOUTH - 5000 * cos(SLOPE); p = cut(along(PO / 2, L0, MOUTH), along(PI / 2, L0 - 5, MOUTH + 5)); return cut(p, cyl(RI - 8, zp(XR), 0, XR))      # window in its upper side below the delivery valve
@part("pipe_joint", "Glue coupler 110, PN 16, first joint of the drive pipe, 250 mm outside the block", "PVC-U", "the pipe behind it can be cut off and replaced", inst=[I(T(), "A")], tol=.3, ang=.25)
def _(): return cut(along(CO, BX0 - 250 - 113, BX0 - 250), along(PO / 2 + .2, BX0 - 420, BX0 - 200))
@part("snifter_tube", "Copper tube 8 x 1, 110 mm, bent once, cast in", "copper", "lets a sip of air in at every beat", inst=[I(T(), "A")], tol=.1)
def _(): return cut(fuse(rod(4, (XR, RI - 4, -30), (0, 1, 0), AIR - RI + 4), cyl(4, -35, 0, XR, AIR)), rod(3, (XR, RI - 5, -30), (0, 1, 0), AIR - RI + 5), cyl(3, -34, 1, XR, AIR))
@part("snifter_top", "Copper tube 8 x 1, 300 mm, with sleeve, small check valve and clamp", "copper", "keeps the air vessel full; lies above the splash water", inst=[I(T(XR, AIR), "A")], tol=.1)
def _(): return cut(fuse(cyl(4, 0, 300), cyl(5.5, 0, 12), cyl(9, 255, 290)), cyl(3, -1, 301))
@part("rod_lid", "Threaded rod M16 x 350, stainless, with 2 nuts and 2 washers", "stainless steel", "holds the lid", inst=[I(T(x, y), "A") for x, y in LBOLT])
def _(): return fuse(cyl(8, -285, 65), hexa(24, Z1 + 3, Z1 + 16), cyl(15, Z1, Z1 + 3), hexa(24, -285, -272), cyl(25, -272, -268))
@part("rod_vessel", "Threaded rod M12 x 690, stainless, with nut and washer", "stainless steel", "holds delivery plate and air vessel", inst=[I(T(x, y), "A") for x, y in VBOLT])
def _(): return fuse(cyl(6, -20, 670), hexa(19, ZT + LT + 2.5, ZT + LT + 12.5), cyl(12, ZT + LT, ZT + LT + 2.5))
@part("anchor_vessel", "Threaded rod M12 x 265, stainless, with coupling nut M12 x 36, nut and washer, cast in", "stainless steel", "anchor of the air vessel; nothing sticks out when the block is turned over", inst=[I(T(x, y), "A") for x, y in VBOLT])
def _(): return fuse(cyl(6, -285, -20), cut(hexa(19, -38, -2), cyl(5.9, -20, 0)), hexa(19, -285, -275), cyl(18, -275, -272))
ZT = Z1 + GAS + VL + GAS                                         # lower face of the top plate

# ------------------------------------------------------------ plates and rubber
FEET_W = [(0., 0.)] + [pol(104., 90 * k) for k in range(4)]      # screws M6 of the cages
SENSOR = pol(100., 202.)                                          # hole G 1/4 in the lid for a pressure sensor: the gauge on the vessel does not see the hits
FEET_D = [(XR, 0.)] + [(XR + pol(78., 120 * k)[0], pol(78., 120 * k)[1]) for k in range(3)]
@part("lid", "Lid, steel 15 mm, zinc-plated or painted", "steel", "carries the four waste valves", inst=[I(T(), "A")])
def _(): return cut(rbox(-LID / 2, LID / 2, -LID / 2, LID / 2, 12, Z0, Z1), *[cyl(HOLE / 2, 0, 20, x, y) for x, y in WASTE], *[cyl(8.75, 0, 20, x, y) for x, y in LBOLT], *[cyl(3.3, 0, 20, x, y) for x, y in FEET_W], cyl(6.6, 0, 20, *SENSOR))
@part("sensor_plug", "Plug G 1/4 with seal, or the pressure sensor during the test", "stainless steel", "closes the hole for the pressure sensor", inst=[I(T(*SENSOR, Z1), "A")])
def _(): return fuse(cyl(6.5, -12, 0), cyl(9, 0, 5))
@part("lid_gasket", "Rubber NR/SBR 5 mm with fabric, under the lid", "rubber", "seal", inst=[I(T(), "A")])
def _(): return cut(rbox(-LID / 2, LID / 2, -LID / 2, LID / 2, 12, 0, Z0), cyl(CH_O, -1, 9), *[cyl(8.75, -1, 9, x, y) for x, y in LBOLT])
@part("delivery_plate", "Plate of the delivery valve, steel 15 mm", "steel", "carries the three delivery valves", inst=[I(T(), "A")])
def _(): return cut(rbox(XR - DPL / 2, XR + DPL / 2, -DPL / 2, DPL / 2, 12, Z0, Z1), *[cyl(HOLE / 2, 0, 20, x, y) for x, y in DELIV], *[cyl(6.75, 0, 20, x, y) for x, y in VBOLT], *[cyl(3.3, 0, 20, x, y) for x, y in FEET_D])
@part("delivery_gasket", "Rubber NR/SBR 5 mm with fabric, under the delivery plate", "rubber", "seal", inst=[I(T(), "A")])
def _(): return cut(rbox(XR - DPL / 2, XR + DPL / 2, -DPL / 2, DPL / 2, 12, 0, Z0), cyl(RI, -1, 9, XR), *[cyl(6.75, -1, 9, x, y) for x, y in VBOLT])
@part("vessel", "Air vessel: steel tube 193.7 x 6.3, 600 mm, painted inside and outside", "steel", "turns pushes into a steady flow", inst=[I(T(XR), "A")], tol=.2, ang=.2)
def _(): return ring(VO / 2, VI / 2, Z1 + GAS, ZT - GAS)
@part("vessel_gasket", "Rubber ring NR/SBR 5 mm, 200 / 176", "rubber", "seal at both ends of the vessel", inst=[I(T(XR, 0, Z1), "A"), I(T(XR, 0, ZT - GAS), "A")])
def _(): return ring(100, 88, 0, GAS)
PORT = 66.                                                       # gauge and vent cock beside the outlet
@part("top_plate", "Top plate, steel 15 mm", "steel", "closes the vessel, carries outlet, gauge and vent cock", inst=[I(T(), "A")])
def _(): return cut(rbox(XR - DPL / 2, XR + DPL / 2, -DPL / 2, DPL / 2, 12, ZT, ZT + LT), *[cyl(6.75, ZT - 1, ZT + 20, x, y) for x, y in VBOLT], cyl(31, ZT - 1, ZT + 20, XR), cyl(6.6, ZT - 1, ZT + 20, XR + PORT), cyl(6.6, ZT - 1, ZT + 20, XR, PORT))
@part("dip_tube", "Outlet: tank connector 50 mm, dip tube PVC-U 50 x 3.7, tee 50 with 1 inch branch", "PVC-U", "takes water, never air; sets the water level", inst=[I(T(XR), "A")], tol=.15)
def _(): return cut(fuse(cyl(25, 165, ZT + 190), cyl(31, ZT + 78, ZT + 142), rod(22, (0, 0, ZT + 110), (-1, 0, 0), 52), cyl(30.5, ZT - 14, ZT + 34), cyl(45, ZT - 14, ZT), cyl(43, ZT + LT, ZT + LT + 16)), cyl(21.3, 160, ZT + 200), rod(13, (0, 0, ZT + 110), (-1, 0, 0), 60))
@part("gauge", "Pressure gauge 0 to 4 bar, G 1/4", "steel", "shows the pressure behind the ram", inst=[I(T(XR + PORT, 0, ZT + LT), "A")], tol=.15)
def _(): return fuse(cyl(6.5, -12, 0), hexa(14, 0, 14), cyl(5, 14, 30), rod(31, (0, -12, 58), (0, 1, 0), 24))

@part("relief_valve", "Safety valve, adjustable, 1 inch, set to 1.3 bar", "steel", "opens when the outlet is blocked: keeps the hits small and the voltage of the generator below 60 V; no tap between it and the vessel", inst=[I(T(XR - 52, 0, ZT + 110), "A")], tol=.15)
def _(): return fuse(rod(20, (0, 0, 0), (-1, 0, 0), 45), cyl(22, -22, 22).moved(T(-45)), cyl(17, 20, 70).moved(T(-45)), cyl(24, 70, 90).moved(T(-45)), rod(20, (-45, 0, 0), (0, 1, 0), 45))
@part("vent_cock", "Vent cock G 1/4", "steel", "lets the pressure out before anybody opens a nut", inst=[I(T(XR, PORT, ZT + LT), "A")], tol=.15)
def _(): return fuse(cyl(6.5, -12, 0), hexa(14, 0, 12), cyl(5, 12, 26), rod(4, (0, 0, 20), (0, 1, 0), 26))

# ------------------------------------------------------------ valves
WO = Z0 - SW                                                     # upper face of the rubber of an open waste valve
def disc_(r, t): return cut(cq.Workplane(obj=cyl(r, 0, t)).edges().chamfer(.8).val(), cyl(TO / 2 + .15, -1, t + 1))
@part("disc", "Disc of the waste valve, POM 80 x 12 (for the first test printed in PETG)", "POM", "closes one hole", inst=[I(T(x, y, WO - RUB - DT), "A") for x, y in WASTE], moves=True,
      prnt=PR("flat", walls=6, infill=100, layer=.2, notes="Only for the test. For day and night cut them from POM."))
def _(): return disc_(DISC / 2, DT)
@part("disc_delivery", "Disc of the delivery valve, POM 75 x 10 (for the first test printed in PETG)", "POM", "closes one hole", inst=[I(T(x, y, Z1 + RUBD), "A") for x, y in DELIV], moves=True,
      prnt=PR("flat", walls=6, infill=100, layer=.2, notes="Only for the test. For day and night cut them from POM."))
def _(): return disc_(DISD / 2, DTD)
@part("disc_rubber", "Rubber of the waste valve: two layers of 5 mm NR/SBR with fabric, 80 mm", "rubber", "seals and softens the hit; new every six months", inst=[I(T(x, y, WO - RUB), "A") for x, y in WASTE], moves=True)
def _(): return ring(DISC / 2, TO / 2 + .1, 0, RUB)
@part("rubber_delivery", "Rubber of the delivery valve: 5 mm NR/SBR with fabric, 75 mm", "rubber", "seals and softens the hit; new every six months", inst=[I(T(x, y, Z1), "A") for x, y in DELIV], moves=True)
def _(): return ring(DISD / 2, TO / 2 + .1, 0, RUBD)
@part("washer_thick", "Washer M8, 21 x 4 (DIN 7349), stainless", "stainless steel", "clamps disc and tube", inst=[I(T(x, y, z), "A") for x, y in WASTE for z in (WO - RUB - DT - WT, WO)] + [I(T(x, y, z), "A") for x, y in DELIV for z in (Z1 - WT, Z1 + RUBD + DTD, HUB1 + 12)], moves=True)
def _(): return ring(WR, 4.2, 0, WT)
@part("washer_24", "Washer M8, 24 x 2 (DIN 9021), stainless", "stainless steel", "stops the waste valve on the rubber; one more below the lock nut of every knob", inst=[I(T(*W1, HW1 + 3 + RAISE), "A")] + [I(T(x, y, HW1 + 3), "A") for x, y in W3] + [I(T(x, y, HW1 + g - SINK + 26), "A") for (x, y), g in zip(W3, GAPS)], moves=True)
def _(): return ring(12, 4.2, 0, 2)
SHORT = .5                                                       # the inner tubes are this much shorter than disc and rubber: the rubber is held, the steel carries
LS = HW1 + 3 - (WO + WT); LSD = HUB1 + 12 - (Z1 + RUBD + DTD + WT)      # tubes above the disc: their length sets the stroke
@part("tube_waste", f"Tube above the disc, waste valve: stainless 14 x 2, {LS:.0f} mm", "stainless steel", "slides in the guide, its length sets the stroke of 15 mm; carries more than half of every hit", inst=[I(T(x, y, WO + WT), "A") for x, y in W3], moves=True)
def _(): return ring(TO / 2, TI / 2, 0, LS)
@part("tube_first", f"Tube above the disc, valve 1: stainless 14 x 2, {LS + RAISE:.0f} mm", "stainless steel", "6 mm longer, because valve 1 stops on three rubber rings", inst=[I(T(*W1, WO + WT), "A")], moves=True)
def _(): return ring(TO / 2, TI / 2, 0, LS + RAISE)
@part("tube_waste_in", f"Tube inside disc and rubber, waste valve: stainless 14 x 2, {DT + RUB - SHORT:.1f} mm", "stainless steel", "steel on steel from nut to nut, so the thread does not work alone", inst=[I(T(x, y, WO - RUB - DT), "A") for x, y in WASTE], moves=True)
def _(): return ring(TO / 2, TI / 2, 0, DT + RUB - SHORT)
@part("tube_delivery", f"Tube above the disc, delivery valve: stainless 14 x 2, {LSD:.0f} mm", "stainless steel", "slides in the guide", inst=[I(T(x, y, Z1 + RUBD + DTD + WT), "A") for x, y in DELIV], moves=True)
def _(): return ring(TO / 2, TI / 2, 0, LSD)
@part("tube_delivery_in", f"Tube inside disc and rubber, delivery valve: stainless 14 x 2, {DTD + RUBD - SHORT:.1f} mm", "stainless steel", "steel on steel from nut to nut", inst=[I(T(x, y, Z1), "A") for x, y in DELIV], moves=True)
def _(): return ring(TO / 2, TI / 2, 0, DTD + RUBD - SHORT)
def stem(up, l, *more): z = WO - RUB - DT - WT; return fuse(cyl(4, z - 9, z - 9 + l), hexa(13, z - 6.5, z), hexa(13, HW1 + 5 + up, HW1 + 11.5 + up), *more)
@part("stem_waste", f"Threaded rod M8, stainless, {STEM:.0f} mm, with 2 nuts", "stainless steel", "joins disc, tubes and knob; new every 6 months", inst=[I(T(x, y), "A") for x, y in W3], moves=True)
def _(): return stem(0., STEM)
@part("stem_first", f"Threaded rod M8, stainless, {STEM1:.0f} mm, with 3 nuts, for valve 1", "stainless steel", "10 mm shorter, its upper nut sits 6 mm higher, the third nut locks the magnet cup; new every 6 months", inst=[I(T(*W1), "A")], moves=True)
def _(): return stem(RAISE, STEM1, hexa(13, START - 6.5, START))
@part("stem_delivery", "Threaded rod M8, stainless, 110 mm, with 2 nuts", "stainless steel", "joins disc and tubes", inst=[I(T(x, y), "A") for x, y in DELIV], moves=True)
def _(): z = Z1 - WT; return fuse(cyl(4, z - 9, z + 101), hexa(13, z - 6.5, z), hexa(13, HUB1 + 12 + WT, HUB1 + 18.5 + WT))
@part("spring", "Compression spring, stainless, wire 1.0, 24 mm, 40 mm long, 0.2 N/mm", "stainless steel", "shuts the delivery valve before the water turns back", inst=[I(T(x, y, Z1 + RUBD + DTD), "A") for x, y in DELIV])
def _(): return fuse(*[ring(12.5, 11.5, z, z + 1) for z in (0, 8, 16, 24)], box(11.5, 12.5, -.5, .5, 0, 25))
STOP = HUB0 - (Z1 + RUBD + DTD + WT) - SD                        # stop on the stem of the delivery valve: printed ring and 3 mm of rubber
@part("stroke_ring", f"Stroke ring {STOP - 3:.0f} mm", "PETG", "stops the delivery valve after 10 mm", inst=[I(T(x, y, Z1 + RUBD + DTD + WT), "A") for x, y in DELIV], moves=True, prnt=PR("flat", walls=5, infill=100, notes="Glue the rubber ring of 3 mm on top."))
def _(): return ring(10.9, TO / 2 + .3, 0, STOP - 3)
@part("stroke_rubber", "Rubber ring 3 mm on the stroke ring, 22 / 15", "rubber", "softens the stop of the delivery valve", inst=[I(T(x, y, HUB0 - SD - 3), "A") for x, y in DELIV], moves=True)
def _(): return ring(10.9, TO / 2 + .3, 0, 3)
@part("bush", "Plastic bush 14 / 16 x 20, for wet use", "iglidur", "guide without grease", inst=[I(T(x, y, z), "A") for x, y in WASTE for z in (HW0 + 1, HW1 - 8.5 - BL)] + [I(T(x, y, HUB0 + 2.5), "A") for x, y in DELIV])
def _(): return ring(BO / 2, TO / 2 + .05, 0, BL)
@part("target_washer", "Washer M14, 28 x 2.5, zinc-plated steel", "zinc-plated steel", "the magnet pulls on it", inst=[I(T(x, y, HW1 - 2.5), "A") for x, y in WASTE])
def _(): return ring(14, 7.5, 0, 2.5)
@part("cushion", "Rubber ring 5 mm below the steel washer, 28 / 15", "rubber", "softens the stop when a valve opens", inst=[I(T(x, y, HW1 - 7.5), "A") for x, y in WASTE])
def _(): return ring(14, 7.6, 0, 5)
@part("bumper", "Rubber ring 3 mm on the steel washer, 24 / 15", "rubber", "softens the stop when a valve opens; three of them on valve 1", inst=[I(T(*W1, HW1 + 3 * k), "A") for k in range(3)] + [I(T(x, y, HW1), "A") for x, y in W3])
def _(): return ring(12, 7.6, 0, 3)
@part("magnet_ring", "Ring magnet NdFeB 27 / 16 x 5, N42", "NdFeB", "holds the waste valve open until the water is fast", inst=[I(T(x, y, HW1 + g), "A") for (x, y), g in zip(W3, GAPS)], moves=True)
def _(): return ring(13.5, 8, 0, 5)
@part("knob", "Knob with nut M8 from below: sets the distance of the magnet", "PETG", "tuning by hand; the web between its nut and the lock nut holds it in both directions, no glue", inst=[I(T(x, y, HW1 + g - SINK), "A") for (x, y), g in zip(W3, GAPS)], moves=True, print_loc=RX(180), prnt=PR("upside down, magnet pocket up", walls=5, infill=100, notes="Print it in ASA. Glue the magnet in with epoxy and cover it with epoxy: water must not touch it."))
def _():
    k = cut(cyl(18, 0, 26), cyl(13.6, -1, 5. + SINK + .1), cyl(8.2, -1, 13), cyl(4.3, 0, 30), hexa(13.3, 12.5, 19.6)); return cut(k, *[rod(2.2, (*pol(19.2, 30 * a), -1), (0, 0, 1), 30) for a in range(12)])
@part("knob_nuts", "Nut M8, stainless: one inside the knob, one on top of it", "stainless steel", "the web of the knob is squeezed between them", inst=[I(T(x, y, HW1 + g - SINK + z), "A") for (x, y), g in zip(W3, GAPS) for z in (13.05, 28)], moves=True)
def _(): return cut(hexa(13, 0, 6.5), cyl(4.02, -1, 14))

# ------------------------------------------------------------ starter magnet: opens valve 1 when the ram stands still. No electricity
def cup(n):
    """Cup for n layers of magnets. Its flange nut goes in through a slot from the side: so plastic lies above and below the nut and no glue has to hold the cup on the rod."""
    h = CUPF + 6. * n; slot = [cyl(9.2, 6, 8.4), box(0, 30, -9.2, 9.2, 6, 8.4), hexa(13.3, 6.5, 14.2), box(0, 30, -6.65, 6.65, 6.5, 14.2)]
    return cut(cq.Workplane(obj=cyl(23, 0, h)).faces("<Z").edges().chamfer(3).val(), cyl(20.1, CUPF - .1, h + 1).cut(cyl(11.4, 0, h + 2)), cyl(10.1, h - 5. * n - .1, h + 1), cyl(4.3, -1, CUPF - 1.2), *slot)
@part("starter_cup", "Cup for the starter magnets, one layer, up to 2.5 m of drop", "PETG", "the same cup on rod 1 and, upside down, below the bar", inst=[I(T(*W1, START), "A"), I(T(*W1, FACE + CUP) * RX(180), "A")], moves=True, prnt=PR("flat, magnet pocket up", walls=5, infill=100, notes="Print it in ASA. Ring and disc glued in with epoxy, poles against each other, faces covered with epoxy."))
def _(): return cup(1)
@part("starter_cup_high", "The same cup for two layers of magnets, for 3 to 4 m of drop", "PETG", "takes the place of starter_cup where the drop is higher", inst=[], qty=2, prnt=PR("flat, magnet pocket up", walls=5, infill=100, notes="Only for 3 to 4 m of drop, in place of starter_cup."))
def _(): return cup(2)
@part("starter_nut", "Flange nut M8 (DIN 6923), stainless", "stainless steel", "sits in the slot of the cup", inst=[I(T(*W1, START + 6.05), "A"), I(T(*W1, FACE + CUP - 6.05) * RX(180), "A")], moves=True)
def _(): return cut(fuse(cyl(8.9, 0, 2), hexa(13, 0, 8)), cyl(4.02, -1, 9))
@part("starter_ring", "Ring magnet NdFeB 40 / 23 x 6, N42", "NdFeB", "equal poles of the two sets face each other and push valve 1 open", inst=[I(T(*W1, START + CUP - 6), "A"), I(T(*W1, FACE), "A")], moves=True)
def _(): return ring(20, 11.5, 0, 6)
@part("starter_disc", "Disc magnet NdFeB 20 x 5, N42, poles the other way round than the ring", "NdFeB", "makes the push short: strong when the valve is shut, almost nothing when it is open", inst=[I(T(*W1, START + CUP - 5), "A"), I(T(*W1, FACE), "A")], moves=True)
def _(): return cyl(10, 0, 5)
@part("starter_bar", "Flat bar 80 x 12, aluminum, 350 mm, on two posts", "aluminum", "carries the upper magnets", inst=[I(T(), "A")])
def _(): return cut(rbox(-175, 175, -40, 40, 6, BAR0, BAR1).moved(BAR_AT), *[cyl(8.75, BAR0 - 1, BAR1 + 1, *p) for p in POSTS], cyl(4.5, BAR0 - 1, BAR1 + 1, *W1))
@part("starter_post", f"Threaded rod M16 x {POST - 65:.0f}, stainless, with coupling nut M16 x 48, 2 nuts and 2 washers", "stainless steel", "stands on a rod of the lid, so the block stays the same with or without the starter magnet", inst=[I(T(x, y), "A") for x, y in POSTS])
def _(): return fuse(cut(hexa(24, Z1 + 16, Z1 + 64), cyl(7.9, Z1 + 15, 65)), cyl(8, 65, POST), hexa(24, BAR0 - 16, BAR0 - 3), cyl(15, BAR0 - 3, BAR0), cyl(15, BAR1, BAR1 + 3), hexa(24, BAR1 + 3, BAR1 + 16))
@part("starter_rod", "Threaded rod M8, stainless, 65 mm, with 3 nuts", "stainless steel", "turn it to set the air between the magnets", inst=[I(T(*W1), "A")])
def _(): b = FACE + CUP; return fuse(cyl(4, b - 15.5, b + 49.5), hexa(13, b, b + 6.5), hexa(13, BAR0 - 6.5, BAR0), hexa(13, BAR1, BAR1 + 6.5))

# ------------------------------------------------------------ guide cages
def cage(centers, feet, ox, seat, h0, h1, wide=8., high=99.):
    """Hubs above the holes, joined by upright ribs to feet beside the holes. seat: pocket for rubber ring and steel washer in the hub. wide, high: size of the ribs."""
    s = []; fz = Z1; r = HUB_R + 2 if seat else HUB_R
    for x, y in centers: s += [cone(9, 13, h0, h0 + 9).moved(T(x, y)), cyl(13, h0 + 9, h1, x, y), cone(13, r, h1 - 18, h1 - 12).moved(T(x, y)), cyl(r, h1 - 12, h1, x, y)] if seat else [cone(9.5, r, h0, h0 + 9).moved(T(x, y)), cyl(r, h0 + 9, h1, x, y)]
    for k, (x, y) in enumerate(feet): s.append(cyl(6.5 if k == 0 and not seat else 9, fz, h1, x, y))      # the middle foot of the delivery cage is thin: the discs move 3 mm beside it
    for x, y in centers:                                         # every hub hangs on ribs to its neighbor feet
        for d, u, v in sorted((math.hypot(x - u, y - v), u, v) for u, v in feet)[:3]:
            a = math.degrees(math.atan2(v - y, u - x)); s.append(box(9.5, d, -wide / 2, wide / 2, max(h0 + 4, h1 - high), h1).moved(T(x, y) * RZ(a)))
    c = s[0].fuse(*s[1:]).clean(); h = [cyl(BO / 2 + .05, h0 - 1, h1 + 1, x, y) for x, y in centers] + [cyl(3.3, fz - 1, h1 + 1, x, y) for x, y in feet] + ([cyl(14.3, h1 - 7.5, h1 + 1, x, y) for x, y in centers] if seat else [])
    return one(c.cut(*h).clean()).moved(T(-ox))
@part("cage_waste", "Guide cage for the four waste valves", "PETG", "guides the stems, carries the steel washers", inst=[I(T(), "A")], prnt=PR("upside down", walls=6, infill=60, brim=4, notes="Print it in ASA. Feet point up. New one ready on the shelf."), print_loc=RX(180))
def _(): return cage(WASTE, FEET_W, 0, True, HW0, HW1, 12., 30.)
@part("cage_delivery", "Guide cage for the three delivery valves", "PETG", "guides the stems, stops the springs", inst=[I(T(XR), "A")], prnt=PR("upside down", walls=6, infill=60, brim=4, notes="Print it in ASA."), print_loc=RX(180))
def _(): return cage(DELIV, FEET_D, XR, False, HUB0, HUB1)
@part("screw_m6_waste", "Screw M6 x 140, stainless, hexagon head below, nut above", "stainless steel", "holds the cage", inst=[I(T(x, y), "A") for x, y in FEET_W])
def _(): return fuse(cyl(3, Z0, Z0 + 136.5), hexa(10, Z0 - 4, Z0), hexa(10, HW1, HW1 + 6))
@part("screw_m6_delivery", "Screw M6 x 100, stainless, hexagon head below, nut above", "stainless steel", "holds the cage", inst=[I(T(x, y), "A") for x, y in FEET_D])
def _(): return fuse(cyl(3, Z0, Z0 + 96.5), hexa(10, Z0 - 4, Z0), hexa(10, HUB1, HUB1 + 6))
@part("rubber_template", "Cutting template for rubber discs and rings", "PETG", "cut around it with a knife, use the holes for the punch", inst=[], qty=1, prnt=PR("flat", walls=4, infill=30))
def _(): return cut(cyl(DISC / 2, 0, 4), cyl(TO / 2, -1, 9), cyl(12, -1, 9, 24).cut(cyl(TO / 2 + .5, -2, 10, 24)))

@part("gap_gauges", "Six forks to set the magnet gap: 7, 8, 9, 10, 11 and 12 mm", "PETG", "slide one between knob and cage, turn the knob until it touches", inst=[], qty=1, prnt=PR("flat", walls=4, infill=100, notes="Every fork is 0.6 mm thinner than its number, because the magnet sits 0.6 mm below the rim."))
def _(): return one(fuse(box(0, 6 * 42 - 6, -8, 0, 0, 3), *[cut(box(42 * k, 42 * k + 36, -1, 40, 0, g - SINK), box(42 * k + 5.5, 42 * k + 30.5, 12, 41, -1, 20)) for k, g in enumerate((7, 8, 9, 10, 11, 12))]))
