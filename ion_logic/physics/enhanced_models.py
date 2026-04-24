"""Enhanced physics-based models for ion transport."""

import math
from dataclasses import dataclass
from typing import Optional


@dataclass
class NernstPlanckResult:
    """Nernst-Planck equation results."""
    flux: float  # mol/(m²·s)
    diffusion_term: float
    migration_term: float
    convection_term: float


@dataclass
class DebyeHuckelResult:
    """Debye-Hückel theory results."""
    activity_coefficient: float
    debye_length: float  # nm
    ionic_strength: float  # M


@dataclass
class ButlerVolmerResult:
    """Butler-Volmer kinetics results."""
    current_density: float  # A/m²
    exchange_current: float
    overpotential: float
    tafel_slope_anodic: float
    tafel_slope_cathodic: float


class EnhancedPhysicsModels:
    """Enhanced physics models for ion transport analysis."""
    
    F = 96485.0
    R = 8.314
    epsilon_r = 78.4
    epsilon_0 = 8.854e-12
    
    def __init__(self, temperature: float = 298.15):
        self.T = temperature
        self.RT = self.R * self.T
        self.kT = 1.380649e-23 * temperature
        self.beta = 1.0 / (self.kT)
    
    def nernst_planck(
        self,
        concentration: float,  # mol/m³
        gradient: float,  # mol/m⁴
        potential_gradient: float,  # V/m
        diffusion_coefficient: float,  # m²/s
        valence: int = 1,
        convection_velocity: float = 0.0,
    ) -> NernstPlanckResult:
        """Solve Nernst-Planck equation for ion flux."""
        diffusion = -diffusion_coefficient * gradient
        migration = -(valence * self.F / self.RT) * diffusion_coefficient * concentration * potential_gradient
        convection = concentration * convection_velocity
        flux = diffusion + migration + convection
        
        return NernstPlanckResult(flux, diffusion, migration, convection)
    
    def debye_huckel(
        self,
        concentration: float,  # mol/L
        mean_ionic_diameter: float = 0.35,  # nm
        valence_plus: int = 1,
        valence_minus: int = 1,
    ) -> DebyeHuckelResult:
        """Extended Debye-Hückel activity coefficient."""
        I = concentration  # ionic strength for 1:1 electrolyte
        sqrt_I = math.sqrt(max(0.0, I))
        
        # Debye-Hückel constants for water at 25°C
        A = 0.509
        B = 3.28
        
        # Mean ionic diameter in Angstroms (convert from nm)
        a = mean_ionic_diameter * 10
        
        denominator = 1.0 + B * a * sqrt_I
        if denominator > 0:
            log_gamma = -A * abs(valence_plus * valence_minus) * sqrt_I / denominator
            gamma = 10 ** log_gamma
        else:
            gamma = 1.0
        
        # Debye length
        if I > 0:
            kappa = math.sqrt(2 * self.F ** 2 * I * 1000 / (self.epsilon_r * self.epsilon_0 * self.RT))
            debye_length = 1 / kappa * 1e9  # nm
        else:
            debye_length = float('inf')
        
        return DebyeHuckelResult(gamma, debye_length, I)
    
    def butler_volmer(
        self,
        overpotential: float,  # V
        exchange_current: float,  # A/m²
        symmetry_factor: float = 0.5,
    ) -> ButlerVolmerResult:
        """Butler-Volmer kinetics equation."""
        alpha = symmetry_factor
        F_RT = self.F / self.RT
        
        anodic = math.exp(alpha * F_RT * overpotential)
        cathodic = math.exp(-(1 - alpha) * F_RT * overpotential)
        
        current = exchange_current * (anodic - cathodic)
        
        # Tafel slopes (mV/decade)
        tafel_anodic = (self.RT / (alpha * self.F)) * math.log(10) * 1000
        tafel_cathodic = (self.RT / ((1 - alpha) * self.F)) * math.log(10) * 1000
        
        return ButlerVolmerResult(current, exchange_current, overpotential, tafel_anodic, tafel_cathodic)
    
    def estimate_diffusion_from_eis(
        self,
        warburg_coefficient: float,  # Ohm/√Hz
        concentration: float,  # mol/m³
        area: float = 1e-4,  # m²
    ) -> float:
        """Estimate diffusion coefficient from Warburg coefficient."""
        # σ = RT/(n²F²A√2) * (1/D^{1/2} * 1/c)
        n = 1
        term = self.RT / (n**2 * self.F**2 * area * math.sqrt(2))
        if warburg_coefficient > 0 and concentration > 0:
            D = (term / (warburg_coefficient * concentration)) ** 2
        else:
            D = 1e-10
        return min(1e-7, max(1e-12, D))
    
    def estimate_exchange_current_from_rct(
        self,
        rct: float,  # Ohm
        area: float = 1e-4,  # m²
    ) -> float:
        """Estimate exchange current from charge transfer resistance."""
        # Rct = RT/(nF i_0 A)
        if rct > 0 and area > 0:
            i_0 = self.RT / (self.F * rct * area)
        else:
            i_0 = 0.001
        return i_0
