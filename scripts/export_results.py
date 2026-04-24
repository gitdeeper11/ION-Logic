#!/usr/bin/env python
"""Export analysis results to JSON and CSV formats."""

import sys
import os
import json
import csv
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.eis import EISParser, ImprovedEISToLFIConverter


def export_to_json(results, filename):
    """Export results to JSON file."""
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"✅ JSON exported to: {filename}")


def export_to_csv(results, filename):
    """Export results to CSV file."""
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            "System", "LFI", "Status", "DaysToFailure",
            "Rs_Ohm", "Rct_Ohm", "Warburg", "Coherence",
            "Diffusion_m2s", "IonicStrength_M", "DebyeLength_nm", "ExchangeCurrent_Am2",
            "NIFP", "DHCT", "RKT", "MSC", "ICFD", "NTII",
            "Recommendation", "Timestamp"
        ])
        
        for r in results:
            writer.writerow([
                r["system"], r["lfi"], r["status"], r["days_to_failure"],
                r["rs"], r["rct"], r["warburg"], r["coherence"],
                f"{r['diffusion']:.2e}", r["ionic_strength"], r["debye_length"], f"{r['exchange_current']:.2e}",
                r["nifp"], r["dhct"], r["rkt"], r["msc"], r["icfd"], r["ntii"],
                r["recommendation"], r["timestamp"]
            ])
    print(f"✅ CSV exported to: {filename}")


def main():
    print("="*60)
    print("Exporting Analysis Results")
    print("="*60)
    
    parser = EISParser()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    eis_files = [
        ("data/examples/battery_electrolyte_real.csv", "Li-ion Battery"),
        ("data/examples/pem_membrane_real.csv", "PEM Fuel Cell"),
        ("data/examples/neural_channel_real.csv", "Neural Channel"),
        ("data/examples/solid_state_real.csv", "Solid-State LLZO"),
    ]
    
    results = []
    
    for filepath, name in eis_files:
        if not os.path.exists(filepath):
            continue
        
        spectrum = parser.parse_csv(filepath, freq_col=0, real_col=1, imag_col=2)
        converter = ImprovedEISToLFIConverter(temperature=298.15, concentration=1.0)
        lfi_result, eis_params, physics = converter.convert(spectrum)
        
        results.append({
            "system": name,
            "lfi": lfi_result.lfi,
            "status": lfi_result.status,
            "days_to_failure": lfi_result.days_to_failure,
            "rs": eis_params.solution_resistance,
            "rct": eis_params.charge_transfer_resistance,
            "warburg": eis_params.warburg_coefficient,
            "coherence": eis_params.coherence_length,
            "diffusion": physics.diffusion_coefficient,
            "ionic_strength": physics.ionic_strength,
            "debye_length": physics.debye_length,
            "exchange_current": physics.exchange_current,
            "nifp": lfi_result.nifp,
            "dhct": lfi_result.dhct,
            "rkt": lfi_result.rkt,
            "msc": lfi_result.msc,
            "icfd": lfi_result.icfd,
            "ntii": lfi_result.ntii,
            "recommendation": lfi_result.intervention_recommendation,
            "timestamp": timestamp,
        })
    
    # Create export directory
    os.makedirs("results/exports", exist_ok=True)
    
    # Export
    export_to_json(results, f"results/exports/lfi_results_{timestamp}.json")
    export_to_csv(results, f"results/exports/lfi_results_{timestamp}.csv")
    
    # Print summary
    print("\n" + "="*60)
    print("EXPORT SUMMARY")
    print("="*60)
    for r in results:
        print(f"  {r['system']}: LFI={r['lfi']:.4f} [{r['status']}]")
    
    print(f"\n📁 Files saved in: results/exports/")


if __name__ == "__main__":
    main()
