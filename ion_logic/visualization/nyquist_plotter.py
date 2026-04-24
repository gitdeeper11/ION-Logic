"""Nyquist plot visualization for EIS data."""

import matplotlib.pyplot as plt
import numpy as np
from typing import List, Optional, Tuple
import os

from ion_logic.eis.eis_parser import EISPoint, EISSpectrum


class NyquistPlotter:
    """Generate Nyquist plots from EIS data."""

    def __init__(self, figsize: Tuple[int, int] = (8, 6), dpi: int = 100):
        self.figsize = figsize
        self.dpi = dpi

    def plot(
        self,
        spectrum: EISSpectrum,
        title: Optional[str] = None,
        save_path: Optional[str] = None,
        show: bool = False,
    ) -> plt.Figure:
        """Generate Nyquist plot (-Z_imag vs Z_real)."""
        fig, ax = plt.subplots(figsize=self.figsize, dpi=self.dpi)

        # Extract data
        z_real = [p.Z_real for p in spectrum.points]
        z_imag = [abs(p.Z_imag) for p in spectrum.points]

        # Plot
        ax.plot(z_real, z_imag, 'o-', color='#0066cc', linewidth=2, markersize=6)
        ax.set_xlabel('Z_real (Ohm)', fontsize=12)
        ax.set_ylabel('-Z_imag (Ohm)', fontsize=12)

        # Set title
        if title:
            ax.set_title(title, fontsize=14)
        else:
            ax.set_title(f"Nyquist Plot - {spectrum.platform_id}", fontsize=14)

        ax.grid(True, alpha=0.3)
        ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
        ax.set_aspect('equal', adjustable='box')

        # Add annotation for high frequency point
        high_freq = min(spectrum.points, key=lambda p: p.frequency)
        ax.annotate(
            f'High freq\n{high_freq.frequency:.0f} Hz',
            xy=(high_freq.Z_real, abs(high_freq.Z_imag)),
            xytext=(10, 10),
            textcoords='offset points',
            fontsize=8,
        )

        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
            print(f"Plot saved to: {save_path}")

        if show:
            plt.show()

        return fig

    def plot_with_lfi(
        self,
        spectrum: EISSpectrum,
        lfi_value: float,
        lfi_status: str,
        save_path: Optional[str] = None,
    ) -> plt.Figure:
        """Generate Nyquist plot with LFI annotation."""
        fig, ax = plt.subplots(figsize=self.figsize, dpi=self.dpi)

        z_real = [p.Z_real for p in spectrum.points]
        z_imag = [abs(p.Z_imag) for p in spectrum.points]

        # Color based on LFI status
        if lfi_status == "EXCELLENT":
            color = '#00cc44'
        elif lfi_status == "GOOD":
            color = '#88cc00'
        elif lfi_status == "MODERATE":
            color = '#ffaa00'
        elif lfi_status == "CRITICAL":
            color = '#ff4400'
        else:
            color = '#cc0000'

        ax.plot(z_real, z_imag, 'o-', color=color, linewidth=2, markersize=6)
        ax.set_xlabel('Z_real (Ohm)', fontsize=12)
        ax.set_ylabel('-Z_imag (Ohm)', fontsize=12)
        ax.set_title(f"Nyquist Plot - LFI = {lfi_value:.4f} [{lfi_status}]", fontsize=14)
        ax.grid(True, alpha=0.3)
        ax.set_aspect('equal', adjustable='box')

        # Add text box with LFI info
        props = dict(boxstyle='round', facecolor=color, alpha=0.3)
        ax.text(
            0.05, 0.95, f"LFI: {lfi_value:.4f}\nStatus: {lfi_status}",
            transform=ax.transAxes, fontsize=10,
            verticalalignment='top', bbox=props
        )

        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
            print(f"Plot saved to: {save_path}")

        return fig
