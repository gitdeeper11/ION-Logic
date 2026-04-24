"""LFI monitoring dashboard visualization."""

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class DashboardData:
    """Data for dashboard visualization."""
    lfi_value: float
    status: str
    descriptors: Dict[str, float]
    history: List[float]
    alert_level: str


class LFIDashboard:
    """Generate dashboard data for LFI monitoring."""

    def __init__(self):
        self.history: List[float] = []

    def update(self, lfi: float) -> None:
        """Update LFI history."""
        self.history.append(lfi)
        if len(self.history) > 100:
            self.history.pop(0)

    def get_data(
        self,
        lfi: float,
        status: str,
        descriptors: Dict[str, float],
    ) -> DashboardData:
        """Get dashboard data for current state."""
        self.update(lfi)

        # Determine alert level
        if lfi >= 0.78:
            alert = "COLLAPSE"
        elif lfi >= 0.58:
            alert = "CRITICAL"
        elif lfi >= 0.38:
            alert = "WARNING"
        else:
            alert = "NORMAL"

        return DashboardData(
            lfi_value=lfi,
            status=status,
            descriptors=descriptors,
            history=self.history.copy(),
            alert_level=alert,
        )

    def format_ascii_dashboard(self, data: DashboardData) -> str:
        """Format dashboard as ASCII art for terminal display."""
        bar_length = 20
        lfi_bar = int(data.lfi_value * bar_length)

        dashboard = f"""
╔════════════════════════════════════════════════════════════╗
║                    ION-Logic Dashboard                     ║
╠════════════════════════════════════════════════════════════╣
║  LFI: {data.lfi_value:.4f} [{data.status}]                    ║
║  Alert: [{data.alert_level}]                                ║
╠════════════════════════════════════════════════════════════╣
║  LFI Bar: [{'█' * lfi_bar}{'░' * (bar_length - lfi_bar)}] {data.lfi_value:.1%} ║
╠════════════════════════════════════════════════════════════╣
║  Descriptors:                                              ║
║    NIFP: {data.descriptors.get('nifp', 0):.4f}   (26%)                    ║
║    DHCT: {data.descriptors.get('dhct', 0):.4f}   (22%)                    ║
║    RKT:  {data.descriptors.get('rkt', 0):.4f}   (20%)                    ║
║    MSC:  {data.descriptors.get('msc', 0):.4f}   (16%)                    ║
║    ICFD: {data.descriptors.get('icfd', 0):.4f}   (10%)                    ║
║    NTII: {data.descriptors.get('ntii', 0):.4f}   (6%)                     ║
╚════════════════════════════════════════════════════════════╝
"""
        return dashboard
