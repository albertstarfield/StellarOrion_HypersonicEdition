#!/usr/bin/env python3
"""Graphic-heavy canvas: analytical recirculation models for low fidelity.

Four published low-fidelity models of separated/reattaching flow are drawn with
their defining equations. The bottom strip shows that the exp() reattachment
proxy currently used in the thesis is NOT derived from any of them.

Sources:
  Gai, Prakash & Khraibut, EUCASS 2019-1015 (Chapman recompression, Burggraf scaling)
  Dillmann/University of Calgary thesis (Crocco-Lees, Reeves-Lees, force balance eq 5.1)
  Chapman, Kuehn & Larson (1958) free-interaction theory
Run with venv_validation/bin/python3.
"""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import (Arc, Circle, FancyArrowPatch, FancyBboxPatch,  # noqa: E402
                                Polygon)

HERE = Path(__file__).resolve().parent
plt.rcParams['font.family'] = 'DejaVu Sans'
INK = '#1d3557'
BLUE = '#dbeafe'
ORANGE = '#fde8cd'
GREEN = '#e2f0d9'
RED = '#8A2B2B'


def card(ax, x, y, w, h, title, eq, sub, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle='round,pad=0.02,rounding_size=0.07',
                                facecolor=color, edgecolor=INK, lw=1.2))
    ax.text(x + w / 2, y + h - 0.22, title, ha='center', va='top',
            fontsize=10.3, weight='bold', color=INK)
    ax.text(x + w / 2, y + h - 0.70, eq, ha='center', va='top',
            fontsize=11.2, color='#1a1a1a', weight='bold')
    ax.text(x + w / 2, y + 0.25, sub, ha='center', va='bottom',
            fontsize=8.3, color='#333333')


