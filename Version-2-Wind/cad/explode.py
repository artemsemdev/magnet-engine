"""Offsets for an exploded view, mm in assembly coordinates. Generator and hub parts move along the shaft axis x, the head and the tail along their own directions."""
from windlib import *
AXIS = (cos(RO["tilt_deg"]), 0.0, sin(RO["tilt_deg"]))
SHAFT = [("stator_washer_a", 30), ("stator_nut_a", 10), ("stator_stud", 60), ("angle_bolt_b", 130), ("cover_nut", 230), ("cover_washer", 30), ("cover_screw", 10), ("generator_cover", 230), ("cable_foot", 330), ("foot_screw", 480), ("cable_tie", 330), ("cable_grommet", 150), ("generator_cable", 0),
         ("wheel_hub", 170), ("hub_stud", 170), ("disc_rear", 260), ("holder_nut_rear", 230), ("magnet_rear", 300), ("holder_rear", 330), ("holder_screw_rear", 360), ("nut_rear_disc", 345), ("stator_tube", 300), ("stator_sleeve", 400), ("coil", 440), ("carrier", 400), ("stator_resin", 490), ("stator_washer_b", 540), ("stator_nut_b", 555),
         ("disc_sleeve", 590), ("plate_screw", 610), ("jack_plate", 640), ("holder_screw_front", 610), ("holder_front", 650), ("magnet_front", 680), ("jack_nut", 700), ("disc_front", 730), ("holder_nut_front", 760), ("plate_nut", 760), ("washer_front_disc", 790), ("nut_front_disc", 805),
         ("blade_plate_rear", 880), ("plate_sleeve", 950), ("blade_plate_front", 1060), ("washer_blades", 1110), ("nut_blades", 1130), ("locknut_blades", 1160), ("dome_washer", 1300), ("dome_screw", 1330), ("hub_dome", 1240)]
BLADE_BOLT = dict(washer_a=840, washer_b=1090, nut=1110)
UP = [("yaw_hood", 260), ("hood_washer", 290), ("hood_screw", 310), ("lift_nut", 150), ("lift_rod", 150), ("lift_ring", 90), ("yaw_bush_top", 50), ("mast_ring", 200), ("cable_grip_base", 60), ("cable_grip_cap", 130), ("grip_washer", 170), ("grip_screw", 190), ("yaw_bush_bottom", -50), ("yaw_washer", -90), ("pipe_clamp", -130), ("clamp_bolt", -130), ("frame", 0)]
def offset(name, group, hinge=None):
    """hinge: direction square to the rear flange, for bracket and tail."""
    ax = lambda d: [round(d * c, 1) for c in AXIS]
    if name.startswith("blade_") and "segment" in name or name.split("_")[-1].isdigit() and "_pin_" in name or any(t in name for t in ("_spar_", "_socket", "_anchor", "_root_stud", "_ring_inner", "_ring_outer")) and name.startswith("blade_"): return ax(980)
    if name.startswith(("blade_bolt", "sleeve_bolt")): return ax(next((v for k, v in BLADE_BOLT.items() if name.endswith(k)), 820))
    hit = [(len(k), v) for k, v in SHAFT if name.startswith(k)]
    if hit: return ax(max(hit)[1])
    hit = [(len(k), v) for k, v in UP if name.startswith(k)]
    if hit: return [0.0, 0.0, float(max(hit)[1])]
    if name.startswith(("stator_plate",)): return ax(100)
    if name.startswith(("plate_angle", "angle_bolt")): return ax(60) if name.startswith("angle_bolt_b") else [0.0, 60.0 if name.startswith("plate_angle") else 120.0, 0.0]
    if name.startswith(("bar_clamp", "bar_bolt")): return [0.0, -120.0 if name.endswith(("_b", "_nut")) else 160.0, 0.0]
    h = hinge or (-1.0, 0.0, 0.0)
    if group == "tail": return [round(420 * c, 1) for c in h] if not name.startswith(("tail_vane", "vane", "angle_cap", "u_bolt", "u_nut", "u_washer")) else [round(420 * h[0], 1), round(420 * h[1] - 160, 1), 0.0]
    if group == "head" and name.startswith(("hinge", "stop", "rubber", "buffer", "bar_washer", "bar_screw")): return [round((150 if name == "hinge_bracket" else 200) * c, 1) for c in h]
    return [0.0, 0.0, 0.0]
