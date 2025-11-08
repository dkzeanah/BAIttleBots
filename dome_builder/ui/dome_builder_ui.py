"""
Main UI for interactive dome building and design.

Provides a comprehensive interface for creating, customizing, and managing
geodesic dome designs.
"""

from typing import Optional, Dict, List
from dome_builder.core.geometry import GeodesicCalculator
from dome_builder.core.materials import MaterialLibrary, Material
from dome_builder.core.components import Dome, Frame, Strut, Panel, AttachmentMethod
from dome_builder.core.calculations import CostCalculator, TimeCalculator, MaterialCalculator
from dome_builder.renderer.renderer_3d import DomeRenderer
from dome_builder.database.models import DomeDatabase
from dome_builder.database.operations import DomeCRUD
from dome_builder.ui.panel_creator import PanelCreator


class DomeBuilderUI:
    """
    Main interface for geodesic dome design and construction management.

    This class provides high-level methods for creating and managing domes.
    """

    def __init__(self, db_path: str = "dome_builder.db"):
        """
        Initialize the Dome Builder UI.

        Args:
            db_path: Path to database file
        """
        self.material_library = MaterialLibrary()
        self.panel_creator = PanelCreator(self.material_library)
        self.renderer = DomeRenderer()

        # Database
        self.database = DomeDatabase(db_path)
        self.database.setup()
        self.crud = DomeCRUD(self.database)

        # Calculators
        self.cost_calculator = CostCalculator(hourly_labor_rate=25.0)
        self.time_calculator = TimeCalculator(efficiency_factor=1.0)
        self.material_calculator = MaterialCalculator()

        # Current working dome
        self.current_dome: Optional[Dome] = None
        self.current_calculator: Optional[GeodesicCalculator] = None

    def create_dome_from_specs(self, name: str, frequency: int, radius: float = None,
                              diameter: float = None, circumference: float = None) -> Dome:
        """
        Create a new dome from specifications.

        Args:
            name: Dome name
            frequency: Geodesic frequency (1, 2, 3, etc.)
            radius: Radius (provide one of radius, diameter, or circumference)
            diameter: Diameter
            circumference: Circumference

        Returns:
            New Dome instance
        """
        # Calculate radius from provided dimension
        if radius is None:
            if diameter is not None:
                radius = GeodesicCalculator.radius_from_diameter(diameter)
            elif circumference is not None:
                radius = GeodesicCalculator.radius_from_circumference(circumference)
            else:
                raise ValueError("Must provide radius, diameter, or circumference")

        # Generate geometry
        calc = GeodesicCalculator(frequency=frequency, radius=radius)
        calc.generate_dome(hemisphere_only=True)
        self.current_calculator = calc

        # Get specs
        specs = calc.get_specs()

        # Create dome object
        dome = Dome(
            name=name,
            frequency=frequency,
            radius=radius,
            diameter=radius * 2,
            circumference=2 * 3.14159 * radius,
            total_surface_area=specs['surface_area'],
            total_struts_by_type=specs['strut_counts'],
            specifications=specs
        )

        self.current_dome = dome
        return dome

    def assign_strut_materials(self, material_assignments: Dict[str, str]):
        """
        Assign materials to strut types.

        Args:
            material_assignments: Dict mapping strut_type to material_name
                e.g., {'A': 'Pine Wooden Dowel 3/8"', 'B': 'Pine Wooden Dowel 3/8"'}
        """
        if not self.current_dome or not self.current_calculator:
            raise ValueError("No dome created. Call create_dome_from_specs first.")

        # Create frames from calculator edges
        face_to_frame = {}

        for face in self.current_calculator.faces:
            frame = Frame(name=f"Frame_{len(self.current_dome.frames)}", face=face)

            # Create struts from face edges
            for edge in face.edges():
                material_name = material_assignments.get(edge.strut_type)
                if not material_name:
                    raise ValueError(f"No material assigned for strut type {edge.strut_type}")

                material = self.material_library.get_material(material_name)
                if not material:
                    raise ValueError(f"Material '{material_name}' not found")

                strut = Strut(
                    material=material,
                    length=edge.length,
                    strut_type=edge.strut_type,
                    edge=edge
                )
                strut.calculate_properties()
                frame.struts.append(strut)

            # Set frame assembly time (estimate based on struts)
            frame.assembly_time = 15.0  # 15 minutes per frame

            self.current_dome.add_frame(frame)

    def assign_panels_to_frames(self, panel_template: str = 'basic'):
        """
        Assign panels to all frames.

        Args:
            panel_template: Panel template to use
        """
        if not self.current_dome:
            raise ValueError("No dome created.")

        for frame in self.current_dome.frames:
            # Calculate frame area
            if frame.face:
                area = frame.face.area()
            else:
                area = 100.0  # Default

            # Create panel
            panel = self.panel_creator.create_template_panel(panel_template, area)
            frame.exterior_panel = panel

    def calculate_dome_totals(self):
        """Calculate all totals for the current dome."""
        if not self.current_dome:
            raise ValueError("No dome created.")

        self.current_dome.calculate_totals(self.cost_calculator.hourly_labor_rate)

        # Estimate hardware costs
        hardware_cost = self.cost_calculator.estimate_hardware_cost(self.current_dome)
        self.current_dome.total_hardware_cost = hardware_cost

        # Recalculate with hardware
        self.current_dome.total_cost = (
            self.current_dome.total_material_cost +
            self.current_dome.total_labor_cost +
            self.current_dome.foundation_cost +
            self.current_dome.total_hardware_cost
        )

    def visualize_dome(self, mode: str = 'wireframe', color_by: str = 'strut_type',
                      save_to: Optional[str] = None):
        """
        Visualize the current dome.

        Args:
            mode: 'wireframe' or 'solid'
            color_by: 'strut_type' or 'material'
            save_to: If provided, save figure to this file
        """
        if not self.current_calculator:
            raise ValueError("No dome geometry calculated.")

        self.renderer.render_geodesic_calculator(
            self.current_calculator,
            mode=mode,
            color_by=color_by,
            show_vertices=False
        )

        if save_to:
            self.renderer.save_figure(save_to)
        else:
            self.renderer.show()

    def show_cost_breakdown(self, save_to: Optional[str] = None):
        """Show cost breakdown chart."""
        if not self.current_dome:
            raise ValueError("No dome created.")

        fig = self.renderer.render_cost_breakdown(self.current_dome)

        if save_to:
            fig.savefig(save_to, dpi=300, bbox_inches='tight')
        else:
            import matplotlib.pyplot as plt
            plt.show()

    def show_strut_analysis(self, save_to: Optional[str] = None):
        """Show strut length and quantity analysis."""
        if not self.current_calculator:
            raise ValueError("No dome geometry calculated.")

        fig = self.renderer.render_strut_length_comparison(self.current_calculator)

        if save_to:
            fig.savefig(save_to, dpi=300, bbox_inches='tight')
        else:
            import matplotlib.pyplot as plt
            plt.show()

    def generate_shopping_list(self, waste_percentage: float = 10.0) -> Dict:
        """Generate shopping list with material quantities."""
        if not self.current_dome:
            raise ValueError("No dome created.")

        return self.material_calculator.generate_shopping_list(
            self.current_dome,
            waste_percentage
        )

    def get_dome_summary(self) -> Dict:
        """Get comprehensive dome summary."""
        if not self.current_dome:
            raise ValueError("No dome created.")

        return self.current_dome.get_summary()

    def save_dome_to_database(self) -> str:
        """Save current dome to database."""
        if not self.current_dome:
            raise ValueError("No dome created.")

        with self.database:
            # Save materials first
            for material in self.material_library.get_all_materials():
                try:
                    self.crud.create_material(material)
                except Exception:
                    # Material might already exist
                    pass

            # Save dome
            dome_id = self.crud.create_dome(self.current_dome)

        return dome_id

    def load_dome_from_database(self, dome_id: str):
        """Load a dome from database."""
        with self.database:
            dome = self.crud.get_dome(dome_id, load_components=True)

        if dome:
            self.current_dome = dome
            return dome
        return None

    def list_saved_domes(self) -> List[Dict]:
        """List all saved domes."""
        with self.database:
            domes = self.crud.get_all_domes(load_components=False)

        return [
            {
                'id': dome.id,
                'name': dome.name,
                'frequency': dome.frequency,
                'radius': dome.radius,
                'total_cost': dome.total_cost
            }
            for dome in domes
        ]

    def print_dome_report(self):
        """Print a comprehensive dome report."""
        if not self.current_dome:
            print("No dome created.")
            return

        summary = self.get_dome_summary()

        print("\n" + "=" * 70)
        print(f"GEODESIC DOME REPORT: {summary['name']}")
        print("=" * 70)

        print("\n📐 SPECIFICATIONS:")
        print(f"  Frequency: {summary['specifications']['frequency']}")
        print(f"  Radius: {summary['specifications']['radius']:.2f}\"")
        print(f"  Diameter: {summary['specifications']['diameter']:.2f}\"")
        print(f"  Circumference: {summary['specifications']['circumference']:.2f}\"")

        print("\n🏗️  STRUCTURE:")
        print(f"  Total Frames: {summary['structure']['total_frames']}")
        print(f"  Total Panels: {summary['structure']['total_panels']}")
        print(f"  Surface Area: {summary['structure']['total_surface_area']:.2f} sq.in")

        print("\n🔨 STRUTS BY TYPE:")
        for strut_type, count in sorted(summary['structure']['struts_by_type'].items()):
            length = self.current_calculator.strut_lengths.get(strut_type, 0)
            print(f"  Type {strut_type}: {count} struts @ {length:.2f}\" each")

        print("\n📦 MATERIALS NEEDED:")
        for material, quantity in sorted(summary['materials'].items()):
            print(f"  {material}: {quantity:.2f} inches")

        print("\n💰 COSTS:")
        print(f"  Material Cost: ${summary['costs']['material_cost']:.2f}")
        print(f"  Labor Cost: ${summary['costs']['labor_cost']:.2f}")
        print(f"  Foundation Cost: ${summary['costs']['foundation_cost']:.2f}")
        print(f"  Hardware Cost: ${summary['costs']['hardware_cost']:.2f}")
        print(f"  ─────────────────────")
        print(f"  TOTAL COST: ${summary['costs']['total_cost']:.2f}")

        print("\n⏱️  CONSTRUCTION TIME:")
        print(f"  Total Hours: {summary['construction']['total_hours']:.1f}")
        print(f"  Person-Hours: {summary['construction']['person_hours']:.1f}")
        print(f"  Estimated Days (8hr/day): {summary['construction']['total_hours'] / 8:.1f}")

        print("\n⚖️  PHYSICAL PROPERTIES:")
        print(f"  Total Weight: {summary['physical']['total_weight']:.2f} lbs")

        print("\n" + "=" * 70)
