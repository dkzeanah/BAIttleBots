"""
Interactive panel creator for designing custom panels.

This module provides utilities for creating and customizing panels
with different materials, layers, and features.
"""

from typing import List, Dict, Optional
from dome_builder.core.components import Panel, AttachmentMethod
from dome_builder.core.materials import Material, MaterialLibrary


class PanelCreator:
    """
    Interactive tool for creating custom panels.

    Allows composition of hybrid material panels with various features.
    """

    def __init__(self, material_library: Optional[MaterialLibrary] = None):
        """
        Initialize panel creator.

        Args:
            material_library: MaterialLibrary instance (creates default if None)
        """
        self.material_library = material_library or MaterialLibrary()
        self.current_panel: Optional[Panel] = None

    def create_basic_panel(self, name: str, area: float) -> Panel:
        """
        Create a basic panel with default settings.

        Args:
            name: Panel name
            area: Panel area in square inches

        Returns:
            New Panel instance
        """
        self.current_panel = Panel(
            name=name,
            area=area
        )
        return self.current_panel

    def add_layer(self, material_name: str, thickness: float):
        """
        Add a material layer to the current panel.

        Args:
            material_name: Name of material from library
            thickness: Thickness of layer in inches
        """
        if not self.current_panel:
            raise ValueError("No panel created. Call create_basic_panel first.")

        material = self.material_library.get_material(material_name)
        if not material:
            raise ValueError(f"Material '{material_name}' not found in library.")

        self.current_panel.layers.append(material)
        self.current_panel.layer_thicknesses.append(thickness)

        # Update monolithic status
        if len(self.current_panel.layers) > 1:
            self.current_panel.is_monolithic = False

        # Recalculate properties
        self.current_panel.calculate_properties()

    def set_transparency(self, is_transparent: bool):
        """Set panel transparency."""
        if self.current_panel:
            self.current_panel.is_transparent = is_transparent

    def set_structural(self, is_structural: bool):
        """Set whether panel adds structural strength."""
        if self.current_panel:
            self.current_panel.is_structural = is_structural

    def add_internal_feature(self, feature: str):
        """
        Add an internal feature to the panel.

        Args:
            feature: Feature type ('wiring', 'plumbing', 'insulation', 'battery', or custom)
        """
        if not self.current_panel:
            raise ValueError("No panel created.")

        if feature == 'wiring':
            self.current_panel.has_wiring = True
        elif feature == 'plumbing':
            self.current_panel.has_plumbing = True
        elif feature == 'insulation':
            self.current_panel.has_insulation = True
        elif feature == 'battery':
            self.current_panel.has_battery = True
        else:
            # Custom component
            self.current_panel.internal_components.append(feature)

    def add_ports(self, port_type: str, count: int):
        """
        Add connection ports to the panel.

        Args:
            port_type: 'electrical', 'plumbing', 'airflow', or 'tunnel'
            count: Number of ports to add
        """
        if not self.current_panel:
            raise ValueError("No panel created.")

        if port_type == 'electrical':
            self.current_panel.electrical_ports += count
        elif port_type == 'plumbing':
            self.current_panel.plumbing_ports += count
        elif port_type == 'airflow':
            self.current_panel.airflow_ports += count
        elif port_type == 'tunnel':
            self.current_panel.tunnel_ports += count

    def add_construction_step(self, step: str):
        """Add a construction step."""
        if self.current_panel:
            self.current_panel.construction_steps.append(step)

    def set_attachment_method(self, method: AttachmentMethod):
        """Set how this panel attaches to the frame."""
        if self.current_panel:
            self.current_panel.attachment_method = method

    def set_component_cost(self, cost: float):
        """Set the cost of internal components."""
        if self.current_panel:
            self.current_panel.component_cost = cost

    def get_panel_summary(self) -> Dict:
        """Get a summary of the current panel design."""
        if not self.current_panel:
            return {}

        return {
            'name': self.current_panel.name,
            'area': self.current_panel.area,
            'layers': [
                {
                    'material': layer.name,
                    'thickness': thick
                }
                for layer, thick in zip(self.current_panel.layers, self.current_panel.layer_thicknesses)
            ],
            'features': {
                'is_monolithic': self.current_panel.is_monolithic,
                'is_transparent': self.current_panel.is_transparent,
                'is_structural': self.current_panel.is_structural,
                'has_wiring': self.current_panel.has_wiring,
                'has_plumbing': self.current_panel.has_plumbing,
                'has_insulation': self.current_panel.has_insulation,
                'has_battery': self.current_panel.has_battery,
            },
            'ports': {
                'electrical': self.current_panel.electrical_ports,
                'plumbing': self.current_panel.plumbing_ports,
                'airflow': self.current_panel.airflow_ports,
                'tunnel': self.current_panel.tunnel_ports,
            },
            'costs': {
                'material_cost': self.current_panel.material_cost,
                'component_cost': self.current_panel.component_cost,
                'labor_cost': self.current_panel.labor_cost,
                'total_cost': self.current_panel.get_total_cost(),
            },
            'construction': {
                'time': self.current_panel.construction_time,
                'steps': self.current_panel.construction_steps,
                'attachment': self.current_panel.attachment_method.value,
            }
        }

    def finalize_panel(self) -> Panel:
        """
        Finalize and return the current panel.

        Returns:
            Completed Panel instance
        """
        if not self.current_panel:
            raise ValueError("No panel created.")

        # Final calculations
        self.current_panel.calculate_properties()

        panel = self.current_panel
        self.current_panel = None  # Reset for next panel
        return panel

    def create_template_panel(self, template: str, area: float) -> Panel:
        """
        Create a panel from a predefined template.

        Args:
            template: Template name
            area: Panel area

        Returns:
            Panel instance
        """
        self.create_basic_panel(f"{template.title()} Panel", area)

        if template == 'clear_window':
            # Single layer acrylic
            self.add_layer("Clear Acrylic Sheet 1/8\"", 0.125)
            self.set_transparency(True)
            self.set_structural(False)
            self.add_construction_step("Cut acrylic to triangular shape")
            self.add_construction_step("Sand edges smooth")
            self.add_construction_step("Drill mounting holes")
            self.set_attachment_method(AttachmentMethod.SCREWS)

        elif template == 'insulated_wall':
            # Multi-layer: exterior plywood, insulation, interior plywood
            self.add_layer("Clear Acrylic Sheet 1/8\"", 0.125)  # Outer protection
            # Note: Would need insulation material in real implementation
            self.add_layer("Clear Acrylic Sheet 1/8\"", 0.125)  # Inner wall
            self.set_transparency(False)
            self.set_structural(True)
            self.add_internal_feature('insulation')
            self.add_construction_step("Cut all layers to size")
            self.add_construction_step("Assemble sandwich panel")
            self.add_construction_step("Seal edges")
            self.set_attachment_method(AttachmentMethod.SCREWS)

        elif template == 'solar_panel':
            # Solar with wiring
            self.add_layer("Polycarbonate Panel 1/4\"", 0.25)
            self.set_transparency(True)
            self.set_structural(False)
            self.add_internal_feature('wiring')
            self.add_ports('electrical', 2)
            self.set_component_cost(150.0)  # Solar cell cost
            self.add_construction_step("Install solar cells")
            self.add_construction_step("Wire solar cells in series")
            self.add_construction_step("Install junction box")
            self.add_construction_step("Mount to polycarbonate backing")
            self.set_attachment_method(AttachmentMethod.BOLTS)

        elif template == 'ventilation':
            # Ventilation panel with airflow
            self.add_layer("Clear Acrylic Sheet 1/8\"", 0.125)
            self.set_transparency(False)
            self.add_internal_feature('airflow')
            self.add_ports('airflow', 4)
            self.add_construction_step("Cut material to size")
            self.add_construction_step("Install vent grills")
            self.add_construction_step("Add screen mesh")
            self.set_attachment_method(AttachmentMethod.SCREWS)

        elif template == 'battery_storage':
            # Battery storage panel
            self.add_layer("Clear Acrylic Sheet 1/8\"", 0.125)
            self.add_layer("Clear Acrylic Sheet 1/8\"", 0.125)  # Double wall for protection
            self.set_transparency(False)
            self.set_structural(True)
            self.add_internal_feature('battery')
            self.add_internal_feature('wiring')
            self.add_ports('electrical', 4)
            self.set_component_cost(200.0)  # Battery cost
            self.add_construction_step("Build battery enclosure")
            self.add_construction_step("Install battery management system")
            self.add_construction_step("Wire connections")
            self.add_construction_step("Add ventilation ports")
            self.set_attachment_method(AttachmentMethod.BOLTS)

        else:
            # Basic solid panel
            self.add_layer("Clear Acrylic Sheet 1/8\"", 0.125)
            self.set_transparency(False)
            self.set_structural(False)
            self.add_construction_step("Cut to size")
            self.add_construction_step("Finish edges")
            self.set_attachment_method(AttachmentMethod.SCREWS)

        return self.finalize_panel()

    def list_available_materials(self) -> List[str]:
        """Get list of available materials."""
        return [mat.name for mat in self.material_library.get_all_materials()]

    def get_material_info(self, material_name: str) -> Optional[Dict]:
        """Get detailed information about a material."""
        material = self.material_library.get_material(material_name)
        if not material:
            return None

        return {
            'name': material.name,
            'type': material.material_type.value,
            'cost_per_unit': material.cost_per_unit,
            'unit': material.unit,
            'weight_per_unit': material.weight_per_unit,
            'dimensions': material.dimensions,
            'color': material.color,
            'texture': material.texture,
            'supplier': material.supplier,
            'notes': material.notes
        }

    def reset(self):
        """Reset the creator (discard current panel)."""
        self.current_panel = None


