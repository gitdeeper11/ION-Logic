"""Electrochemical Impedance Spectroscopy (EIS) module."""

from ion_logic.eis.eis_parser import EISParser, EISSpectrum, EISPoint
from ion_logic.eis.nyquist_analyzer import NyquistAnalyzer, NyquistParameters
from ion_logic.eis.eis_to_lfi import EISToLFIConverter, EISToLFIResult
from ion_logic.eis.eis_to_lfi_improved import ImprovedEISToLFIConverter, PhysicsParameters
from ion_logic.eis.physics_integrated_converter import PhysicsIntegratedConverter, PhysicsIntegratedResult

__all__ = [
    "EISParser",
    "EISSpectrum",
    "EISPoint",
    "NyquistAnalyzer",
    "NyquistParameters",
    "EISToLFIConverter",
    "EISToLFIResult",
    "ImprovedEISToLFIConverter",
    "PhysicsParameters",
    "PhysicsIntegratedConverter",
    "PhysicsIntegratedResult",
]
