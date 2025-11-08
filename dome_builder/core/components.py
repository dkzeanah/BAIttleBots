"""
Component models for geodesic dome construction.

This module defines the building blocks: Struts, Panels, Frames, and complete Domes.
Each component tracks materials, costs, construction details, and connections.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Set
from enum import Enum
import uuid
from dome_builder.core.materials import Material
from dome_builder.core.geometry import Vertex, Edge, Face


class AttachmentMethod(Enum):
    """Methods for attaching components."""
    SCREWS = "screws"
    GLUE = "glue"
    BANDS = "bands"
    ZIP_TIES = "zip_ties"
    PARACORD = "paracord"
    STAPLES = "staples"
    MECHANICAL_SNAP = "mechanical_snap"
    BOLTS = "bolts"
    CLAMPS = "clamps"
    WELDING = "welding"
    CUSTOM = "custom"


@dataclass
class Strut:
    """
    Represents a single strut (structural member) in the dome.

    A strut is the basic building block - essentially a piece of material
    cut to a specific length with attachment points at both ends.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    material: Material = None
    length: float = 0.0  # Actual length needed
    strut_type: str = "A"  # A, B, C, D, etc. based on geodesic classification
    edge: Optional[Edge] = None  # Reference to geometric edge

    # Construction details
    cut_time: float = 0.0  # minutes
    prep_time: float = 0.0  # minutes (sanding, drilling, etc.)
    attachment_methods: List[AttachmentMethod] = field(default_factory=list)

    # Cost tracking
    material_cost: float = 0.0
    labor_cost: float = 0.0  # based on time

    # Physical properties
    weight: float = 0.0

    # Metadata
    notes: str = ""
    tags: List[str] = field(default_factory=list)

    def __post_init__(self):
        if self.material and self.length > 0:
            self.calculate_properties()

    def calculate_properties(self):
        """Calculate derived properties based on material and length."""
        if not self.material:
            return

        self.material_cost = self.material.get_cost_for_length(self.length)
        self.weight = self.material.get_weight_for_length(self.length)
        self.cut_time = self.material.get_construction_time(self.length)
        # Add prep time (10% of cut time as default)
        self.prep_time = self.cut_time * 0.1

    def calculate_labor_cost(self, hourly_rate: float = 25.0) -> float:
        """Calculate labor cost based on time and hourly rate."""
        total_minutes = self.cut_time + self.prep_time
        self.labor_cost = (total_minutes / 60.0) * hourly_rate
        return self.labor_cost

    def get_total_cost(self, hourly_rate: float = 25.0) -> float:
        """Get total cost including material and labor."""
        self.calculate_labor_cost(hourly_rate)
        return self.material_cost + self.labor_cost

    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            'id': self.id,
            'material_name': self.material.name if self.material else None,
            'length': self.length,
            'strut_type': self.strut_type,
            'cut_time': self.cut_time,
            'prep_time': self.prep_time,
            'attachment_methods': [m.value for m in self.attachment_methods],
            'material_cost': self.material_cost,
            'labor_cost': self.labor_cost,
            'weight': self.weight,
            'notes': self.notes,
            'tags': self.tags
        }

    def __repr__(self) -> str:
        mat_name = self.material.name if self.material else "No material"
        return f"Strut(type={self.strut_type}, {mat_name}, {self.length:.2f}\")"