def main() -> int:
    fig = plt.figure(figsize=(20, 12), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 12)
    ax.axis('off')
    ax.text(10, 11.62, 'Low-fidelity recirculation: published theory vs the current screening proxy',
            ha='center', fontsize=15.5, weight='bold', color=INK)

    # ---- big separation / reattachment diagram ---------------------------
    ax.add_patch(FancyBboxPatch((0.30, 2.45), 9.5, 8.4,
                                boxstyle='round,pad=0.02,rounding_size=0.08',
                                facecolor='#f8fbff', edgecolor=INK, lw=1.3))
    ax.text(5.05, 10.55, 'Separation bubble and reattachment (large-scale laminar separated flow)',
            ha='center', fontsize=10.6, weight='bold', color=INK)
    # wall and bubble
    ax.plot([0.8, 9.3], [3.1, 3.1], color='#333333', lw=2.2)
    ax.fill([1.9, 2.7, 4.6, 6.7, 7.8, 7.8, 1.9],
            [3.1, 4.4, 4.75, 4.15, 3.1, 3.1, 3.1],
            color='#e76f51', alpha=0.20, hatch='///', edgecolor='#c0392b', lw=0.5)
    ax.annotate('', xy=(4.5, 4.55), xytext=(3.2, 4.7),
                arrowprops=dict(arrowstyle='->', color='#c0392b', lw=1.8,
                                connectionstyle='arc3,rad=-0.35'))
    ax.text(4.0, 5.05, 'recirculation', color=RED, fontsize=9)
    # shear layer
    ax.plot([1.9, 2.7, 4.6, 6.7, 7.8],
            [3.1, 4.4, 4.75, 4.15, 3.1], color='#6a4c93', lw=2.2)
    ax.text(4.9, 5.05, 'dividing streamline (DSL)', color='#6a4c93', fontsize=8.8)
    # separation and reattachment points
    ax.add_patch(Circle((1.9, 3.1), 0.10, color='#1d3557', zorder=5))
    ax.add_patch(Circle((7.8, 3.1), 0.10, color='#d1495b', zorder=5))
    ax.text(1.9, 2.78, 'S: separation', ha='center', fontsize=8.5, color=INK)
    ax.text(7.8, 2.78, 'R: reattachment', ha='center', fontsize=8.5, color='#d1495b')
    # recompression shock and triple point
    ax.plot([7.8, 8.75], [3.1, 6.4], color='#e9c46a', lw=2.0)
    ax.text(8.55, 5.9, 'reattachment shock', fontsize=8.5, color='#9a7b1f',
            rotation=73, ha='left')
    ax.add_patch(Circle((7.3, 4.35), 0.09, color='#e9c46a', zorder=5))
    ax.text(7.0, 4.62, 'triple point', fontsize=8.2, color='#9a7b1f')
    # external flow arrow and ramp angle
    ax.add_patch(FancyArrowPatch((0.95, 6.0), (2.6, 5.25),
                                 arrowstyle='->', mutation_scale=13,
                                 lw=1.8, color='#457b9d'))
    ax.text(1.0, 6.25, 'M_inf, cf', fontsize=8.8, color='#457b9d')
    ax.plot([0.8, 1.9], [3.1, 4.0], color='#333333', lw=1.6)
    ax.text(1.15, 3.75, 'alpha', fontsize=8.4, color='#333333')
    # plateau and length marks
    ax.plot([2.7, 6.7], [4.75, 4.75], color='#7f8c8d', lw=1.0, ls='--')
    ax.text(4.7, 4.9, 'plateau pressure', fontsize=8.5, color='#7f8c8d', ha='center')
    ax.annotate('', xy=(1.9, 2.55), xytext=(7.8, 2.55),
                arrowprops=dict(arrowstyle='<->', lw=1.2, color=INK))
    ax.text(4.85, 2.28, 'separation / wake length L_w, base height h',
            fontsize=8.6, color=INK, ha='center')
    ax.text(5.05, 2.75,
            'Reattachment is viscous at low Re; inviscid (Chapman) at large separation.',
            fontsize=8.4, color='#555555', ha='center')

    # ---- four model cards -------------------------------------------------
    cx, cw, ch = 10.1, 9.55, 1.92
    card(ax, cx, 9.02, cw, ch, 'A  Chapman isentropic recompression (1950)',
         'u*_d = 0.587  (constant along DSL)',
         'High Re, moderate Mach; dividing-streamline velocity ratio.', BLUE)
    card(ax, cx, 6.90, cw, ch, 'B  Burggraf large-separation asymptotics (1966)',
         'l_p ~ 3.47 (alpha - 1.55)^(3/2)   l_R ~ (alpha Re)^(-1/2)',
         'Plateau length independent of wall temperature; EUCASS 2019.', BLUE)
    card(ax, cx, 4.78, cw, ch, 'C  Crocco-Lees (1952) / Reeves-Lees (1965)',
         'Integral continuity + momentum + entrainment; PM function; critical point',
         'Viscous-inviscid near-wake closure, no Navier-Stokes solve.', BLUE)
    card(ax, cx, 2.66, cw, ch, 'D  Control-volume force balance (thesis eq. 5.1)',
         'L_w / h = (p_DSL - p_Base) / tau_DSL',
         'No net mass flux in the bubble: pressure and shear balance.', BLUE)

    # ---- bottom strip: the current proxy is not from these ----------------
    ax.add_patch(FancyBboxPatch((0.30, 0.25), 19.35, 1.95,
                                boxstyle='round,pad=0.02,rounding_size=0.07',
                                facecolor=ORANGE, edgecolor=RED, lw=1.4))
    ax.text(10, 1.92, 'Current code proxy (NOT derived from A, B, C or D)',
            ha='center', fontsize=10.6, weight='bold', color=RED)
    ax.text(10, 1.30, 'r_re = X1 exp(-k nu_total),  k = 2.5',
            ha='center', fontsize=12.2, color='#1a1a1a', weight='bold')
    ax.text(10, 0.70,
            'No conservation law, no Reynolds number, no cf, no pressure or shear. It is a fitted screen gain, not a recirculation theory.',
            ha='center', fontsize=8.7, color='#333333')

    fig.savefig(HERE / 'recirculation_theory_canvas.png', dpi=200,
                facecolor='white')
    plt.close(fig)
    print('wrote recirculation_theory_canvas.png')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
