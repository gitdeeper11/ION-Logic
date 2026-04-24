#!/usr/bin/env python
"""Analyze real EIS data and compute LFI."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.eis import EISParser, EISToLFIConverter


def main():
    print("=" * 60)
    print("ION-Logic: Real EIS Data Analysis")
    print("=" * 60)

    parser = EISParser()
    converter = EISToLFIConverter(temperature=298.15)

    # Option 1: Use simulated data (for testing)
    print("\n📊 Using simulated EIS data...")
    spectrum = parser.create_simulated(platform_id="SIM-BATTERY-01", lfi=0.5)

    print(f"Platform: {spectrum.platform_id}")
    print(f"Temperature: {spectrum.temperature} K")
    print(f"Concentration: {spectrum.concentration} M")
    print(f"EIS points: {len(spectrum.points)}")

    # Convert to LFI
    result = converter.convert(spectrum)

    print("\n" + "=" * 60)
    print("EIS Analysis Results")
    print("=" * 60)
    print(f"Solution Resistance (Rs): {result.eis_params.solution_resistance:.2f} Ω")
    print(f"Charge Transfer Resistance (Rct): {result.eis_params.charge_transfer_resistance:.2f} Ω")
    print(f"Warburg Coefficient: {result.eis_params.warburg_coefficient:.4f} Ω/√Hz")
    print(f"Double Layer Capacitance: {result.eis_params.double_layer_capacitance:.2e} F")
    print(f"Ionic Coherence Length: {result.eis_params.coherence_length:.3f}")

    print("\n" + "=" * 60)
    print("LFI Prediction")
    print("=" * 60)
    lfi = result.lfi_result
    print(f"LFI Score: {lfi.lfi:.4f} [{lfi.status}]")
    print(f"Days to predicted failure: {lfi.days_to_failure}")
    print(f"Recommendation: {lfi.intervention_recommendation}")
    print(f"Confidence: {result.confidence:.1%}")

    print("\n📈 Descriptor mapping from EIS:")
    print(f"  NIFP: {lfi.nifp:.4f}")
    print(f"  DHCT: {lfi.dhct:.4f}")
    print(f"  RKT:  {lfi.rkt:.4f}")
    print(f"  MSC:  {lfi.msc:.4f}")
    print(f"  ICFD: {lfi.icfd:.4f}")
    print(f"  NTII: {lfi.ntii:.4f}")

    # Option 2: Try to load real file if exists
    real_files = [
        "data/examples/battery_electrolyte.mpt",
        "data/examples/pem_membrane.dta",
        "data/examples/neural_channel.csv",
    ]

    for filepath in real_files:
        if os.path.exists(filepath):
            print(f"\n📁 Found real file: {filepath}")
            try:
                if filepath.endswith('.mpt'):
                    real_spectrum = parser.parse_mpt(filepath)
                elif filepath.endswith('.dta'):
                    real_spectrum = parser.parse_dta(filepath)
                else:
                    real_spectrum = parser.parse_csv(filepath)

                real_result = converter.convert(real_spectrum)
                print(f"  LFI from real data: {real_result.lfi_result.lfi:.4f} [{real_result.lfi_result.status}]")
            except Exception as e:
                print(f"  Could not parse: {e}")
            break

    print("\n✅ Analysis complete!")


if __name__ == "__main__":
    main()
