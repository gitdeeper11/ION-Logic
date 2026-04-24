"""Direct physics integration: EIS to LFI via Nernst-Planck and Butler-Volmer.

This module provides direct coupling between EIS measurements and fundamental
physics equations:
- Nernst-Planck equation for ion transport (NIFP)
- Debye-Hückel theory for activity coefficients (DHCT)
- Butler-Volmer equation for electrode kinetics (RKT)
"""

import math
from dataclasses import dataclass
from typing import Optional, Tuple

from ion_logic.eis.eis_parser import EISSpectrum
from ion_logic.eis.nyquist_analyzer import NyquistAnalyzer, NyquistParameters


@dataclass
class PhysicsIntegratedResult:
    """Complete physics-integrated LFI result."""
    lfi: float
    status: str
    days_to_failure: int
    recommendation: str
    
    # Physics parameters
    nernst_planck_flux: float  # mol/(m²·s)
    debye_length: float  # nm
    exchange_current: float  # A/m²
    tafel_slope_anodic: float  # mV/dec
    tafel_slope_cathodic: float  # mV/dec
    
    # Descriptors
    nifp: float
    dhct: float
    rkt: float
    msc: float
    icfd: float
    ntii: float


class PhysicsIntegratedConverter:
    """Direct physics integration: EIS → Nernst-Planck → Butler-Volmer → LFI.
    
    Physical workflow:
    1. EIS → Rs, Rct, Warburg
    2. Warburg → Diffusion coefficient (Nernst-Planck)
    3. Rs, Rct → Exchange current (Butler-Volmer)
    4. Diffusion + Exchange current → NIFP, DHCT, RKT
    5. Weighted combination → LFI
    """
    
    # Physical constants
    F = 96485.0  # C/mol
    R = 8.314  # J/(mol·K)
    T = 298.15  # K (standard)
    RT = R * T
    F_RT = F / RT
    
    # LFI weights from paper
    WEIGHTS = {
        "nifp": 0.26,
        "dhct": 0.22,
        "rkt": 0.20,
        "msc": 0.16,
        "icfd": 0.10,
        "ntii": 0.06,
    }
    
    def __init__(self, temperature: float = 298.15, electrode_area: float = 1e-4):
        self.T = temperature
        self.RT = self.R * self.T
        self.F_RT = self.F / self.RT
        self.area = electrode_area  # m²
        self.analyzer = NyquistAnalyzer()
    
    def convert(self, spectrum: EISSpectrum) -> PhysicsIntegratedResult:
        """Convert EIS directly to LFI using physics equations."""
        
        # Step 1: Extract EIS parameters
        eis = self.analyzer.analyze(spectrum)
        
        # Step 2: Compute diffusion coefficient from Warburg coefficient
        # Nernst-Planck: D = (RT/(n²F²A√2))² / (σ·c)²
        D = self._warburg_to_diffusion(eis.warburg_coefficient, spectrum.concentration)
        
        # Step 3: Compute exchange current from Rct
        # Butler-Volmer: i_0 = RT/(nF·A·Rct)
        i_0 = self._rct_to_exchange_current(eis.charge_transfer_resistance)
        
        # Step 4: Compute NIFP from Nernst-Planck equation
        nifp = self._compute_nifp(D, eis, spectrum)
        
        # Step 5: Compute DHCT from Debye-Hückel theory
        dhct = self._compute_dhct(eis, spectrum)
        
        # Step 6: Compute RKT from Butler-Volmer equation
        rkt, i_0_actual, tafel_a, tafel_c = self._compute_rkt(i_0, eis)
        
        # Step 7: Compute other descriptors
        msc = self._compute_msc(eis)
        icfd = self._compute_icfd(eis)
        ntii = self._compute_ntii(eis)
        
        # Step 8: Compute LFI
        lfi = (self.WEIGHTS["nifp"] * nifp +
               self.WEIGHTS["dhct"] * dhct +
               self.WEIGHTS["rkt"] * rkt +
               self.WEIGHTS["msc"] * msc +
               self.WEIGHTS["icfd"] * icfd +
               self.WEIGHTS["ntii"] * ntii)
        
        # Step 9: Determine status and recommendation
        status, days, rec = self._get_status_and_recommendation(lfi, dhct, rkt)
        
        # Step 10: Compute Nernst-Planck flux for output
        flux = self._compute_nernst_planck_flux(D, eis, spectrum)
        
        return PhysicsIntegratedResult(
            lfi=lfi,
            status=status,
            days_to_failure=days,
            recommendation=rec,
            nernst_planck_flux=flux,
            debye_length=self._compute_debye_length(spectrum.concentration),
            exchange_current=i_0_actual,
            tafel_slope_anodic=tafel_a,
            tafel_slope_cathodic=tafel_c,
            nifp=nifp,
            dhct=dhct,
            rkt=rkt,
            msc=msc,
            icfd=icfd,
            ntii=ntii,
        )
    
    def _warburg_to_diffusion(self, sigma: float, concentration: float) -> float:
        """Convert Warburg coefficient to diffusion coefficient (Nernst-Planck).
        
        Warburg: σ = RT/(n²F²A√2) * (1/√D) * (1/c)
        Therefore: D = (RT/(n²F²A√2))² / (σ·c)²
        """
        n = 1  # electron number
        if sigma <= 0 or concentration <= 0:
            return 1e-10
        
        term = self.RT / (n**2 * self.F**2 * self.area * math.sqrt(2))
        D = (term / (sigma * concentration)) ** 2
        # Clamp to reasonable range
        return max(1e-12, min(1e-8, D))
    
    def _rct_to_exchange_current(self, rct: float) -> float:
        """Convert charge transfer resistance to exchange current (Butler-Volmer).
        
        Rct = RT/(nF·A·i_0)
        Therefore: i_0 = RT/(nF·A·Rct)
        """
        n = 1
        if rct <= 0:
            return 1e-3
        
        i_0 = self.RT / (n * self.F * self.area * rct)
        return max(1e-6, min(1e-1, i_0))
    
    def _compute_nifp(self, D: float, eis: NyquistParameters, spectrum: EISSpectrum) -> float:
        """Compute NIFP from Nernst-Planck equation.
        
        NIFP = -D·∇c - (zF/RT)·D·c·∇φ
        ∇c ∝ Rct/Rs (concentration gradient from EIS)
        ∇φ ∝ 1/Rs (potential gradient)
        """
        # Estimate gradients from EIS
        if eis.solution_resistance > 0:
            grad_c = min(1.0, eis.charge_transfer_resistance / (eis.solution_resistance * 100))
            grad_phi = min(100.0, 10.0 / eis.solution_resistance)
        else:
            grad_c = 0.1
            grad_phi = 10.0
        
        c = spectrum.concentration * 1000  # convert to mol/m³
        
        # Nernst-Planck terms
        diffusion = D * grad_c
        migration = (self.F_RT) * D * c * grad_phi
        
        nifp_raw = diffusion + migration
        nifp_norm = min(1.0, max(0.0, nifp_raw / 1e-6))
        return nifp_norm
    
    def _compute_dhct(self, eis: NyquistParameters, spectrum: EISSpectrum) -> float:
        """Compute DHCT from Debye-Hückel theory.
        
        DHCT ∝ 1/(1 + Ba√I) where I = concentration
        Also affected by Rs (higher Rs → lower conductivity → lower DHCT)
        """
        I = spectrum.concentration  # ionic strength
        sqrt_I = math.sqrt(max(0.0, I))
        
        # Debye-Hückel parameters
        A = 0.509
        B = 3.28
        a = 0.35  # nm (mean ionic diameter)
        
        denom = 1.0 + B * a * sqrt_I
        dhct_debye = 1.0 / denom if denom > 0 else 1.0
        
        # Rs correction (higher Rs = worse conductivity)
        if eis.solution_resistance > 0:
            rs_factor = 1.0 / (1.0 + eis.solution_resistance / 20.0)
        else:
            rs_factor = 1.0
        
        dhct = dhct_debye * rs_factor
        return min(1.0, max(0.0, dhct))
    
    def _compute_rkt(self, i_0: float, eis: NyquistParameters) -> Tuple[float, float, float, float]:
        """Compute RKT from Butler-Volmer equation.
        
        RKT = i_0·[exp(αFη/RT) - exp(-(1-α)Fη/RT)]
        Overpotential η estimated from Rct (higher Rct = higher η)
        """
        alpha = 0.5  # symmetry factor
        
        # Estimate overpotential from Rct
        # Higher Rct = higher overpotential (worse kinetics)
        eta = min(0.3, eis.charge_transfer_resistance / 500.0)
        
        # Butler-Volmer equation
        anodic = math.exp(alpha * self.F_RT * eta)
        cathodic = math.exp(-(1 - alpha) * self.F_RT * eta)
        
        rkt_raw = i_0 * (anodic - cathodic)
        
        # Normalize: optimal RKT around 0.5-1.0
        rkt_norm = min(1.0, max(0.0, rkt_raw * 10))
        
        # Calculate Tafel slopes (mV/decade)
        tafel_anodic = (self.RT / (alpha * self.F)) * math.log(10) * 1000
        tafel_cathodic = (self.RT / ((1 - alpha) * self.F)) * math.log(10) * 1000
        
        return rkt_norm, i_0, tafel_anodic, tafel_cathodic
    
    def _compute_msc(self, eis: NyquistParameters) -> float:
        """Compute Membrane Selectivity Coefficient."""
        # Higher coherence = better selectivity
        return min(1.0, max(0.0, eis.coherence_length))
    
    def _compute_icfd(self, eis: NyquistParameters) -> float:
        """Compute Ion Concentration Fractal Dimension."""
        # Higher Warburg = more diffusion limitation = lower fractal dimension
        if eis.warburg_coefficient > 0:
            icfd = 1.0 / (1.0 + eis.warburg_coefficient / 20.0)
        else:
            icfd = 0.5
        return min(1.0, max(0.0, icfd))
    
    def _compute_ntii(self, eis: NyquistParameters) -> float:
        """Compute Noise-Transport Inhibition Index."""
        # Baseline optimal is 0.37, higher Warburg increases NTII
        ntii = 0.37 + eis.warburg_coefficient / 100.0
        return min(1.0, max(0.0, ntii))
    
    def _compute_debye_length(self, concentration: float) -> float:
        """Compute Debye length in nanometers."""
        I = concentration
        if I <= 0:
            return 10.0
        
        # Debye length in water at 25°C: κ⁻¹ ≈ 0.304/√I nm
        debye = 0.304 / math.sqrt(I)
        return min(100.0, max(0.1, debye))
    
    def _compute_nernst_planck_flux(self, D: float, eis: NyquistParameters, spectrum: EISSpectrum) -> float:
        """Compute total ion flux from Nernst-Planck equation."""
        if eis.solution_resistance > 0:
            grad_c = eis.charge_transfer_resistance / (eis.solution_resistance * 100)
            grad_phi = 10.0 / eis.solution_resistance
        else:
            grad_c = 0.1
            grad_phi = 10.0
        
        c = spectrum.concentration * 1000
        
        J_diffusion = D * grad_c
        J_migration = (self.F_RT) * D * c * grad_phi
        
        return J_diffusion + J_migration
    
    def _get_status_and_recommendation(self, lfi: float, dhct: float, rkt: float) -> Tuple[str, int, str]:
        """Determine status, days to failure, and recommendation."""
        if lfi < 0.20:
            status = "EXCELLENT"
            days = 90
            rec = "Continue standard ionic coherence monitoring"
        elif lfi < 0.38:
            status = "GOOD"
            days = 60
            rec = "Schedule seasonal impedance spectroscopy review"
        elif lfi < 0.58:
            status = "MODERATE"
            days = 38
            if dhct < 0.4:
                rec = "Adjust electrolyte concentration or ionic strength"
            elif rkt < 0.3:
                rec = "Inspect electrode surfaces for contamination"
            else:
                rec = "Electrolyte redesign planning required"
        elif lfi < 0.78:
            status = "CRITICAL"
            days = 14
            rec = "Emergency transport recalibration - reduce current density"
        else:
            status = "COLLAPSE"
            days = 3
            rec = "IMMEDIATE IONIC RECOVERY PROTOCOL"
        
        return status, days, rec
