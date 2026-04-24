#!/usr/bin/env python
"""Export analysis results with full physics parameters to JSON and CSV."""

import sys
import os
import json
import csv
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.eis import EISParser, PhysicsIntegratedConverter


def main():
    print("=" * 60)
    print("Exporting Physics-Integrated Results")
    print("=" * 60)
    
    parser = EISParser()
    converter = PhysicsIntegratedConverter(temperature=298.15, electrode_area=1e-4)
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
        spectrum.platform_id = name
        result = converter.convert(spectrum)
        
        results.append({
            "system": name,
            "lfi": round(result.lfi, 4),
            "status": result.status,
            "days_to_failure": result.days_to_failure,
            "recommendation": result.recommendation,
            "nernst_planck_flux": f"{result.nernst_planck_flux:.4e}",
            "debye_length_nm": round(result.debye_length, 2),
            "exchange_current_A_m2": f"{result.exchange_current:.4e}",
            "tafel_anodic_mV_dec": round(result.tafel_slope_anodic, 1),
            "tafel_cathodic_mV_dec": round(result.tafel_slope_cathodic, 1),
            "nifp": round(result.nifp, 4),
            "dhct": round(result.dhct, 4),
            "rkt": round(result.rkt, 4),
            "msc": round(result.msc, 4),
            "icfd": round(result.icfd, 4),
            "ntii": round(result.ntii, 4),
            "timestamp": timestamp,
        })
    
    # Create export directory
    os.makedirs("results/exports", exist_ok=True)
    
    # Export JSON
    json_path = f"results/exports/physics_results_{timestamp}.json"
    with open(json_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"✅ JSON exported: {json_path}")
    
    # Export CSV
    csv_path = f"results/exports/physics_results_{timestamp}.csv"
    with open(csv_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    print(f"✅ CSV exported: {csv_path}")
    
    # Print summary
    print("\n" + "=" * 60)
    print("EXPORT SUMMARY")
    print("=" * 60)
    for r in results:
        print(f"  {r['system']}: LFI={r['lfi']:.4f} [{r['status']}] | Flux={r['nernst_planck_flux']} mol/(m²·s)")
    
    print(f"\n📁 Files saved in: results/exports/")


if __name__ == "__main__":
    main()
