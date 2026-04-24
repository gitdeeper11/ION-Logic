#!/usr/bin/env python
"""Command-line tool to analyze any EIS file with physics-integrated LFI."""

import sys
import os
import argparse
import json
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.eis import EISParser, PhysicsIntegratedConverter


def main():
    parser = argparse.ArgumentParser(
        description="ION-Logic: Analyze EIS file and compute LFI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python bin/analyze_eis.py --file data/examples/battery_electrolyte_real.csv
  python bin/analyze_eis.py --file my_eis_data.csv --format csv --temperature 298.15
  python bin/analyze_eis.py --file data.mpt --output results.json --verbose
        """
    )
    
    parser.add_argument("--file", "-f", required=True, help="Path to EIS file")
    parser.add_argument("--format", choices=["auto", "csv", "mpt", "dta"], default="auto", help="File format")
    parser.add_argument("--temperature", "-t", type=float, default=298.15, help="Temperature (K)")
    parser.add_argument("--concentration", "-c", type=float, default=1.0, help="Concentration (mol/L)")
    parser.add_argument("--area", "-a", type=float, default=1e-4, help="Electrode area (m²)")
    parser.add_argument("--output", "-o", help="Output JSON file")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    
    args = parser.parse_args()
    
    # Check file exists
    if not os.path.exists(args.file):
        print(f"Error: File not found: {args.file}")
        sys.exit(1)
    
    # Parse file
    eis_parser = EISParser()
    
    if args.format == "mpt" or (args.format == "auto" and args.file.endswith('.mpt')):
        spectrum = eis_parser.parse_mpt(args.file)
    elif args.format == "dta" or (args.format == "auto" and args.file.endswith('.dta')):
        spectrum = eis_parser.parse_dta(args.file)
    else:
        spectrum = eis_parser.parse_csv(args.file)
    
    spectrum.temperature = args.temperature
    spectrum.concentration = args.concentration
    spectrum.platform_id = os.path.basename(args.file).replace('.csv', '').replace('.mpt', '').replace('.dta', '')
    
    if args.verbose:
        print(f"Loaded {len(spectrum.points)} EIS points from {args.file}")
        print(f"Temperature: {args.temperature} K, Concentration: {args.concentration} M")
    
    # Analyze
    converter = PhysicsIntegratedConverter(temperature=args.temperature, electrode_area=args.area)
    result = converter.convert(spectrum)
    
    # Prepare output
    output = {
        "file": args.file,
        "platform": spectrum.platform_id,
        "temperature_k": args.temperature,
        "concentration_molL": args.concentration,
        "timestamp": datetime.now().isoformat(),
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
    
    # Output
    if args.json or args.output:
        json_str = json.dumps(output, indent=2)
        if args.output:
            with open(args.output, 'w') as f:
                f.write(json_str)
            print(f"Results saved to: {args.output}")
        else:
            print(json_str)
    else:
        # Pretty text output
        print("\n" + "=" * 60)
        print(f"ION-Logic Analysis: {spectrum.platform_id}")
        print("=" * 60)
        print(f"\n📊 LFI Result:")
        print(f"  LFI = {result.lfi:.4f}  [{result.status}]")
        print(f"  Days to Failure: {result.days_to_failure}")
        print(f"  Recommendation: {result.recommendation}")
        
        print(f"\n🔬 Physics Parameters:")
        print(f"  Nernst-Planck Flux:     {result.nernst_planck_flux:.4e} mol/(m²·s)")
        print(f"  Debye Length:           {result.debye_length:.2f} nm")
        print(f"  Exchange Current:       {result.exchange_current:.4e} A/m²")
        print(f"  Tafel Slopes:           {result.tafel_slope_anodic:.1f} / {result.tafel_slope_cathodic:.1f} mV/dec")
        
        print(f"\n📈 LFI Descriptors:")
        print(f"  NIFP (Nernst-Planck):   {result.nifp:.4f}")
        print(f"  DHCT (Debye-Hückel):    {result.dhct:.4f}")
        print(f"  RKT (Butler-Volmer):    {result.rkt:.4f}")
        print(f"  MSC (Selectivity):      {result.msc:.4f}")
        print(f"  ICFD (Fractal):         {result.icfd:.4f}")
        print(f"  NTII (Noise):           {result.ntii:.4f}")
        print("=" * 60)
    
    return output


if __name__ == "__main__":
    main()
