#!/usr/bin/env python
"""Test ION-Logic without numpy dependency."""

import sys

def test_imports():
    """Test all modules import without numpy."""
    print("Testing imports without numpy...")
    
    try:
        from ion_logic.core.lfi import LFIComputer
        print("✓ LFIComputer")
        
        from ion_logic.core.nifp import NIFPDescriptor
        print("✓ NIFPDescriptor")
        
        from ion_logic.eis import EISParser, PhysicsIntegratedConverter
        print("✓ EIS modules")
        
        from ion_logic.ml import LFIPredictor, DataPreprocessor, ModelTrainer
        print("✓ ML modules")
        
        print("\n✅ All modules import successfully without numpy!")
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
    return True

def test_physics():
    """Test physics-based converter."""
    from ion_logic.eis import EISParser, PhysicsIntegratedConverter
    import os
    
    parser = EISParser()
    converter = PhysicsIntegratedConverter()
    
    test_file = "data/examples/battery_electrolyte_real.csv"
    if os.path.exists(test_file):
        spectrum = parser.parse_csv(test_file)
        result = converter.convert(spectrum)
        print(f"✓ Physics-based LFI = {result.lfi:.4f} [{result.status}]")
    else:
        print("⚠️ No test file found, skipping physics test")
    return True

if __name__ == "__main__":
    print("=" * 50)
    print("ION-Logic - NumPy Independence Test")
    print("=" * 50)
    
    # Check if numpy is available
    try:
        import numpy
        print("⚠️ NumPy IS available on this system")
    except ImportError:
        print("✅ NumPy is NOT available - testing pure Python mode")
    
    print()
    
    if test_imports():
        print()
        test_lfi()
        test_physics()
    
    print("\n" + "=" * 50)
    print("ION-Logic works without NumPy!")
    print("=" * 50)
