"""Second-iteration HIAD design screen: Prandtl--Meyer recirculation constraint.

This module is an OPT-IN second iteration.  The first-pass campaign
(``seeded_ga_campaign.py``) and the formally verified Ada/SPARK core are left
UNTOUCHED -- this matches the thesis requirement "keep old methodology but
also an update one".  Nothing here is imported by the first-pass pipeline.

What the first pass missed
--------------------------
The first-pass cost J(x) screened a candidate only on forebody heating, drag,
ballistic coefficient and mass.  The DSMC surface mesh was the HIAD outer mold
line, so the payload cavity was never meshed.  Shoulder expansion drives a wake
recirculation whose reattachment can land on the payload; with no Prandtl--
Meyer term in J(x) and no payload in the mesh, that wake heating was invisible
and a payload could be placed in a damaging recirculation zone at zero cost.

What this iteration adds
------------------------
1. ``prandtl_meyer_nu`` -- the exact Prandtl--Meyer expansion angle nu(M).
2. ``recirculation_penalty`` -- a SCREENING proxy (not a validated wake solver)
   that penalises a candidate whose shoulder-driven reattachment radius falls
   inside the payload radius.  It is documented as a first-order proxy; the
   definitive check is the payload-meshed DSMC validation leg (item 4).
3. Widened design space: body radius 5--7 m (first pass was ~3 m), with the
   remaining analytic coordinates kept inside the kernel-validity box.
4. ``augment_surf_with_payload`` -- appends a payload surface patch to a COPY of
   the generated HIAD .surf so the payload is present in the validation mesh.

All numeric geometry constants are the same as the first-pass campaign
(payload radius 0.275 m, height 1.7 m, standoff 0.15 m).  No result number is
invented: this module only computes geometry-based screening penalties.

References:
    - Anderson (2003), Modern Compressible Flow, Ch. 3 (Prandtl--Meyer).
    - stellarorion_optimization.ads -- payload geometry constants.
"""

from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
from typing import Any

import numpy as np

# --- Reuse the verified first-pass wrappers and GA operators (import only) ---
_THIS = Path(__file__).resolve().parent
import sys  # noqa: E402

if str(_THIS) not in sys.path:
    sys.path.insert(0, str(_THIS))

from ada_pinn_wrapper import (  # noqa: E402
    hiad_cost_components,
    hiad_cost_function,
    set_validation_refs,
)
from pipeline_comparison import (  # noqa: E402
    blx_alpha_crossover,
    gaussian_mutation,
)

# ---------------------------------------------------------------------------
# First-pass constants (identical to stellarorion_optimization.ads:703-710)
# ---------------------------------------------------------------------------
PAYLOAD_RADIUS_M = 0.275
PAYLOAD_HEIGHT_M = 1.7
PAYLOAD_STANDOFF_M = 0.15
GAMMA = 1.4  # air, calorically perfect (first-pass gas model)

# ---------------------------------------------------------------------------
# SECOND-ITERATION design space: body radius 5--7 m.
# X1 = body/junction radius (vehicle diameter = 2*X1).  Torus radius and cone
# angle kept inside the analytic kernel-validity box [0.05,0.5] / [40,80].
# ---------------------------------------------------------------------------
BOUNDS2: tuple[tuple[float, float], ...] = (
    (5.0, 7.0),     # X1 body radius [m] -- ENLARGED from first-pass ~3 m
    (0.05, 0.5),    # X2 torus radius [m]
    (40.0, 80.0),   # X3 half-cone angle [deg]
)

# Freestream Mach at the validation snapshot (h=51.8 km, V=3378 m/s).
# Supplied explicitly by the caller so no number is silently hard-coded.
DEFAULT_MACH_INF = 3378.0 / math.sqrt(GAMMA * 287.05 * 270.65)  # ~10.25


