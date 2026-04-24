#!/usr/bin/env python
"""Quick start example for ION-Logic."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.core.lfi import LFIComputer
from ion_logic.core.nifp import NIFPDescriptor
from ion_logic.core.dhct import DHCTDescriptor
from ion_logic.core.rkt import RKTDescriptor
from ion_logic.core.icfd import ICFDDescriptor
from ion_logic.environments import BatteryElectrolyteEnvironment


def main():
    print("=" * 60)
    print("ION-Logic Quick Start Example")
    print("=" * 60)

    # Create environment
    env = BatteryElectrolyteEnvironment(
        electrolyte="LiPF6_EC_DMC",
        concentration=1.0,
        temperature=298.15,
        cycling_rate="2C",  # Fast charging
    )
    print(f"\nEnvironment: {env.electrolyte} at {env.concentration} M, {env.cycling_rate}")

    # Compute LFI
    computer = LFIComputer(temperature=env.temperature)
    result = computer.compute(
        concentration=env.concentration,
        concentration_gradient=0.2,
        potential_gradient=15.0,
        overpotential=0.08,
        fractal_dimension=1.65,
    )

    print(f"\n📊 LFI Result: {result.lfi:.4f} [{result.status}]")
    print(f"⏰ Days to predicted failure: {result.days_to_failure}")
    print(f"💡 Recommendation: {result.intervention_recommendation}")

    print("\n📈 Descriptor breakdown:")
    print(f"   NIFP: {result.nifp:.4f} (Neural Ion-Flux Path)")
    print(f"   DHCT: {result.dhct:.4f} (Debye-Hückel Coupling)")
    print(f"   RKT:  {result.rkt:.4f} (Redox Kinetic Tensor)")
    print(f"   MSC:  {result.msc:.4f} (Membrane Selectivity)")
    print(f"   ICFD: {result.icfd:.4f} (Ion Conc. Fractal Dim.)")
    print(f"   NTII: {result.ntii:.4f} (Noise-Transport Inhibition)")

    # Individual descriptor examples
    print("\n" + "=" * 60)
    print("Individual Descriptor Calculations")
    print("=" * 60)

    nifp_desc = NIFPDescriptor(temperature=298.15)
    nifp_result = nifp_desc.compute(1.0, 0.1, 10.0)
    print(f"NIFP: {nifp_result.value:.4e} [{nifp_result.status}]")

    dhct_desc = DHCTDescriptor()
    dhct_result = dhct_desc.compute(1, 1, 1.0, 165.0)
    print(f"DHCT: {dhct_result.value:.4f} [{dhct_result.status}]")

    rkt_desc = RKTDescriptor()
    rkt_result = rkt_desc.compute(0.05)
    print(f"RKT: {rkt_result.value:.4f} [{rkt_result.status}]")

    icfd_desc = ICFDDescriptor()
    icfd_result = icfd_desc.compute_fractal_dimension(1.75)
    print(f"ICFD: {icfd_result.value:.4f} [{icfd_result.status}]")

    print("\n✅ ION-Logic is ready for use!")
    print("📚 For more examples, see the notebooks/ directory")
    print("🌐 Dashboard: https://ion-logic.netlify.app")


if __name__ == "__main__":
    main()
