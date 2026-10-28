"""
egg_analytic.py -- Analytic Golden Egg geometry engine (shared module)
=====================================================================
Extracted from egg_golden_outline_A.py so that both the A-panel chart
and the 5-panel curvature chart use ONE consistent, exact geometry.

WHY THIS MODULE EXISTS
----------------------
The old egg_golden_curvature.py had two defects:

1) It built the outline from parametric_form()'s r_minus branch with the
   transform  x = y_raw, y = -x_raw.  That puts the BLUNT end on top, so
   every "sharp tip" label actually pointed at the blunt pole.

2) It took curvature from egg.curvature(), which runs np.gradient on a
   NON-uniform arc-length grid produced by get_curve_points_t().  That
   sampler is sparse exactly at the poles, so the numeric derivative
   blows up there (measured kappa = 26.7, nonsense).

FIX: closed-form analytic curvature. No finite differences, no sampling
error, and finite AT the poles.

MATH
----
Schauberger t-parametrisation of the hyperboloid-cone section.
Half-width at ordinate t:

    V(t)   = 1/(z0 + t sinA)^2 - (t cosA)^2
    V'(t)  = -2 sinA/(z0 + t sinA)^3 - 2 t cosA^2
    V''(t) = 6 sinA^2/(z0 + t sinA)^4 - 2 cosA^2

Closed curve (sharp tip UP):

    r(t) = ( sqrt(V(t)) , -t ),   t in [t_tip, t_blunt]
    y_tip   = -t_tip   > 0   (top)
    y_blunt = -t_blunt < 0   (bottom)

Curvature, tangent and normal in cancellation-free / overflow-free form:

    kappa_s = 2 (2 V V'' - V'^2) / (4 V + V'^2)^{3/2}
    T       = ( V' , -2 sqrt(V) ) / sqrt(4V + V'^2)
    N       = ( 2 sqrt(V) , V' ) / sqrt(4V + V'^2)
    centre  C = P + N / kappa_s,     radius R = 1/|kappa_s|

At a pole V -> 0 and the formula reduces to the exact limit
    kappa_pole = -2 / |V'(t_pole)|        (negative -> centre is inside)

SAMPLING
--------
Chebyshev end-point clustering on t.  Near a pole V ~ V'(t - t_pole), so
ds = sqrt(1 + X'^2) dt ~ dt / sqrt|t - t_pole|; with u = (1 - cos(pi v))/2
we get |t - t_pole| ~ v^2 hence ds ~ dv = uniform. One pass suffices.
"""

import numpy as np

from egg_curve import EggCurve, EggParams


# ============================================================
# Golden ratio limit k_E :  phi*k^2 - phi^2*k - 1 = 0  (positive root)
# ============================================================
_PHI = (1.0 + np.sqrt(5.0)) / 2.0
kE_GOLDEN = (-(-_PHI ** 2) + np.sqrt(_PHI ** 4 + 4.0 * _PHI)) / (2.0 * _PHI)   # ~1.9371

# Octave egg (Fibonacci n = 2) -- the usual comparison baseline
kE_OCTAVE = 2.0


def kE_to_alpha_deg(kE):
    """Shear angle of the cutting plane: alpha = atan( k(k-1)/(k+1) )"""
    return float(np.degrees(np.arctan(kE * (kE - 1.0) / (kE + 1.0))))


