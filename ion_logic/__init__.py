"""ION-Logic: Neural Ion-Kinetic Intelligence for Electrochemical Flow Prediction.

A physics-informed AI framework for Lambda-Flow Index computation,
Nernst-Planck neural transport modeling, and redox kinetic tensor prediction
in complex electrochemical and biological ion-conducting environments.
"""

__version__ = "1.0.0"
__doi__ = "10.5281/zenodo.19702569"
__author__ = "Samir Baladi"
__email__ = "gitdeeper@gmail.com"

from ion_logic.core.lfi import LFIComputer
from ion_logic.core.nifp import NIFPDescriptor
from ion_logic.core.dhct import DHCTDescriptor
from ion_logic.core.rkt import RKTDescriptor
from ion_logic.core.icfd import ICFDDescriptor

__all__ = [
    "LFIComputer",
    "NIFPDescriptor",
    "DHCTDescriptor",
    "RKTDescriptor",
    "ICFDDescriptor",
]
