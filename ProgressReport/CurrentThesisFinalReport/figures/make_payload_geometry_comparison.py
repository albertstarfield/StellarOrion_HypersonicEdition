#!/usr/bin/env python3
"""Three-way payload geometry comparison: reference, Pass-1 and Pass-2.

Each panel overlays the SAME fixed IRVE-3 payload specification on the meridional
body outline of one design, so the payload shape and placement are identical
and only the shield changes. The dashed horizontal marker is the first-order
expansion-wake reattachment radius r_re; where it lies below the payload radius
the modelled reattachment touches the payload.

The Pass-2 panel also shows the coarse box that its DSMC surface file actually
meshes as the cavity, demonstrating that the mesh is not spec-parametrized.

Sources:
  results/00_reference/HIAD_custom.surf
  results/seeded_ga_campaign/elite1_seed42/HIAD_custom.surf
  results/seeded_ga_iteration2/payload_clean_20261209_c6_2200/HIAD_custom.surf

Wake numbers come from recirculation_penalty() at the common screening
Mach 10.2427 used in Table 4.8.  Two distinct nu_tot values are printed: the
arc is the geometric Prandtl--Meyer turn at the common screening Mach (the one
that enters r_re); the info box is the same turn at the design's own run Mach.

Run with:
    stellarorion_program_proc/venv_validation/bin/python3 \
        figures/make_payload_geometry_comparison.py
"""
from __future__ import annotations

import math
import sys
import os
from pathlib import Path

ROOT = Path('/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition')
SCRIPTS = ROOT / 'stellarorion_program_proc' / 'scripts'
sys.path.insert(0, str(SCRIPTS))
sys.dont_write_bytecode = True

from plot_hiad_3d import read_surf  # noqa: E402
from matplotlib.patches import Arc, FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

RES = ROOT / 'stellarorion_program_proc' / 'results'
FIG = ROOT / 'ProgressReport' / 'CurrentThesisFinalReport' / 'figures'
R_PAY, H_PAY, STANDOFF = 0.275, 1.7, 0.15
R_N_REQUIRED = math.sqrt(R_PAY ** 2 + (H_PAY / 2.0) ** 2) + STANDOFF
M_SCREEN = 10.242661870573217

# (title, surf, X1, half_cone_deg, meshed box, r_re, touch %, nu common, nu own)
# Wake numbers use the operator-selected PHYSICAL body-radius convention:
# body_radius_m = r_max from each meshed profile, common screening Mach.
_SPEC = Path(os.environ['SO_SPEC_PROGRESS']) if os.environ.get('SO_SPEC_PROGRESS') else None
PANELS = [
    ('Reference (spec leg)',
     _SPEC / 'HIAD_spec_payload_1to1_reference.surf' if _SPEC else RES / '00_reference' / 'HIAD_custom.surf',
     1.5, 60.0, (0.000288, 0.275, 1.4194, 3.1194) if _SPEC else None,
     0.1129, 58.96, 64.468898, 64.150364),
    ('Pass-1 (seed 42)',
     _SPEC / 'HIAD_spec_payload_1to1_pass1.surf' if _SPEC else RES / 'seeded_ga_campaign' / 'elite1_seed42' / 'HIAD_custom.surf',
     3.0, 40.0, (0.000288, 0.275, 0.9108, 2.6108) if _SPEC else None,
     0.0886, 67.78, 56.572812, 53.138916),
    ('Pass-2 (seed 42)',
     _SPEC / 'spec1to1_2200' / 'HIAD_custom.surf' if _SPEC else RES / 'seeded_ga_iteration2' / 'payload_clean_20261209_c6_2200' / 'HIAD_custom.surf',
     5.0, 40.0, (0.000288, 0.275, 1.0824, 2.7824) if _SPEC else (0.05, 0.35, 0.30, 0.60),
     0.1285, 53.26, 56.572812, 56.572812),
]

plt.rcParams['font.family'] = 'Times New Roman'