def prandtl_meyer_nu(mach: float, gamma: float = GAMMA) -> float:
    """Prandtl--Meyer function nu(M) in radians (Anderson 2003, eq. 3.12).

    nu(M) = sqrt((g+1)/(g-1)) * arctan sqrt((g-1)/(g+1)*(M^2-1))
            - arctan sqrt(M^2-1)

    Valid for M >= 1; raises ValueError below the sonic limit.
    """
    if mach < 1.0:
        raise ValueError(f"prandtl_meyer_nu: M={mach!r} < 1 (subsonic)")
    g = float(gamma)
    m2 = mach * mach - 1.0
    root = math.sqrt(m2)
    a = math.sqrt((g + 1.0) / (g - 1.0)) * math.atan(
        math.sqrt(((g - 1.0) / (g + 1.0)) * m2)
    )
    return a - math.atan(root)


def normal_shock_downstream_mach(mach_inf: float, gamma: float = GAMMA) -> float:
    """Post-normal-shock Mach number M2 (Anderson 2003, eq. 3.19).

    Retained for the unit check (M1=2 -> M2=0.57735).  NOT used by the
    recirculation proxy: a normal shock is subsonic downstream at high M_inf,
    so the shoulder flow is modelled with the attached oblique shock below.
    """
    if mach_inf < 1.0:
        raise ValueError(f"normal_shock_downstream_mach: M={mach_inf!r} < 1")
    g = float(gamma)
    m2 = mach_inf * mach_inf
    p = 1.0 + 0.5 * (g - 1.0) * m2
    q = g * m2 - 0.5 * (g - 1.0)
    m2_down = p / q
    return math.sqrt(m2_down)


def oblique_shock_downstream_mach(
    mach_inf: float, half_cone_deg: float, gamma: float = GAMMA
) -> float:
    """Weak-solution Mach downstream of the attached bow shock.

    Solves the theta-beta-M relation for the shock angle beta given the cone
    half-angle theta (Anderson 2003, eq. 3-16), then applies the oblique-shock
    relations.  The flow behind an attached oblique shock at M_inf ~ 10 stays
    SUPERSONIC, which is the physically correct state entering the shoulder
    expansion; using the normal-shock value here would be subsonic and make
    the Prandtl--Meyer function undefined.
    """
    if mach_inf <= 1.0:
        raise ValueError("oblique_shock_downstream_mach: M_inf must be > 1")
    theta = math.radians(float(half_cone_deg))
    g = float(gamma)
    m1 = float(mach_inf)

    def theta_of_beta(beta: float) -> float:
        num = 2.0 / math.tan(beta) * (m1 * m1 * math.sin(beta) ** 2 - 1.0)
        den = m1 * m1 * (g + math.cos(2.0 * beta)) + 2.0
        return math.atan(num / den)

    mu = math.asin(1.0 / m1)
    # Find the maximum attached deflection angle theta_max (peak of
    # theta_of_beta on the weak branch).  Cone half-angles above this detach
    # the bow shock; the weak oblique solution then collapses to a normal
    # shock (subsonic M2), which would make the PM expansion undefined.  For a
    # SCREENING proxy we clamp theta just below the attached limit so M2 stays
    # supersonic across the whole 40--80 deg design box.
    lo_t, hi_t = mu + 1.0e-9, math.pi / 2.0 - 1.0e-9
    for _ in range(200):
        a = lo_t + (hi_t - lo_t) / 3.0
        b = hi_t - (hi_t - lo_t) / 3.0
        if theta_of_beta(a) < theta_of_beta(b):
            lo_t = a
        else:
            hi_t = b
    beta_peak = 0.5 * (lo_t + hi_t)
    theta_max = theta_of_beta(beta_peak)
    theta_eff = min(theta, 0.98 * theta_max)

    # Bisection on the weak branch beta in (mu, beta_peak).
    lo, hi = mu + 1.0e-9, beta_peak
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if theta_of_beta(mid) < theta_eff:
            lo = mid
        else:
            hi = mid
    beta = 0.5 * (lo + hi)
    m1n = m1 * math.sin(beta)
    if m1n <= 1.0:
        raise RuntimeError(f"oblique shock detached for theta={half_cone_deg} deg")
    p = 1.0 + 0.5 * (g - 1.0) * m1n * m1n
    q = g * m1n * m1n - 0.5 * (g - 1.0)
    m2n = math.sqrt(p / q)
    return m2n / math.sin(beta - theta_eff)


