#!/usr/bin/env python3
"""Generate the four operator-requested plot types for reference, Pass-1, Pass-2.

All numbers come from Table 4.8 / campaign artifacts; no simulation is run.
Outputs are standalone PNGs for visual inspection, not thesis figures yet.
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
from generate_field_panels import (  # noqa: E402
    DISPLAY_WIDTH_IN, DPI, _apply_typography, _imshow_panel, _pyplot,
    _stats_note, cell_mask, load_grid_dump,
)
from _grid_dump_unique import load_grid_dump_unique  # noqa: E402
from matplotlib.patches import Arc, FancyBboxPatch  # noqa: E402
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

RES = ROOT / 'stellarorion_program_proc' / 'results'
HERE = ROOT / 'ProgressReport' / 'CurrentThesisFinalReport' / 'figures'
R_PAY, H_PAY, STANDOFF = 0.275, 1.7, 0.15
CX = math.sqrt(R_PAY ** 2 + (H_PAY / 2) ** 2) + STANDOFF
X0, X1 = CX - H_PAY / 2, CX + H_PAY / 2

D = [
    ('Reference', RES / '00_reference', 'grid.2200.out', 'grid.2200.out', True,
     60.0, 64.468898, 0.1129, 58.96, 0.3476),
    ('Pass-1', RES / 'seeded_ga_campaign/elite1_seed42', 'grid_final.out',
     'grid_final.out', False, 40.0, 56.572812, 0.0886, 67.78, 0.4594),
    ('Pass-2', RES / 'seeded_ga_iteration2/payload_clean_20261209_c6_2200',
     'grid_final.out', 'grid_final.out', False, 40.0, 56.572812, 0.1285, 53.26, 0.2836),
]

plt.rcParams['font.family'] = 'DejaVu Sans'


def payload(ax):
    ax.add_patch(FancyBboxPatch((X0, 0.0), H_PAY, R_PAY,
                                boxstyle='round,pad=0,rounding_size=0.09',
                                facecolor='#EAF9FF', edgecolor='#00A5C4',
                                lw=2.0, hatch='///', zorder=5))


def expansion(ax, name, theta, nu):
    pts = read_surf(str(D[[d[0] for d in D].index(name)][1] / 'HIAD_custom.surf'))[:77]
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color='#c0392b', lw=2.0)
    payload(ax)
    sx, sr = max(pts, key=lambda p: p[1])
    final = theta - nu
    ca, sa = math.cos(math.radians(theta)), math.sin(math.radians(theta))
    cb, sb = math.cos(math.radians(final)), math.sin(math.radians(final))
    ax.plot([sx, sx + 0.70 * ca], [sr, sr + 0.70 * sa], color='#7f8c8d',
            lw=1.5, ls='--')
    ax.plot([sx, sx + 1.20 * cb], [sr, sr + 1.20 * sb], color='#6a4c93',
            lw=1.8, ls='--')
    ax.add_patch(Arc((sx, sr), 0.58, 0.58, theta1=final, theta2=theta,
                     color='#6a4c93', lw=2.2))
    ax.text(sx + 0.45, sr + 0.16, 'nu=%.2f deg' % nu, fontsize=8,
            color='#6a4c93', zorder=8,
            bbox=dict(facecolor='white', edgecolor='none', pad=0.8))
    ax.set_xlim(-0.15, 2.15); ax.set_ylim(-0.05, 2.15)
    ax.set_aspect('equal'); ax.axis('off'); ax.set_title(name, fontsize=11)


def recirculation(ax, name, r_re, cp, theta, nu):
    ax.plot([0.2, 2.0], [0.0, 0.0], color='#333333', lw=1.6)
    ax.add_patch(FancyBboxPatch((0.55, 0.0), 1.2, 0.22,
                                boxstyle='round,pad=0,rounding_size=0.05',
                                facecolor='#EAF9FF', edgecolor='#00A5C4', lw=1.6))
    sx, sr = 0.35, 1.25
    ax.fill([sx, 0.7, 1.35, 1.75, 1.75, sx],
            [0.0, 0.95, 1.05, 0.55, 0.0, 0.0], color='#e76f51', alpha=0.22,
            hatch='///', edgecolor='#c0392b', lw=0.4)
    ax.plot([sx, 0.7, 1.35, 1.75], [0.0, 0.95, 1.05, 0.55],
            color='#6a4c93', lw=2.0)
    ax.text(1.0, 0.78, 'DSL', color='#6a4c93', fontsize=8)
    ax.text(0.35, 0.10, 'S', fontsize=9, color='#1d3557')
    ax.text(1.75, 0.10, 'R', fontsize=9, color='#d1495b')
    ax.text(0.9, 1.60, 'l_p ~ 3.47 (alpha-1.55)^1.5', fontsize=7.5)
    ax.text(0.9, 1.40, 'l_R ~ (alpha Re)^-0.5', fontsize=7.5)
    ax.text(1.0, -0.22, 'r_re=%.4f m  C_PM=%.4f' % (r_re, cp),
            fontsize=8.5, color='#8A2B2B', ha='center')
    ax.set_xlim(0, 2.1); ax.set_ylim(-0.35, 1.9)
    ax.set_aspect('equal'); ax.axis('off'); ax.set_title(name, fontsize=11)


def hit(ax, name, r_re, touch):
    ax.plot([0.1, 2.0], [0.0, 0.0], color='#333333', lw=1.4)
    ax.plot([0.1, 2.0], [R_PAY, R_PAY], color='#00A5C4', lw=1.5, ls='--')
    payload(ax)
    if r_re < R_PAY:
        ax.fill_between([X0, X1], r_re, R_PAY, color='#e76f51', alpha=0.45,
                        hatch='///', edgecolor='#c0392b', lw=0.5, zorder=6)
        ax.text(CX, (r_re + R_PAY) / 2, '%.2f%% touch' % touch, fontsize=9,
                ha='center', va='center', color='#8A2B2B', zorder=8,
                bbox=dict(facecolor='white', edgecolor='#e76f51', alpha=0.95))
    else:
        ax.text(CX, 0.42, 'no payload touch', fontsize=9,
                ha='center', color='#008A9E')
    ax.plot([0.1, 2.0], [r_re, r_re], color='#e76f51', lw=1.6, ls=':',
            zorder=7)
    ax.text(2.02, 0.46, 'r_pay=0.275 m', color='#008A9E',
            fontsize=8, ha='right', va='top')
    ax.text(2.02, 0.39, 'r_re=%.4f m' % r_re, color='#8A2B2B',
            fontsize=8, ha='right', va='top')
    ax.set_xlim(0, 2.1); ax.set_ylim(-0.1, 0.52)
    ax.set_aspect('auto'); ax.axis('off'); ax.set_title(name, fontsize=11)


def thermal(ax, tree, dump, unique, name):
    d = load_grid_dump_unique(str(tree / dump)) if unique else load_grid_dump(str(tree / dump))
    mask = cell_mask(d)
    _imshow_panel(ax, d, d['temp'], name, 'temperature [K]',
                  cmap='inferno', mask=mask)
    _stats_note(ax, d, mask, 2200)
    pts = read_surf(str(tree / 'HIAD_custom.surf'))[:77]
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color='#c0392b', lw=1.6)
    payload(ax)
    ax.set_xlim(-0.3, 3.0); ax.set_ylim(0.0, 2.4)


def main() -> int:
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.4), dpi=200)
    for ax, d in zip(axes, D):
        expansion(ax, d[0], d[5], d[6])
    fig.suptitle('Expansion angle, analytic Prandtl-Meyer', fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(HERE / 'goal_expansion_three_way.png', dpi=DPI, facecolor='white')
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.4), dpi=200)
    for ax, d in zip(axes, D):
        recirculation(ax, d[0], d[7], d[9], d[5], d[6])
    fig.suptitle('Recirculation model, low-fidelity', fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(HERE / 'goal_recirculation_three_way.png', dpi=DPI, facecolor='white')
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.0), dpi=200)
    for ax, d in zip(axes, D):
        hit(ax, d[0], d[7], d[8])
    fig.suptitle('Payload hit by recirculation', fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(HERE / 'goal_hit_three_way.png', dpi=DPI, facecolor='white')
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(14.0, 4.4), dpi=200)
    for ax, d in zip(axes, D):
        thermal(ax, d[1], d[2], d[4], d[0])
    _apply_typography(fig)
    fig.suptitle('Thermal contours, three designs at step 2200', fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(HERE / 'goal_thermal_three_way.png', dpi=DPI, facecolor='white')
    plt.close(fig)
    print('wrote four goal plots')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
