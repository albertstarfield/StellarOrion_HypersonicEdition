#!/usr/bin/env python3
"""Single clean three-design illustration: reference, Pass-1 and Pass-2.

One panel per design: shield outline, fixed IRVE-3 payload from the spec, the
Prandtl-Meyer expansion turn drawn at the shoulder, and the recirculation
reattachment band that produces the wake-touch percentage. Values are copied
from Table 4.8 of chapter 4; no number is recomputed here.

Run with:
    stellarorion_program_proc/venv_validation/bin/python3 \
        figures/make_prandtl_meyer_cost_canvas.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path('/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition')
SCRIPTS = ROOT / 'stellarorion_program_proc' / 'scripts'
sys.path.insert(0, str(SCRIPTS))
sys.dont_write_bytecode = True

from plot_hiad_3d import read_surf  # noqa: E402
from matplotlib.patches import Arc, FancyBboxPatch  # noqa: E402
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

RES = ROOT / 'stellarorion_program_proc' / 'results'
HERE = ROOT / 'ProgressReport' / 'CurrentThesisFinalReport' / 'figures'
R_PAY, H_PAY, STANDOFF = 0.275, 1.7, 0.15
CX = math.sqrt(R_PAY ** 2 + (H_PAY / 2.0) ** 2) + STANDOFF
X0, X1 = CX - H_PAY / 2.0, CX + H_PAY / 2.0

# (name, surf, cone angle, nu from Table 4.8, r_re from Table 4.8, touch from Table 4.8)
DESIGNS = [
    ('Reference', RES / '00_reference' / 'HIAD_custom.surf', 60.0,
     64.468898, 0.1129, 58.96),
    ('Pass-1', RES / 'seeded_ga_campaign' / 'elite1_seed42' / 'HIAD_custom.surf',
     40.0, 56.572812, 0.0886, 67.78),
    ('Pass-2', RES / 'seeded_ga_iteration2' / 'payload_clean_20261209_c6_2200' / 'HIAD_custom.surf',
     40.0, 56.572812, 0.1285, 53.26),
]

plt.rcParams['font.family'] = 'DejaVu Sans'


def main() -> int:
    fig, axes = plt.subplots(1, 3, figsize=(17.5, 7.0), dpi=200)
    for ax, (name, surf, theta, nu, r_re, touch) in zip(axes, DESIGNS):
        pts = read_surf(str(surf))[:77]
        ax.plot([p[0] for p in pts], [p[1] for p in pts],
                color='#c0392b', lw=2.4)
        ax.add_patch(FancyBboxPatch(
            (X0, 0.0), H_PAY, R_PAY,
            boxstyle='round,pad=0,rounding_size=0.09',
            facecolor='#EAF9FF', edgecolor='#00A5C4', linewidth=2.2,
            hatch='///', zorder=5))

        # Expansion turn at the shoulder: unturned cone ray and turned flow ray.
        sx, sr = max(pts, key=lambda p: p[1])
        final = theta - nu
        ca, sa = math.cos(math.radians(theta)), math.sin(math.radians(theta))
        cb, sb = math.cos(math.radians(final)), math.sin(math.radians(final))
        ax.plot([sx, sx + 0.75 * ca], [sr, sr + 0.75 * sa],
                color='#7f8c8d', lw=1.6, ls='--', zorder=6)
        ax.plot([sx, sx + (2.12 - sx) / cb * cb],
                [sr, sr + (2.12 - sx) / cb * sb],
                color='#6a4c93', lw=2.0, ls='--', zorder=6)
        ax.add_patch(Arc((sx, sr), 0.62, 0.62, theta1=final, theta2=theta,
                         color='#6a4c93', lw=2.2, zorder=7))
        ax.text(sx + 0.45, sr + 0.16, 'nu=%.2f deg' % nu, fontsize=8.4,
                color='#6a4c93', zorder=8,
                bbox=dict(facecolor='white', edgecolor='none', pad=0.8))

        # Recirculation reattachment and the payload overlap it produces.
        ax.plot([-0.1, 2.14], [R_PAY, R_PAY], color='#00A5C4', lw=1.2,
                ls='--', zorder=6)
        if r_re < R_PAY:
            ax.fill_between([X0, X1], r_re, R_PAY, color='#e76f51',
                            alpha=0.32, hatch='///', edgecolor='#c0392b',
                            linewidth=0.4, zorder=6)
            ax.text((X0 + X1) / 2, (r_re + R_PAY) / 2,
                    '%.2f%% touch' % touch, fontsize=8.6, color='#8A2B2B',
                    ha='center', va='center', zorder=8,
                    bbox=dict(facecolor='white', edgecolor='#e76f51', pad=1))
        ax.plot([-0.1, 2.14], [r_re, r_re], color='#e76f51', lw=1.8,
                ls=':', zorder=6)

        ax.set_title(name, fontsize=12.5, weight='bold', pad=9)
        ax.text(1.0, -0.30,
                'r_re=%.4f m   touch=%.2f%%' % (r_re, touch),
                transform=ax.transData, ha='center', fontsize=9.2,
                color='#1d3557')
        ax.set_xlim(-0.15, 2.2)
        ax.set_ylim(-0.55, 2.15)
        ax.set_aspect('equal', adjustable='box')
        ax.axis('off')

    fig.suptitle('Main-thread thesis: reference, Pass-1 and Pass-2',
                 fontsize=16, weight='bold', y=0.98)
    fig.text(0.5, 0.025,
             'Red: shield.  Cyan hatched: IRVE-3 payload from spec.  '
             'Purple: Prandtl-Meyer expansion turn.  Orange band: recirculation touch.',
             ha='center', fontsize=9.2, color='#555555')
    fig.tight_layout(rect=(0, 0.06, 1, 0.94), w_pad=1.0)
    out = HERE / 'prandtl_meyer_cost_canvas.png'
    fig.savefig(out, dpi=200, facecolor='white')
    plt.close(fig)
    print('wrote', out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
