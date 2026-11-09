"""
Bipolar Jet -> Spherical Halo -> Accretion Disc  ::  3D recirculation attractor
===============================================================================
TUNED RUN:  R x2   (halo radius)   |   J x3   (jet thrust)   |   Omega0 x2 (winding)
baseline:   R=1.0  J=2.2  OM0=2.4      ->   tuned:  R=2.0  J=6.6  OM0=4.8

Kinematic model, cylindrical coords (rho, phi, z).

MERIDIONAL (poloidal) field from a stream function -> guarantees closed
circulation cells that can never leave the sphere of radius R:

    psi(rho,z) = A * rho^2 * z * ( 1 - (rho^2 + z^2) / R^2 )

    v_rho = -(1/rho) dpsi/dz  = -A*rho*[ 1 - (rho^2 + 3 z^2)/R^2 ]
    v_z   =  (1/rho) dpsi/drho =  2A*z *[ 1 - (2 rho^2 + z^2)/R^2 ]

    * psi = 0 on the axis, the equator and r = R -> all three are streamlines,
      so "up the axis / out at the apex / down the outer shell / inward along
      the disc / back to the core" is an exact closed cell.
    * rho < R/sqrt2 : v_z has the SAME sign as z      -> bipolar launch
    * rho > R/sqrt2 : v_z has the OPPOSITE sign to z  -> collapses onto z = 0
    * along z = 0   : v_rho = -A*rho*(1-rho^2/R^2) < 0 -> disc accretion
    * radial velocity vanishes identically on r = R   -> spherical halo shell

AZIMUTHAL field (differential / Keplerian-like rotation -> the orbiting
return of the flow around the axis):

    dphi/dt = Omega0 / (rho + rc)^1.5

CENTRAL LAUNCHER + weak non-autonomous braiding (breaks the invariant plane
so real trajectories cycle, and braids them into an attractor-like tangle):

    v_z   += J * exp(-r^2/r0^2) * sgn(z)
    v_rho += eps * rho * sin(3 phi + 0.9 t)
    v_z   += eps * z   * cos(2 phi + 0.6 t)
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

plt.style.use("dark_background")

# =====================================================================
# 0. parameters  (R x2 | J x3 | Omega0 x2)
# =====================================================================
R    = 2.0      # halo (sphere) radius        [baseline 1.0]
A    = 1.0
OM0  = 4.8      # winding / rotation strength [baseline 2.4]
RC   = 0.22
J    = 6.6      # bipolar jet thrust          [baseline 2.2]
R0J  = 0.17     # launcher mouth radius (kept -> jet is now much thinner)
EPS  = 0.055

# =====================================================================
# 1. exact meridional streamlines: level sets of psi  (closed cells)
# =====================================================================
def psi(rho, z, R):
    return rho * rho * z * (1.0 - (rho * rho + z * z) / (R * R))


# interior critical point of psi scales linearly with R
C_RHO_F, C_Z_F = np.sqrt(0.4), 1.0 / np.sqrt(5.0)
PSI_MAX = 0.0715542 * R ** 3


def level_loop(c, R, n=620):
    """closed meridian curve psi(rho,z) = c   (upper lobe, c > 0)."""
    cx, cy = R * C_RHO_F, R * C_Z_F
    cc = cx * cx + cy * cy - R * R
    pts = np.empty((n, 2))
    for i, a in enumerate(np.linspace(0, 2 * np.pi, n, endpoint=False)):
        ca, sa = np.cos(a), np.sin(a)
        smax = 5.0 * R
        if ca < -1e-12:                                   # hits the axis (rho=0)
            smax = min(smax, cx / (-ca))
        b = cx * ca + cy * sa
        if b * b - cc >= 0:                               # hits the sphere r=R
            s2 = -b + np.sqrt(b * b - cc)
            if s2 > 0:
                smax = min(smax, s2)
        lo, hi = 0.0, smax
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            if psi(max(cx + mid * ca, 0.0), cy + mid * sa, R) > c:
                lo = mid
            else:
                hi = mid
        s = 0.5 * (lo + hi)
        pts[i] = (max(cx + s * ca, 0.0), cy + s * sa)
    return pts[:, 0], pts[:, 1]


FRACS = np.geomspace(0.0035, 0.96, 13)
LOOPS_UP = [level_loop(PSI_MAX * f, R) for f in FRACS]
print("meridian loops:", len(LOOPS_UP))


# =====================================================================
# 2. vector field + RK4  (the attractor itself)
# =====================================================================
def field(x, y, z, t):
    rho = np.sqrt(x * x + y * y) + 1e-12
    r2 = x * x + y * y + z * z
    ph = np.arctan2(y, x)

    vr = -A * rho * (1.0 - (rho * rho + 3.0 * z * z) / (R * R))
    vz = 2.0 * A * z * (1.0 - (2.0 * rho * rho + z * z) / (R * R))

    vz += J * np.exp(-r2 / (R0J * R0J)) * np.where(z >= 0.0, 1.0, -1.0)

    vr += EPS * rho * np.sin(3.0 * ph + 0.9 * t)
    vz += EPS * z * np.cos(2.0 * ph + 0.6 * t)

    om = OM0 / (rho + RC) ** 1.5
    return vr * (x / rho) - om * y, vr * (y / rho) + om * x, vz


def rk4(x, y, z, t, dt):
    k1 = field(x, y, z, t)
    k2 = field(x + .5 * dt * k1[0], y + .5 * dt * k1[1], z + .5 * dt * k1[2], t + .5 * dt)
    k3 = field(x + .5 * dt * k2[0], y + .5 * dt * k2[1], z + .5 * dt * k2[2], t + .5 * dt)
    k4 = field(x + dt * k3[0], y + dt * k3[1], z + dt * k3[2], t + dt)
    return (x + dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
            y + dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]),
            z + dt / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2]))


def integrate(N=22, steps=15000, dt=0.0022, seed=11):
    rng = np.random.default_rng(seed)
    rho0 = 0.06 + 0.88 * R * rng.random(N)
    phi0 = 2 * np.pi * rng.random(N)
    sgn = rng.choice([-1.0, 1.0], size=N)
    x, y = rho0 * np.cos(phi0), rho0 * np.sin(phi0)
    z = sgn * (0.01 + 0.05 * rng.random(N))

    X = np.empty((steps, N)); Y = np.empty((steps, N)); Z = np.empty((steps, N))
    t = 0.0
    for i in range(steps):
        X[i], Y[i], Z[i] = x, y, z
        x, y, z = rk4(x, y, z, t, dt)
        t += dt
        r = np.sqrt(x * x + y * y + z * z)
        bad = r > R * 1.02
        if bad.any():
            f = R * 0.999 / r[bad]
            x[bad] *= f; y[bad] *= f; z[bad] *= f
    return X, Y, Z


# =====================================================================
# 3. drawing helpers
# =====================================================================
COL_UP, COL_DN, COL_DISC = "#ff4d6d", "#4dd8ff", "#ffe9b0"


def shell(ax, n_az, c_up=COL_UP, c_dn=COL_DN, alpha=0.10, lw=0.30, loops=None):
    for (rp, zp) in (LOOPS_UP if loops is None else loops):
        for k in range(n_az):
            p = 2 * np.pi * k / n_az
            ax.plot(rp * np.cos(p), rp * np.sin(p), zp, color=c_up, lw=lw, alpha=alpha)
            ax.plot(rp * np.cos(p), rp * np.sin(p), -zp, color=c_dn, lw=lw, alpha=alpha)


def disc(ax, alpha=0.20, lw=0.32):
    Rd = 0.995 * R
    for rr in np.linspace(0.14 * R, Rd, 8):
        th = np.linspace(0, 2 * np.pi, 200)
        ax.plot(rr * np.cos(th), rr * np.sin(th), np.zeros_like(th),
                color=COL_DISC, lw=lw * 0.8, alpha=alpha * 0.85)
    for k in range(22):
        r = np.linspace(0.13 * R, Rd, 300)
        th = 2 * np.pi * k / 22 + 2.4 * np.log(Rd / r)
        ax.plot(r * np.cos(th), r * np.sin(th), np.zeros_like(r),
                color=COL_DISC, lw=lw, alpha=alpha)


def core(ax):
    ax.scatter([0], [0], [0], s=150, c="#fffbe8", edgecolors="none", zorder=6)
    ax.scatter([0], [0], [0], s=560, c="#ffcf6b", edgecolors="none", alpha=0.30, zorder=5)
    ax.plot([0, 0], [0, 0], [-1.05 * R, 1.05 * R], color="#ffe08a", lw=0.8,
            ls=(0, (4, 4)), alpha=0.45, zorder=4)


def annotate(ax, fs=11):
    ax.text(0.0, 0.64 * R, 1.00 * R, "Galactic Halo", color="#ff8fa8", fontsize=fs, ha="center")
    ax.plot([0, 0], [0.58 * R, 0.30 * R], [0.94 * R, 0.72 * R], color="#ff8fa8", lw=0.9, alpha=0.75)
    ax.text(0.0, -0.64 * R, -1.00 * R, "Galactic Halo", color="#7fdcff", fontsize=fs, ha="center")
    ax.plot([0, 0], [-0.58 * R, -0.30 * R], [-0.94 * R, -0.72 * R], color="#7fdcff", lw=0.9, alpha=0.75)
    ax.text(1.34 * R, 0.40 * R, 0.02, "Galactic Disc", color=COL_DISC, fontsize=fs, ha="left")
    ax.plot([1.28 * R, 1.06 * R], [0.38 * R, 0.30 * R], [0.02, 0.0], color=COL_DISC, lw=0.9, alpha=0.75)


def frame(ax, elev=20, azim=-58):
    L = 1.08 * R
    ax.set_xlim(-L, L); ax.set_ylim(-L, L); ax.set_zlim(-L * 0.99, L * 0.99)
    ax.set_box_aspect((1, 1, 1.02))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()


def load_png(path, tries=6):
    """sandbox writes can land short - retry until the PNG is complete"""
    import time
    for k in range(tries):
        try:
            im = np.array(Image.open(path).convert("RGB"))
            if im.ndim == 3 and im.shape[0] > 10:
                return np.ascontiguousarray(im)
        except Exception:
            pass
        time.sleep(0.6)
    raise RuntimeError("unreadable png: " + path)


def crop_ink(arr, pad=16, thr=10):
    """trim the empty margin so the object fills the frame"""
    a = arr.astype(np.int16).mean(axis=2)
    m = a > thr
    rows = np.where(m.any(axis=1))[0]; cols = np.where(m.any(axis=0))[0]
    if len(rows) == 0:
        return arr
    y0, y1 = max(0, rows[0] - pad), min(a.shape[0], rows[-1] + pad)
    x0, x1 = max(0, cols[0] - pad), min(a.shape[1], cols[-1] + pad)
    return arr[y0:y1, x0:x1]


def save_png(arr, path, tries=6):
    import time
    for k in range(tries):
        Image.fromarray(arr).save(path, optimize=False)
        try:
            with open(path, "rb") as f:
                if f.read()[-8:] == b"IEND\xaeB\x60\x82":
                    return
        except Exception:
            pass
        time.sleep(0.6)
    raise RuntimeError("truncated png: " + path)


# =====================================================================
# 4. the tuned figure
# =====================================================================
print("integrating (R=%.1f  J=%.1f  Omega0=%.1f) ..." % (R, J, OM0))
X, Y, Z = integrate(N=22, steps=15000, dt=0.0022, seed=11)
print("done:", X.shape)

fig = plt.figure(figsize=(11.6, 8.0), dpi=170)
fig.patch.set_facecolor("black")
ax = fig.add_subplot(111, projection="3d"); ax.set_facecolor("black")

shell(ax, 13, alpha=0.075, lw=0.30)

up = Z[0] > 0
for j in range(X.shape[1]):
    ax.plot(X[::3, j], Y[::3, j], Z[::3, j],
            color=(COL_UP if up[j] else COL_DN), lw=0.28, alpha=0.13)

for j in (3, 16):                       # two highlighted closed loops
    ax.plot(X[::2, j], Y[::2, j], Z[::2, j], color="#fff3c4", lw=0.85, alpha=0.85)

disc(ax, alpha=0.16, lw=0.30)
core(ax)
annotate(ax, fs=11.5)
frame(ax, elev=20, azim=-58)

fig.text(0.5, 0.145,
         "3D recirculation attractor  -  tuned:  R x2   J x3   Omega_0 x2   "
         "·   bipolar jet → spherical halo → accretion disc",
         color="#dfe6f0", ha="center", fontsize=11.5)

plt.tight_layout(rect=(0, 0.02, 1, 1))
OUT = "/data/workspace/halo_jet_attractor_tuned.png"
fig.savefig(OUT, dpi=170, facecolor="black", bbox_inches="tight")
plt.close(fig)
save_png(crop_ink(load_png(OUT)), OUT)
print("saved", OUT, Image.open(OUT).size)

# =====================================================================
# 5. 360 deg turntable of the same object
# =====================================================================
os.makedirs("/data/workspace/_frames", exist_ok=True)
NF = 80
LOOPS_A = [level_loop(PSI_MAX * f, R) for f in np.geomspace(0.0035, 0.96, 10)]
for i in range(NF):
    az = -58 + 360.0 * i / NF
    fig = plt.figure(figsize=(7.6, 6.8), dpi=125)
    fig.patch.set_facecolor("black")
    a2 = fig.add_subplot(111, projection="3d"); a2.set_facecolor("black")
    shell(a2, 12, alpha=0.045, lw=0.26, loops=LOOPS_A)
    for j in range(X.shape[1]):
        a2.plot(X[::4, j], Y[::4, j], Z[::4, j],
                color=(COL_UP if up[j] else COL_DN), lw=0.28, alpha=0.13)
    disc(a2, alpha=0.14, lw=0.28)
    a2.scatter([0], [0], [0], s=110, c="#fffbe8", edgecolors="none", zorder=6)
    a2.scatter([0], [0], [0], s=420, c="#ffcf6b", edgecolors="none", alpha=0.30, zorder=5)
    frame(a2, elev=20, azim=az)
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig("/data/workspace/_frames/f%03d.png" % i, facecolor="black")
    plt.close(fig)
    if i % 20 == 0:
        print("frame", i, flush=True)
print("frames done")
