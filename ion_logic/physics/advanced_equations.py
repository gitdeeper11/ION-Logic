"""Advanced physics equations: Einstein relation and Nernst equation."""

import math
from dataclasses import dataclass


@dataclass
class EinsteinRelationResult:
    """Einstein relation results."""
    diffusion_coefficient: float  # m²/s
    mobility: float  # m²/(V·s)
    thermal_voltage: float  # V


@dataclass
class NernstEquationResult:
    """Nernst equation results."""
    equilibrium_potential: float  # V
    concentration_ratio: float
    nernst_factor: float  # mV/decade


class AdvancedPhysicsEquations:
    """Advanced physics models for ion transport analysis."""
    
    F = 96485.0  # C/mol
    R = 8.314  # J/(mol·K)
    k_B = 1.380649e-23  # J/K
    
    def __init__(self, temperature: float = 298.15):
        self.T = temperature
        self.RT = self.R * self.T
        self.kT = self.k_B * self.T
    
    def einstein_relation(self, mobility: float, valence: int = 1) -> EinsteinRelationResult:
        """Einstein relation: D = μ·kT/q or D = μ·RT/(zF)
        
        Relates diffusion coefficient (D) to ionic mobility (μ).
        """
        # D = μ * RT / (zF)
        D = mobility * self.RT / (valence * self.F)
        
        # Thermal voltage: V_th = kT/q
        thermal_voltage = self.kT / self.F
        
        return EinsteinRelationResult(D, mobility, thermal_voltage)
    
    def einstein_relation_reverse(self, diffusion_coefficient: float, valence: int = 1) -> float:
        """Compute mobility from diffusion coefficient."""
        # μ = D * zF / RT
        return diffusion_coefficient * valence * self.F / self.RT
    
    def nernst_equation(
        self,
        concentration_out: float,  # mol/L
        concentration_in: float,  # mol/L
        valence: int = 1,
    ) -> NernstEquationResult:
        """Nernst equation: E = (RT/zF) ln(c_out/c_in)
        
        Calculates equilibrium potential across a membrane.
        """
        if concentration_in <= 0:
            return NernstEquationResult(0.0, float('inf'), 59.2)
        
        ratio = concentration_out / concentration_in
        nernst_factor = (self.RT / (valence * self.F)) * 1000  # mV
        
        potential = nernst_factor * math.log(ratio)
        
        # Nernst factor at 25°C is ~59.2 mV/decade for z=1
        nernst_per_decade = nernst_factor * math.log(10)
        
        return NernstEquationResult(potential, ratio, nernst_per_decade)
    
    def goldman_hodgkin_katz(
        self,
        concentrations: dict,  # {"Na": (out, in, P), "K": (out, in, P), ...}
        temperature: float = None,
    ) -> float:
        """GHK voltage equation for multiple ions.
        
        V_m = (RT/F) ln( Σ P_i·[i]_out / Σ P_i·[i]_in )
        """
        T = temperature or self.T
        RT_F = (self.R * T) / self.F
        
        numerator = 0.0
        denominator = 0.0
        
        for ion, (c_out, c_in, P) in concentrations.items():
            numerator += P * c_out
            denominator += P * c_in
        
        if denominator == 0:
            return 0.0
        
        return RT_F * math.log(numerator / denominator)
    
    def nernst_einstein_conductivity(
        self,
        diffusion_coefficient: float,
        concentration: float,  # mol/L
        valence: int = 1,
    ) -> float:
        """Nernst-Einstein relation for conductivity.
        
        σ = (z²F²/RT) · D · c
        """
        c_m3 = concentration * 1000  # convert to mol/m³
        conductivity = (valence**2 * self.F**2 / self.RT) * diffusion_coefficient * c_m3
        return conductivity  # S/m
