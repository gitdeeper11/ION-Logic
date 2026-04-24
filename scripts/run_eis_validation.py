#!/usr/bin/env python
"""EIS validation pipeline launcher."""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.eis.eis_parser import EISParser
from ion_logic.eis.nyquist_analyzer import NyquistAnalyzer
from ion_logic.eis.circuit_fitter import CircuitFitter


def main():
    parser = argparse.ArgumentParser(description="Run EIS validation pipeline")
    parser.add_argument("--input", type=str, required=True, help="Input EIS file")
    parser.add_argument("--format", type=str, default="auto", choices=["mpt", "dta", "csv", "auto"])
    parser.add_argument("--verbose", action="store_true", help="Verbose output")

    args = parser.parse_args()

    eis_parser = EISParser()
    analyzer = NyquistAnalyzer()
    fitter = CircuitFitter()

    # Parse file
    if args.format == "mpt" or (args.format == "auto" and args.input.endswith('.mpt')):
        spectrum = eis_parser.parse_mpt(args.input)
    elif args.format == "dta" or (args.format == "auto" and args.input.endswith('.dta')):
        spectrum = eis_parser.parse_dta(args.input)
    else:
        spectrum = eis_parser.parse_csv(args.input)

    print(f"Loaded {len(spectrum.points)} EIS points")

    # Analyze
    nyquist_params = analyzer.analyze(spectrum)
    print(f"Solution Resistance (Rs): {nyquist_params.solution_resistance:.4f} Ω")
    print(f"Charge Transfer Resistance (Rct): {nyquist_params.charge_transfer_resistance:.4f} Ω")
    print(f"Warburg Coefficient: {nyquist_params.warburg_coefficient:.4f} Ω/√Hz")

    # Fit circuit
    circuit_params = fitter.fit_randles(spectrum)
    print(f"Randles Circuit Fit Quality: {circuit_params.fit_quality:.2%}")

    coherence = analyzer.compute_coherence_length(spectrum)
    print(f"Ionic Coherence Length: {coherence:.4f}")

    if args.verbose:
        print("\nDetailed Parameters:")
        print(f"  Double Layer Capacitance: {circuit_params.Cdl:.2e} F")
        print(f"  Characteristic Frequency: {nyquist_params.characteristic_frequency:.2f} Hz")


if __name__ == "__main__":
    main()
