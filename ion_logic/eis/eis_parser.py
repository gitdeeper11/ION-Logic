"""EIS spectrum parser for .mpt, .dta, .csv, and direct data."""

import csv
import json
import math
from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Dict, Any


@dataclass
class EISPoint:
    """Single EIS measurement point."""
    frequency: float  # Hz
    Z_real: float  # Ohms
    Z_imag: float  # Ohms (negative for capacitive)


@dataclass
class EISSpectrum:
    """Complete EIS spectrum with metadata."""
    points: List[EISPoint] = field(default_factory=list)
    platform_id: str = "unknown"
    temperature: float = 298.15  # K
    concentration: float = 1.0  # mol/L
    electrolyte: str = "LiPF6_EC_DMC"


class EISParser:
    """Parser for electrochemical impedance spectroscopy files."""

    def parse_mpt(self, filepath: str) -> EISSpectrum:
        """Parse Autolab .mpt file format."""
        points = []
        with open(filepath, 'r') as f:
            lines = [line for line in f if not line.startswith(('#', '/', '•'))]

        for line in lines:
            parts = line.strip().split('\t')
            if len(parts) >= 3:
                try:
                    freq = float(parts[0])
                    z_real = float(parts[1])
                    z_imag = -abs(float(parts[2]))
                    points.append(EISPoint(freq, z_real, z_imag))
                except ValueError:
                    continue

        return EISSpectrum(points=points)

    def parse_csv(self, filepath: str, freq_col: int = 0, real_col: int = 1, imag_col: int = 2) -> EISSpectrum:
        """Parse generic CSV file."""
        points = []
        with open(filepath, 'r') as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) > max(freq_col, real_col, imag_col):
                    try:
                        freq = float(row[freq_col])
                        z_real = float(row[real_col])
                        z_imag = -abs(float(row[imag_col]))
                        points.append(EISPoint(freq, z_real, z_imag))
                    except (ValueError, IndexError):
                        continue

        return EISSpectrum(points=points)

    def create_simulated(self, platform_id: str = "SIM-01", lfi: float = 0.5) -> EISSpectrum:
        """Create simulated EIS data for testing based on LFI value."""
        points = []
        # Frequency range: 0.01 Hz to 100 kHz (log scale)
        frequencies = [0.01, 0.1, 1, 10, 100, 1000, 10000, 100000]

        # Randles circuit parameters (adjusted for realistic Nyquist plot)
        Rs = 10.0  # Solution resistance (Ohms)
        # Rct increases with LFI (higher degradation = higher Rct)
        Rct = 30.0 + (lfi * 100.0)  # Range: 30-130 Ohms
        Cdl = 20e-6  # Double layer capacitance (F)
        # Warburg coefficient increases with LFI
        sigma = 2.0 + (lfi * 10.0)  # Range: 2-12

        for f in frequencies:
            omega = 2 * math.pi * f

            # Cdl impedance: Z_Cdl = -j/(ωCdl)
            Z_cdl_imag = -1.0 / (omega * Cdl)

            # Parallel Rct || Cdl
            # 1/Z_parallel = 1/Rct + 1/Z_Cdl
            # Z_parallel = (Rct * Z_Cdl) / (Rct + Z_Cdl)
            Z_cdl = complex(0, Z_cdl_imag)
            Z_parallel = (complex(Rct, 0) * Z_cdl) / (complex(Rct, 0) + Z_cdl)

            # Warburg: Z_W = sigma/√ω (1 - j)
            if omega > 0:
                sqrt_omega = math.sqrt(omega)
                Z_warburg = complex(sigma / sqrt_omega, -sigma / sqrt_omega)
            else:
                Z_warburg = complex(0, 0)

            # Total: Rs + Z_parallel + Z_warburg
            Z_total = complex(Rs, 0) + Z_parallel + Z_warburg

            points.append(EISPoint(f, Z_total.real, Z_total.imag))

        return EISSpectrum(
            points=points,
            platform_id=platform_id,
            temperature=298.15,
            concentration=1.0,
            electrolyte="LiPF6_EC_DMC",
        )
