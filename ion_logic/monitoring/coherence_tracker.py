"""Real-time ionic coherence tracking for electrochemical platforms."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional


@dataclass
class CoherenceRecord:
    """Single coherence measurement record."""
    timestamp: datetime
    lfi: float
    status: str
    descriptors: Dict[str, float]
    days_to_failure: int
    recommendation: str


@dataclass
class PlatformStatus:
    """Current status of a monitored platform."""
    platform_id: str
    current_lfi: float
    current_status: str
    history: List[CoherenceRecord]
    trend: str  # improving, stable, degrading
    alert_level: str


class CoherenceTracker:
    """Real-time ionic coherence tracker for multiple platforms."""

    def __init__(
        self,
        alert_threshold: float = 0.58,
        monitoring_interval_hours: int = 24,
    ):
        self.alert_threshold = alert_threshold
        self.monitoring_interval_hours = monitoring_interval_hours
        self.platforms: Dict[str, PlatformStatus] = {}

    def register_platform(self, platform_id: str) -> None:
        """Register a new platform for monitoring."""
        if platform_id not in self.platforms:
            self.platforms[platform_id] = PlatformStatus(
                platform_id=platform_id,
                current_lfi=0.0,
                current_status="UNKNOWN",
                history=[],
                trend="unknown",
                alert_level="INFO",
            )

    def update(
        self,
        platform_id: str,
        lfi: float,
        status: str,
        descriptors: Dict[str, float],
        days_to_failure: int,
        recommendation: str,
    ) -> CoherenceRecord:
        """Update platform with new measurement."""
        self.register_platform(platform_id)

        record = CoherenceRecord(
            timestamp=datetime.now(),
            lfi=lfi,
            status=status,
            descriptors=descriptors,
            days_to_failure=days_to_failure,
            recommendation=recommendation,
        )

        platform = self.platforms[platform_id]
        platform.history.append(record)
        platform.current_lfi = lfi
        platform.current_status = status

        # Update trend
        if len(platform.history) >= 3:
            recent = [r.lfi for r in platform.history[-3:]]
            if recent[-1] > recent[0] * 1.05:
                platform.trend = "improving"
            elif recent[-1] < recent[0] * 0.95:
                platform.trend = "degrading"
            else:
                platform.trend = "stable"

        # Update alert level
        if lfi >= 0.78:
            platform.alert_level = "COLLAPSE"
        elif lfi >= 0.58:
            platform.alert_level = "CRITICAL"
        elif lfi >= 0.38:
            platform.alert_level = "WARNING"
        else:
            platform.alert_level = "INFO"

        return record

    def get_platform_status(self, platform_id: str) -> Optional[PlatformStatus]:
        """Get current status of a platform."""
        return self.platforms.get(platform_id)

    def get_all_status(self) -> Dict[str, PlatformStatus]:
        """Get status of all monitored platforms."""
        return self.platforms

    def get_critical_platforms(self) -> List[PlatformStatus]:
        """Get platforms in CRITICAL or COLLAPSE state."""
        return [
            p for p in self.platforms.values()
            if p.alert_level in ("CRITICAL", "COLLAPSE")
        ]
