"""Integration tests for full ION-Logic pipeline."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from ion_logic.core.lfi import LFIComputer
from ion_logic.environments import BatteryElectrolyteEnvironment
from ion_logic.monitoring.coherence_tracker import CoherenceTracker
from ion_logic.models.shap_explainer import SHAPExplainer


def test_full_pipeline():
    """Test complete ION-Logic pipeline."""
    # 1. Create environment
    env = BatteryElectrolyteEnvironment(
        electrolyte="LiPF6_EC_DMC",
        concentration=1.0,
        temperature=298.15,
    )

    # 2. Compute LFI
    computer = LFIComputer(temperature=env.temperature)
    result = computer.compute(concentration=env.concentration)

    # 3. Track coherence
    tracker = CoherenceTracker()
    tracker.register_platform("TEST-01")
    tracker.update(
        "TEST-01",
        result.lfi,
        result.status,
        {"nifp": result.nifp, "dhct": result.dhct, "rkt": result.rkt,
         "msc": result.msc, "icfd": result.icfd, "ntii": result.ntii},
        result.days_to_failure,
        result.intervention_recommendation,
    )

    # 4. SHAP explanation
    explainer = SHAPExplainer()
    explanation = explainer.explain(
        result.lfi,
        {"nifp": result.nifp, "dhct": result.dhct, "rkt": result.rkt,
         "msc": result.msc, "icfd": result.icfd, "ntii": result.ntii},
    )

    # 5. Verify all components worked
    assert result.lfi >= 0
    assert tracker.get_platform_status("TEST-01") is not None
    assert explanation.dominant_driver is not None

    print(f"✓ Full pipeline test passed: LFI={result.lfi:.4f}, Driver={explanation.dominant_driver}")


if __name__ == "__main__":
    test_full_pipeline()
    print("\n✅ All integration tests passed!")