# ============================================================
# Geometry engine
# ============================================================
class GoldenEgg:
    """Closed egg curve, sharp tip UP, with analytic curvature."""

    def __init__(self, kE, n_half=4000):
        self.kE = float(kE)
        self.p = EggParams(z1=1.0, z2=self.kE)
        self.egg = EggCurve(self.p)
        self.z0 = self.p.z0
        self.sa = self.p.sin_a
        self.ca = self.p.cos_a
        self.alpha_deg = float(np.degrees(self.p.alpha))
        self.t_tip, self.t_blunt = self.egg._find_t_roots()
        self._build(n_half)

    # ---------- V and its derivatives ----------
    def _V(self, t):
        u = self.z0 + t * self.sa
        V = 1.0 / u ** 2 - (t * self.ca) ** 2
        Vp = -2.0 * self.sa / u ** 3 - 2.0 * t * self.ca ** 2
        Vpp = 6.0 * self.sa ** 2 / u ** 4 - 2.0 * self.ca ** 2
        return np.maximum(V, 0.0), Vp, Vpp

    # ---------- build the closed curve ----------
    def _build(self, n_half):
        v = np.linspace(0.0, 1.0, n_half)
        u = 0.5 * (1.0 - np.cos(np.pi * v))          # Chebyshev clustering
        t_r = self.t_tip + (self.t_blunt - self.t_tip) * u

        V, Vp, Vpp = self._V(t_r)
        x_r = np.sqrt(V)
        y_r = -t_r

        # mirror for the left half (blunt -> tip), skipping the duplicated tip
        rev = slice(-2, None, -1)
        x_l = -x_r[rev]
        y_l = y_r[rev]

        x = np.concatenate([x_r, x_l])
        y = np.concatenate([y_r, y_l])

        # analytic signed curvature (valid at the poles too)
        kappa_r = 2.0 * (2.0 * V * Vpp - Vp ** 2) / (4.0 * V + Vp ** 2) ** 1.5
        kappa_s = np.concatenate([kappa_r, kappa_r[rev]])

        # overflow-free unit tangent and left normal
        nrm = np.sqrt(4.0 * V + Vp ** 2)
        Tx_r = Vp / nrm
        Ty_r = -2.0 * np.sqrt(V) / nrm
        Tx = np.concatenate([Tx_r, -Tx_r[rev]])
        Ty = np.concatenate([Ty_r, Ty_r[rev]])
        Nx = -Ty
        Ny = Tx

        R = 1.0 / np.abs(kappa_s)
        with np.errstate(divide='ignore', invalid='ignore'):
            inv = 1.0 / kappa_s
        Cx = x + inv * Nx
        Cy = y + inv * Ny

        ds = np.hypot(np.diff(x), np.diff(y))
        s = np.concatenate([[0.0], np.cumsum(ds)])
        L = s[-1] + np.hypot(x[0] - x[-1], y[0] - y[-1])

        A = 0.5 * abs(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))

        self.x, self.y = x, y
        self.kappa_s = kappa_s
        self.kappa = np.abs(kappa_s)
        self.T = (Tx, Ty)
        self.N = (Nx, Ny)
        self.Cx, self.Cy, self.R = Cx, Cy, R
        self.s, self.L, self.A = s, L, A
        self.s_norm = s / L
        self.i_tip = int(np.argmax(y))
        self.i_blunt = int(np.argmin(y))

    # ---------- helpers ----------
    def equal_arc_indices(self, n):
        """Indices of n points equally spaced along arc length."""
        targets = np.linspace(0.0, self.L, n, endpoint=False)
        return np.searchsorted(self.s, targets)

    def summary(self):
        k_tip = float(self.kappa[self.i_tip])
        k_blunt = float(self.kappa[self.i_blunt])
        return dict(
            kE=self.kE,
            alpha_deg=self.alpha_deg,
            y_tip=float(self.y[self.i_tip]),
            y_blunt=float(self.y[self.i_blunt]),
            half_width=float(self.x.max()),
            L=float(self.L),
            A=float(self.A),
            circularity=float(4 * np.pi * self.A / self.L ** 2),
            k_tip=k_tip,
            k_blunt=k_blunt,
            R_tip=1.0 / k_tip,
            R_blunt=1.0 / k_blunt,
            k_max=float(self.kappa.max()),
            k_min=float(self.kappa.min()),
            k_mean=float(self.kappa.mean()),
            k_cv=float(self.kappa.std() / self.kappa.mean()),
            s_at_kmax=float(self.s_norm[int(np.argmax(self.kappa))]),
            s_at_kmin=float(self.s_norm[int(np.argmin(self.kappa))]),
        )


# ============================================================
# Shared colour ramp (gold family -- deliberately no blue)
# ============================================================
def gold_ramp():
    import matplotlib.colors as mcolors
    return mcolors.LinearSegmentedColormap.from_list(
        'gold_ramp',
        ['#fff2b8', '#ffd75e', '#f0a500', '#d2691e', '#8c3b0e'], N=256)
