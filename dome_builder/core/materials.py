"""
Material definitions and properties for dome construction.

This module defines various material types, their properties, costs, and characteristics.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Optional, List
import json


class MaterialType(Enum):
    """Enumeration of available material types."""
    WOODEN_PLANK = "wooden_plank"
    WOODEN_DOWEL = "wooden_dowel"
    TREE_LOG = "tree_log"
    METAL_TUBE = "metal_tube"
    METAL_CYLINDER = "metal_cylinder"
    METAL_SQUARE = "metal_square"
    PVC = "pvc"
    ACRYLIC = "acrylic"
    POLYCARBONATE = "polycarbonate"
    BAMBOO = "bamboo"
    CARBON_FIBER = "carbon_fiber"
    ALUMINUM = "aluminum"
    STEEL = "steel"
    CUSTOM = "custom"


@dataclass
class Material:
    """
    Represents a material used in dome construction.

    Attributes:
        name: Material name/identifier
        material_type: Type of material
        cost_per_unit: Cost per unit length ($/unit)
        unit: Unit of measurement (inches, cm, feet, etc.)
        weight_per_unit: Weight per unit length (lbs, kg, etc.)
        cross_section_type: Shape of cross-section (circular, square, rectangular)
        dimensions: Dict of dimensional properties (diameter, width, height, thickness, etc.)
        tensile_strength: Material tensile strength (PSI, MPa, etc.)
        color: Visual color for rendering (RGB tuple or hex)
        properties: Additional custom properties
    """
    name: str
    material_type: MaterialType
    cost_per_unit: float
    unit: str = "inches"
    weight_per_unit: float = 0.0
    cross_section_type: str = "circular"  # circular, square, rectangular, custom
    dimensions: Dict[str, float] = field(default_factory=dict)  # diameter, width, height, thickness
    tensile_strength: float = 0.0  # PSI or MPa
    color: tuple = (200, 200, 200)  # RGB for rendering
    texture: str = "smooth"  # smooth, rough, textured, wood_grain, etc.
    properties: Dict = field(default_factory=dict)
    construction_time_per_unit: float = 0.0  # minutes per unit length
    supplier: str = ""
    notes: str = ""

    def get_cross_sectional_area(self) -> float:
        """Calculate cross-sectional area based on dimensions."""
        import math

        if self.cross_section_type == "circular":
            diameter = self.dimensions.get("diameter", 0)
            return math.pi * (diameter / 2) ** 2

        elif self.cross_section_type == "square":
            side = self.dimensions.get("side", 0)
            return side ** 2

        elif self.cross_section_type == "rectangular":
            width = self.dimensions.get("width", 0)
            height = self.dimensions.get("height", 0)
            return width * height

        return 0.0

    def get_cost_for_length(self, length: float) -> float:
        """Calculate cost for a given length of material."""
        return self.cost_per_unit * length

    def get_weight_for_length(self, length: float) -> float:
        """Calculate weight for a given length of material."""
        return self.weight_per_unit * length

    def get_construction_time(self, length: float) -> float:
        """Calculate construction time for a given length (in minutes)."""
        return self.construction_time_per_unit * length

    def to_dict(self) -> Dict:
        """Convert material to dictionary for serialization."""
        return {
            'name': self.name,
            'material_type': self.material_type.value,
            'cost_per_unit': self.cost_per_unit,
            'unit': self.unit,
            'weight_per_unit': self.weight_per_unit,
            'cross_section_type': self.cross_section_type,
            'dimensions': self.dimensions,
            'tensile_strength': self.tensile_strength,
            'color': self.color,
            'texture': self.texture,
            'properties': self.properties,
            'construction_time_per_unit': self.construction_time_per_unit,
            'supplier': self.supplier,
            'notes': self.notes
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Material':
        """Create material from dictionary."""
        data = data.copy()
        data['material_type'] = MaterialType(data['material_type'])
        data['color'] = tuple(data['color']) if isinstance(data['color'], list) else data['color']
        return cls(**data)

    def __repr__(self) -> str:
        return f"Material({self.name}, type={self.material_type.value}, cost=${self.cost_per_unit}/{self.unit})"


class MaterialLibrary:
    """
    A library of pre-defined and custom materials.

    This class manages a collection of materials and provides utilities
    for adding, retrieving, and managing material definitions.
    """

    def __init__(self):
        self.materials: Dict[str, Material] = {}
        self._load_default_materials()

    def _load_default_materials(self):
        """Load default material definitions."""

        # Wooden materials
        self.add_material(Material(
            name="Pine Wooden Dowel 3/8\"",
            material_type=MaterialType.WOODEN_DOWEL,
            cost_per_unit=0.05,  # $0.05 per inch
            unit="inches",
            weight_per_unit=0.002,  # lbs per inch
            cross_section_type="circular",
            dimensions={"diameter": 0.375},
            tensile_strength=8000,  # PSI
            color=(222, 184, 135),  # Burlywood
            texture="wood_grain",
            construction_time_per_unit=0.1,  # minutes per inch (cutting, sanding)
            supplier="Hardware Store",
            notes="Common pine dowel, good for small domes"
        ))

        self.add_material(Material(
            name="Oak Wooden Plank 1x2\"",
            material_type=MaterialType.WOODEN_PLANK,
            cost_per_unit=0.15,  # $0.15 per inch
            unit="inches",
            weight_per_unit=0.01,
            cross_section_type="rectangular",
            dimensions={"width": 1.0, "height": 2.0},
            tensile_strength=12000,  # PSI
            color=(205, 133, 63),  # Peru
            texture="wood_grain",
            construction_time_per_unit=0.15,
            supplier="Lumber Yard"
        ))

        # Metal materials
        self.add_material(Material(
            name="Aluminum Tube 1/2\"",
            material_type=MaterialType.ALUMINUM,
            cost_per_unit=0.25,
            unit="inches",
            weight_per_unit=0.008,
            cross_section_type="circular",
            dimensions={"diameter": 0.5, "wall_thickness": 0.065},
            tensile_strength=45000,  # PSI
            color=(192, 192, 192),  # Silver
            texture="smooth",
            construction_time_per_unit=0.2,
            supplier="Metal Supply Co."
        ))

        self.add_material(Material(
            name="Steel Square Tube 1x1\"",
            material_type=MaterialType.STEEL,
            cost_per_unit=0.40,
            unit="inches",
            weight_per_unit=0.03,
            cross_section_type="square",
            dimensions={"side": 1.0, "wall_thickness": 0.065},
            tensile_strength=65000,  # PSI
            color=(105, 105, 105),  # Dim gray
            texture="smooth",
            construction_time_per_unit=0.25,
            supplier="Steel Supplier"
        ))

        # PVC
        self.add_material(Material(
            name="PVC Pipe 1/2\" Schedule 40",
            material_type=MaterialType.PVC,
            cost_per_unit=0.03,
            unit="inches",
            weight_per_unit=0.004,
            cross_section_type="circular",
            dimensions={"diameter": 0.84, "wall_thickness": 0.109},
            tensile_strength=7000,  # PSI
            color=(255, 255, 255),  # White
            texture="smooth",
            construction_time_per_unit=0.05,
            supplier="Plumbing Supply"
        ))

        # Acrylic / Polycarbonate (for panels)
        self.add_material(Material(
            name="Clear Acrylic Sheet 1/8\"",
            material_type=MaterialType.ACRYLIC,
            cost_per_unit=2.0,  # $ per square inch
            unit="square_inches",
            weight_per_unit=0.015,  # lbs per square inch
            cross_section_type="rectangular",
            dimensions={"thickness": 0.125},
            tensile_strength=10000,  # PSI
            color=(220, 220, 255, 180),  # Semi-transparent blue
            texture="transparent",
            construction_time_per_unit=0.3,
            supplier="Plastics Store"
        ))

        self.add_material(Material(
            name="Polycarbonate Panel 1/4\"",
            material_type=MaterialType.POLYCARBONATE,
            cost_per_unit=2.5,
            unit="square_inches",
            weight_per_unit=0.018,
            cross_section_type="rectangular",
            dimensions={"thickness": 0.25},
            tensile_strength=9500,  # PSI
            color=(200, 220, 255, 150),
            texture="transparent",
            construction_time_per_unit=0.35,
            supplier="Plastics Store"
        ))

        # Bamboo
        self.add_material(Material(
            name="Bamboo Pole 1\"",
            material_type=MaterialType.BAMBOO,
            cost_per_unit=0.08,
            unit="inches",
            weight_per_unit=0.005,
            cross_section_type="circular",
            dimensions={"diameter": 1.0, "wall_thickness": 0.15},
            tensile_strength=15000,  # PSI
            color=(218, 165, 32),  # Goldenrod
            texture="natural",
            construction_time_per_unit=0.12,
            supplier="Natural Materials Co."
        ))

        # Example from user: 24 sticks for 12 dollars = 240 inches long of ~3/8d hot glue
        self.add_material(Material(
            name="Hot Glue Stick 3/8\"",
            material_type=MaterialType.CUSTOM,
            cost_per_unit=0.05,  # $12 / 240 inches = $0.05 per inch
            unit="inches",
            weight_per_unit=0.001,
            cross_section_type="circular",
            dimensions={"diameter": 0.375},
            tensile_strength=500,  # PSI (low, hot glue is not structural)
            color=(255, 255, 200),  # Light yellow
            texture="smooth",
            construction_time_per_unit=0.05,
            supplier="Craft Store",
            notes="24 sticks for $12, 240 inches total, covers 20 linear feet"
        ))

    def add_material(self, material: Material):
        """Add a material to the library."""
        self.materials[material.name] = material

    def get_material(self, name: str) -> Optional[Material]:
        """Get a material by name."""
        return self.materials.get(name)

    def get_all_materials(self) -> List[Material]:
        """Get all materials in the library."""
        return list(self.materials.values())

    def get_materials_by_type(self, material_type: MaterialType) -> List[Material]:
        """Get all materials of a specific type."""
        return [m for m in self.materials.values() if m.material_type == material_type]

    def remove_material(self, name: str):
        """Remove a material from the library."""
        if name in self.materials:
            del self.materials[name]

    def save_to_json(self, filename: str):
        """Save material library to JSON file."""
        data = {name: mat.to_dict() for name, mat in self.materials.items()}
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)

    def load_from_json(self, filename: str):
        """Load materials from JSON file."""
        with open(filename, 'r') as f:
            data = json.load(f)
        for name, mat_data in data.items():
            material = Material.from_dict(mat_data)
            self.add_material(material)

    def __repr__(self) -> str:
        return f"MaterialLibrary({len(self.materials)} materials)"
