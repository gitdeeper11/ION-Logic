"""Ion Concentration Fractal Dimension (ICFD) - Fractal topology.

Equation: ICFD = D_f · ln(N_ε) / ln(1/ε)

D_f = 1.0: linear — near failure | D_f = 1.5-1.71: normal intact | D_f > 1.71: optimal
Weight in LFI: 10%
"""

import math
from dataclasses import dataclass
from typing import List


@dataclass
class ICFDResult:
    """ICFD computation result."""
    value: float  # D_f (fractal dimension)
    normalized: float
    status: str
    box_count: int
    box_size: float


class ICFDDescriptor:
    """Ion Concentration Fractal Dimension using box-counting method."""

    THRESHOLDS = {
        "EXCELLENT": (1.90, float("inf")),
        "GOOD": (1.77, 1.90),
        "MODERATE": (1.59, 1.77),
        "CRITICAL": (1.40, 1.59),
        "COLLAPSE": (-float("inf"), 1.40),
    }

    def compute_from_array(self, concentration_field: List[List[float]], epsilon: float = 1.0) -> ICFDResult:
        """Compute fractal dimension from 2D concentration field array.

        Uses box-counting method: D_f = log(N_ε) / log(1/ε)

        Args:
            concentration_field: 2D list of concentration values
            epsilon: box size

        Returns:
            ICFDResult
        """
        n = len(concentration_field)
        if n == 0:
            return self.compute_fractal_dimension(1.7)  # default normal

        # Simplified box-counting for demonstration
        # Count non-zero boxes
        box_count = 0
        step = max(1, int(n * epsilon))

        for i in range(0, n, step):
            for j in range(0, n, step):
                if i < n and j < n and concentration_field[i][j] > 0:
                    box_count += 1

        if box_count > 0 and epsilon > 0:
            d_f = math.log(box_count) / math.log(1.0 / epsilon)
        else:
            d_f = 1.7  # default normal value

        return self.compute_fractal_dimension(d_f)

    def compute_fractal_dimension(self, d_f: float) -> ICFDResult:
        """Compute ICFD from fractal dimension value.

        Args:
            d_f: Fractal dimension (D_f)

        Returns:
            ICFDResult with normalized value and status
        """
        # Normalize: map [1.40, 1.90] to [0, 1]
        if d_f >= 1.90:
            normalized = 1.0
        elif d_f <= 1.40:
            normalized = 0.0
        else:
            normalized = (d_f - 1.40) / (1.90 - 1.40)

        normalized = max(0.0, min(1.0, normalized))

        status = self._get_status(d_f)

        return ICFDResult(
            value=d_f,
            normalized=normalized,
            status=status,
            box_count=0,
            box_size=0,
        )

    def _get_status(self, value: float) -> str:
        """Get status based on fractal dimension value."""
        for status, (low, high) in self.THRESHOLDS.items():
            if low <= value < high:
                return status
        if value >= 1.90:
            return "EXCELLENT"
        return "COLLAPSE"
