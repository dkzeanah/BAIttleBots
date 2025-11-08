"""
Geodesic Dome Builder - A comprehensive dome design and construction management system.

This package provides tools for:
- Parametric geodesic dome design
- Material and component management
- Cost and time calculations
- 3D visualization
- Database persistence
"""

__version__ = "0.1.0"
__author__ = "Geodesic Dome Builder Team"

from dome_builder.core.components import Strut, Panel, Frame, Dome
from dome_builder.core.materials import Material, MaterialType
from dome_builder.core.geometry import GeodesicCalculator

__all__ = [
    'Strut', 'Panel', 'Frame', 'Dome',
    'Material', 'MaterialType',
    'GeodesicCalculator'
]