def main() -> int:
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 5.0), dpi=200)
    for ax, (title, surf, x1, theta, box, r_re, touch,
             nu_common, nu_own) in zip(axes, PANELS):
        pts = read_surf(str(surf))
        body = pts[:77]
        ax.plot([p[0] for p in body], [p[1] for p in body],
                color='#c0392b', lw=2.0, label='shield surface')

        # Fixed IRVE-3 payload from the spec, identically placed in all panels.
        payload = FancyBboxPatch(
            (R_N_REQUIRED - H_PAY / 2.0, 0.0), H_PAY, R_PAY,
            boxstyle='round,pad=0,rounding_size=0.10',
            facecolor='#EAF9FF', edgecolor='#00A5C4', linewidth=2.4,
            hatch='///', zorder=5)
        ax.add_patch(payload)

        # Meshed cavity box actually supplied to SPARTA in Pass-2.
        if box:
            r0, r1, z0, z1 = box
            ax.add_patch(Rectangle((z0, r0), z1 - z0, r1 - r0,
                                   fill=False, edgecolor='#8A2B2B',
                                   linewidth=1.8, linestyle='--', zorder=6,
                                   label='meshed cavity (not spec)'))
            # In-place label: a legend would cover the payload, so the box is
            # named next to the box itself.
            # WHY: the centred label overlapped the payload-radius text and
            # crossed the right spine; anchor it at the box's left edge.
            ax.text(z0 + 0.10, r1 + 0.10, 'meshed cavity\n(not spec)',
                    fontsize=6.5, color='#8A2B2B', ha='left', va='bottom',
                    zorder=9,
                    bbox=dict(facecolor='white', edgecolor='none', alpha=0.9,
                              pad=0.4))

        # Prandtl-Meyer expansion turn at the shoulder. The arc is measured
        # BETWEEN TWO DOWNSTREAM RAYS both starting at the shoulder:
        #   ray A = the direction the post-shock flow would keep if the
        #           shoulder did not expand it (angle +theta_c);
        #   ray B = the direction after the Prandtl-Meyer turn
        #           (angle theta_c - nu_total).
        # The wedge between them is the expansion fan, of opening nu_total.
        # Ray B is extended past the payload so the wake relation is visible.
        sx, sr = max(body, key=lambda p: p[1])
        final_deg = theta - nu_common
        ca, sa = math.cos(math.radians(theta)), math.sin(math.radians(theta))
        cb, sb = (math.cos(math.radians(final_deg)),
                  math.sin(math.radians(final_deg)))
        la = 0.75
        lb = (2.18 - sx) / cb if cb > 0 else 1.2
        turn_color = '#6a4c93'
        # Approach along the cone, ending at the shoulder.
        ax.annotate('', xy=(sx, sr), xytext=(sx - 0.55 * ca, sr - 0.55 * sa),
                    arrowprops=dict(arrowstyle='->', color=turn_color,
                                    lw=1.7), zorder=7)
        ax.text(sx - 0.58 * ca, sr - 0.58 * sa + 0.06, 'post-shock flow',
                fontsize=7.5, color=turn_color, ha='right', zorder=9)
        # Ray A: unturned continuation of the cone direction.
        ax.plot([sx, sx + la * ca], [sr, sr + la * sa],
                color='#7f8c8d', lw=1.5, ls='--', zorder=6,
                label='unturned cone direction')
        ax.text(sx + la * ca, sr + la * sa + 0.04, 'no expansion',
                fontsize=7.5, color='#7f8c8d', ha='center', zorder=9)
        # Ray B: flow after the expansion, extended past the payload.
        ax.annotate('', xy=(sx + lb * cb, sr + lb * sb), xytext=(sx, sr),
                    arrowprops=dict(arrowstyle='->', color=turn_color,
                                    lw=2.0, linestyle='--'), zorder=7)
        ax.text(sx + lb * cb, sr + lb * sb + 0.05,
                'turned flow (inviscid)',
                fontsize=7.5, color=turn_color, ha='right', zorder=9)
        # Shade the fan so the opening angle is unmistakable.
        ax.fill([sx, sx + la * ca, sx + lb * cb],
                [sr, sr + la * sa, sr + lb * sb],
                color=turn_color, alpha=0.10, zorder=3)
        # Arc measured from ray A down to ray B, with its value on the arc.
        arc_r = 0.28
        ax.add_patch(Arc((sx, sr), 2 * arc_r, 2 * arc_r,
                         theta1=final_deg, theta2=theta,
                         color=turn_color, lw=2.4, zorder=8))
        mid = math.radians((final_deg + theta) / 2.0)
        # Offset the value clear of the top-left info box and the aft-axis text.
        ax.text(sx + (arc_r + 0.14) * math.cos(mid) + 0.25,
                sr + (arc_r + 0.14) * math.sin(mid) - 0.10,
                'nu_tot=%.2f deg\n(common Mach; in r_re)' % nu_common,
                fontsize=8.0,
                color=turn_color, ha='center', va='center', zorder=9,
                bbox=dict(facecolor='white', edgecolor='none', alpha=1.0, pad=1))
        # Horizontal aft reference so the reader can also read the two angles.
        ax.plot([sx, 2.18], [sr, sr], color='#95a5a6', lw=1.0, ls=':',
                zorder=3)
        # WHY: the common-Mach annotation can sit just above the shoulder
        # line for the wide reference design; put this label below the line.
        ax.text(2.18, sr - 0.14, 'aft axis direction', fontsize=7.0,
                color='#7f8c8d', ha='right', va='top', zorder=9)

        # Touch is from the RECIRCULATION reattachment, not from the turned
        # inviscid ray above. r_re < r_pay means the reattachment lands inside
        # the payload radius; the shaded band is that overlap and its height
        # relative to r_pay IS the reported percentage.
        ax.axhline(R_PAY, color='#00A5C4', lw=1.1, ls='--', zorder=6)
        ax.text(2.18, R_PAY + 0.04, 'payload radius 0.275 m', fontsize=7.0,
                color='#008A9E', ha='right', zorder=9)
        x0 = R_N_REQUIRED - H_PAY / 2.0
        x1 = R_N_REQUIRED + H_PAY / 2.0
        if r_re < R_PAY:
            # Draw ON TOP of the payload patch: the overlap is the touch.
            ax.fill_between([x0, x1], r_re, R_PAY,
                            color='#e76f51', alpha=0.30, hatch='///',
                            edgecolor='#c0392b', linewidth=0.4, zorder=6)
            ax.text((x0 + x1) / 2.0, (r_re + R_PAY) / 2.0,
                    'recirculation touches payload: %.2f%%' % touch,
                    fontsize=7.6, color='#8A2B2B', ha='center', va='center',
                    zorder=9,
                    bbox=dict(facecolor='white', edgecolor='#e76f51',
                              alpha=0.95, pad=1.5))
        # Curved recirculation arrow: shoulder to the reattachment radius.
        # Its tip lands inside the payload only when r_re < R_PAY.
        tip_x = min(max((x0 + x1) / 2.0, 0.4), 1.7)
        ax.add_patch(FancyArrowPatch(
            (sx + 0.18, sr - 0.18), (tip_x, r_re),
            connectionstyle='arc3,rad=-0.35', arrowstyle='->',
            mutation_scale=11, color='#d1495b', lw=2.0, zorder=7))
        ax.axhline(r_re, color='#e76f51', lw=1.6, linestyle=':', zorder=4,
                   label='recirculation reattachment')
        ax.text(2.18, r_re + 0.04, 'r_re=%.4f m' % r_re, fontsize=8,
                color='#8A2B2B', ha='right', zorder=8,
                bbox=dict(facecolor='white', edgecolor='none', alpha=0.85, pad=1))

        ax.set_title(title, fontsize=10.5)
        ax.set_xlabel('axial x [m]', fontsize=9)
        ax.set_ylabel('radial r [m]', fontsize=9)
        ax.set_xlim(-0.15, 2.25)
        ax.set_ylim(0.0, 2.20)
        ax.set_aspect('equal', adjustable='box')
        ax.grid(alpha=0.25)
        ax.text(0.06, 2.14,
                'payload: h=1.7 m, r=0.275 m\n'
                'nu_tot=%.2f deg @ own run Mach\n'
                'wake touch=%.2f%%' % (nu_own, touch),
                fontsize=8.2, va='top', ha='left', color='#1d3557',
                bbox=dict(facecolor='white', edgecolor='#bbbbbb', alpha=1.0))
        # All lines are labelled in place; a legend would overlap the payload.

    fig.suptitle('Payload geometry: same specification, three shield designs',
                 fontsize=12.5, weight='bold')
    fig.text(0.5, 0.012,
             'Common screening Mach 10.2427; r_re = r_max exp(-2.5 nu_tot), where r_max is the '
             'profile maximum radius and the arc nu_tot = nu(M2)+theta_c at the common Mach '
             '(the value that enters r_re); the info-box nu_tot is evaluated at each design own '
             'run Mach.\n'
             'r_re = 0.1129 / 0.0886 / 0.1285 m (reference / Pass-1 / Pass-2); '
             'touch = max(0,(r_pay-r_re)/r_pay) x 100 with r_pay = 0.275 m. Proxy, not a wake solver.',
             ha='center', fontsize=7.6)
    fig.tight_layout(rect=(0, 0.10, 1, 0.94))
    out = FIG / 'payload_geometry_three_way.png'
    fig.savefig(out, dpi=200, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('wrote', out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