def recirculation_penalty(
    body_radius_m: float,
    half_cone_deg: float,
    mach_inf: float = DEFAULT_MACH_INF,
    gamma: float = GAMMA,
    payload_radius_m: float = PAYLOAD_RADIUS_M,
    kappa: float = 2.5,
) -> dict[str, float]:
    """First-order screening proxy for payload wake-heating exposure.

    The shoulder expansion is the Prandtl--Meyer turn by which the post-shock
    flow (Mach M2 from the attached oblique shock) expands round the shoulder
    back toward the afterbody direction.  The total expansion is

        nu_total = nu(M2) + theta,   theta = half-cone angle [rad]

    A stronger expansion drives a larger recirculation bubble; its reattachment
    radius measured inward from the axis is modelled as

        r_reattach = X1 * exp(-kappa * nu_total)

    so that a stronger expansion or a larger body pulls reattachment toward the
    axis.  If r_reattach < payload radius the reattachment lands ON the payload
    and a quadratic penalty is applied.  ``kappa`` is a transparent screening
    gain; the definitive check is the payload-meshed DSMC validation leg.

    Returns a dict containing the penalty and all intermediate quantities so
    the screening decision is fully auditable (no hidden magic numbers).
    """
    if body_radius_m <= 0.0:
        raise ValueError("body_radius_m must be positive")
    cone = math.radians(float(half_cone_deg))
    if not (0.0 < cone < math.pi / 2.0):
        raise ValueError("half_cone_deg must be in (0, 90)")

    m2 = oblique_shock_downstream_mach(mach_inf, half_cone_deg, gamma)
    nu = prandtl_meyer_nu(m2, gamma) + cone  # expansion through the shoulder
    l_shoulder = body_radius_m / math.tan(cone)
    r_reattach = body_radius_m * math.exp(-kappa * nu)
    deficit = max(0.0, payload_radius_m - r_reattach)
    pen = (deficit / payload_radius_m) ** 2
    return {
        "mach_downstream": m2,
        "prandtl_meyer_rad": nu,
        "prandtl_meyer_deg": math.degrees(nu),
        "shoulder_length_m": l_shoulder,
        "reattach_radius_m": r_reattach,
        "recirculation_penalty": pen,
    }


PASS1_MAX_RADIUS_LIMIT = 3.0
PASS1_NOSE_RADIUS_LIMIT = 1.0
PASS1_PAYLOAD_NOSE_RADIUS_MIN = math.sqrt(
    PAYLOAD_RADIUS_M**2 + (PAYLOAD_HEIGHT_M / 2.0) ** 2
) + PAYLOAD_STANDOFF_M
LAMBDA_PEN = 100.0


def _max_radius(x1: float, x2: float, x3: float, n_tori: int = 6) -> float:
    """Outer radius R_max from the verified first-pass geometry relation."""
    gamma = math.radians(90.0 - float(x3))
    r_tang = float(x1) * math.cos(gamma)
    s_last = float(2 * n_tori - 1) * float(x2)
    return r_tang + s_last * math.cos(gamma) + float(x2)


def _cost_components(
    x1: float,
    x2: float,
    x3: float,
    max_radius_limit: float = PASS1_MAX_RADIUS_LIMIT,
    nose_radius_limit: float = PASS1_NOSE_RADIUS_LIMIT,
    payload_nose_radius_min: float = PASS1_PAYLOAD_NOSE_RADIUS_MIN,
    lambda_pen: float = LAMBDA_PEN,
) -> dict[str, float]:
    """Ada FFI components with *Pass-2-opt-in* envelope limits.

    Defaults reproduce the verified first-pass/Pass-2 objective exactly.
    Nothing in ``seeded_ga_campaign.py`` or verified Ada core is changed.
    Only ``penalty`` and ``total`` are rebuilt when a caller explicitly
    overrides one of the penalty limits for an experimental Pass-2 objective.
    """
    comps = dict(hiad_cost_components(x1, x2, x3))  # never bypass FFI guard
    if (
        float(max_radius_limit) == PASS1_MAX_RADIUS_LIMIT
        and float(nose_radius_limit) == PASS1_NOSE_RADIUS_LIMIT
        and float(payload_nose_radius_min) == PASS1_PAYLOAD_NOSE_RADIUS_MIN
        and float(lambda_pen) == LAMBDA_PEN
    ):
        return comps
    old_penalty = float(comps.get("penalty", 0.0))
    pen_r = max(0.0, _max_radius(x1, x2, x3) - float(max_radius_limit)) ** 2
    pen_n = max(0.0, float(nose_radius_limit) - float(x1)) ** 2
    pen_p = max(0.0, float(payload_nose_radius_min) - float(x1)) ** 2
    new_penalty = float(lambda_pen) * (pen_r + pen_n + pen_p)
    total_without_old_penalty = float(comps["total"]) - old_penalty
    comps["penalty"] = new_penalty
    comps["total"] = total_without_old_penalty + new_penalty
    return comps


