"""Lightweight EIS visualization using Plotly (ASCII fallback)."""

import json
from typing import Optional, Tuple

from ion_logic.eis.eis_parser import EISSpectrum


class LightPlotter:
    """Generate EIS plots using Plotly or ASCII."""

    def __init__(self, use_plotly: bool = True):
        self.use_plotly = use_plotly

    def plot_to_html(
        self,
        spectrum: EISSpectrum,
        lfi_value: float,
        lfi_status: str,
        save_path: str,
    ) -> bool:
        """Generate interactive HTML plot using Plotly."""
        if not self.use_plotly:
            return self._plot_ascii(spectrum, lfi_value, lfi_status, save_path)

        try:
            import plotly.graph_objects as go

            z_real = [p.Z_real for p in spectrum.points]
            z_imag = [-p.Z_imag for p in spectrum.points]

            # Color based on LFI
            colors = {
                "EXCELLENT": "#00cc44",
                "GOOD": "#88cc00",
                "MODERATE": "#ffaa00",
                "CRITICAL": "#ff4400",
                "COLLAPSE": "#cc0000",
            }
            color = colors.get(lfi_status, "#0066cc")

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=z_real, y=z_imag,
                mode='lines+markers',
                name='EIS Data',
                line=dict(color=color, width=2),
                marker=dict(size=6, color=color)
            ))

            fig.update_layout(
                title=f"Nyquist Plot - LFI = {lfi_value:.4f} [{lfi_status}]",
                xaxis_title="Z_real (Ohm)",
                yaxis_title="-Z_imag (Ohm)",
                template="plotly_dark",
                width=700,
                height=500,
            )

            fig.write_html(save_path)
            return True

        except ImportError:
            return self._plot_ascii(spectrum, lfi_value, lfi_status, save_path)

    def _plot_ascii(
        self,
        spectrum: EISSpectrum,
        lfi_value: float,
        lfi_status: str,
        save_path: str,
    ) -> bool:
        """Generate ASCII art plot for terminal display."""
        z_real = [p.Z_real for p in spectrum.points]
        z_imag = [abs(p.Z_imag) for p in spectrum.points]

        # Normalize for ASCII
        max_real = max(z_real)
        max_imag = max(z_imag)
        width = 50
        height = 20

        plot = []
        plot.append("=" * 70)
        plot.append(f"Nyquist Plot (ASCII) - LFI: {lfi_value:.4f} [{lfi_status}]")
        plot.append("=" * 70)

        # Simple ASCII grid
        for i in range(height, -1, -1):
            y_val = (i / height) * max_imag
            line = ""
            for j in range(width + 1):
                x_val = (j / width) * max_real
                # Check if any point is near this coordinate
                found = False
                for k, (x, y) in enumerate(zip(z_real, z_imag)):
                    if abs(x - x_val) < max_real / width and abs(y - y_val) < max_imag / height:
                        found = True
                        break
                line += "•" if found else " "
            plot.append(line)

        plot.append("-" * 70)
        plot.append(f"X: Z_real (0 to {max_real:.1f} Ohm)")
        plot.append(f"Y: -Z_imag (0 to {max_imag:.1f} Ohm)")

        with open(save_path, 'w') as f:
            f.write("\n".join(plot))

        return True
