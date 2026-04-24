"""Unit tests for LFI composite formula."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from ion_logic.core.lfi import LFIComputer


def test_lfi_weights_sum_to_one():
    computer = LFIComputer()
    total = sum(computer.WEIGHTS.values())
    assert abs(total - 1.0) < 0.01
    print(f"✓ LFI weights sum to {total}")


def test_lfi_range():
    computer = LFIComputer()
    result = computer.compute()
    assert 0 <= result.lfi <= 1
    print(f"✓ LFI within [0,1]: {result.lfi}")


def test_lfi_status_categories():
    computer = LFIComputer()
    for lfi, expected in [(0.1, "EXCELLENT"), (0.3, "GOOD"), (0.48, "MODERATE"), (0.68, "CRITICAL"), (0.88, "COLLAPSE")]:
        status = computer._get_status(lfi)
        assert status == expected
    print("✓ All status categories work")


if __name__ == "__main__":
    test_lfi_weights_sum_to_one()
    test_lfi_range()
    test_lfi_status_categories()
    print("\n✅ All LFI composite tests passed!")
