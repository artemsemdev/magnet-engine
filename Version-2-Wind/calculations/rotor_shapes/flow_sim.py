"""Three-dimensional flow simulation of wind rotors with thin sheet blades ("spiral rotor", "Savonius rotor", flat disc).   [SIM]
Method: lattice Boltzmann, D3Q27, recursive regularized collision, Smagorinsky turbulence model. The turning body is a voxel map that is forced to
move with the wall speed in every time step; the force on the body is the momentum that the air loses in these cells.
Wall model: no flow through the sheet, and skin friction from the flat plate coefficient (0.005 for each side), because the grid is far too
coarse to resolve the thin layer of slow air on the wall. The usual no-slip wall (slip=0) gives far too much friction here.
Needs PyTorch with an Apple GPU (Metal). Library part: run single cases with case(...); studies are in run_study.py."""
import math, time
import numpy as np, torch
from scipy.ndimage import convolve1d

METAL = r"""
#include <metal_stdlib>
using namespace metal;
constant int NX=@NX@, NY=@NY@, NZ=@NZ@, MX=@MX@, MY=@MY@, MZ=@MZ@;
constant uint N=(uint)NX*(uint)NY*(uint)NZ;
constant float S=32768.0f;
constant int BIN=64;
#define CX(i) ((i)%3-1)
#define CY(i) (((i)/3)%3-1)
#define CZ(i) ((i)/9-1)
#define W1(c) ((c)==0?2.f/3:1.f/6)
#define WW(i) (W1(CX(i))*W1(CY(i))*W1(CZ(i)))
inline uint id(int x,int y,int z){ return (uint)x+(uint)NX*((uint)y+(uint)NY*(uint)z); }
// P: 0 U, 1 tau0, 2 Smagorinsky factor, 3 cos, 4 sin, 5 omega, 6 cx, 7 cy, 8 cz, 9 map spacing, 10 reach of the body, 11 slip share, 12 disc force, 13 sponge start x, 14 friction coefficient / sheet cells, 15 speed of the whole body along x, 16 to 18 sideways waves in the wind: strength, phase, wave number
kernel void step(device const REAL* A [[buffer(0)]], device REAL* B [[buffer(1)]], device const half4* M [[buffer(2)]], device atomic_float* H [[buffer(3)]],
                 constant float* P [[buffer(4)]], constant int& slot [[buffer(5)]], uint3 g [[thread_position_in_grid]]){
  int x=g.x,y=g.y,z=g.z; uint n=id(x,y,z); float f[27]; float U=P[0];
  bool side=@OPEN@ && (y==0||y==NY-1||z==0||z==NZ-1);
  if(x==0||x==NX-1||side){                       // open borders: equilibrium with values of the neighbor cell
    int xn=clamp(x,1,NX-2), yn=side?clamp(y,1,NY-2):y, zn=side?clamp(z,1,NZ-2):z; uint m=id(xn,yn,zn);
    float r=0,ux=0,uy=0,uz=0; for(int i=0;i<27;i++){ float q=A[(uint)i*N+m]/S; r+=q; ux+=CX(i)*q; uy+=CY(i)*q; uz+=CZ(i)*q; }
    r+=1; ux/=r; uy/=r; uz/=r;
    if(x==0){ ux=U; uy=P[16]*sin(P[18]*z+P[17]); uz=P[16]*sin(.8f*P[18]*y+1.3f*P[17]+1); } else r=1;
    float3 u=float3(ux,uy,uz), p0=2.f/3-u*u, pm=1.f/6-.5f*u+.5f*u*u, pp=1.f/6+.5f*u+.5f*u*u; float3 ph[3]={pm,p0,pp};
    for(int i=0;i<27;i++) B[(uint)i*N+n]=REAL(S*(r*ph[i%3].x*ph[(i/3)%3].y*ph[i/9].z-WW(i)));
    return; }
  float r=0,jx=0,jy=0,jz=0;
  uint X3[3]={(uint)x+1,(uint)x,(uint)x-1}, Y3[3]={(uint)NX*(uint)(y+1==NY?0:y+1),(uint)NX*(uint)y,(uint)NX*(uint)(y==0?NY-1:y-1)}, Z3[3]={(uint)NX*(uint)NY*(uint)(z+1==NZ?0:z+1),(uint)NX*(uint)NY*(uint)z,(uint)NX*(uint)NY*(uint)(z==0?NZ-1:z-1)};
@PULL@
  r+=1; float3 us=float3(jx,jy,jz)/r, F=0; float3 p=float3(x,y,z)-float3(P[6],P[7],P[8]);
  if(all(abs(p)<P[10])){
    float c=P[3], s=P[4]; float3 b, wall;
#if AXIS==0
    b=float3(p.x, c*p.y+s*p.z, -s*p.y+c*p.z); wall=P[5]*float3(0,-p.z,p.y);
#else
    b=float3(c*p.x+s*p.y, -s*p.x+c*p.y, p.z); wall=P[5]*float3(-p.y,p.x,0);
#endif
    wall.x+=P[15]; float3 q=b/P[9]+.5f*float3(MX-1,MY-1,MZ-1); int3 k=int3(floor(q)); 
    if(all(k>=0)&&k.x<MX-1&&k.y<MY-1&&k.z<MZ-1){ float3 t=q-float3(k); float4 v=0;
      for(int e=0;e<8;e++){ int3 o=int3(e&1,(e>>1)&1,e>>2); float a=(o.x?t.x:1-t.x)*(o.y?t.y:1-t.y)*(o.z?t.z:1-t.z);
        v+=a*float4(M[(uint)(k.x+o.x)+(uint)MX*((uint)(k.y+o.y)+(uint)MY*(uint)(k.z+o.z))]); }
      if(v.x>.002f){ int hb=(slot*BIN+((x+5*y+11*z)&(BIN-1)))*8;
#if DISC
        F=float3(-P[12]*v.x,0,0); float3 u1=us+.5f*F/r;
        if(slot>=0){ atomic_fetch_add_explicit(&H[hb+0],-F.x,memory_order_relaxed); atomic_fetch_add_explicit(&H[hb+3],-F.x*u1.x,memory_order_relaxed); }
#else
        float3 d=wall-us, nb=v.yzw; float l=length(nb);
        if(l>.05f*v.x && P[11]>0){ nb/=l;
#if AXIS==0
          float3 nn=float3(nb.x, c*nb.y-s*nb.z, s*nb.y+c*nb.z);
#else
          float3 nn=float3(c*nb.x-s*nb.y, s*nb.x+c*nb.y, nb.z);
#endif
          float3 dn=dot(d,nn)*nn, dt=d-dn; d=(1-P[11])*d+P[11]*dn+P[11]*.5f*P[14]*length(dt)*dt; }
        F=2*r*min(v.x,1.f)*d; float3 T=-cross(p,F);
        if(slot>=0){ atomic_fetch_add_explicit(&H[hb+0],-F.x,memory_order_relaxed); atomic_fetch_add_explicit(&H[hb+1],-F.y,memory_order_relaxed); atomic_fetch_add_explicit(&H[hb+2],-F.z,memory_order_relaxed); }
        if(slot>=0) atomic_fetch_add_explicit(&H[hb+3],AXIS==0?T.x:T.z,memory_order_relaxed);
#endif
      } } }
  float3 u=us+.5f*F/r;
  // second central moments of the part that is not in equilibrium
  float xx=0,yy=0,zz=0,xy=0,xz=0,yz=0;
@SECOND@
  float pr=(r-1)/3; xx+=u.x*F.x-pr-r*u.x*u.x; yy+=u.y*F.y-pr-r*u.y*u.y; zz+=u.z*F.z-pr-r*u.z*u.z;
  xy+=.5f*(u.x*F.y+u.y*F.x)-r*u.x*u.y; xz+=.5f*(u.x*F.z+u.z*F.x)-r*u.x*u.z; yz+=.5f*(u.y*F.z+u.z*F.y)-r*u.y*u.z;
  float tr=(xx+yy+zz)/3; xx-=tr; yy-=tr; zz-=tr;                       // compression waves are damped at once
  float tau0=P[1]; if(x>P[13]) tau0+=.1f*(x-P[13])/(NX-P[13]);
  float Q=sqrt(xx*xx+yy*yy+zz*zz+2*(xy*xy+xz*xz+yz*yz)); float tau=.5f*(tau0+sqrt(tau0*tau0+P[2]*Q/r));
  float a=1-1/tau; xx*=a; yy*=a; zz*=a; xy*=a; xz*=a; yz*=a; float3 h=.5f*F;
  // recursive regularized: all higher central moments go to equilibrium
  float3 ph[3]={1.f/6-.5f*u+.5f*u*u, 2.f/3-u*u, 1.f/6+.5f*u+.5f*u*u}, ch[3]={u-.5f, -2*u, u+.5f}; float ps[3]={.5f,-1.f,.5f};
@PUSH@
}
"""
C = np.array([[i % 3 - 1, i // 3 % 3 - 1, i // 9 - 1] for i in range(27)])

def unroll(src):
    """writes the loops over the 27 directions out as plain lines (three times faster on the graphics unit)"""
    ax = lambda v, k, i: {-1: f"-{v}[{i}]", 0: "", 1: f"+{v}[{i}]"}[k]; R = range(27); w1 = lambda c: 2 / 3 if c == 0 else 1 / 6; W = [w1(a) * w1(b) * w1(c) for a, b, c in C.tolist()]
    pull = "\n".join(f"  f[{i}]=A[{i}u*N+X3[{i % 3}]+Y3[{i // 3 % 3}]+Z3[{i // 9}]]*(1/S);" for i in R)
    pull += "\n  r=" + "+".join(f"f[{i}]" for i in R) + ";" + "".join(f" {n}=" + "".join(ax("f", C[i][k], i) for i in R) + ";" for k, n in enumerate(("jx", "jy", "jz")))
    sec = "  " + " ".join(f"{n}=" + "".join(ax("f", C[i][k] * C[i][l], i) for i in R) + ";" for n, k, l in (("xx", 0, 0), ("yy", 1, 1), ("zz", 2, 2), ("xy", 0, 1), ("xz", 0, 2), ("yz", 1, 2)))
    push = []
    for m in range(3):
        for l in range(3):
            # everything that belongs to one pair of y and z directions, then the three x directions
            push.append(f"  {{ float Y=ph[{l}].y,Z=ph[{m}].z,Yc=ch[{l}].y,Zc=ch[{m}].z,YZ=Y*Z, g0=r*YZ+h.y*Yc*Z+h.z*Y*Zc+yy*ps[{l}]*Z+zz*Y*ps[{m}]+yz*Yc*Zc, g1=h.x*YZ+xy*Yc*Z+xz*Y*Zc, g2=xx*YZ;")
            push += [f"    B[{k + 3 * l + 9 * m}u*N+n]=REAL(S*(ph[{k}].x*g0+ch[{k}].x*g1+ps[{k}]*g2-{W[k + 3 * l + 9 * m]:.10f}f));" for k in range(3)]; push.append("  }")
    return src.replace("@PULL@", pull).replace("@SECOND@", sec).replace("@PUSH@", "\n".join(push))

# ---------------------------------------------------------------- shapes: list of (points, normals, areas), lengths in diameters, rotation axis through the origin
def sheet(X):
    """surface given as X[i, j, 3]: points in the middle of every small patch, normals, patch areas"""
    p = (X[1:, 1:] + X[:-1, 1:] + X[1:, :-1] + X[:-1, :-1]) / 4; n = np.cross(X[1:, 1:] - X[:-1, :-1], X[:-1, 1:] - X[1:, :-1]) / 2; l = np.linalg.norm(n, axis=2); return p.reshape(-1, 3), (n / np.maximum(l, 1e-15)[..., None]).reshape(-1, 3), l.reshape(-1)
def disc(d=1., x=0., axis=0, k=400, tilt=0.):
    """flat disc across the axis; a small tilt (degrees) keeps the wake from staying perfectly symmetric, which no real wake does"""
    r, a = np.meshgrid(np.linspace(1e-4, d / 2, k // 2), np.linspace(0, 2 * np.pi, 3 * k)); P = np.stack([0 * r + x, r * np.cos(a), r * np.sin(a)], 2)
    if tilt: c, q = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); P = np.stack([c * P[..., 0] - q * P[..., 1], q * P[..., 0] + c * P[..., 1], P[..., 2]], 2)
    if axis == 2: P = P[..., [1, 2, 0]]
    return [sheet(P)]
def savonius(gap=.1, height=1., plate=1.0, k=300):
    """two half cylinders with bucket diameter d and gap s = gap x d, total diameter 1, axis z, two end plates"""
    d = 1 / (2 - gap); out = []; a, z = np.meshgrid(np.linspace(0, np.pi, 2 * k), np.linspace(-height / 2, height / 2, 2 * k), indexing="ij")
    for s in (1, -1): out.append(sheet(np.stack([s * (.5 - d / 2 + d / 2 * np.cos(a)), s * d / 2 * np.sin(a), z], 2)))
    for s in (1, -1): out += disc(plate, s * height / 2, 2)
    return out
def spiral(blades=3, depth=.5, wrap=360., lean=30., inner=0., apex=.06, power=1., cone=1., skew=0., k=360):
    """Spiral rotor. Outer edge: spiral on a cone from radius apex (wind side) to 0.5, over the angle wrap and the depth. Every blade is made of straight lines
    from the outer edge to the axis (or to the share inner of the outer radius); the inner end lies on the wind side, lean degrees out of the rotor plane.
    power: 1 = even slope, above 1 = steeper at the big end. cone: 1 = straight cone, below 1 = bell (radius grows fast at first). Turns in the positive sense."""
    t, s = np.meshgrid(np.linspace(0, 1, 2 * k), np.linspace(0, 1, k), indexing="ij"); ro = apex + (.5 - apex) * t ** cone; ri = np.maximum(inner * ro, .012); r = ri + (ro - ri) * s
    x = (depth) * t ** power - (ro - r) * math.tan(math.radians(lean)); a = -np.radians(wrap) * t - np.radians(skew) * s; x = x - x.mean(); out = []
    for b in range(blades): q = a + 2 * np.pi * b / blades; out.append(sheet(np.stack([x, r * np.cos(q), r * np.sin(q)], 2)))
    return out
def body_map(shape, D, thick, h=.5):
    """voxel map of the body in its own frame: share of solid and wall direction. Every surface patch is spread over the sheet thickness (in cells),
    so volume and area are exact also at the edges."""
    P = np.concatenate([a[0] for a in shape]) * D; Nn = np.concatenate([a[1] for a in shape]); Ar = np.concatenate([a[2] for a in shape]) * D * D; reach = np.abs(P).max(0) + thick / 2 + 1.5; n = (2 * np.ceil(reach / h) + 1).astype(int)
    lay = max(2, int(round(thick / .2))); M = np.zeros((4, n.prod()))
    for o in (np.arange(lay) + .5) / lay - .5:
        q = (P + Nn * o * thick) / h + (n - 1) / 2; k = np.floor(q).astype(int); t = q - k
        for e in range(8):
            c = np.array([e & 1, (e >> 1) & 1, e >> 2]); g = k + c; w = np.where(c, t, 1 - t).prod(1) * Ar * thick / lay / h ** 3; i = g[:, 0] + n[0] * (g[:, 1] + n[1] * g[:, 2])
            M[0] += np.bincount(i, w, n.prod())
            for j in range(3): M[j + 1] += np.bincount(i, w * Nn[:, j], n.prod())
    M = M.reshape(4, n[2], n[1], n[0])
    for ax in (1, 2, 3): M = convolve1d(M, [.25, .5, .25], axis=ax, mode="constant")
    return np.moveaxis(np.clip(M, -1, 1), 0, 3).astype(np.float32), n, float(np.sqrt((reach ** 2).sum()))

def case(shape, D=64, tsr=(0.,), U=None, axis=0, slip=1., friction=.005, thick=1.6, Re=3e4, cs=.1, W=5., up=2.5, down=3., settle=8., average=6., first=None, opened=True, disc_ct=None, area_factor=math.pi / 4, picture=False, quiet=False, mach=.15, sym=1, half=True, wind=1., drift=0., waves=0.):
    """One run. tsr: list of tip speed ratios that are run one after another in the same flow. Returns a list of results.
    D cells per diameter, W tunnel width, up and down = distance to inlet and outlet in diameters, times in D/U. wind and drift: share of U that is wind, and speed of the whole body along x in units of U (only for the test of the moving wall).
    waves: strength of small sideways waves in the wind (0.03 = about 2 % turbulence). They let the wake of a blunt body break up as in real wind."""
    dev = "mps"; U = U or min(.09, mach / max(1.2, math.hypot(1, max(tsr)))); nx, ny = int(round((up + down) * D / 8)) * 8, int(round(W * D / 8)) * 8; nz = ny
    M, n, reach = body_map(shape, D, thick); src = unroll(METAL)
    for k, v in dict(NX=nx, NY=ny, NZ=nz, MX=n[0], MY=n[1], MZ=n[2], OPEN="true" if opened else "false").items(): src = src.replace(f"@{k}@", str(v))
    src = f"#define REAL {'half' if half else 'float'}\n#define AXIS {axis}\n#define DISC {int(disc_ct is not None)}\n" + src; lib = torch.mps.compile_shader(src); N = nx * ny * nz; Mt = torch.from_numpy(M.astype(np.float16)).to(dev).reshape(-1)
    ph = lambda c, u: {0: 2 / 3 - u * u, 1: 1 / 6 + u / 2 + u * u / 2, -1: 1 / 6 - u / 2 + u * u / 2}[c]; feq = [ph(a, U * wind) * ph(b, 0) * ph(c, 0) - ph(a, 0) * ph(b, 0) * ph(c, 0) for a, b, c in C.tolist()]
    A = torch.empty(27 * N, dtype=torch.half if half else torch.float32, device=dev)
    for i in range(27): A[i * N:(i + 1) * N] = 32768. * feq[i]
    B = A.clone(); T = D / U; tau0 = .5 + 3 * U * D / Re; cen = (up * D, (ny - 1) / 2, (nz - 1) / 2); ang = 0.; out = []; first = settle if first is None else first; t0 = time.time(); steps = 0
    K = 0. if disc_ct is None else .5 * disc_ct * U * U * area_factor * D * D / (float(M[..., 0].sum()) * .5 ** 3)
    for j, x in enumerate(map(float, tsr)):
        om = 2 * x * U / D; ns, na = int((first if j == 0 else settle) * T), int(average * T)
        if x > 0 and disc_ct is None: turn = 2 * math.pi / om / sym; na = int(max(1, round(na / turn)) * turn)
        H = torch.zeros(8 * 64 * (na // 4 + 1), device=dev); mean = [None, None]; cnt = 0
        for k in range(ns + na):
            ang = (ang + om) % (2 * math.pi); steps_now = steps + k; lib.step(A, B, Mt, H, [U * wind, tau0, 18 * math.sqrt(2) * cs * cs, math.cos(ang), math.sin(ang), om, cen[0] + drift * U * steps_now, *cen[1:], .5, reach + 1, slip, K, nx - .6 * D, friction / thick, drift * U, waves * U, 2 * math.pi * .9 * steps_now / T % (20 * math.pi), 2 * math.pi / D], (k - ns) // 4 if k >= ns and (k - ns) % 4 == 0 else -1, threads=(nx, ny, nz), arg_casts={5: "int32"}); A, B = B, A
            if k % 100 == 99: torch.mps.synchronize()
            if picture and k >= ns and k % 25 == 0:
                F = A.view(27, nz, ny, nx); 
                for q, z in enumerate((F[:, nz // 2], F[:, :, :, int(cen[0] + 1.0 * D)])): f = z.float() / 32768; r = 1 + f.sum(0); v = torch.stack([(f * torch.tensor(C[:, m], dtype=torch.float32, device=dev)[:, None, None]).sum(0) / r / U for m in range(3)]); mean[q] = v if mean[q] is None else mean[q] + v
                cnt += 1
        steps += ns + na; a = H.cpu().numpy().reshape(-1, 64, 8).sum(1); a = a[:(na + 3) // 4]; q = .5 * U * U * area_factor * D * D
        if not np.isfinite(a).all() or abs(a[:, 0].mean() / q) > 20: out.append(dict(tsr=x, error="unstable")); break
        cq = a[:, 3] / (q * D / 2); m = len(a) // 2; f = lambda s: float(s.mean())
        if disc_ct is not None: r = dict(ct=f(a[:, 0]) / q, cp=f(a[:, 3]) / (q * U))
        else: r = dict(tsr=x, cp=f(cq) * x, cq=f(cq), ct=f(a[:, 0]) / q, cy=f(a[:, 1]) / q, cz=f(a[:, 2]) / q, cq_halves=[f(cq[:m]), f(cq[m:])], ct_halves=[f(a[:m, 0]) / q, f(a[m:, 0]) / q], cq_min=float(cq.min()), cq_max=float(cq.max()))
        r = {k: (round(v, 4) if isinstance(v, float) else [round(z, 4) for z in v]) for k, v in r.items()};
        if picture: r["mean"], r["trace"], r["last"] = [m.cpu().numpy() / cnt for m in mean], cq, v.cpu().numpy()
        out.append(r)
        if not quiet: print({k: v for k, v in r.items() if k not in ("mean", "trace", "last")}, f"{time.time() - t0:.0f} s", flush=True)
    s = time.time() - t0; info = dict(cells_per_diameter=D, cells=N, steps=steps, U=U, Re=Re, blockage=round(area_factor / W ** 2, 4), sheet_cells=thick, wall=f"tight, friction coefficient {friction}" if slip else "no slip", open_sides=opened, waves=waves, seconds=round(s), million_cells_per_s=round(N * steps / s / 1e6))
    if not quiet: print(info, flush=True)
    del A, B; torch.mps.empty_cache(); return out, info
