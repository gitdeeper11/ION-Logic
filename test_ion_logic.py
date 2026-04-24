#!/usr/bin/env python
"""Quick test script to verify ION-Logic installation."""

import sys

def test_imports():
    """Test all modules import correctly."""
    try:
        from ion_logic.core.lfi import LFIComputer
        from ion_logic.core.nifp import NIFPDescriptor
        from ion_logic.core.dhct import DHCTDescriptor
        from ion_logic.core.rkt import RKTDescriptor
        from ion_logic.core.icfd import ICFDDescriptor
        from ion_logic.transport.nernst_planck_solver import NernstPlanckSolver
        from ion_logic.models.shap_explainer import SHAPExplainer
        from ion_logic.monitoring.coherence_tracker import CoherenceTracker
        print("✓ All modules imported successfully")
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False

def test_lfi():
    """Test LFI computation."""
    from ion_logic.core.lfi import LFIComputer
    computer = LFIComputer()
    result = computer.compute()
    print(f"✓ LFI = {result.lfi:.4f} [{result.status}]")
    print(f"✓ Days to failure: {result.days_to_failure}")
    print(f"✓ Recommendation: {result.intervention_recommendation}")
    return True

def test_descriptors():
    """Test individual descriptors."""
    from ion_logic.core.nifp import NIFPDescriptor
    from ion_logic.core.dhct import DHCTDescriptor
    from ion_logic.core.rkt import RKTDescriptor
    from ion_logic.core.icfd import ICFDDescriptor

    nifp = NIFPDescriptor()
    nifp_result = nifp.compute(1.0, 0.1, 10.0)
    print(f"✓ NIFP: {nifp_result.value:.4e} [{nifp_result.status}]")

    dhct = DHCTDescriptor()
    dhct_result = dhct.compute(1, 1, 1.0, 165.0)
    print(f"✓ DHCT: {dhct_result.value:.4f} [{dhct_result.status}]")

    rkt = RKTDescriptor()
    rkt_result = rkt.compute(0.05)
    print(f"✓ RKT: {rkt_result.value:.4f} [{rkt_result.status}]")

    icfd = ICFDDescriptor()
    icfd_result = icfd.compute_fractal_dimension(1.75)
    print(f"✓ ICFD: {icfd_result.value:.4f} [{icfd_result.status}]")
    return True

def main():
    print("=" * 50)
    print("ION-Logic v1.0.0 - Verification Test")
    print("=" * 50)

    success = True
    success &= test_imports()
    print()
    success &= test_descriptors()
    print()
    success &= test_lfi()

    print()
    print("=" * 50)
    if success:
        print("✅ ION-Logic is ready for use!")
        print("📚 Run: python bin/compute_lfi.py --platform test --verbose")
        print("🌐 Dashboard: https://ion-logic.netlify.app")
    else:
        print("❌ Some tests failed. Please check installation.")
    print("=" * 50)

if __name__ == "__main__":
    main()