@dataclass
class Panel:
    """
    Represents a panel that fills or covers a triangular frame.

    A panel can be:
    - Monolithic (single piece of material)
    - Composite (multiple layers)
    - Functional (contains wiring, plumbing, batteries, etc.)
    - Transparent, opaque, or mixed
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "Panel"

    # Geometric reference
    face: Optional[Face] = None
    area: float = 0.0

    # Panel composition (layers from outside to inside)
    layers: List[Material] = field(default_factory=list)
    layer_thicknesses: List[float] = field(default_factory=list)  # inches per layer

    # Panel type and features
    is_monolithic: bool = True
    is_transparent: bool = False
    is_structural: bool = False  # Does it add structural strength?

    # Internal features
    has_wiring: bool = False
    has_plumbing: bool = False
    has_insulation: bool = False
    has_battery: bool = False
    internal_components: List[str] = field(default_factory=list)  # descriptions

    # Construction details
    construction_steps: List[str] = field(default_factory=list)
    construction_time: float = 0.0  # minutes per panel
    attachment_method: AttachmentMethod = AttachmentMethod.SCREWS

    # Costs
    material_cost: float = 0.0
    component_cost: float = 0.0  # cost of internal components
    labor_cost: float = 0.0

    # Physical properties
    weight: float = 0.0
    insulation_value: float = 0.0  # R-value

    # Porting/connections to adjacent panels
    electrical_ports: int = 0
    plumbing_ports: int = 0
    airflow_ports: int = 0
    tunnel_ports: int = 0  # physical pass-throughs

    notes: str = ""
    tags: List[str] = field(default_factory=list)

    def calculate_properties(self):
        """Calculate costs and properties based on layers and area."""
        self.material_cost = 0.0
        self.weight = 0.0
        self.construction_time = 0.0

        for material, thickness in zip(self.layers, self.layer_thicknesses):
            # For sheet materials, cost is typically per square unit
            if material.unit == "square_inches":
                self.material_cost += material.get_cost_for_length(self.area)
                self.weight += material.get_weight_for_length(self.area)
                self.construction_time += material.get_construction_time(self.area)
            else:
                # For other materials, estimate based on area
                # This is simplified - real calculation would depend on panel shape
                estimated_length = self.area ** 0.5  # rough estimate
                self.material_cost += material.get_cost_for_length(estimated_length)
                self.weight += material.get_weight_for_length(estimated_length)
                self.construction_time += material.get_construction_time(estimated_length)

        # Add time for construction steps
        self.construction_time += len(self.construction_steps) * 5  # 5 min per step

    def calculate_labor_cost(self, hourly_rate: float = 25.0):
        """Calculate labor cost."""
        self.labor_cost = (self.construction_time / 60.0) * hourly_rate
        return self.labor_cost

    def get_total_cost(self, hourly_rate: float = 25.0) -> float:
        """Get total panel cost."""
        self.calculate_labor_cost(hourly_rate)
        return self.material_cost + self.component_cost + self.labor_cost

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'area': self.area,
            'layers': [layer.name for layer in self.layers],
            'layer_thicknesses': self.layer_thicknesses,
            'is_monolithic': self.is_monolithic,
            'is_transparent': self.is_transparent,
            'is_structural': self.is_structural,
            'has_wiring': self.has_wiring,
            'has_plumbing': self.has_plumbing,
            'has_insulation': self.has_insulation,
            'has_battery': self.has_battery,
            'internal_components': self.internal_components,
            'construction_steps': self.construction_steps,
            'construction_time': self.construction_time,
            'attachment_method': self.attachment_method.value,
            'material_cost': self.material_cost,
            'component_cost': self.component_cost,
            'labor_cost': self.labor_cost,
            'weight': self.weight,
            'electrical_ports': self.electrical_ports,
            'plumbing_ports': self.plumbing_ports,
            'notes': self.notes,
            'tags': self.tags
        }

    def __repr__(self) -> str:
        return f"Panel({self.name}, area={self.area:.2f} sq.in, layers={len(self.layers)})"


@dataclass
class Frame:
    """
    Represents a triangular frame in the dome structure.

    A frame is composed of 3 struts forming a triangle, and can contain
    one or more panels (inside, outside, or internal separator panels).
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "Frame"

    # Geometric reference
    face: Optional[Face] = None

    # Structural components
    struts: List[Strut] = field(default_factory=list)  # Should be 3 struts

    # Panels (a frame can have multiple panels)
    exterior_panel: Optional[Panel] = None  # Outside facing
    interior_panel: Optional[Panel] = None  # Inside facing
    separator_panels: List[Panel] = field(default_factory=list)  # Middle panels/barriers

    # Frame features
    has_electrical: bool = False
    has_plumbing: bool = False
    has_airflow: bool = False
    has_insulation: bool = False

    # Connection to adjacent frames
    adjacent_frames: List[str] = field(default_factory=list)  # Frame IDs
    electrical_connections: List[str] = field(default_factory=list)
    plumbing_connections: List[str] = field(default_factory=list)

    # Construction
    assembly_time: float = 0.0  # minutes
    attachment_hardware: Dict[AttachmentMethod, int] = field(default_factory=dict)  # method: quantity

    notes: str = ""
    tags: List[str] = field(default_factory=list)

    def calculate_total_cost(self, hourly_rate: float = 25.0) -> float:
        """Calculate total cost of frame including all components."""
        total = 0.0

        # Strut costs
        for strut in self.struts:
            total += strut.get_total_cost(hourly_rate)

        # Panel costs
        if self.exterior_panel:
            total += self.exterior_panel.get_total_cost(hourly_rate)
        if self.interior_panel:
            total += self.interior_panel.get_total_cost(hourly_rate)
        for panel in self.separator_panels:
            total += panel.get_total_cost(hourly_rate)

        # Assembly labor
        assembly_cost = (self.assembly_time / 60.0) * hourly_rate
        total += assembly_cost

        return total

    def get_total_weight(self) -> float:
        """Calculate total weight of frame."""
        weight = sum(strut.weight for strut in self.struts)

        if self.exterior_panel:
            weight += self.exterior_panel.weight
        if self.interior_panel:
            weight += self.interior_panel.weight
        for panel in self.separator_panels:
            weight += panel.weight

        return weight

    def get_all_panels(self) -> List[Panel]:
        """Get all panels in this frame."""
        panels = []
        if self.exterior_panel:
            panels.append(self.exterior_panel)
        if self.interior_panel:
            panels.append(self.interior_panel)
        panels.extend(self.separator_panels)
        return panels

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'struts': [strut.to_dict() for strut in self.struts],
            'exterior_panel': self.exterior_panel.to_dict() if self.exterior_panel else None,
            'interior_panel': self.interior_panel.to_dict() if self.interior_panel else None,
            'separator_panels': [p.to_dict() for p in self.separator_panels],
            'has_electrical': self.has_electrical,
            'has_plumbing': self.has_plumbing,
            'assembly_time': self.assembly_time,
            'notes': self.notes,
            'tags': self.tags
        }

    def __repr__(self) -> str:
        return f"Frame({self.name}, struts={len(self.struts)}, panels={len(self.get_all_panels())})"


