#!/usr/bin/env python
"""Analyze custom EIS file with ION-Logic."""

import sys
import os
import argparse
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.eis import EISParser, PhysicsIntegratedConverter


def main():
    parser = argparse.ArgumentParser(
        description="Analyze custom EIS file with ION-Logic",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python bin/analyze_custom_eis.py --file my_data.csv
  python bin/analyze_custom_eis.py --file data.txt --format csv --temperature 298.15
  python bin/analyze_custom_eis.py --file experiment.mpt --output results.json
        """
    )
    
    parser.add_argument("--file", "-f", required=True, help="Path to EIS file")
    parser.add_argument("--format", choices=["auto", "csv", "mpt", "dta"], default="auto", help="File format")
    parser.add_argument("--temperature", "-t", type=float, default=298.15, help="Temperature (K)")
    parser.add_argument("--concentration", "-c", type=float, default=1.0, help="Concentration (mol/L)")
    parser.add_argument("--platform", "-p", type=str, default=None, help="Platform name")
    parser.add_argument("--output", "-o", help="Output JSON file")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Check file exists
    if not os.path.exists(args.file):
        print(f"❌ Error: File not found: {args.file}")
        sys.exit(1)
    
    print(f"\n📁 Loading EIS file: {args.file}")
    
    # Parse file
    eis_parser = EISParser()
    
    if args.format == "mpt" or (args.format == "auto" and args.file.endswith('.mpt')):
        spectrum = eis_parser.parse_mpt(args.file)
        print(f"   Format: MPT (Autolab)")
    elif args.format == "dta" or (args.format == "auto" and args.file.endswith('.dta')):
        spectrum = eis_parser.parse_dta(args.file)
        print(f"   Format: DTA (Bio-Logic)")
    else:
        spectrum = eis_parser.parse_csv(args.file)
        print(f"   Format: CSV")
    
    spectrum.temperature = args.temperature
    spectrum.concentration = args.concentration
    spectrum.platform_id = args.platform or os.path.basename(args.file).replace('.csv', '').replace('.mpt', '').replace('.dta', '')
    
    print(f"   Points: {len(spectrum.points)}")
    print(f"   Temperature: {args.temperature} K")
    print(f"   Concentration: {args.concentration} M")
    print(f"   Platform: {spectrum.platform_id}")
    
    # Analyze
    print("\n🔬 Analyzing with physics-integrated model...")
    converter = PhysicsIntegratedConverter(temperature=args.temperature, electrode_area=1e-4)
    result = converter.convert(spectrum)
    
    # Prepare output
    output = {
        "file": args.file,
        "platform": spectrum.platform_id,
        "temperature_k": args.temperature,
        "concentration_molL": args.concentration,
        "lfi": {
            "value": round(result.lfi, 4),
            "status": result.status,
            "days_to_failure": result.days_to_failure,
            "recommendation": result.recommendation
        },
        "physics_parameters": {
            "nernst_planck_flux_mol_m2s": round(result.nernst_planck_flux, 6),
            "debye_length_nm": round(result.debye_length, 2),
            "exchange_current_A_m2": round(result.exchange_current, 6),
            "tafel_slope_anodic_mV_dec": round(result.tafel_slope_anodic, 1),
            "tafel_slope_cathodic_mV_dec": round(result.tafel_slope_cathodic, 1)
        },
        "descriptors": {
            "nifp": round(result.nifp, 4),
            "dhct": round(result.dhct, 4),
            "rkt": round(result.rkt, 4),
            "msc": round(result.msc, 4),
            "icfd": round(result.icfd, 4),
            "ntii": round(result.ntii, 4)
        }
    }
    
    # Print results
    print("\n" + "=" * 60)
    print(f"📊 ION-Logic Analysis Results: {spectrum.platform_id}")
    print("=" * 60)
    
    print(f"\n🎯 Lambda-Flow Index (LFI):")
    print(f"   Value: {result.lfi:.4f}")
    print(f"   Status: {result.status}")
    print(f"   Days to predicted failure: {result.days_to_failure}")
    print(f"   Recommendation: {result.recommendation}")
    
    print(f"\n🔬 Physics Parameters:")
    print(f"   Nernst-Planck Flux: {result.nernst_planck_flux:.4e} mol/(m²·s)")
    print(f"   Debye Length: {result.debye_length:.2f} nm")
    print(f"   Exchange Current: {result.exchange_current:.4e} A/m²")
    print(f"   Tafel Slope (Anodic): {result.tafel_slope_anodic:.1f} mV/dec")
    print(f"   Tafel Slope (Cathodic): {result.tafel_slope_cathodic:.1f} mV/dec")
    
    print(f"\n📈 LFI Descriptors (0-1 scale):")
    print(f"   NIFP (Nernst-Planck):    {result.nifp:.4f}")
    print(f"   DHCT (Debye-Hückel):     {result.dhct:.4f}")
    print(f"   RKT (Butler-Volmer):     {result.rkt:.4f}")
    print(f"   MSC (Selectivity):       {result.msc:.4f}")
    print(f"   ICFD (Fractal):          {result.icfd:.4f}")
    print(f"   NTII (Noise):            {result.ntii:.4f}")
    
    # Show dominant and limiting factors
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
    
    print(f"\n💡 Insights:")
    print(f"   ✓ Strongest descriptor: {dominant} = {descriptors[dominant]:.4f}")
    print(f"   ✗ Weakest descriptor: {limiting} = {descriptors[limiting]:.4f}")
    
    if result.debye_length < 1.0:
        print(f"   ⚠️  Very short Debye length ({result.debye_length:.2f} nm) → Strong ion-ion correlations")
    if result.exchange_current < 0.001:
        print(f"   ⚠️  Low exchange current ({result.exchange_current:.4e} A/m²) → Poor electrode kinetics")
    
    print("=" * 60)
    
    # Save output if requested
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(output, f, indent=2)
        print(f"\n💾 Results saved to: {args.output}")
    
    return output


if __name__ == "__main__":
    main()
