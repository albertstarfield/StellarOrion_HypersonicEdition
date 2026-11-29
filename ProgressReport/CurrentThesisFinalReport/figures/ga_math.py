"""Pure arithmetic helpers for the genetic-algorithm figure renderer."""

from itertools import pairwise
import math


def cumulative_min(values: list[float]) -> list[float]:
    """Return the running minimum while preserving the input length.

    pre: all(math.isfinite(value) for value in values)
    post: len(__return__) == len(values)
    post: all(__return__[i] <= __return__[i - 1] + 1e-12
              for i in range(1, len(__return__)))
    """
    assert all(math.isfinite(value) for value in values)
    result: list[float] = []
    for value in values:
        result.append(value if not result else min(result[-1], value))
    assert len(result) == len(values)
    assert all(b <= a + 1e-12 for a, b in pairwise(result))
    return result
