"""Basic tests for ION-Logic."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.core.lfi import LFIComputer
from ion_logic.core.nifp import NIFPDescriptor
from ion_logic.core.dhct import DHCTDescriptor
from ion_logic.core.rkt import RKTDescriptor


def test_nifp():
    desc = NIFPDescriptor()
    result = desc.compute(1.0, 0.1, 10.0)
    assert result.value is not None
    assert 0 <= result.normalized <= 1
    print(f"✓ NIFP test passed: {result.value:.4e}")


def test_dhct():
    desc = DHCTDescriptor()
    result = desc.compute(1, 1, 1.0, 165.0)
    assert result.value is not None
    assert result.status in ["COHERENT", "MODERATE", "COMPROMISED"]
    print(f"✓ DHCT test passed: {result.value:.4f}")


def test_rkt():
    desc = RKTDescriptor()
    result = desc.compute(0.05)
    assert result.value is not None
    assert result.status in ["EXCELLENT", "GOOD", "MODERATE", "CRITICAL", "COLLAPSE"]
    print(f"✓ RKT test passed: {result.value:.4f}")


def test_lfi():
    computer = LFIComputer()
    result = computer.compute()
    assert 0 <= result.lfi <= 1
    assert result.status in ["EXCELLENT", "GOOD", "MODERATE", "CRITICAL", "COLLAPSE"]
    print(f"✓ LFI test passed: {result.lfi:.4f} [{result.status}]")


if __name__ == "__main__":
    test_nifp()
    test_dhct()
    test_rkt()
    test_lfi()
    print("\n✅ All basic tests passed!")