@dataclass
class Dome:
    """
    Represents a complete geodesic dome structure.

    The dome ties together all components: skeleton (frames), skin (panels),
    and foundation, with comprehensive tracking of materials, costs, and construction.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "Geodesic Dome"

    # Geometric specifications
    frequency: int = 2
    radius: float = 120.0  # inches
    diameter: float = 240.0
    circumference: float = 754.0

    # Components
    frames: List[Frame] = field(default_factory=list)

    # Foundation
    has_foundation: bool = True
    foundation_type: str = "concrete_piers"  # concrete_piers, slab, posts, etc.
    foundation_cost: float = 0.0
    foundation_time: float = 0.0  # hours

    # Overall structure
    total_struts_by_type: Dict[str, int] = field(default_factory=dict)
    total_panels: int = 0
    total_surface_area: float = 0.0

    # Materials inventory
    materials_needed: Dict[str, float] = field(default_factory=dict)  # material_name: quantity

    # Costs
    total_material_cost: float = 0.0
    total_labor_cost: float = 0.0
    total_hardware_cost: float = 0.0
    total_cost: float = 0.0

    # Construction timeline
    total_construction_time: float = 0.0  # hours
    estimated_person_hours: float = 0.0

    # Physical properties
    total_weight: float = 0.0
    structural_capacity: float = 0.0  # lbs or kg

    # Specifications and notes
    specifications: Dict = field(default_factory=dict)
    notes: str = ""
    tags: List[str] = field(default_factory=list)

    def add_frame(self, frame: Frame):
        """Add a frame to the dome."""
        self.frames.append(frame)

    def calculate_totals(self, hourly_rate: float = 25.0):
        """Calculate all totals for the dome."""
        self.total_material_cost = 0.0
        self.total_labor_cost = 0.0
        self.total_panels = 0
        self.total_weight = 0.0
        self.total_construction_time = 0.0
        self.materials_needed.clear()
        self.total_struts_by_type.clear()

        for frame in self.frames:
            # Frame costs
            frame_cost = frame.calculate_total_cost(hourly_rate)
            self.total_material_cost += sum(s.material_cost for s in frame.struts)

            # Panel costs
            for panel in frame.get_all_panels():
                self.total_material_cost += panel.material_cost
                self.total_panels += 1

            # Weight
            self.total_weight += frame.get_total_weight()

            # Construction time
            self.total_construction_time += frame.assembly_time / 60.0  # convert to hours

            # Track struts by type
            for strut in frame.struts:
                self.total_struts_by_type[strut.strut_type] = \
                    self.total_struts_by_type.get(strut.strut_type, 0) + 1

                # Track materials
                if strut.material:
                    mat_name = strut.material.name
                    self.materials_needed[mat_name] = \
                        self.materials_needed.get(mat_name, 0) + strut.length

        # Add foundation
        self.total_cost = (self.total_material_cost + self.total_labor_cost +
                          self.foundation_cost + self.total_hardware_cost)

        # Calculate labor cost
        self.estimated_person_hours = self.total_construction_time + self.foundation_time
        self.total_labor_cost = self.estimated_person_hours * hourly_rate

        self.total_cost = (self.total_material_cost + self.total_labor_cost +
                          self.foundation_cost + self.total_hardware_cost)

    def get_summary(self) -> Dict:
        """Get a comprehensive summary of the dome."""
        return {
            'name': self.name,
            'specifications': {
                'frequency': self.frequency,
                'radius': self.radius,
                'diameter': self.diameter,
                'circumference': self.circumference,
            },
            'structure': {
                'total_frames': len(self.frames),
                'total_panels': self.total_panels,
                'total_surface_area': self.total_surface_area,
                'struts_by_type': self.total_struts_by_type,
            },
            'materials': self.materials_needed,
            'costs': {
                'material_cost': self.total_material_cost,
                'labor_cost': self.total_labor_cost,
                'foundation_cost': self.foundation_cost,
                'hardware_cost': self.total_hardware_cost,
                'total_cost': self.total_cost,
            },
            'construction': {
                'total_hours': self.total_construction_time,
                'person_hours': self.estimated_person_hours,
            },
            'physical': {
                'total_weight': self.total_weight,
            }
        }

    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            'id': self.id,
            'name': self.name,
            'frequency': self.frequency,
            'radius': self.radius,
            'diameter': self.diameter,
            'frames': [frame.to_dict() for frame in self.frames],
            'summary': self.get_summary(),
        }

    def __repr__(self) -> str:
        return (f"Dome({self.name}, freq={self.frequency}, "
                f"radius={self.radius}\", frames={len(self.frames)})")