def second_iteration_cost(
    x: np.ndarray,
    mach_inf: float = DEFAULT_MACH_INF,
    pm_weight: float = 100.0,
    max_radius_limit: float = PASS1_MAX_RADIUS_LIMIT,
    nose_radius_limit: float = PASS1_NOSE_RADIUS_LIMIT,
    payload_nose_radius_min: float = PASS1_PAYLOAD_NOSE_RADIUS_MIN,
    lambda_pen: float = LAMBDA_PEN,
) -> float:
    """Verified base J(x) + envelope rebuild + Prandtl--Meyer penalty.

    Defaults are backwards-compatible. Pass-2 experiments can explicitly
    override envelope limits for X1=5..7 without touching Pass-1.
    """
    x1, x2, x3 = (float(x[0]), float(x[1]), float(x[2]))
    base = _cost_components(
        x1, x2, x3,
        max_radius_limit=max_radius_limit,
        nose_radius_limit=nose_radius_limit,
        payload_nose_radius_min=payload_nose_radius_min,
        lambda_pen=lambda_pen,
    )["total"]
    rec = recirculation_penalty(x1, x3, mach_inf=mach_inf)
    return base + pm_weight * rec["recirculation_penalty"]


def augment_surf_with_payload(
    surf_path: str | os.PathLike[str],
    out_path: str | os.PathLike[str],
    payload_radius_m: float = PAYLOAD_RADIUS_M,
    payload_height_m: float = PAYLOAD_HEIGHT_M,
    standoff_m: float = PAYLOAD_STANDOFF_M,
    n_ring: int = 16,
    placement: str = "auto",
) -> int:
    """Append a payload surface patch to a COPY of a HIAD .surf.

    The payload is a cylinder on the axis, downstream of the nose, offset by
    ``standoff_m`` from the nose apex.  We write a closed cylinder wall plus a
    flat aft cap as SPARTA line elements.  The input .surf is never modified;
    ``out_path`` receives the augmented mesh.  Returns the number of new lines.

    SPARTA .surf layout (verified from HIAD_custom.surf) is 2D axisymmetric:
        # comment
        N points
        N lines
        Points
        id x y          (1-based; x = axial, y = radial in SPARTA coordinates)
        Lines
        line_id i j     (1-based)
    A 3D variant (`id x y z`) is also accepted for robustness.

    AXIOM A1: the first column is the axial coordinate and the second is the
    radial coordinate. This is proven by the SPARTA domain in ``in.hiad``
    (axial x = -5..9, radial y = 0..3.9375) and by the surf bounds printed by
    SPARTA for the spec-1to1 run: xlo/xhi 0.000288..0.932383, ylo/yhi 0..1.85.
    The earlier docstring called the first column radial, which caused the
    payload patch to be emitted on the wrong axis; that patch crossed the body
    and SPARTA aborted with "Cell type mis-match when marking on self".

    Placement: a 1:1 payload (h=1.7 m) cannot fit inside the 0.932 m-deep
    shield. With ``placement="auto"`` the payload is placed aft of the body's
    aft face (standoff measured from that face) so the surfaces do not
    intersect; ``placement="nose"`` keeps the original nose-arc placement and
    is retained for reproducibility of the earlier failed run.
    """
    src = Path(surf_path)
    lines = src.read_text(encoding="utf-8").splitlines()

    def _index_of(token: str) -> int:
        for i, ln in enumerate(lines):
            if ln.strip().split()[:1] == [token]:
                return i
        raise ValueError(f"augment_surf_with_payload: no '{token}' section in {src}")

    p_idx = _index_of("Points")
    l_idx = _index_of("Lines")

    # Detect dimension from the first point row: 3 tokens -> 2D (id r z),
    # 4 tokens -> 3D (id x y z).
    first_pt = next(
        (ln.split() for ln in lines[p_idx + 1 : l_idx] if ln.split() and ln.split()[0].isdigit()),
        None,
    )
    if first_pt is None:
        raise ValueError(f"augment_surf_with_payload: no points parsed from {src}")
    dim = 3 if len(first_pt) >= 4 else 2

    # points: id -> coordinate tuple (2D: (r,z), 3D: (x,y,z))
    points: dict[int, tuple[float, ...]] = {}
    for ln in lines[p_idx + 1 : l_idx]:
        parts = ln.split()
        want = 4 if dim == 3 else 3
        if len(parts) >= want and parts[0].isdigit():
            vals = tuple(float(v) for v in parts[1 : 1 + (3 if dim == 3 else 2)])
            points[int(parts[0])] = vals
    if not points:
        raise ValueError(f"augment_surf_with_payload: no points parsed from {src}")

    existing_lines = [
        ln
        for ln in lines[l_idx + 1 :]
        if len(ln.split()) >= 3 and all(p.isdigit() for p in ln.split()[:3])
    ]

    # Payload placement (AXIOM A1).  For 2D the axial coordinate is column 0;
    # for 3D it is column 2.  ``auto`` detects that a full-height payload
    # cannot fit inside the shield and puts it aft of the aft face, which
    # keeps the two surfaces disjoint so SPARTA can mark cells consistently.
    if placement not in ("auto", "nose", "aft"):
        raise ValueError(f"placement must be auto/nose/aft, got {placement!r}")
    axial_idx = 2 if dim == 3 else 0
    z_apex = min(p[axial_idx] for p in points.values())
    z_aft = max(p[axial_idx] for p in points.values())
    if placement == "auto":
        placement = "nose" if z_apex + standoff_m + payload_height_m <= z_aft else "aft"
    z0 = (z_apex if placement == "nose" else z_aft) + standoff_m
    z1 = z0 + payload_height_m
    if placement == "aft":
        print(
            f"[augment_surf_with_payload] spec payload h={payload_height_m} m cannot "
            f"fit inside the {z_aft - z_apex:.4f} m-deep shield; placed aft of the "
            f"aft face at x={z0:.4f}..{z1:.4f} m (surfaces remain disjoint)."
        )
    next_id = max(points) + 1
    new_points: list[tuple[float, ...]] = []
    new_lines: list[tuple[int, int, int]] = []  # (line_id, i, j)
    line_id = len(existing_lines) + 1

    if dim == 2:
        # CLOSED rectangle in (axial, radial) = SPARTA (x, y) so the surface
        # is watertight. A tiny inner radius avoids a degenerate axis line;
        # four lines give every point degree 2.
        r_inner = 0.000287532806
        ids = {
            "front_axis": next_id,
            "front_wall": next_id + 1,
            "aft_wall": next_id + 2,
            "aft_axis": next_id + 3,
        }
        new_points = [
            (z0, r_inner),
            (z0, payload_radius_m),
            (z1, payload_radius_m),
            (z1, r_inner),
        ]
        for i, j in (
            (ids["front_axis"], ids["front_wall"]),
            (ids["front_wall"], ids["aft_wall"]),
            (ids["aft_wall"], ids["aft_axis"]),
            (ids["aft_axis"], ids["front_axis"]),  # closing line -> watertight
        ):
            new_lines.append((line_id, i, j))
            line_id += 1
    else:
        # 3D: two rings of n_ring points plus two centre points for caps.
        for z in (z0, z1):
            for k in range(n_ring):
                ang = 2.0 * math.pi * k / n_ring
                new_points.append(
                    (
                        payload_radius_m * math.cos(ang),
                        payload_radius_m * math.sin(ang),
                        z,
                    )
                )
        centre_front = next_id + 2 * n_ring
        centre_aft = centre_front + 1
        new_points += [(0.0, 0.0, z0), (0.0, 0.0, z1)]
        for base in (next_id, next_id + n_ring):
            for k in range(n_ring):
                new_lines.append((line_id, base + k, base + (k + 1) % n_ring))
                line_id += 1
        for k in range(n_ring):
            new_lines.append((line_id, centre_front, next_id + k))
            line_id += 1
            new_lines.append((line_id, centre_aft, next_id + n_ring + k))
            line_id += 1

    total_points = len(points) + len(new_points)
    total_lines = len(existing_lines) + len(new_lines)

    count_idx = next(
        (i for i, ln in enumerate(lines) if ln.strip().endswith("points")), 0
    )
    out_lines: list[str] = list(lines[:count_idx])
    out_lines.append(f" {total_points} points")
    out_lines.append(f" {total_lines} lines")
    out_lines.append("")
    out_lines.append("Points")
    out_lines.append("")
    for pid in sorted(points):
        out_lines.append(
            " " + str(pid) + " " + " ".join(f"{v:.12f}" for v in points[pid])
        )
    for j, vals in enumerate(new_points):
        out_lines.append(
            " " + str(next_id + j) + " " + " ".join(f"{v:.12f}" for v in vals)
        )
    out_lines.append("")
    out_lines.append("Lines")
    out_lines.append("")
    for ln in existing_lines:
        out_lines.append(" " + " ".join(ln.split()[:3]))
    for lid, i, j in new_lines:
        out_lines.append(f" {lid} {i} {j}")

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    return len(new_lines)


