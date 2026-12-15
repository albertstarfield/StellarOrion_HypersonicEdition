#!/usr/bin/env python3
"""Render the scalloped heat-flux cross-section from a repaired VTU.

The archived validation_scalloped/paraview/surf_2200.vtu has malformed
connectivity: adjacent integer indices are concatenated without a separator,
so connectivity has 11856 tokens while offsets require 14592. The point set
is byte-for-byte identical to 00_reference/paraview/surf_2200.vtu, whose
connectivity is valid. This script repairs the cell connectivity from that
reference file (without changing any point or CellData value) and renders the
meridional heat-flux cross-section from the repaired data.

Run with stellarorion_program_proc/venv_validation/bin/python3.
"""
from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np

ROOT = Path("/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition")
RESULTS = ROOT / "stellarorion_program_proc" / "results"
HERE = ROOT / "ProgressReport" / "CurrentThesisFinalReport" / "figures"
SCAL = RESULTS / "validation_scalloped" / "paraview" / "surf_2200.vtu"
REF = RESULTS / "00_reference" / "paraview" / "surf_2200.vtu"
OUT = HERE / "scalloped_heatflux_cross_section_repaired.png"
REPAIRED = HERE / "surf_2200_scalloped_repaired.vtu"


def data_array(piece, section: str, name: str):
    for da in piece.find(section).findall("DataArray"):
        if da.get("Name") == name:
            return da
    raise ValueError(f"{name} not found in {section}")


def repair_vtu() -> None:
    tree = ET.parse(SCAL)
    piece = tree.getroot().find(".//Piece")
    ref_piece = ET.parse(REF).getroot().find(".//Piece")
    ref_conn = data_array(ref_piece, "Cells", "connectivity")
    conn = data_array(piece, "Cells", "connectivity")
    conn.text = " ".join(str(int(v)) for v in ref_conn.text.split())
    offsets = data_array(piece, "Cells", "offsets")
    assert len(conn.text.split()) == int(offsets.text.split()[-1])
    tree.write(REPAIRED, encoding="utf-8", xml_declaration=True)
    print(f"wrote {REPAIRED.name}: {len(conn.text.split())} connectivity tokens")


def main() -> int:
    repair_vtu()
    piece = ET.parse(REPAIRED).getroot().find(".//Piece")
    for da in piece.find("Points").findall("DataArray"):
        points = np.array([float(v) for v in da.text.split()]).reshape(-1, 3)
        break
    heat = np.array([float(v)
                     for v in data_array(piece, "CellData", "HeatFlux_Wm2").text.split()])
    conn = np.array([int(v)
                     for v in data_array(piece, "Cells", "connectivity").text.split()])
    offsets = np.array([int(v)
                        for v in data_array(piece, "Cells", "offsets").text.split()])
    xs, ys, qs, angs = [], [], [], []
    prev = 0
    for ci, end in enumerate(offsets):
        idx = conn[prev:end]
        prev = end
        c = points[idx].mean(axis=0)
        xs.append(c[0])
        ys.append(float(np.hypot(c[1], c[2])))
        qs.append(float(heat[ci]) / 1.0e4)
        angs.append(float(np.arctan2(c[2], c[1]) % (2 * np.pi)))
    xs = np.array(xs); ys = np.array(ys); qs = np.array(qs); angs = np.array(angs)
    # One meridian, chosen to contain the maximum cell.
    a0 = angs[int(np.argmax(qs))]
    mask = np.abs(((angs - a0 + np.pi) % (2 * np.pi)) - np.pi) < 1e-3
    fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=200)
    sc = ax.scatter(xs[mask], ys[mask], c=qs[mask], cmap="inferno", s=42,
                    vmin=0.0, edgecolors="#222222", linewidths=0.35)
    ax.set_xlabel("axial x [m]")
    ax.set_ylabel("radial r [m]")
    ax.set_aspect("auto")
    ax.set_xlim(-0.1, 1.4)
    ax.set_ylim(-0.05, 2.0)
    fig.colorbar(sc, ax=ax, label="heat flux [W/cm$^2$]")
    ax.set_title("Scalloped HIAD heat flux, meridional slice, step 2200")
    fig.tight_layout()
    fig.savefig(OUT, dpi=200, facecolor="white")
    plt.close(fig)
    print(f"wrote {OUT.name}: {int(mask.sum())} cells on meridian, "
          f"q_max={qs[mask].max():.2f} W/cm^2")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
