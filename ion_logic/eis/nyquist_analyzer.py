"""Nyquist plot analyzer for extracting transport parameters."""

import math
from dataclasses import dataclass
from typing import List, Optional, Tuple

from ion_logic.eis.eis_parser import EISPoint, EISSpectrum


@dataclass
class NyquistParameters:
    """Parameters extracted from Nyquist plot."""
    solution_resistance: float  # Rs (Ohms)
    charge_transfer_resistance: float  # Rct (Ohms)
    warburg_coefficient: float  # σ (Ohms/s^(1/2))
    double_layer_capacitance: float  # Cdl (F)
    characteristic_frequency: float  # Hz
    coherence_length: float  # Ionic coherence (0-1)


class NyquistAnalyzer:
    """Extract transport parameters from Nyquist plots."""

    def analyze(self, spectrum: EISSpectrum) -> NyquistParameters:
        """Extract all parameters from EIS spectrum."""
        points = spectrum.points
        if not points or len(points) < 3:
            return NyquistParameters(10.0, 50.0, 5.0, 1e-6, 100.0, 0.5)

        # Sort by frequency (high to low)
        points_sorted = sorted(points, key=lambda p: p.frequency, reverse=True)

        # 1. Solution resistance (Rs) - highest frequency intercept
        high_freq_points = points_sorted[:min(3, len(points_sorted))]
        Rs = sum(p.Z_real for p in high_freq_points) / len(high_freq_points)

        # 2. Find semicircle - look for maximum -Z_imag (positive values)
        # Convert Z_imag to absolute for finding maximum
        imag_values = [abs(p.Z_imag) for p in points]
        max_imag_idx = imag_values.index(max(imag_values)) if imag_values else 0
        max_imag_point = points[max_imag_idx]
        
        # Calculate Rct from semicircle diameter
        # If Z_imag is negative (capacitive), the diameter is at the peak
        Rct = (max_imag_point.Z_real - Rs) * 2 if max_imag_point.Z_real > Rs else 50.0
        if Rct <= 0:
            Rct = 50.0
        
        char_freq = max_imag_point.frequency

        # 3. Estimate Cdl from characteristic frequency: f = 1/(2π Rct Cdl)
        if Rct > 0 and char_freq > 0:
            Cdl = 1.0 / (2 * math.pi * Rct * char_freq)
        else:
            Cdl = 1e-6
        Cdl = min(1e-3, max(1e-9, Cdl))

        # 4. Estimate Warburg coefficient from low frequency region (f < 10 Hz)
        low_freq_points = [p for p in points if p.frequency < 10]
        warburg = 0.0
        if len(low_freq_points) > 1:
            # Warburg: Z_imag ≈ Z_real - Rs at low frequencies
            diffs = [abs(abs(p.Z_imag) - (p.Z_real - Rs)) for p in low_freq_points if p.Z_real > Rs]
            warburg = sum(diffs) / len(diffs) if diffs else 5.0
        else:
            warburg = 5.0
        warburg = min(20.0, max(0.1, warburg))

        # 5. Ionic coherence length
        # High coherence = small Rs, moderate Rct, low Warburg
        if Rs > 0:
            coherence = min(1.0, Rct / (Rs * 20))
            coherence = max(0.1, coherence)
        else:
            coherence = 0.5

        return NyquistParameters(Rs, Rct, warburg, Cdl, char_freq, coherence)
