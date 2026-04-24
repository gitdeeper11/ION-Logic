"""Electrochemical environment configurations for ION-Logic.

Supported environments:
- battery_electrolyte: Li-ion / Na-ion battery electrolytes
- pem_membrane: PEM fuel cell / electrolyzer membranes
- neural_channel: Biological ion channels
- desalination: Seawater desalination (RO/ED)
- solid_state: Solid-state ionic conductors (LLZO, NASICON)
- electroplating: Industrial electroplating baths
"""

from ion_logic.environments.battery_electrolyte import BatteryElectrolyteEnvironment
from ion_logic.environments.pem_membrane import PEMMembraneEnvironment
from ion_logic.environments.neural_channel import NeuralChannelEnvironment
from ion_logic.environments.solid_state import SolidStateEnvironment

__all__ = [
    "BatteryElectrolyteEnvironment",
    "PEMMembraneEnvironment",
    "NeuralChannelEnvironment",
    "SolidStateEnvironment",
]
