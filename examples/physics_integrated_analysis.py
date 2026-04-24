#!/usr/bin/env python
"""Complete EIS analysis with direct physics integration (Nernst-Planck + Butler-Volmer)."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.eis import EISParser
from ion_logic.eis.physics_integrated_converter import PhysicsIntegratedConverter


def main():
    print("=" * 70)
    print("ION-Logic: Physics-Integrated EIS Analysis")
    print("Direct coupling: EIS → Nernst-Planck → Butler-Volmer → LFI")
    print("=" * 70)
    
    parser = EISParser()
    converter = PhysicsIntegratedConverter(temperature=298.15, electrode_area=1e-4)
    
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
        
        print(f"\n{'='*60}")
        print(f"Analyzing: {name}")
        print('='*60)
        
        # Parse EIS data
        spectrum = parser.parse_csv(filepath, freq_col=0, real_col=1, imag_col=2)
        spectrum.platform_id = name
        
        # Convert using physics-integrated converter
        result = converter.convert(spectrum)
        
        print(f"\n📊 LFI Result:")
        print(f"  LFI = {result.lfi:.4f}  [{result.status}]")
        print(f"  Days to Failure: {result.days_to_failure}")
        print(f"  Recommendation: {result.recommendation}")
        
        print(f"\n🔬 Direct Physics Parameters:")
        print(f"  Nernst-Planck Flux:     {result.nernst_planck_flux:.4e} mol/(m²·s)")
        print(f"  Debye Length:           {result.debye_length:.2f} nm")
        print(f"  Exchange Current:       {result.exchange_current:.4e} A/m²")
        print(f"  Tafel Slopes:           {result.tafel_slope_anodic:.1f} / {result.tafel_slope_cathodic:.1f} mV/dec")
        
        print(f"\n📈 LFI Descriptors (0-1 scale):")
        print(f"  NIFP (Neural Ion-Flux):     {result.nifp:.4f}  (from Nernst-Planck)")
        print(f"  DHCT (Debye-Hückel):        {result.dhct:.4f}  (from activity coefficients)")
        print(f"  RKT (Redox Kinetics):       {result.rkt:.4f}  (from Butler-Volmer)")
        print(f"  MSC (Membrane Selectivity): {result.msc:.4f}")
        print(f"  ICFD (Fractal Dim.):        {result.icfd:.4f}")
        print(f"  NTII (Noise-Transport):     {result.ntii:.4f}")
        
        results.append((name, result))
    
    # Summary comparison
    print("\n" + "=" * 70)
    print("SUMMARY - Physics-Integrated LFI Comparison")
    print("=" * 70)
    print(f"{'System':<25} {'LFI':<10} {'Status':<15} {'Exchange Current':<20}")
    print("-" * 70)
    for name, result in results:
        print(f"{name:<25} {result.lfi:<10.4f} {result.status:<15} {result.exchange_current:.4e} A/m²")
    
    # Physics insights
    print("\n" + "=" * 70)
    print("🔬 PHYSICS INSIGHTS")
    print("=" * 70)
    
    for name, result in results:
        print(f"\n{name}:")
        
        # Debye length insight
        if result.debye_length < 1.0:
            print(f"  ⚠️  Debye length ({result.debye_length:.2f} nm) < 1 nm → Strong ion-ion correlations")
        else:
            print(f"  ✓  Debye length ({result.debye_length:.2f} nm) → Ideal electrolyte behavior")
        
        # Exchange current insight
        if result.exchange_current < 1e-4:
            print(f"  ⚠️  Low exchange current ({result.exchange_current:.2e} A/m²) → Poor electrode kinetics")
        elif result.exchange_current < 1e-3:
            print(f"  📉 Moderate exchange current ({result.exchange_current:.2e} A/m²) → Acceptable kinetics")
        else:
            print(f"  ✓  High exchange current ({result.exchange_current:.2e} A/m²) → Fast electrode kinetics")
        
        # Nernst-Planck flux insight
        if result.nernst_planck_flux > 1e-4:
            print(f"  ✓  High ion flux ({result.nernst_planck_flux:.2e} mol/(m²·s)) → Good transport")
        else:
            print(f"  ⚠️  Low ion flux ({result.nernst_planck_flux:.2e} mol/(m²·s)) → Transport limitation")
        
        # Dominant descriptor
        descriptors = {
            "NIFP": result.nifp,
            "DHCT": result.dhct,
            "RKT": result.rkt,
            "MSC": result.msc,
            "ICFD": result.icfd,
            "NTII": result.ntii,
        }
        dominant = max(descriptors, key=descriptors.get)
        limiting = min(descriptors, key=descriptors.get)
        print(f"  📊 Dominant descriptor: {dominant} = {descriptors[dominant]:.4f}")
        print(f"  📉 Limiting descriptor: {limiting} = {descriptors[limiting]:.4f}")
    
    print("\n" + "=" * 70)
    print("✅ Physics-integrated analysis complete!")
    print("=" * 70)
    print("\n📐 Physical equations used:")
    print("  • Nernst-Planck: J = -D∇c - (zF/RT)Dc∇φ")
    print("  • Debye-Hückel: log γ = -A|z+z-|√I/(1+Ba√I)")
    print("  • Butler-Volmer: i = i₀[exp(αFη/RT) - exp(-(1-α)Fη/RT)]")
    print("  • LFI = 0.26·NIFP + 0.22·DHCT + 0.20·RKT + 0.16·MSC + 0.10·ICFD + 0.06·NTII")


if __name__ == "__main__":
    main()
