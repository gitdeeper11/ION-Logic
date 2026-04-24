#!/usr/bin/env python
"""Analyze real EIS files for different electrochemical systems."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.eis import EISParser, EISToLFIConverter

def analyze_file(filepath, name):
    print(f"\n{'='*60}")
    print(f"Analyzing: {name}")
    print(f"File: {filepath}")
    print('='*60)
    
    parser = EISParser()
    converter = EISToLFIConverter(temperature=298.15)
    
    # Parse file
    spectrum = parser.parse_csv(filepath, freq_col=0, real_col=1, imag_col=2)
    spectrum.platform_id = name
    
    print(f"EIS points: {len(spectrum.points)}")
    
    # Convert to LFI
    result = converter.convert(spectrum)
    
    print(f"\nEIS Parameters:")
    print(f"  Rs (Solution Resistance):      {result.eis_params.solution_resistance:.2f} Ohm")
    print(f"  Rct (Charge Transfer):         {result.eis_params.charge_transfer_resistance:.2f} Ohm")
    print(f"  sigma (Warburg Coefficient):   {result.eis_params.warburg_coefficient:.2f} Ohm/√Hz")
    print(f"  Cdl (Double Layer Capacitance): {result.eis_params.double_layer_capacitance:.2e} F")
    print(f"  Ionic Coherence Length:        {result.eis_params.coherence_length:.3f}")
    
    print(f"\nLFI Result:")
    lfi = result.lfi_result
    print(f"  LFI = {lfi.lfi:.4f}  [{lfi.status}]")
    print(f"  Days to predicted failure: {lfi.days_to_failure}")
    print(f"  Recommendation: {lfi.intervention_recommendation}")
    print(f"  Confidence: {result.confidence:.1%}")
    
    print(f"\nDescriptor Mapping from EIS:")
    print(f"  NIFP: {lfi.nifp:.4f}  (Neural Ion-Flux Path)")
    print(f"  DHCT: {lfi.dhct:.4f}  (Debye-Huckel Coupling)")
    print(f"  RKT:  {lfi.rkt:.4f}  (Redox Kinetic Tensor)")
    print(f"  MSC:  {lfi.msc:.4f}  (Membrane Selectivity)")
    print(f"  ICFD: {lfi.icfd:.4f}  (Ion Conc. Fractal Dim.)")
    print(f"  NTII: {lfi.ntii:.4f}  (Noise-Transport Inhibition)")
    
    return result

def main():
    print("="*60)
    print("ION-Logic: Real EIS File Analysis")
    print("="*60)
    
    eis_files = [
        ("data/examples/battery_electrolyte_real.csv", "Li-ion Battery Electrolyte"),
        ("data/examples/pem_membrane_real.csv", "PEM Fuel Cell Membrane"),
        ("data/examples/neural_channel_real.csv", "Biological Neural Channel"),
        ("data/examples/solid_state_real.csv", "Solid-State LLZO Electrolyte"),
    ]
    
    results = []
    for filepath, name in eis_files:
        if os.path.exists(filepath):
            result = analyze_file(filepath, name)
            results.append((name, result))
        else:
            print(f"\nFile not found: {filepath}")
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY - LFI Comparison Across Systems")
    print("="*60)
    print(f"{'System':<35} {'LFI':<10} {'Status':<15}")
    print("-"*60)
    for name, result in results:
        lfi = result.lfi_result
        print(f"{name:<35} {lfi.lfi:<10.4f} {lfi.status:<15}")
    
    print("\n✅ Analysis complete!")

if __name__ == "__main__":
    main()
