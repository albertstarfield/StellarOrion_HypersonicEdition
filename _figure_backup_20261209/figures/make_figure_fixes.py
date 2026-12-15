#!/usr/bin/env python3
"""Regenerate the seven flagged thesis figures as readable schematics.

Every diagram is illustrative and explicitly marked "not to scale"; no
numeric result is claimed from these drawings.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Arc, Ellipse, Polygon

plt.rcParams['font.family'] = 'Times New Roman'
OUT = os.path.dirname(os.path.abspath(__file__))
NOTE = "Illustrative schematic; not to scale. No numeric result is claimed from this drawing."


def base(title, size=(10, 4.2)):
    fig, ax = plt.subplots(figsize=size, dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title(title, fontsize=14, fontweight="bold", pad=8)
    return fig, ax


def finish(fig, ax, name):
    ax.text(5, 0.18, NOTE, ha="center", fontsize=8, color="#555")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight", facecolor="white")
    plt.close(fig)


def box(ax, x, y, w, h, label, text, fc="#e9f2f3", ec="#264653"):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.05",
                       linewidth=1.4, edgecolor=ec, facecolor=fc)
    ax.add_patch(p)
    ax.text(x + w/2, y + h*0.68, label, ha="center", fontsize=10.5, fontweight="bold")
    ax.text(x + w/2, y + h*0.32, text, ha="center", fontsize=8.6)


def arrow(ax, x1, y1, x2, y2, color="#e76f51", text=None):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=12, lw=1.5, color=color))
    if text:
        ax.text((x1+x2)/2, (y1+y2)/2 + 0.12, text, ha="center", fontsize=8, color=color)


def aerothermo():
    fig, ax = base("Hypersonic aerothermodynamics: shock layer and boundary layer")
    # freestream
    ax.annotate("", xy=(1.2, 3.2), xytext=(1.2, 3.9),
                arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#1d3557"))
    ax.text(1.4, 3.55, "freestream  M∞ > 5", fontsize=9)
    # bow shock arc
    ax.add_patch(Arc((5, 2.2), 4.6, 3.0, theta1=20, theta2=160, lw=2.2, color="#e76f51"))
    ax.text(4.0, 3.55, "detached bow shock", fontsize=9, color="#e76f51")
    # shock layer band
    ax.add_patch(Arc((5, 2.2), 4.0, 2.5, theta1=20, theta2=160, lw=8, color="#f6c6a8", alpha=0.35))
    ax.text(5.0, 2.85, "hot shock layer", ha="center", fontsize=9)
    # wall
    ax.plot([3.5, 6.5], [1.25, 1.25], color="#264653", lw=5)
    ax.text(5.0, 0.95, "wall / TPS surface", ha="center", fontsize=9)
    # boundary layer
    ax.fill_between([3.6, 6.4], 1.28, 1.55, color="#bde0fe", alpha=0.75)
    ax.plot([3.6, 6.4], [1.55, 1.55], color="#457b9d", lw=1.5, ls="--")
    ax.text(6.55, 1.62, "boundary layer edge", fontsize=8, color="#457b9d")
    ax.text(4.6, 1.36, "boundary layer", fontsize=8, color="#1d3557")
    # heat flux arrows terminate at wall
    arrow(ax, 4.2, 2.1, 4.2, 1.28, "#a4161a", "q_c")
    arrow(ax, 5.5, 2.1, 5.5, 1.28, "#6a4c93", "q_R")
    ax.text(7.3, 2.5, "red arc = bow shock\nblue dashed = BL edge", fontsize=8)
    finish(fig, ax, "fig_aerothermodynamics_fixed.png")


def loftid():
    fig, ax = base("LOFTID mission altitude-time history (illustrative, through loss of signal)")
    t = [0, 100, 180, 350, 430, 580, 620, 670, 690, 700, 720]
    h = [0, 150, 180, 470, 448, 260, 195, 85, 50, 45, 25]
    ax.plot(t, h, color="#1d3557", lw=2)
    ax.set_xlabel("time (s)", fontsize=9)
    ax.set_ylabel("altitude (km)", fontsize=9)
    ax.grid(alpha=0.25)
    for x, y, lab in [(100,150,"separation"),(430,448,"inflation start"),
                      (620,195,"inflation complete"),(620,175,"ACS hold attitude"),
                      (670,85,"q = 25 Pa"),(690,50,"max heat rate"),
                      (700,45,"max dynamic pressure"),(720,25,"loss of signal")]:
        ax.plot(x, y, "o", color="#e76f51", ms=4)
        ax.annotate(lab, (x,y), xytext=(6,7), textcoords="offset points", fontsize=7.2)
    ax.annotate("Mach 0.7 (transonic)", (710,30), xytext=(-120,30),
                textcoords="offset points", arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=7.5)
    ax.set_xlim(0, 760)
    ax.set_ylim(0, 500)
    ax.legend(["trajectory (schematic)"], loc="upper right", fontsize=7.5)
    finish(fig, ax, "fig_loftid_fixed.png")


def recirc():
    fig, ax = base("Recirculation in a HIAD toroid valley (anchored schematic)")
    for cx in (3.2, 6.8):
        ax.add_patch(Circle((cx, 2.0), 0.85, fc="#dbeef3", ec="#264653", lw=2))
        ax.add_patch(Circle((cx, 2.0), 0.18, fc="white", ec="#457b9d", lw=1.2))
    ax.text(3.2, 1.0, "upstream toroid", ha="center", fontsize=8)
    ax.text(6.8, 1.0, "downstream toroid", ha="center", fontsize=8)
    ax.plot([3.9, 6.1], [1.35, 1.35], color="#264653", lw=3)
    ax.text(5.0, 1.05, "valley floor (backing layer)", ha="center", fontsize=8)
    # shear layer anchored at shoulders
    ax.plot([3.9, 4.3, 5.2, 6.1], [2.75, 3.0, 3.0, 2.75], color="#e76f51", lw=2, ls="--")
    ax.text(5.0, 3.2, "bridging shear layer", ha="center", fontsize=8.5, color="#e76f51")
    ax.annotate("", xy=(4.0, 2.75), xytext=(3.7, 2.7), arrowprops=dict(arrowstyle="->", lw=1))
    ax.annotate("", xy=(6.0, 2.75), xytext=(6.3, 2.7), arrowprops=dict(arrowstyle="->", lw=1))
    ax.text(3.2, 3.45, "separation", fontsize=8)
    ax.text(5.8, 3.45, "reattachment", fontsize=8)
    ax.add_patch(FancyArrowPatch((4.7,2.0),(4.7,2.45),connectionstyle="arc3,rad=-0.9",
                                 arrowstyle="-|>", lw=1.6, color="#1d3557"))
    ax.text(4.7, 1.65, "primary vortex", ha="center", fontsize=8, color="#1d3557")
    ax.add_patch(FancyArrowPatch((5.8,1.5),(5.9,1.8),connectionstyle="arc3,rad=0.9",
                                 arrowstyle="-|>", lw=1.4, color="#2a9d8f"))
    ax.text(6.0, 1.45, "corner eddy", fontsize=8, color="#2a9d8f")
    ax.annotate("", xy=(2.0,3.0), xytext=(0.6,3.0), arrowprops=dict(arrowstyle="-|>", lw=1.5))
    ax.text(0.5, 3.2, "freestream (upstream)", fontsize=8)
    finish(fig, ax, "fig_recirculation_fixed.png")


def scalloped():
    fig, ax = base("Hypersonic flow over a scalloped HIAD wall (schematic)")
    xs = [i*0.25 for i in range(41)]
    ys = [2.0 + 0.35*__import__("math").sin(2*__import__("math").pi*x/2.5) for x in xs]
    ax.plot(xs, ys, color="#0077b6", lw=2.5, label="scalloped wall")
    ax.fill_between(xs, 0.6, ys, color="#cde7f0", alpha=0.7)
    ax.plot(xs, [3.4 + 0.15*__import__("math").sin(2*__import__("math").pi*x/2.5) for x in xs],
            color="#e76f51", lw=2, label="bow shock (schematic)")
    for y0 in (2.6, 2.9, 3.15):
        ax.plot(xs, [y0 + 0.08*__import__("math").sin(2*__import__("math").pi*x/2.5) for x in xs],
                color="#888", lw=0.7)
    ax.annotate("", xy=(9.8,3.75), xytext=(8.3,3.75), arrowprops=dict(arrowstyle="-|>", lw=1.5))
    ax.text(8.2, 3.9, "V∞ = 3378 m/s (peak-heating state)", fontsize=8)
    ax.text(0.1, 3.75, "Mach 10.29; illustrative", fontsize=8)
    ax.text(1.0, 1.4, "α = local heat-flux amplification factor\n(discussed in text; no value shown)", fontsize=8)
    ax.add_patch(Circle((5.0,1.7),0.22,fc="none",ec="#2a9d8f",lw=1.5))
    ax.text(5.3,1.5,"recirculation", fontsize=8, color="#2a9d8f")
    ax.legend(loc="upper left", fontsize=7.5)
    finish(fig, ax, "fig_scalloped_wall_fixed.png")


def sbli():
    fig, ax = base("Shock-wave / boundary-layer interaction with vortex control (schematic)")
    ax.plot([0.5,9.5],[1.5,1.5], color="#264653", lw=4)
    ax.text(0.6,1.15,"wall", fontsize=9)
    ax.plot([0.5,9.5],[1.9,1.9], color="#457b9d", lw=1.4, ls="--")
    ax.text(7.5,2.0,"boundary layer edge", fontsize=8, color="#457b9d")
    # incident shock
    ax.plot([3.2,6.2],[3.6,1.6], color="#e76f51", lw=2)
    ax.text(3.3,3.75,"incident shock", fontsize=8.5, color="#e76f51")
    # separation bubble
    ax.add_patch(Ellipse((5.6,1.72),2.0,0.45,fc="#f6c6a8",ec="#a4161a",lw=1.2,alpha=0.6))
    ax.text(5.1,1.15,"separation bubble", fontsize=8, color="#a4161a")
    # shock foot
    ax.text(6.2,1.65,"shock foot", fontsize=8)
    # vortex generators
    for x in (2.1,2.6,3.1):
        ax.add_patch(Polygon([[x,1.5],[x+0.2,2.15],[x+0.35,1.5]],closed=True,
                             fc="#e9c46a",ec="#7f4f24",lw=1))
    ax.text(1.4,2.35,"vortex generators", fontsize=8, color="#7f4f24")
    for y,c in [(2.55,"#e9c46a"),(2.75,"#2a9d8f"),(2.95,"#457b9d")]:
        ax.plot([2.7,6.0],[y,y], color=c, lw=1.2)
    ax.text(6.3,2.75,"streamwise vortices", fontsize=8)
    ax.annotate("", xy=(9.4,3.5), xytext=(8.0,3.5), arrowprops=dict(arrowstyle="-|>", lw=1.5))
    ax.text(8.0,3.65,"flow", fontsize=8)
    ax.legend(handles=[plt.Line2D([0],[0],color="#e76f51",lw=2,label="incident shock"),
                       plt.Line2D([0],[0],color="#457b9d",lw=1.4,ls="--",label="boundary-layer edge"),
                       plt.Line2D([0],[0],color="#2a9d8f",lw=1.2,label="streamwise vortex")],
              loc="upper left", fontsize=7.5)
    finish(fig, ax, "fig_sbli_fixed.png")


def flowchart():
    """fig_flowchart_fixed.png is owned by make_standard_flowcharts.ch1_flowchart.

    This batch used to draw its own forked variant here (decision diamond with
    Yes/No branches and a reseed loop).  It now delegates so that running this
    script can never reintroduce a branch into the Chapter 1 figure: the
    operator instruction is a single linear chain with no fork.
    """
    from make_standard_flowcharts import ch1_flowchart
    ch1_flowchart()

def deployed():
    fig, ax = base("Deployed HIAD: labelled configuration schematic")
    ax.add_patch(Ellipse((5,2.2),6.8,2.6,fc="#f4e4d4",ec="#7f4f24",lw=2))
    for i,(x,y) in enumerate([(2.6,2.5),(4.0,3.0),(5.4,3.15),(6.8,3.0),(8.0,2.5)]):
        ax.add_patch(Circle((x,y),0.55,fc="#cde7f0",ec="#0077b6",lw=1.8))
        ax.text(x,y,f"T{i+1}",ha="center",va="center",fontsize=7)
    ax.add_patch(Polygon([[4.3,2.2],[5.7,2.2],[5.4,1.1],[4.6,1.1]],closed=True,
                         fc="#adb5bd",ec="#264653",lw=1.5))
    ax.text(5.0,1.6,"payload",ha="center",fontsize=8)
    ax.text(5.0,3.95,"six-torus inflatable stack with flexible TPS",ha="center",fontsize=9)
    ax.text(1.0,1.0,"nose",fontsize=8)
    ax.text(7.6,1.0,"aft stack",fontsize=8)
    finish(fig, ax, "fig_hiad_deployed_fixed.png")


if __name__ == "__main__":
    for f in (aerothermo, loftid, recirc, scalloped, sbli, flowchart, deployed):
        f()
    print("wrote 7 corrected schematic figures")
