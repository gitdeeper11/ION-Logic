"""Physical and electrochemical constants for ION-Logic."""

# Universal constants
FARADAY_CONSTANT = 96485.0  # C/mol
GAS_CONSTANT = 8.314  # J/(mol·K)
AVOGADRO_NUMBER = 6.02214076e23
BOLTZMANN_CONSTANT = 1.380649e-23  # J/K
ELECTRON_CHARGE = 1.60217662e-19  # C

# Temperature
STANDARD_TEMPERATURE = 298.15  # K
RT_298 = GAS_CONSTANT * STANDARD_TEMPERATURE  # ~2477.6 J/mol

# Debye-Hückel constants (water at 298.15 K)
DEBYE_HUCKEL_A_298 = 0.509  # (mol/L)^(-1/2)
DEBYE_HUCKEL_B = 3.28e-9  # m^(-1)·(mol/L)^(-1/2)

# Water properties at 298.15 K
WATER_DIELECTRIC_CONSTANT = 78.4
WATER_DENSITY = 997.0  # kg/m³

# Electrochemical
STANDARD_HYDROGEN_POTENTIAL = 0.0  # V

# ION-Logic specific
LFI_WEIGHTS = {
    "nifp": 0.26,
    "dhct": 0.22,
    "rkt": 0.20,
    "msc": 0.16,
    "icfd": 0.10,
    "ntii": 0.06,
}

LFI_THRESHOLDS = {
    "EXCELLENT": 0.20,
    "GOOD": 0.38,
    "MODERATE": 0.58,
    "CRITICAL": 0.78,
    "COLLAPSE": 1.00,
}
