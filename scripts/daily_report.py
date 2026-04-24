#!/usr/bin/env python
"""Generate daily analysis reports in TXT format using results directory."""

import sys
import os
import json
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.eis import EISParser, PhysicsIntegratedConverter


def get_global_status(avg_lfi):
    """Get global status based on average LFI."""
    if avg_lfi < 0.20:
        return "EXCELLENT"
    elif avg_lfi < 0.38:
        return "GOOD"
    elif avg_lfi < 0.58:
        return "MODERATE"
    elif avg_lfi < 0.78:
        return "CRITICAL"
    else:
        return "COLLAPSE"


def generate_daily_report():
    """Generate daily report from EIS analysis."""
    
    date = datetime.now()
    report_date = date.strftime("%Y%m%d")
    report_time = date.strftime("%H:%M:%S")
    
    # Results directory
    results_dir = "results"
    os.makedirs(results_dir, exist_ok=True)
    
    # EIS files to analyze
    eis_files = [
        ("data/examples/battery_electrolyte_real.csv", "Li-ion Battery"),
        ("data/examples/pem_membrane_real.csv", "PEM Fuel Cell"),
        ("data/examples/neural_channel_real.csv", "Neural Channel"),
        ("data/examples/solid_state_real.csv", "Solid-State LLZO"),
    ]
    
    results = []
    parser = EISParser()
    converter = PhysicsIntegratedConverter(temperature=298.15, electrode_area=1e-4)
    
    for filepath, name in eis_files:
        if os.path.exists(filepath):
            spectrum = parser.parse_csv(filepath, freq_col=0, real_col=1, imag_col=2)
            spectrum.platform_id = name
            result = converter.convert(spectrum)
            results.append({
                "name": name,
                "lfi": result.lfi,
                "status": result.status,
                "days": result.days_to_failure,
                "recommendation": result.recommendation,
                "nifp": result.nifp,
                "dhct": result.dhct,
                "rkt": result.rkt,
                "msc": result.msc,
                "icfd": result.icfd,
                "ntii": result.ntii,
                "flux": result.nernst_planck_flux,
                "debye": result.debye_length,
                "exchange": result.exchange_current,
            })
    
    # Generate report content
    report_lines = []
    
    # Header
    report_lines.append("=" * 70)
    report_lines.append("ION-Logic Daily Analysis Report")
    report_lines.append(f"Date: {date.strftime('%Y-%m-%d')}")
    report_lines.append(f"Time: {report_time}")
    report_lines.append(f"Version: 1.0.0 | DOI: 10.5281/zenodo.19702569")
    report_lines.append("=" * 70)
    report_lines.append("")
    
    # Summary
    if results:
        avg_lfi = sum(r['lfi'] for r in results) / len(results)
        report_lines.append("EXECUTIVE SUMMARY")
        report_lines.append("-" * 50)
        report_lines.append(f"Systems Analyzed:     {len(results)}")
        report_lines.append(f"Average LFI:          {avg_lfi:.4f}")
        report_lines.append(f"Global Status:        {get_global_status(avg_lfi)}")
        report_lines.append("")
        
        # Status distribution
        status_counts = {}
        for r in results:
            status = r['status']
            status_counts[status] = status_counts.get(status, 0) + 1
        
        report_lines.append("Status Distribution:")
        for status, count in status_counts.items():
            icon = {"EXCELLENT": "🟢", "GOOD": "🟡", "MODERATE": "🟠", "CRITICAL": "🔴", "COLLAPSE": "⚫"}.get(status, "●")
            report_lines.append(f"  {icon} {status:<12} {count}")
        report_lines.append("")
    
    # System details
    report_lines.append("SYSTEM DETAILS")
    report_lines.append("=" * 70)
    
    for r in results:
        icon = {"EXCELLENT": "🟢", "GOOD": "🟡", "MODERATE": "🟠", "CRITICAL": "🔴", "COLLAPSE": "⚫"}.get(r['status'], "●")
        
        report_lines.append("")
        report_lines.append(f"{icon} {r['name']}")
        report_lines.append("-" * 50)
        report_lines.append(f"  LFI:                    {r['lfi']:.4f}  [{r['status']}]")
        report_lines.append(f"  Days to Failure:        {r['days']}")
        report_lines.append(f"  Recommendation:         {r['recommendation']}")
        report_lines.append("")
        report_lines.append("  LFI Descriptors (0-1):")
        report_lines.append(f"    NIFP (Nernst-Planck):    {r['nifp']:.4f}")
        report_lines.append(f"    DHCT (Debye-Hückel):     {r['dhct']:.4f}")
        report_lines.append(f"    RKT (Butler-Volmer):     {r['rkt']:.4f}")
        report_lines.append(f"    MSC (Selectivity):       {r['msc']:.4f}")
        report_lines.append(f"    ICFD (Fractal):          {r['icfd']:.4f}")
        report_lines.append(f"    NTII (Noise):            {r['ntii']:.4f}")
        report_lines.append("")
        report_lines.append("  Physics Parameters:")
        report_lines.append(f"    Nernst-Planck Flux:     {r['flux']:.4e} mol/(m²·s)")
        report_lines.append(f"    Debye Length:           {r['debye']:.2f} nm")
        report_lines.append(f"    Exchange Current:       {r['exchange']:.4e} A/m²")
        report_lines.append("")
    
    # Alert summary
    report_lines.append("ALERT SUMMARY")
    report_lines.append("-" * 50)
    
    critical_systems = [r for r in results if r['status'] in ["CRITICAL", "COLLAPSE", "MODERATE"]]
    if critical_systems:
        report_lines.append("⚠️ Systems requiring attention:")
        for r in critical_systems:
            report_lines.append(f"  - {r['name']}: LFI={r['lfi']:.4f} [{r['status']}]")
            report_lines.append(f"    → {r['recommendation']}")
    else:
        report_lines.append("✅ All systems operating normally")
    report_lines.append("")
    
    # Recommendations summary
    report_lines.append("RECOMMENDATIONS SUMMARY")
    report_lines.append("-" * 50)
    recommendations = {}
    for r in results:
        rec = r['recommendation']
        if rec not in recommendations:
            recommendations[rec] = []
        recommendations[rec].append(r['name'])
    
    for rec, systems in recommendations.items():
        report_lines.append(f"  📌 {rec}")
        report_lines.append(f"     Systems: {', '.join(systems)}")
    report_lines.append("")
    
    # Footer
    report_lines.append("=" * 70)
    report_lines.append("End of Report")
    report_lines.append(f"Generated by ION-Logic v1.0.0")
    report_lines.append("=" * 70)
    
    # Save report
    report_path = os.path.join(results_dir, f"daily_report_{report_date}.txt")
    with open(report_path, 'w') as f:
        f.write("\n".join(report_lines))
    
    print(f"✅ Daily report saved to: {report_path}")
    
    # Also save JSON version
    json_path = os.path.join(results_dir, f"daily_report_{report_date}.json")
    with open(json_path, 'w') as f:
        json.dump({
            "date": date.isoformat(),
            "systems": results,
            "summary": {
                "total_systems": len(results),
                "average_lfi": avg_lfi if results else 0,
                "status_distribution": status_counts if results else {}
            }
        }, f, indent=2)
    
    print(f"✅ JSON data saved to: {json_path}")
    
    return report_path


if __name__ == "__main__":
    report_path = generate_daily_report()
    print(f"\n📁 Report location: {report_path}")
    
    # Display report preview
    print("\n" + "=" * 50)
    print("REPORT PREVIEW")
    print("=" * 50)
    with open(report_path, 'r') as f:
        content = f.read()
        print(content[:1500])
        if len(content) > 1500:
            print("\n... (truncated)")
