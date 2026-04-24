#!/usr/bin/env python
"""Complete EIS analysis with Plotly interactive graphs."""

import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.eis import EISParser, ImprovedEISToLFIConverter


def create_nyquist_plotly(spectrum, lfi_result, save_path):
    """Create interactive Nyquist plot using Plotly."""
    try:
        import plotly.graph_objects as go
        import plotly.io as pio
        
        z_real = [p.Z_real for p in spectrum.points]
        z_imag = [-p.Z_imag for p in spectrum.points]
        frequencies = [p.frequency for p in spectrum.points]
        
        # Color based on LFI status
        colors = {
            "EXCELLENT": "#00cc44",
            "GOOD": "#88cc00",
            "MODERATE": "#ffaa00",
            "CRITICAL": "#ff4400",
            "COLLAPSE": "#cc0000",
        }
        color = colors.get(lfi_result.status, "#0066cc")
        
        # Create figure
        fig = go.Figure()
        
        # Add EIS data trace
        fig.add_trace(go.Scatter(
            x=z_real,
            y=z_imag,
            mode='lines+markers',
            name='EIS Data',
            line=dict(color=color, width=2),
            marker=dict(size=6, color=color),
            text=[f'Freq: {f:.2f} Hz<br>Z_real: {r:.2f} Ω<br>Z_imag: {i:.2f} Ω' 
                  for f, r, i in zip(frequencies, z_real, z_imag)],
            hoverinfo='text'
        ))
        
        # Add origin line
        fig.add_trace(go.Scatter(
            x=[0, max(z_real)],
            y=[0, 0],
            mode='lines',
            name='Real Axis',
            line=dict(color='gray', width=1, dash='dash'),
            hoverinfo='none'
        ))
        
        # Update layout
        fig.update_layout(
            title=dict(
                text=f"Nyquist Plot - {spectrum.platform_id}<br>LFI = {lfi_result.lfi:.4f} [{lfi_result.status}]",
                font=dict(size=14)
            ),
            xaxis_title="Z_real (Ohm)",
            yaxis_title="-Z_imag (Ohm)",
            template="plotly_dark",
            width=800,
            height=600,
            hovermode='closest',
            showlegend=True,
        )
        
        # Add annotation box
        fig.add_annotation(
            x=0.02,
            y=0.98,
            xref="paper",
            yref="paper",
            text=f"<b>LFI: {lfi_result.lfi:.4f}</b><br>Status: {lfi_result.status}<br>Days to failure: {lfi_result.days_to_failure}",
            showarrow=False,
            font=dict(size=10),
            bgcolor=color,
            bordercolor="white",
            borderwidth=1,
            opacity=0.8
        )
        
        # Save as HTML
        fig.write_html(save_path)
        return True
    except Exception as e:
        print(f"  Plotly error: {e}")
        return False


def main():
    print("=" * 60)
    print("ION-Logic: Complete EIS Analysis with Plotly")
    print("=" * 60)
    
    parser = EISParser()
    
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
        
        print(f"\n📊 EIS Parameters:")
        print(f"  Rs (Solution Resistance):      {eis_params.solution_resistance:.2f} Ohm")
        print(f"  Rct (Charge Transfer):         {eis_params.charge_transfer_resistance:.2f} Ohm")
        print(f"  Warburg Coefficient:           {eis_params.warburg_coefficient:.2f} Ohm/√Hz")
        print(f"  Ionic Coherence:               {eis_params.coherence_length:.3f}")
        
        print(f"\n🔬 Physics-Based Parameters:")
        print(f"  Diffusion Coefficient:         {physics.diffusion_coefficient:.2e} m²/s")
        print(f"  Ionic Strength:                {physics.ionic_strength:.3f} M")
        print(f"  Debye Length:                  {physics.debye_length:.2f} nm")
        print(f"  Exchange Current:              {physics.exchange_current:.2e} A/m²")
        
        print(f"\n📈 LFI Result:")
        print(f"  LFI = {lfi_result.lfi:.4f}  [{lfi_result.status}]")
        print(f"  Days to Failure:               {lfi_result.days_to_failure}")
        print(f"  Recommendation:                {lfi_result.intervention_recommendation}")
        
        print(f"\n📊 Descriptor Values:")
        print(f"  NIFP: {lfi_result.nifp:.4f}  (Neural Ion-Flux Path)")
        print(f"  DHCT: {lfi_result.dhct:.4f}  (Debye-Huckel Coupling)")
        print(f"  RKT:  {lfi_result.rkt:.4f}  (Redox Kinetic Tensor)")
        print(f"  MSC:  {lfi_result.msc:.4f}  (Membrane Selectivity)")
        print(f"  ICFD: {lfi_result.icfd:.4f}  (Ion Conc. Fractal Dim.)")
        print(f"  NTII: {lfi_result.ntii:.4f}  (Noise-Transport Inhibition)")
        
        # Create interactive plot
        os.makedirs("results/plots", exist_ok=True)
        plot_path = f"results/plots/{name.replace(' ', '_')}_nyquist.html"
        if create_nyquist_plotly(spectrum, lfi_result, plot_path):
            print(f"\n📁 Interactive plot saved: {plot_path}")
        
        results.append((name, lfi_result, eis_params, physics))
    
    # Summary table
    print("\n" + "=" * 60)
    print("SUMMARY - LFI Comparison Across Systems")
    print("=" * 60)
    print(f"{'System':<25} {'LFI':<10} {'Status':<15} {'Days':<10}")
    print("-" * 60)
    for name, result, _, _ in results:
        print(f"{name:<25} {result.lfi:<10.4f} {result.status:<15} {result.days_to_failure:<10}")
    
    # Best and worst performers
    if results:
        best = min(results, key=lambda x: x[1].lfi)
        worst = max(results, key=lambda x: x[1].lfi)
        print("\n" + "=" * 60)
        print("📊 ANALYSIS INSIGHTS")
        print("=" * 60)
        print(f"✓ Best performing: {best[0]} (LFI = {best[1].lfi:.4f} [{best[1].status}])")
        print(f"✗ Most degraded:  {worst[0]} (LFI = {worst[1].lfi:.4f} [{worst[1].status}])")
        
        # Physics insights
        print("\n🔬 Physics Insights:")
        for name, result, params, physics in results:
            print(f"\n  {name}:")
            print(f"    Debye Length: {physics.debye_length:.1f} nm  |  Exchange Current: {physics.exchange_current:.2e} A/m²")
            if physics.debye_length < 1.0:
                print(f"    ⚠️  Very short Debye length - strong ion-ion correlations")
            if physics.exchange_current < 0.01:
                print(f"    ⚠️  Low exchange current - poor electrode kinetics")
    
    print("\n✅ Analysis complete!")
    print("\n📁 Results saved in:")
    print("   - results/plots/*.html (interactive Nyquist plots)")
    print("   - Open HTML files in browser to view interactive graphs")


if __name__ == "__main__":
    main()
