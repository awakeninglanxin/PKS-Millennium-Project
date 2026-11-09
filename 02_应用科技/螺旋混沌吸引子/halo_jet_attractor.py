"""
Bipolar Jet -> Spherical Halo -> Accretion Disc  ::  3D recirculation attractor
===============================================================================
Kinematic model, cylindrical coords (rho, phi, z).

MERIDIONAL (poloidal) field from a stream function  ->  guarantees closed
circulation cells that can never leave the sphere of radius R:

    psi(rho,z) = A * rho^2 * z * ( 1 - (rho^2 + z^2) / R^2 )

    v_rho = -(1/rho) dpsi/dz  = -A*rho*[ 1 - (rho^2 + 3 z^2)/R^2 ]
    v_z   =  (1/rho) dpsi/drho =  2A*z *[ 1 - (2 rho^2 + z^2)/R^2 ]

    * psi = 0 on the axis, on the equator and on r = R  ->  all three are
      streamlines, so the "up the axis / out at the top / down the outer
      shell / inward along the disc" loop is an exact closed cell.
    * rho < R/sqrt2 : v_z has the SAME sign as z      -> bipolar launch
    * rho > R/sqrt2 : v_z has the OPPOSITE sign to z  -> collapses to a
      thin disc at z = 0
    * along z = 0   : v_rho = -A*rho*(1-rho^2/R^2) < 0 -> disc accretion
    * radial velocity vanishes identically on r = R -> spherical halo shell

AZIMUTHAL field (differential / Keplerian-like rotation -> the "orbiting"
return of the flow around the axis):

    dphi/dt = Omega0 / (rho + rc)^1.5

CENTRAL LAUNCHER + weak non-autonomous braiding (breaks the invariant plane
so real trajectories cycle, and braids them into an attractor-like tangle):

    v_z   += J * exp(-r^2/r0^2) * sgn(z)
    v_rho += eps * rho * sin(3 phi + 0.9 t)
    v_z   += eps * z   * cos(2 phi + 0.6 t)
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
from PIL import Image


def crop_ink(path, pad=16, thr=10):
    """trim the empty margin so the object fills the frame"""
    im = np.array(Image.open(path).convert("RGB"))
    a = im.astype(np.int16).mean(axis=2)
    m = a > thr
    rows = np.where(m.any(axis=1))[0]
    cols = np.where(m.any(axis=0))[0]
    if len(rows) == 0:
        return
    y0, y1 = max(0, rows[0] - pad), min(a.shape[0], rows[-1] + pad)
    x0, x1 = max(0, cols[0] - pad), min(a.shape[1], cols[-1] + pad)
    out = np.asarray(im)[y0:y1, x0:x1]
    Image.fromarray(out).save(path, optimize=False)

plt.style.use("dark_background")

R   = 1.0     # halo (sphere) radius
A   = 1.0
OM0 = 2.4     # rotation strength
RC  = 0.22
J   = 2.2     # central bipolar launcher
R0J = 0.17
EPS = 0.055

# =====================================================================
# 1. exact meridional streamlines: level sets of psi  (closed cells)
# =====================================================================
RC_P, ZC_P = np.sqrt(0.4), 1.0 / np.sqrt(5.0)          # argmax of psi (upper lobe)
PSI_MAX = 0.5 * ZC_P * (1 - 0.4 - ZC_P ** 2) ** 2 * 2   # = 0.07155...
PSI_MAX = 0.0715542


def _psi(rho, z):
    return rho * rho * z * (1.0 - rho * rho - z * z)


def level_loop(c, n=520):
    """closed meridian curve psi(rho,z) = c  (upper lobe, c>0)."""
    pts = np.empty((n, 2))
    for i, a in enumerate(np.linspace(0, 2 * np.pi, n, endpoint=False)):
        ca, sa = np.cos(a), np.sin(a)
        smax = 5.0
        if ca < -1e-12:
            smax = min(smax, RC_P / (-ca))              # hit the axis, rho = 0
        b = RC_P * ca + ZC_P * sa
        cc = RC_P ** 2 + ZC_P ** 2 - 1.0
        if b * b - cc >= 0:
            s2 = -b + np.sqrt(b * b - cc)               # hit r = R
            if s2 > 0:
                smax = min(smax, s2)
        lo, hi = 0.0, smax
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            if _psi(max(RC_P + mid * ca, 0.0), ZC_P + mid * sa) > c:
                lo = mid
            else:
                hi = mid
        s = 0.5 * (lo + hi)
        pts[i] = (max(RC_P + s * ca, 0.0), ZC_P + s * sa)
    return pts[:, 0], pts[:, 1]


FRACS = np.geomspace(0.0035, 0.96, 13)          # nested: boundary -> core
LOOPS_UP = [level_loop(PSI_MAX * f) for f in FRACS]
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


def integrate(N=150, steps=9000, dt=0.0035, seed=11):
    rng = np.random.default_rng(seed)
    rho0 = 0.10 + 0.84 * rng.random(N)
    phi0 = 2 * np.pi * rng.random(N)
    sgn = rng.choice([-1.0, 1.0], size=N)
    x, y = rho0 * np.cos(phi0), rho0 * np.sin(phi0)
    z = sgn * (0.01 + 0.06 * rng.random(N))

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
# 3. shared drawing helpers
# =====================================================================
def draw_disc(ax, col="#ffe9b0", alpha=0.35, lw=0.45):
    Rd = 0.995
    for rr in np.linspace(0.18, Rd, 7):
        th = np.linspace(0, 2 * np.pi, 200)
        ax.plot(rr * np.cos(th), rr * np.sin(th), np.zeros_like(th),
                color=col, lw=lw * 0.8, alpha=alpha * 0.8)
    for k in range(20):                       # logarithmic inflow spiral arms
        r = np.linspace(0.16, Rd, 260)
        th = 2 * np.pi * k / 30 + 2.4 * np.log(Rd / r)
        ax.plot(r * np.cos(th), r * np.sin(th), np.zeros_like(r),
                color=col, lw=lw, alpha=alpha)


def draw_core(ax):
    ax.scatter([0], [0], [0], s=170, c="#fffbe8", edgecolors="none", zorder=6)
    ax.scatter([0], [0], [0], s=620, c="#ffcf6b", edgecolors="none", alpha=0.30, zorder=5)
    ax.plot([0, 0], [0, 0], [-1.06, 1.06], color="#ffe08a", lw=0.8,
            ls=(0, (4, 4)), alpha=0.5, zorder=4)


def shell(ax, n_az, col_up, col_dn, alpha, lw, loops_up=None, nlv=None):
    loops_up = LOOPS_UP if loops_up is None else loops_up
    nlv = len(loops_up) if nlv is None else nlv
    for idx in range(nlv):
        rp, zp = loops_up[idx]
        for k in range(n_az):
            p = 2 * np.pi * k / n_az
            ax.plot(rp * np.cos(p), rp * np.sin(p), zp,
                    color=col_up, lw=lw, alpha=alpha)
            ax.plot(rp * np.cos(p), rp * np.sin(p), -zp,
                    color=col_dn, lw=lw, alpha=alpha)


def annotate(ax, c_up="#ff8fa8", c_dn="#7fdcff", c_disc="#ffe9b0", fs=11):
    ax.text(0.0, 0.66, 1.02, "Galactic Halo", color=c_up, fontsize=fs, ha="center")
    ax.plot([0, 0], [0.60, 0.30], [0.96, 0.74], color=c_up, lw=0.9, alpha=0.75)
    ax.text(0.0, -0.66, -1.02, "Galactic Halo", color=c_dn, fontsize=fs, ha="center")
    ax.plot([0, 0], [-0.60, -0.30], [-0.96, -0.74], color=c_dn, lw=0.9, alpha=0.75)
    ax.text(0.80, 0.34, 0.02, "Galactic Disc", color=c_disc, fontsize=fs, ha="left")
    ax.plot([0.76, 0.62], [0.32, 0.26], [0.02, 0.0], color=c_disc, lw=0.9, alpha=0.75)


def style(ax, elev, azim, title=None):
    ax.set_xlim(-1.10, 1.10); ax.set_ylim(-1.10, 1.10); ax.set_zlim(-1.06, 1.06)
    ax.set_box_aspect((1, 1, 1.02))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    if title:
        ax.set_title(title, color="white", fontsize=11.5, pad=2)


# =====================================================================
# FIG A — clean wireframe (left: neutral / right: halo-red + halo-blue)
# =====================================================================
fig = plt.figure(figsize=(12.6, 6.0), dpi=165)
fig.patch.set_facecolor("black")

ax1 = fig.add_subplot(1, 2, 1, projection="3d"); ax1.set_facecolor("black")
shell(ax1, 30, "#aab4c2", "#aab4c2", alpha=0.34, lw=0.45)
draw_disc(ax1, col="#cfd6e0", alpha=0.55, lw=0.5)
draw_core(ax1)
style(ax1, 16, -58, "Galactic Halo + Galactic Disc  (wireframe)")

ax2 = fig.add_subplot(1, 2, 2, projection="3d"); ax2.set_facecolor("black")
shell(ax2, 30, "#ff4d6d", "#3ecbff", alpha=0.38, lw=0.45)
draw_disc(ax2, col="#ffe9b0", alpha=0.55, lw=0.5)
draw_core(ax2)
style(ax2, 16, -58, "upper cell (red)  /  lower cell (blue)")

annotate(ax2, fs=10.5)

plt.tight_layout()
plt.savefig("/data/workspace/halo_disc_wireframe.png", dpi=165,
            facecolor="black", bbox_inches="tight")
plt.close(fig)
crop_ink("/data/workspace/halo_disc_wireframe.png")
print("saved halo_disc_wireframe.png")

# =====================================================================
# FIG B — the attractor: real 3D trajectories (jet -> halo -> disc)
# =====================================================================
print("integrating ...")
X, Y, Z = integrate(N=30, steps=9000, dt=0.0035, seed=11)
print("done:", X.shape)

fig = plt.figure(figsize=(11.2, 7.6), dpi=170)
fig.patch.set_facecolor("black")
ax = fig.add_subplot(111, projection="3d"); ax.set_facecolor("black")

shell(ax, 12, "#ff5f7e", "#5fd3ff", alpha=0.055, lw=0.28)

up = Z[0] > 0
for j in range(X.shape[1]):
    ax.plot(X[::3, j], Y[::3, j], Z[::3, j],
            color=("#ff4d6d" if up[j] else "#4dd8ff"),
            lw=0.32, alpha=0.17)

# highlight 3 individual loops: jet -> apex -> halo return -> disc rim -> core
for j in (3, 21):
    ax.plot(X[::2, j], Y[::2, j], Z[::2, j], color="#fff3c4", lw=0.9, alpha=0.85)

draw_disc(ax, col="#fff0c8", alpha=0.17, lw=0.32)
draw_core(ax)
annotate(ax, fs=11.5)

style(ax, 21, -58)
fig.text(0.5, 0.145,
         "3D recirculation attractor   ·   bipolar jet → spherical halo → accretion disc",
         color="#dfe6f0", ha="center", fontsize=11.5)
plt.tight_layout()
plt.savefig("/data/workspace/halo_jet_attractor.png", dpi=165,
            facecolor="black", bbox_inches="tight")
plt.close(fig)
crop_ink("/data/workspace/halo_jet_attractor.png")
print("saved halo_jet_attractor.png")