def run_iteration2_ga(
    population: int = 50,
    generations: int = 200,
    seeds: tuple[int, ...] = tuple(range(42, 52)),
    pm_weight: float = 100.0,
    mach_inf: float = DEFAULT_MACH_INF,
    max_radius_limit: float = PASS1_MAX_RADIUS_LIMIT,
    nose_radius_limit: float = PASS1_NOSE_RADIUS_LIMIT,
    payload_nose_radius_min: float = PASS1_PAYLOAD_NOSE_RADIUS_MIN,
    lambda_pen: float = LAMBDA_PEN,
) -> dict[str, Any]:
    """Ten seeded GA runs over the widened design space (screening only).

    Mirrors the first-pass seed scheme (42--51), BLX-alpha crossover and
    Gaussian mutation, but evaluates ``second_iteration_cost`` (base J + PM
    recirculation penalty) over ``BOUNDS2`` (body radius 5--7 m).  This is a
    SCREENING run -- no DSMC is executed here.
    """
    if population < 2:
        raise ValueError("population must be >= 2")
    if generations < 1:
        raise ValueError("generations must be >= 1")

    bounds = np.asarray(BOUNDS2, dtype=float)
    winners: list[dict[str, Any]] = []
    for seed in seeds:
        rng = np.random.RandomState(seed)
        # Latin-hypercube initial population inside the widened box.
        strata = np.empty((population, len(bounds)))
        for j, (lo, hi) in enumerate(bounds):
            cuts = rng.permutation(population)
            strata[:, j] = (cuts + rng.uniform(0.0, 1.0, population)) / population
        pop = bounds[:, 0] + strata * (bounds[:, 1] - bounds[:, 0])

        best_x = pop[0].copy()
        best_cost = math.inf
        for gen in range(generations):
            costs = np.array([
                second_iteration_cost(
                    ind,
                    mach_inf,
                    pm_weight,
                    max_radius_limit=max_radius_limit,
                    nose_radius_limit=nose_radius_limit,
                    payload_nose_radius_min=payload_nose_radius_min,
                    lambda_pen=lambda_pen,
                )
                for ind in pop
            ])
            order = np.argsort(costs)
            if costs[order[0]] < best_cost:
                best_cost = float(costs[order[0]])
                best_x = pop[order[0]].copy()
            # Elitism: carry the top 2 into the next generation.
            elite = pop[order[:2]].copy()
            children = list(elite)
            while len(children) < population:
                p1 = elite[rng.randint(0, len(elite))]
                p2 = elite[rng.randint(0, len(elite))]
                child = blx_alpha_crossover(rng, p1, p2, alpha=0.5)
                child = gaussian_mutation(rng, child, bounds, sigma_frac=0.1)
                children.append(np.clip(child, bounds[:, 0], bounds[:, 1]))
            pop = np.asarray(children)

        winners.append(
            {
                "seed": int(seed),
                "x": [float(v) for v in best_x],
                "cost": float(best_cost),
                "components": _cost_components(
                    *[float(v) for v in best_x],
                    max_radius_limit=max_radius_limit,
                    nose_radius_limit=nose_radius_limit,
                    payload_nose_radius_min=payload_nose_radius_min,
                    lambda_pen=lambda_pen,
                ),
                "recirculation": recirculation_penalty(
                    float(best_x[0]), float(best_x[2]), mach_inf=mach_inf
                ),
            }
        )

    # Single winner = lowest cost across the ten seeded runs (ties: lower seed).
    winners.sort(key=lambda w: (w["cost"], w["seed"]))
    return {
        "iteration": 2,
        "design_space": [list(b) for b in BOUNDS2],
        "mach_inf": float(mach_inf),
        "pm_weight": float(pm_weight),
        "max_radius_limit": float(max_radius_limit),
        "nose_radius_limit": float(nose_radius_limit),
        "payload_nose_radius_min": float(payload_nose_radius_min),
        "lambda_pen": float(lambda_pen),
        "population": int(population),
        "generations": int(generations),
        "winners": winners,
        "selected": winners[0],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True, help="output JSON artifact path")
    ap.add_argument("--population", type=int, default=50)
    ap.add_argument("--generations", type=int, default=200)
    ap.add_argument("--pm-weight", type=float, default=100.0)
    ap.add_argument("--mach-inf", type=float, default=DEFAULT_MACH_INF)
    ap.add_argument("--max-radius-limit", type=float, default=PASS1_MAX_RADIUS_LIMIT,
                    help="Pass-2-only envelope radius limit; Pass-1 remains unchanged")
    ap.add_argument("--nose-radius-limit", type=float, default=PASS1_NOSE_RADIUS_LIMIT,
                    help="Pass-2-only minimum nose-radius envelope; Pass-1 remains unchanged")
    ap.add_argument("--payload-nose-radius-min", type=float, default=PASS1_PAYLOAD_NOSE_RADIUS_MIN,
                    help="Pass-2-only payload nose-radius envelope; Pass-1 remains unchanged")
    ap.add_argument("--lambda-pen", type=float, default=LAMBDA_PEN,
                    help="Envelope penalty weight; default preserves verified objective")
    ap.add_argument("--augment-surf", default=None, help="HIAD .surf to copy+mesh payload")
    ap.add_argument("--augmented-surf-out", default=None, help="destination for augmented .surf")
    args = ap.parse_args()

    # Load the same dynamic validation refs the first pass uses so J(x) is
    # comparable between iterations.
    from hiad_optimizer import _load_validation_refs  # noqa: E402

    refs = _load_validation_refs()
    set_validation_refs(
        refs["q_target_jcm2"], refs["flux_ref_wcm2"], refs["tau_sec"], refs["cd_ref"]
    )

    result = run_iteration2_ga(
        population=args.population,
        generations=args.generations,
        pm_weight=args.pm_weight,
        mach_inf=args.mach_inf,
        max_radius_limit=args.max_radius_limit,
        nose_radius_limit=args.nose_radius_limit,
        payload_nose_radius_min=args.payload_nose_radius_min,
        lambda_pen=args.lambda_pen,
    )
    if args.augment_surf:
        if not args.augmented_surf_out:
            ap.error("--augmented-surf-out is required with --augment-surf")
        n = augment_surf_with_payload(args.augment_surf, args.augmented_surf_out)
        result["payload_mesh"] = {
            "source": args.augment_surf,
            "output": args.augmented_surf_out,
            "new_lines": n,
        }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"wrote {out} (selected cost={result['selected']['cost']:.6f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
