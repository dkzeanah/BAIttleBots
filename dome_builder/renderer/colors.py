"""
Color mappings for material types in visualization.

Provides visual distinction between different materials and components.
"""

from typing import Tuple, Dict
from dome_builder.core.materials import MaterialType


class MaterialColors:
    """Color mappings for materials and components."""

    # Material type to RGB color mapping
    MATERIAL_TYPE_COLORS: Dict[MaterialType, Tuple[int, int, int]] = {
        MaterialType.WOODEN_PLANK: (205, 133, 63),      # Peru (brown)
        MaterialType.WOODEN_DOWEL: (222, 184, 135),     # Burlywood
        MaterialType.TREE_LOG: (139, 90, 43),           # Saddle brown
        MaterialType.METAL_TUBE: (192, 192, 192),       # Silver
        MaterialType.METAL_CYLINDER: (169, 169, 169),   # Dark gray
        MaterialType.METAL_SQUARE: (128, 128, 128),     # Gray
        MaterialType.PVC: (255, 255, 255),              # White
        MaterialType.ACRYLIC: (220, 220, 255),          # Light blue
        MaterialType.POLYCARBONATE: (200, 220, 255),    # Lighter blue
        MaterialType.BAMBOO: (218, 165, 32),            # Goldenrod
        MaterialType.CARBON_FIBER: (32, 32, 32),        # Very dark gray
        MaterialType.ALUMINUM: (211, 211, 211),         # Light gray
        MaterialType.STEEL: (105, 105, 105),            # Dim gray
        MaterialType.CUSTOM: (150, 150, 150),           # Medium gray
    }

    # Strut type colors (for distinguishing A, B, C struts)
    STRUT_TYPE_COLORS = {
        'A': (255, 100, 100),   # Red
        'B': (100, 100, 255),   # Blue
        'C': (100, 255, 100),   # Green
        'D': (255, 255, 100),   # Yellow
        'E': (255, 100, 255),   # Magenta
        'F': (100, 255, 255),   # Cyan
        'G': (255, 165, 0),     # Orange
        'H': (128, 0, 128),     # Purple
        'I': (255, 192, 203),   # Pink
        'J': (165, 42, 42),     # Brown
    }

    # Component type colors
    COMPONENT_COLORS = {
        'frame': (100, 100, 100),
        'panel': (200, 200, 200),
        'vertex': (255, 0, 0),
        'edge': (50, 50, 50),
    }

    @staticmethod
    def get_material_color(material_type: MaterialType) -> Tuple[int, int, int]:
        """Get RGB color for a material type."""
        return MaterialColors.MATERIAL_TYPE_COLORS.get(
            material_type,
            (150, 150, 150)  # Default gray
        )

    @staticmethod
    def get_strut_type_color(strut_type: str) -> Tuple[int, int, int]:
        """Get RGB color for a strut type."""
        return MaterialColors.STRUT_TYPE_COLORS.get(
            strut_type,
            (150, 150, 150)  # Default gray
        )

    @staticmethod
    def rgb_to_normalized(rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
        """Convert RGB (0-255) to normalized (0-1) for matplotlib."""
        return (rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)

    @staticmethod
    def rgba_to_normalized(rgba: Tuple[int, int, int, int]) -> Tuple[float, float, float, float]:
        """Convert RGBA (0-255) to normalized (0-1) for matplotlib."""
        return (rgba[0] / 255.0, rgba[1] / 255.0, rgba[2] / 255.0, rgba[3] / 255.0)

    @staticmethod
    def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB."""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    @staticmethod
    def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
        """Convert RGB to hex color."""
        return '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2])
