#!/usr/bin/env python
"""Complete EIS analysis with Nyquist plots and physics-based LFI."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.eis import EISParser, ImprovedEISToLFIConverter
from ion_logic.visualization.nyquist_plotter import NyquistPlotter


def main():
    print("="*60)
    print("ION-Logic: Complete EIS Analysis with Physics Models")
    print("="*60)

    parser = EISParser()
    plotter = NyquistPlotter(figsize=(8, 6), dpi=120)

    eis_files = [
        ("data/examples/battery_electrolyte_real.csv", "Li-ion Battery"),
        ("data/examples/pem_membrane_real.csv", "PEM Fuel Cell"),
        ("data/examples/neural_channel_real.csv", "Neural Channel"),
        ("data/examples/solid_state_real.csv", "Solid-State LLZO"),
    ]

    results = []
    for filepath, name in eis_files:
        if not os.path.exists(filepath):
            print(f"File not found: {filepath}")
            continue

        print(f"\n{'='*50}")
        print(f"Analyzing: {name}")
        print('='*50)

        # Parse EIS data
        spectrum = parser.parse_csv(filepath, freq_col=0, real_col=1, imag_col=2)
        spectrum.platform_id = name

        # Convert using improved physics-based model
        converter = ImprovedEISToLFIConverter(temperature=298.15, concentration=1.0)
        lfi_result, eis_params, physics = converter.convert(spectrum)

        print(f"EIS Parameters:")
        print(f"  Rs (Solution Resistance):      {eis_params.solution_resistance:.2f} Ohm")
        print(f"  Rct (Charge Transfer):         {eis_params.charge_transfer_resistance:.2f} Ohm")
        print(f"  Warburg Coefficient:           {eis_params.warburg_coefficient:.2f} Ohm/√Hz")
        print(f"  Coherence Length:              {eis_params.coherence_length:.3f}")

        print(f"\nPhysics-Based Parameters:")
        print(f"  Diffusion Coefficient:         {physics.diffusion_coefficient:.2e} m²/s")
        print(f"  Ionic Strength:                {physics.ionic_strength:.3f} M")
        print(f"  Debye Length:                  {physics.debye_length:.2f} nm")
        print(f"  Exchange Current:              {physics.exchange_current:.2e} A/m²")

        print(f"\nLFI Result:")
        print(f"  LFI = {lfi_result.lfi:.4f}  [{lfi_result.status}]")
        print(f"  Days to Failure:               {lfi_result.days_to_failure}")
        print(f"  Recommendation:                {lfi_result.intervention_recommendation}")

        print(f"\nDescriptor Values:")
        print(f"  NIFP: {lfi_result.nifp:.4f}  (Neural Ion-Flux Path)")
        print(f"  DHCT: {lfi_result.dhct:.4f}  (Debye-Huckel Coupling)")
        print(f"  RKT:  {lfi_result.rkt:.4f}  (Redox Kinetic Tensor)")
        print(f"  MSC:  {lfi_result.msc:.4f}  (Membrane Selectivity)")
        print(f"  ICFD: {lfi_result.icfd:.4f}  (Ion Conc. Fractal Dim.)")
        print(f"  NTII: {lfi_result.ntii:.4f}  (Noise-Transport Inhibition)")

        # Generate Nyquist plot
        os.makedirs("results/plots", exist_ok=True)
        plot_path = f"results/plots/{name.replace(' ', '_')}_nyquist.png"
        plotter.plot_with_lfi(spectrum, lfi_result.lfi, lfi_result.status, save_path=plot_path)

        results.append((name, lfi_result))

    # Summary
    print("\n" + "="*60)
    print("SUMMARY - LFI Comparison Across Systems")
    print("="*60)
    print(f"{'System':<25} {'LFI':<10} {'Status':<15} {'Days':<10}")
    print("-"*60)
    for name, result in results:
        print(f"{name:<25} {result.lfi:<10.4f} {result.status:<15} {result.days_to_failure:<10}")

    print(f"\n✅ Plots saved to: results/plots/")
    print("✅ Analysis complete!")


if __name__ == "__main__":
    main()
