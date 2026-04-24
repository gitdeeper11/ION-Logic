#!/usr/bin/env python
"""Standalone LFI computation script."""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.core.lfi import LFIComputer


def main():
    parser = argparse.ArgumentParser(description="Compute Lambda-Flow Index (LFI)")
    parser.add_argument("--platform", type=str, default="test", help="Platform ID")
    parser.add_argument("--concentration", type=float, default=1.0, help="Concentration (mol/L)")
    parser.add_argument("--temperature", type=float, default=298.15, help="Temperature (K)")
    parser.add_argument("--overpotential", type=float, default=0.05, help="Overpotential (V)")
    parser.add_argument("--fractal-dim", type=float, default=1.7, help="Fractal dimension D_f")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")
    parser.add_argument("--output", type=str, default=None, help="Output file")

    args = parser.parse_args()

    computer = LFIComputer(temperature=args.temperature)

    result = computer.compute(
        concentration=args.concentration,
        concentration_gradient=0.1,
        potential_gradient=10.0,
        overpotential=args.overpotential,
        exchange_current=1.0,
        fractal_dimension=args.fractal_dim,
    )

    print("=" * 50)
    print(f"Platform: {args.platform}")
    print(f"LFI: {result.lfi:.4f} [{result.status}]")
    print(f"Days to predicted failure: {result.days_to_failure}")
    print(f"Recommendation: {result.intervention_recommendation}")
    print("-" * 50)
    print("Descriptor values:")
    print(f"  NIFP: {result.nifp:.4f}")
    print(f"  DHCT: {result.dhct:.4f}")
    print(f"  RKT:  {result.rkt:.4f}")
    print(f"  MSC:  {result.msc:.4f}")
    print(f"  ICFD: {result.icfd:.4f}")
    print(f"  NTII: {result.ntii:.4f}")
    print("=" * 50)

    if args.output:
        with open(args.output, 'w') as f:
            f.write(f"LFI,{result.lfi}\n")
            f.write(f"Status,{result.status}\n")
            f.write(f"NIFP,{result.nifp}\n")
            f.write(f"DHCT,{result.dhct}\n")
            f.write(f"RKT,{result.rkt}\n")
            f.write(f"MSC,{result.msc}\n")
            f.write(f"ICFD,{result.icfd}\n")
            f.write(f"NTII,{result.ntii}\n")
            f.write(f"DaysToFailure,{result.days_to_failure}\n")
            f.write(f"Recommendation,{result.intervention_recommendation}\n")


if __name__ == "__main__":
    main()
