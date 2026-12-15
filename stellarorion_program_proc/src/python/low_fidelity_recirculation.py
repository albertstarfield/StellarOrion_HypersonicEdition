"""Closed-form low-fidelity recirculation quantities (opt-in, non-canonical).

PURPOSE
    Supply the parts of a literature-based recirculation model that are genuinely
    analytic: viscosity, Reynolds number, laminar skin friction, Burggraf scaling
    and the control-volume force-balance relation. It does NOT invent a
    free-interaction pressure correlation.

AXIOMS
    A1 The analytic core knows rho, V, T and geometry; therefore Re and cf are
       derivable without a flow solve.
    A2 A control volume enclosing the bubble has no net mass flux, so its length
       follows from pressure and shear only.
    A3 A correlation parameter that exists only as a plotted figure is not an
       analytic input and must not be silently approximated.

THEORIES
    T1 Sutherland viscosity law for air.
    T2 Laminar flat-plate cf = 0.664/sqrt(Re_x).
    T3 Burggraf large-separation asymptotics: l_p ~ 3.47(alpha-1.55)^(3/2),
       l_R ~ (alpha Re)^(-1/2), independent of wall temperature.
    T4 Control-volume force balance (University of Calgary near-wake thesis,
       equation 5.1): Lw/h = (p_DSL-p_Base)/tau_DSL.
    T5 Free-interaction pressure rise (Chapman, Kuehn & Larson 1958; Calgary
       thesis equation 5.36) contains the correlation parameter F_r,N, reported
       only as Figure 5.16 of that thesis. It is therefore an INPUT here, not a
       computed value.

APPLICATIONS
    Called only by explicit opt-in code. It never changes campaign_iter2.json,
    the verified Pass-1 objective, or any rendered number by default.

CITATIONS
    // [Citation: Anderson 2003 - Modern Compressible Flow, Ch. 3]
    // [Citation: Chapman, Kuehn & Larson 1958, NACA Report 1356 -
            https://ntrs.nasa.gov/citations/19930092343]
    // [Citation: Gai, Prakash & Khraibut 2019, EUCASS 2019-1015 -
            https://www.eucass.eu/doi/EUCASS2019-1015]
    // [Citation: University of Calgary near-wake thesis, eq. 5.1 and 5.36 -
            https://ucalgary.scholaris.ca/bitstreams/f2d448d1-391c-4b05-a6a7-f784581a64e6/download]
"""
from __future__ import annotations

import math
from typing import NamedTuple

R_PAY = 0.275
SUTH_A = 1.716e-5      # Pa s at 273.15 K
SUTH_S = 110.4         # K
GAMMA = 1.4
R_AIR = 287.05


class RecirculationEstimate(NamedTuple):
    mu: float
    reynolds: float
    cf: float
    plateau_length_norm: float
    reattach_length_norm: float
    wake_length_over_h: float


def sutherland_viscosity(t_kelvin: float) -> float:
    """Return dynamic viscosity of air by Sutherland's law.

    Parameters: t_kelvin (float) static temperature in K, must be > 0.
    Returns: float viscosity in Pa s.
    Raises: ValueError for non-positive temperature.
    """
    if t_kelvin <= 0.0:
        raise ValueError('temperature must be positive')
    return SUTH_A * (t_kelvin / 273.15) ** 1.5 * (273.15 + SUTH_S) / (t_kelvin + SUTH_S)


def reynolds_number(rho: float, velocity: float, diameter: float,
                    temperature: float) -> float:
    """Return Reynolds number based on body diameter.

    Parameters: rho (kg/m3), velocity (m/s), diameter (m), temperature (K).
    Returns: float dimensionless Reynolds number.
    Raises: ValueError for non-positive inputs.
    """
    if min(rho, velocity, diameter, temperature) <= 0.0:
        raise ValueError('all inputs must be positive')
    return rho * velocity * diameter / sutherland_viscosity(temperature)


def laminar_cf(re_x: float) -> float:
    """Return laminar flat-plate skin friction coefficient.

    Parameters: re_x (float) Reynolds number based on distance from leading edge.
    Returns: float cf, positive.
    Raises: ValueError for re_x <= 0.
    """
    if re_x <= 0.0:
        raise ValueError('Re_x must be positive')
    return 0.664 / math.sqrt(re_x)


