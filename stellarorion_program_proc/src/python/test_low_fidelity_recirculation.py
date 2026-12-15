"""Verification for low_fidelity_recirculation.py (no simulation required)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import low_fidelity_recirculation as lfr  # noqa: E402


def main() -> int:
    mu = lfr.sutherland_viscosity(270.65)
    assert abs(mu - 1.711e-5) < 3e-6, mu
    re = lfr.reynolds_number(7.851e-4, 3378.0, 3.0, 270.65)
    assert re > 0 and math.isfinite(re)
    cf = lfr.laminar_cf(1.0e6)
    assert abs(cf - 0.664 / 1000.0) < 1e-12
    lp, lr = lfr.burggraf_scaling(2.0, 1.0e6)
    assert lp > 0 and lr > 0 and lp > lr
    lw = lfr.force_balance_length(2000.0, 1000.0, 10.0, 0.5)
    assert abs(lw - 50.0) < 1e-9
    for fn, args in [
        (lfr.sutherland_viscosity, (0.0,)),
        (lfr.reynolds_number, (0.0, 1.0, 1.0, 300.0)),
        (lfr.laminar_cf, (0.0,)),
        (lfr.burggraf_scaling, (1.0, 1.0e6)),
        (lfr.force_balance_length, (100.0, 0.0, 0.0, 1.0)),
    ]:
        try:
            fn(*args)
        except ValueError:
            pass
        else:
            raise AssertionError(f'{fn.__name__} did not reject bad input')
    est = lfr.estimate(7.851e-4, 3378.0, 3.0, 270.65, 2.0, 1.0e6,
                       2000.0, 1000.0, 10.0, 0.5)
    assert math.isfinite(est.wake_length_over_h) and est.wake_length_over_h > 0

    assert abs(lfr.wake_touch_fraction(0.09, 0.275) - (0.185 / 0.275)) < 1e-12
    assert lfr.wake_touch_fraction(0.5) == 0.0
    assert abs(lfr.recirculation_penalty_cpm(0.09, 0.275) - 0.452561983) < 1e-6
    assert abs(lfr.recirculation_penalty_cpm(0.09, 0.275)
               - lfr.wake_touch_fraction(0.09, 0.275) ** 2) < 1e-15
    assert abs(lfr.augmented_cost_j2(4.9614, 0.1, 100.0) - 14.9614) < 1e-9
    try:
        lfr.recirculation_penalty_cpm(-1.0)
    except ValueError:
        pass
    else:
        raise AssertionError('negative r_re not rejected')
    print('wake touch, C_PM, J2 checks passed')
    print('low_fidelity_recirculation: all checks passed')
    print(f'mu={mu:.6e} Re={re:.3e} cf={cf:.6f} lp={lp:.4f} lr={lr:.6f} '
          f'Lw={est.wake_length_over_h:.2f}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