def interactive_panel_creator_cli():
    """Command-line interface for interactive panel creation."""
    creator = PanelCreator()

    print("=" * 60)
    print("GEODESIC DOME PANEL CREATOR")
    print("=" * 60)

    # Get basic info
    name = input("\nPanel name: ").strip()
    area = float(input("Panel area (square inches): "))

    creator.create_basic_panel(name, area)
    print(f"\n✓ Created panel '{name}' with area {area} sq.in")

    # Choose template or custom
    print("\nChoose panel type:")
    print("1. Custom (build from scratch)")
    print("2. Clear Window")
    print("3. Insulated Wall")
    print("4. Solar Panel")
    print("5. Ventilation")
    print("6. Battery Storage")

    choice = input("\nChoice (1-6): ").strip()

    if choice != '1':
        templates = {
            '2': 'clear_window',
            '3': 'insulated_wall',
            '4': 'solar_panel',
            '5': 'ventilation',
            '6': 'battery_storage'
        }
        template = templates.get(choice, 'basic')
        panel = creator.create_template_panel(template, area)
        print(f"\n✓ Created {template.replace('_', ' ').title()} panel")
    else:
        # Custom panel creation
        print("\nAvailable materials:")
        for i, mat_name in enumerate(creator.list_available_materials(), 1):
            print(f"{i}. {mat_name}")

        # Add layers
        while True:
            add_layer = input("\nAdd a material layer? (y/n): ").strip().lower()
            if add_layer != 'y':
                break

            mat_name = input("Material name: ").strip()
            thickness = float(input("Thickness (inches): "))
            creator.add_layer(mat_name, thickness)
            print(f"✓ Added {mat_name} layer")

        # Add features
        features = input("\nAdd features (comma-separated, e.g., wiring,plumbing): ").strip()
        for feature in features.split(','):
            feature = feature.strip()
            if feature:
                creator.add_internal_feature(feature)
                print(f"✓ Added {feature}")

        panel = creator.finalize_panel()

    # Show summary
    print("\n" + "=" * 60)
    print("PANEL SUMMARY")
    print("=" * 60)
    summary = creator.get_panel_summary() if creator.current_panel else panel.to_dict()
    print(f"\nName: {panel.name}")
    print(f"Area: {panel.area:.2f} sq.in")
    print(f"Layers: {len(panel.layers)}")
    print(f"Material Cost: ${panel.material_cost:.2f}")
    print(f"Component Cost: ${panel.component_cost:.2f}")
    print(f"Construction Time: {panel.construction_time:.1f} minutes")
    print(f"Total Cost: ${panel.get_total_cost():.2f}")

    return panel
