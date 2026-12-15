"""Load a SPARTA grid dump with duplicate cell IDs removed.

``stellarorion_program_proc/results/00_reference/grid.2200.out`` has one cell
(ID 9096) written twice, the second copy with zero particles.  The shared
renderer's ``load_grid_dump`` does not deduplicate, which would report 19322
rows instead of the 19321 unique production cells.  This loader keeps the
first populated row for each ID.
"""

from __future__ import annotations

import numpy as np


def load_grid_dump_unique(path: str) -> dict[str, np.ndarray] | None:
    """Parse 11-token CELLS rows, keeping one populated row per cell ID."""
    rows: dict[int, list[float]] = {}
    in_cells = False
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("ITEM:"):
                in_cells = "ITEM: CELLS" in line
                continue
            if not in_cells:
                continue
            parts = line.split()
            if len(parts) != 11:
                continue
            try:
                vals = [float(x) for x in parts]
            except ValueError:
                continue
            cid = int(vals[0])
            prev = rows.get(cid)
            if prev is None or (vals[5] > 0 and (prev[5] <= 0 or
                                                 vals[10] > prev[10])):
                rows[cid] = vals
    if not rows:
        return None
    a = np.asarray(list(rows.values()), dtype=float)
    return {
        "xlo": a[:, 1], "ylo": a[:, 2], "xhi": a[:, 3], "yhi": a[:, 4],
        "n": a[:, 5], "u": a[:, 6], "v": a[:, 7], "w": a[:, 8],
        "temp": a[:, 9], "nrho": a[:, 10],
    }
