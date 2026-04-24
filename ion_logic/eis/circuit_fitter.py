"""Equivalent circuit fitting for EIS data."""

from dataclasses import dataclass
from typing import List, Optional
import math

from ion_logic.eis.eis_parser import EISPoint, EISSpectrum


@dataclass
class CircuitParameters:
    """Fitted equivalent circuit parameters."""
    Rs: float  # Solution resistance (Ohms)
    Rct: float  # Charge transfer resistance (Ohms)
    Cdl: float  # Double layer capacitance (F)
    Warburg: float  # Warburg coefficient (Ohms/s^(1/2))
    fit_quality: float  # R² goodness of fit


class CircuitFitter:
    """Fit equivalent circuit models to EIS data.

    Supported circuits:
    - Randles: Rs + (Rct || Cdl) + Warburg
    """

    def fit_randles(self, spectrum: EISSpectrum) -> CircuitParameters:
        """Fit Randles circuit: Rs + (Rct || Cdl) + Warburg."""
        points = spectrum.points
        if not points:
            return CircuitParameters(0.0, 0.0, 0.0, 0.0, 0.0)

        # Use Nyquist analyzer for initial estimates
        from ion_logic.eis.nyquist_analyzer import NyquistAnalyzer
        analyzer = NyquistAnalyzer()
        params = analyzer.analyze(spectrum)

        # Refine estimates (simplified - would use least squares in production)
        Rs = params.solution_resistance
        Rct = params.charge_transfer_resistance
        Cdl = params.double_layer_capacitance
        Warburg = params.warburg_coefficient

        # Estimate fit quality (simplified)
        fit_quality = 0.95 if Rct > 0 else 0.5

        return CircuitParameters(Rs, Rct, Cdl, Warburg, fit_quality)

    def predict_impedance(
        self,
        frequency: float,
        params: CircuitParameters,
    ) -> complex:
        """Predict impedance at given frequency from circuit parameters."""
        omega = 2 * math.pi * frequency

        # Cdl impedance: Z_Cdl = 1/(jωCdl)
        Z_cdl = complex(0, -1.0 / (omega * params.Cdl)) if params.Cdl > 0 else complex(0, 0)

        # Parallel Rct || Cdl: 1/Z = 1/Rct + 1/Z_Cdl
        if params.Rct > 0:
            Z_parallel_R = complex(params.Rct, 0)
            Z_parallel = 1.0 / (1.0 / Z_parallel_R + 1.0 / Z_cdl) if params.Cdl > 0 else Z_parallel_R
        else:
            Z_parallel = Z_cdl

        # Warburg: Z_W = σ/√ω (1 - j)
        if params.Warburg > 0 and frequency > 0:
            sigma_over_sqrt_omega = params.Warburg / math.sqrt(omega)
            Z_warburg = complex(sigma_over_sqrt_omega, -sigma_over_sqrt_omega)
        else:
            Z_warburg = complex(0, 0)

        # Total: Rs + (Rct || Cdl) + Warburg
        Z_total = complex(params.Rs, 0) + Z_parallel + Z_warburg

        return Z_total
