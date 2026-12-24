"""Core electromagnetic model of the axial-flux PM (AFPM) generator.   Evidence level of its outputs: [CALC]

Field
-----
Magnets are exact analytic 3-D bodies (magpylib: rigid axial magnetization, mu_r = 1).
The steel back-iron discs are represented by the method of images for mu -> infinity:
two planes at z = 0 and z = D turn the magnets into an infinite stack of doubled
magnets. Limits: no saturation, no finite disc diameter. Both are checked by FEM in 05-Simulations.

Flux linkage
------------
Bz(r, theta, z) is expanded in theta harmonics n*p. The turn-density function w(r, theta)
(1 in the coil hole, falling linearly to 0 across the coil leg) is integrated against each
harmonic, which gives lambda(theta_rotor), hence EMF, torque constant and waveform.

Units: SI inside, mm in the geometry dataclass.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict, replace
import numpy as np
import magpylib as magpy

MU0 = 4e-7 * np.pi
RHO_CU_20 = 1.724e-8      # ohm*m, annealed copper (IEC 60028: 0.017241 ohm*mm2/m)
ALPHA_CU = 0.00393        # 1/K
RHO_CU_MASS = 8960.0
RHO_NDFEB = 7500.0
RHO_STEEL = 7850.0


@dataclass(frozen=True)
class Geom:
    poles: int = 16            # magnets per magnet rotor
    coils: int = 12
    r_mean: float = 75.0       # mm, magnet center radius
    shape: str = "block"       # block | disc
    mag_t: float = 20.0        # mm, tangential width (block) or diameter (disc)
    mag_r: float = 20.0        # mm, radial length (block); ignored for disc
    mag_h: float = 10.0        # mm, thickness (magnetized direction)
    Br: float = 1.30           # T at 20 degC
    stator_h: float = 11.0     # mm, stator body thickness including skins
    skin: float = 0.5          # mm, insulation/laminate on each stator face
    clear: float = 1.0         # mm, running clearance on each side
    iron_h: float = 5.0        # mm, back-iron thickness
    two_magnet_rotors: bool = True
    back_iron: bool = True
    coil_gap: float = 1.0      # mm, spacing between adjacent coils
    hole_t: float = 10.0       # mm, coil hole tangential width at r_mean
    hole_r: float = 20.0       # mm, coil hole radial length
    wire_d: float = 0.8        # mm, bare copper diameter
    enamel: float = 0.07       # mm, added to diameter by enamel (grade 1/2)
    strands: int = 1           # parallel strands per turn
    fill: float = 0.62         # insulated round wire area / winding window (hand wound)
    turns: int = 0             # 0 -> fill the window

    @property
    def p(self): return self.poles // 2
    @property
    def gap_mm(self): return self.stator_h + 2 * self.clear          # magnet face to magnet face
    @property
    def coil_h(self): return self.stator_h - 2 * self.skin
    @property
    def coil_per_phase(self): return self.coils // 3


# ---------------------------------------------------------------- field
def _sources(g: Geom, images: int = 2):
    """Return magpylib sources: list of (cx, cy, cz, angle, half..., sign)."""
    t, gap = g.mag_h, g.gap_mm
    D = gap + 2 * t if g.two_magnet_rotors else gap + t
    # z = 0 is the iron surface under rotor A
    layers = []
    if g.back_iron:
        if g.two_magnet_rotors:
            for k in range(-images, images + 1):
                layers.append((k * D, 2 * t))
        else:
            for k in range(-images, images + 1):
                layers.append((2 * k * D, 2 * t))
    else:
        layers.append((t / 2, t))
        if g.two_magnet_rotors:
            layers.append((t + gap + t / 2, t))
    pos, ori, sgn, h = [], [], [], []
    for i in range(g.poles):
        a = 2 * np.pi * i / g.poles
        for zc, hh in layers:
            pos.append((g.r_mean * np.cos(a), g.r_mean * np.sin(a), zc))
            ori.append(a); sgn.append((-1) ** i); h.append(hh)
    return np.array(pos), np.array(ori), np.array(sgn), np.array(h)


def b_field(g: Geom, pts_mm: np.ndarray, images: int = 2) -> np.ndarray:
    """B (T) at points (mm). z = 0 is the inner surface of the back iron of rotor A."""
    pos, ori, sgn, h = _sources(g, images)
    pts = np.atleast_2d(pts_mm).astype(float)
    B = np.zeros_like(pts)
    c, sn = np.cos(ori)[:, None], np.sin(ori)[:, None]
    d = pts[None] - pos[:, None]                                   # (source, point, xyz)
    loc = np.stack([d[..., 0] * c + d[..., 1] * sn, -d[..., 0] * sn + d[..., 1] * c, d[..., 2]], -1)
    for hh in np.unique(h):
        k = h == hh
        pol = np.array([0, 0, g.Br])
        if g.shape == "block":
            src = magpy.magnet.Cuboid(polarization=pol, dimension=np.array([g.mag_r, g.mag_t, hh]) * 1e-3)
        else:
            src = magpy.magnet.Cylinder(polarization=pol, dimension=np.array([g.mag_t, hh]) * 1e-3)
        b = src.getB(loc[k].reshape(-1, 3) * 1e-3).reshape(k.sum(), -1, 3) * sgn[k][:, None, None]
        B[:, 0] += (b[..., 0] * c[k] - b[..., 1] * sn[k]).sum(0)
        B[:, 1] += (b[..., 0] * sn[k] + b[..., 1] * c[k]).sum(0)
        B[:, 2] += b[..., 2].sum(0)
    return B


def bz_harmonics(g: Geom, r_mm, z_mm, nmax=9, nq=10):
    """Odd harmonics b_n(z, r): Bz = sum b_n cos(n p theta), Btheta = sum bt_n sin(n p theta).
    The pattern is even about a pole axis and odd about the pole boundary, so a quarter period
    sampled at nq midpoints holds all the information."""
    th = (np.arange(nq) + 0.5) * (np.pi / 2 / g.p) / nq
    R, TH, Z = np.meshgrid(r_mm, th, z_mm, indexing="ij")
    P = np.stack([R * np.cos(TH), R * np.sin(TH), Z], -1).reshape(-1, 3)
    B = b_field(g, P)
    Bz = B[:, 2].reshape(R.shape)
    Bt = (-B[:, 0] * np.sin(TH).ravel() + B[:, 1] * np.cos(TH).ravel()).reshape(R.shape)
    ns = np.arange(1, nmax + 1, 2)
    out = np.array([2 / nq * np.einsum("rtz,t->zr", Bz, np.cos(n * g.p * th)) for n in ns])
    outt = np.array([2 / nq * np.einsum("rtz,t->zr", Bt, np.sin(n * g.p * th)) for n in ns])
    return ns, out, outt


# ---------------------------------------------------------------- coil
def coil_leg_width(g: Geom) -> float:
    """Largest leg width (mm) that fits between neighbors at the inner end of the coil hole."""
    sector = 2 * np.pi / g.coils
    # hole is a keystone: tangential width scales with r so that legs stay radial
    best = 0.0
    for w in np.arange(1.0, 30.0, 0.05):
        ok = True
        for r in np.linspace(g.r_mean - g.hole_r / 2, g.r_mean + g.hole_r / 2, 9):
            if hole_width(g, r) + 2 * w + g.coil_gap > 2 * r * np.sin(sector / 2):
                ok = False; break
        if not ok: break
        best = w
    return best


def hole_width(g: Geom, r):
    """Keystone hole. Sides are inclined by the half sector angle so that each leg has constant width."""
    return np.maximum(g.hole_t + 2 * (r - g.r_mean) * np.tan(np.pi / g.coils), 0.5)


def _hole_polygon(g: Geom):
    r0, r1 = g.r_mean - g.hole_r / 2, g.r_mean + g.hole_r / 2
    w0, w1 = hole_width(g, r0), hole_width(g, r1)
    return np.array([[r0, -w0 / 2], [r1, -w1 / 2], [r1, w1 / 2], [r0, w0 / 2]])


def _dist_outside(poly, X, Y):
    """Distance from points to a convex polygon (0 inside)."""
    P = np.stack([X, Y], -1)
    dmin = np.full(X.shape, 1e9); inside = np.ones(X.shape, bool)
    m = len(poly)
    for i in range(m):
        a, b = poly[i], poly[(i + 1) % m]
        ab = b - a
        t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
        dmin = np.minimum(dmin, np.linalg.norm(P - (a + t[..., None] * ab), axis=-1))
        inside &= (ab[0] * (P[..., 1] - a[1]) - ab[1] * (P[..., 0] - a[0])) >= 0
    return np.where(inside, 0.0, dmin)


def coil_data(g: Geom):
    w = coil_leg_width(g)
    poly = _hole_polygon(g)
    per_in = sum(np.linalg.norm(poly[(i + 1) % 4] - poly[i]) for i in range(4))
    mlt = per_in + np.pi * w                       # mean turn length, mm
    d_ins = g.wire_d + g.enamel
    window = w * g.coil_h
    turns = g.turns or int(window * g.fill / (g.strands * np.pi * d_ins ** 2 / 4))
    a_cu = g.strands * np.pi * g.wire_d ** 2 / 4   # mm2
    r20 = RHO_CU_20 * turns * mlt * 1e-3 / (a_cu * 1e-6)
    return dict(leg=w, mlt=mlt, turns=turns, a_cu=a_cu, R20=r20, wire_len_m=turns * mlt * 1e-3 * g.strands,
                window=window, fill_actual=turns * g.strands * np.pi * d_ins ** 2 / 4 / window,
                r_in=g.r_mean - g.hole_r / 2 - w, r_out=g.r_mean + g.hole_r / 2 + w)


def flux_linkage(g: Geom, nz=4, nr=41, nmax=7):
    """Harmonics of the flux linkage of one coil per turn (Wb), averaged over the coil height."""
    c = coil_data(g)
    r = np.linspace(c["r_in"], c["r_out"], nr)
    z0 = g.mag_h + g.clear + g.skin
    x, wg = np.polynomial.legendre.leggauss(nz)
    z = z0 + g.coil_h * (x + 1) / 2; wz = wg / 2
    ns, bz, bt = bz_harmonics(g, r, z, nmax)
    b_avg = np.einsum("nzr,z->nr", bz, wz)
    th = np.linspace(-np.pi / g.coils * 1.15, np.pi / g.coils * 1.15, 161)
    R, TH = np.meshgrid(r, th, indexing="ij")
    dens = 1 - np.clip(_dist_outside(_hole_polygon(g), R * np.cos(TH), R * np.sin(TH)) / c["leg"], 0, 1)
    lam = []
    for i, n in enumerate(ns):
        inner = np.trapezoid(dens * np.cos(n * g.p * TH), th, axis=1)
        lam.append(np.trapezoid(b_avg[i] * inner * r, r) * 1e-6)
    # mean-square field over the active leg (for strand eddy loss), fundamental + harmonics weighted by n^2
    rr = (r > g.r_mean - g.mag_r / 2) & (r < g.r_mean + g.mag_r / 2) if g.shape == "block" else abs(r - g.r_mean) < g.mag_t / 2
    b2 = sum(n ** 2 * (np.einsum("zr,z->r", bz[i] ** 2 + bt[i] ** 2, wz))[rr].mean() for i, n in enumerate(ns))
    return ns, np.array(lam), c, float(b2), (r, z, bz)


# ---------------------------------------------------------------- machine
@dataclass
class Machine:
    g: Geom
    ke_ph_pk: float      # V*s/rad (mech), fundamental phase EMF peak per rad/s
    lam_h: np.ndarray    # phase flux linkage harmonics, Wb
    ns: np.ndarray
    R20: float           # phase resistance at 20 C (star)
    coil: dict
    b2_eddy: float
    B_gap_pk: float
    B_iron: float
    F_axial: float       # N attraction between rotors
    m_mag: float; m_cu: float; m_iron: float
    J: float

    def R(self, T): return self.R20 * (1 + ALPHA_CU * (T - 20))
    def emf_rms(self, rpm): return self.ke_ph_pk * rpm * np.pi / 30 / np.sqrt(2)
    def vdc0(self, rpm): return 3 * np.sqrt(6) / np.pi * self.emf_rms(rpm)
    def p_eddy(self, rpm, T=40.):
        """Strand eddy loss. The leg integral is scaled to ALL copper and all field components with the factor 1.42 found by the
        independent audit (pass 1, finding N-01). Assumes a twisted bundle: no circulating current."""
        w = self.g.p * rpm * np.pi / 30
        vol = self.m_cu / RHO_CU_MASS * min(1.0, 2 * self.g.hole_r / self.coil["mlt"] * 1.0)
        return w ** 2 * self.b2_eddy * (self.g.wire_d * 1e-3) ** 2 / (32 * RHO_CU_20 * (1 + ALPHA_CU * (T - 20))) * vol * 1.42


def build(g: Geom, fast: bool = False) -> Machine:
    """fast=True skips the axial-force integral (F_axial = nan) for large sweeps."""
    ns, lam1, c, b2, (r, z, bz) = flux_linkage(g)
    ncp = g.coil_per_phase
    lam = lam1 * c["turns"] * ncp
    ke = g.p * lam[0]
    # mid-gap field over the magnet center and flux per pole at the iron surface
    zmid = g.mag_h + g.gap_mm / 2
    Bc = b_field(g, np.array([[g.r_mean, 0, zmid]]))[0, 2]
    # iron: half the pole flux at the iron surface passes through the disc cross-section
    amag = (g.mag_t * g.mag_r if g.shape == "block" else np.pi * g.mag_t ** 2 / 4) * 1e-6
    bfe = b_field(g, np.array([[g.r_mean, 0, 1e-3]]))[0, 2]
    radial_w = (g.mag_r if g.shape == "block" else g.mag_t) + 6.0
    B_iron = abs(bfe) * amag / 2 / (radial_w * g.iron_h * 1e-6)
    # Maxwell stress on the mid plane
    F = np.nan
    a = (np.arange(12) + 0.5) * (np.pi / 2 / g.p) / 12
    rr = np.linspace(g.r_mean - 35, g.r_mean + 35, 36)
    if not fast:
        RR, AA = np.meshgrid(rr, a, indexing="ij")
        BB = b_field(g, np.stack([RR * np.cos(AA), RR * np.sin(AA), np.full(RR.shape, zmid)], -1).reshape(-1, 3))
        s = (BB[:, 2] ** 2 - BB[:, 0] ** 2 - BB[:, 1] ** 2).reshape(RR.shape) / (2 * MU0)
        F = np.trapezoid(s.mean(1) * 2 * np.pi * rr, rr) * 1e-6
    n_mag = g.poles * (2 if g.two_magnet_rotors else 1)
    m_mag = n_mag * amag * g.mag_h * 1e-3 * RHO_NDFEB
    m_cu = g.coils * c["turns"] * c["mlt"] * 1e-3 * c["a_cu"] * 1e-6 * RHO_CU_MASS
    ro = g.r_mean + (g.mag_r if g.shape == "block" else g.mag_t) / 2 + 5
    m_fe = 2 * np.pi * (ro ** 2 - 20 ** 2) * g.iron_h * 1e-9 * RHO_STEEL if g.back_iron else 0
    J = 0.5 * m_fe * ((ro * 1e-3) ** 2 + 0.02 ** 2) + m_mag * (g.r_mean * 1e-3) ** 2
    return Machine(g, ke, lam, ns, c["R20"] * ncp, c, b2, float(Bc), float(B_iron), float(F), m_mag, m_cu, m_fe, J)


def dc_operating_point(m: Machine, rpm: float, p_dc: float, T_cu=70.0, v_diode=0.5):
    """Diode bridge + stiff DC bus free to float with speed (no regulation). Returns None if p_dc is not reachable."""
    v0 = m.vdc0(rpm) - 2 * v_diode
    Rdc = 2 * m.R(T_cu)
    if v0 <= 0 or p_dc > v0 ** 2 / (4 * Rdc): return None
    i = (v0 - np.sqrt(v0 ** 2 - 4 * Rdc * p_dc)) / (2 * Rdc)
    v = v0 - Rdc * i
    p_cu = 2 * m.R(T_cu) * i ** 2; p_d = 2 * v_diode * i; p_e = m.p_eddy(rpm)
    return dict(rpm=rpm, vdc=v, idc=i, p_dc=p_dc, p_cu=p_cu, p_diode=p_d, p_eddy=p_e,
                p_em=p_dc + p_cu + p_d + p_e, eta_em=p_dc / (p_dc + p_cu + p_d + p_e))


if __name__ == "__main__":
    import time
    t = time.time()
    m = build(Geom())
    print(f"build {time.time()-t:.2f}s  Bgap={m.B_gap_pk:.3f} T  Biron={m.B_iron:.2f} T  Fax={m.F_axial:.0f} N")
    print("coil", {k: round(v, 2) for k, v in m.coil.items()}, " R_ph20=%.3f" % m.R20)
    print("harmonics", (m.lam_h / m.lam_h[0]).round(4))
    for rpm in (300, 500, 750, 1000):
        print(rpm, "Vdc0=%.1f" % m.vdc0(rpm), {k: round(v, 2) for k, v in (dc_operating_point(m, rpm, 50) or {}).items()})
    print("masses mag/cu/fe", round(m.m_mag, 3), round(m.m_cu, 3), round(m.m_iron, 3), "J", round(m.J, 5))