def burggraf_scaling(alpha: float, reynolds: float) -> tuple[float, float]:
    """Return Burggraf plateau and reattachment length scalings.

    Parameters: alpha (float) Stewartson scaled deflection angle, dimensionless;
        reynolds (float) positive Reynolds number.
    Returns: tuple (l_p, l_R) in the same scaled length units.
    Raises: ValueError if alpha <= 1.55 or reynolds <= 0.
    """
    if alpha <= 1.55:
        raise ValueError('Burggraf scaling requires alpha > 1.55')
    if reynolds <= 0.0:
        raise ValueError('Reynolds number must be positive')
    return 3.47 * (alpha - 1.55) ** 1.5, (alpha * reynolds) ** -0.5


def force_balance_length(p_dsl: float, p_base: float, tau_dsl: float,
                         base_height: float) -> float:
    """Return recirculation length from the control-volume force balance.

    Parameters: p_dsl, p_base (Pa), tau_dsl (Pa), base_height (m).
    Returns: float wake length in m.
    Raises: ValueError when tau_dsl <= 0 or base_height <= 0.

    WHY: p_DSL and tau_DSL are NOT computable from the analytic core. They are
    explicit inputs. Supplying guessed values would fabricate a validation.
    """
    if tau_dsl <= 0.0 or base_height <= 0.0:
        raise ValueError('tau_dsl and base_height must be positive')
    return base_height * (p_dsl - p_base) / tau_dsl


def estimate(rho: float, velocity: float, diameter: float, temperature: float,
             alpha: float, re_x: float, p_dsl: float, p_base: float,
             tau_dsl: float, base_height: float) -> RecirculationEstimate:
    """Combine the closed-form low-fidelity recirculation quantities.

    Parameters: freestream rho (kg/m3), velocity (m/s), diameter (m),
        temperature (K); alpha scaled deflection; re_x (Reynolds based on the
        upstream boundary-layer length, supplied by the caller); p_dsl, p_base
        (Pa); tau_dsl (Pa); base_height (m).
    Returns: RecirculationEstimate with viscosity, Reynolds, cf, Burggraf
        lengths and force-balance wake length.
    Raises: ValueError propagated from the component functions.
    """
    mu = sutherland_viscosity(temperature)
    re = reynolds_number(rho, velocity, diameter, temperature)
    cf = laminar_cf(re_x)
    lp, lr = burggraf_scaling(alpha, re)
    lw = force_balance_length(p_dsl, p_base, tau_dsl, base_height)
    return RecirculationEstimate(mu, re, cf, lp, lr, lw)

def wake_touch_fraction(r_re: float, r_pay: float = R_PAY) -> float:
    """Return the fraction of payload radius reached inward by recirculation.

    Parameters: r_re (m) reattachment radius; r_pay (m) payload radius.
    Returns: float in [0,1]; zero when r_re >= r_pay.
    Raises: ValueError for r_pay <= 0 or negative r_re.
    """
    if r_pay <= 0.0 or r_re < 0.0:
        raise ValueError('r_pay must be positive and r_re non-negative')
    return max(0.0, (r_pay - r_re) / r_pay)


def recirculation_penalty_cpm(r_re: float, r_pay: float = R_PAY) -> float:
    """Return C_PM = (max(0, r_pay - r_re)/r_pay)^2.

    Parameters: r_re (m) reattachment radius; r_pay (m) payload radius.
    Returns: float in [0,1]; C_PM == (wake_touch_fraction(r_re, r_pay))**2.
    Raises: ValueError propagated from wake_touch_fraction.
    """
    frac = wake_touch_fraction(r_re, r_pay)
    return frac * frac


def augmented_cost_j2(j_base: float, c_pm: float, w_pm: float = 100.0) -> float:
    """Return J2 = J_base + w_PM C_PM (chapter 4 equation 4.3).

    Parameters: j_base float base cost; c_pm float in [0,1]; w_pm float >= 0.
    Returns: float augmented cost.
    Raises: ValueError if c_pm < 0 or w_pm < 0.
    """
    if c_pm < 0.0 or w_pm < 0.0:
        raise ValueError('c_pm and w_pm must be non-negative')
    return j_base + w_pm * c_pm
