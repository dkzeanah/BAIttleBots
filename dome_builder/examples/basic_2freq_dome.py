"""
Example: 2-Frequency Geodesic Dome with Hot Glue Struts

This example demonstrates the complete workflow:
1. Creating a 2-frequency geodesic dome
2. Using the hot glue stick material from user's specification
   (24 sticks for $12 = 240 inches long of ~3/8d hot glue, covers 20 linear feet)
3. Calculating all metrics (cost, time, materials)
4. Visualizing the dome
5. Saving to database

User specifications:
- Dome type: 2 frequency geodesic dome
- Material: 24 sticks for 12 dollars = 240 inches long of ~3/8d hot glue
- Coverage: 20 linear feet
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from dome_builder.ui.dome_builder_ui import DomeBuilderUI
from dome_builder.core.materials import MaterialLibrary


def create_hot_glue_dome_example():
    """
    Create a 2-frequency dome using hot glue sticks.

    This follows the user's example:
    - 24 sticks for $12
    - 240 inches total length
    - ~3/8" diameter
    - Covers 20 linear feet
    """

    print("\n" + "=" * 70)
    print("🏗️  CREATING 2-FREQUENCY GEODESIC DOME WITH HOT GLUE STICKS")
    print("=" * 70)

    # Initialize the UI
    ui = DomeBuilderUI(db_path="example_dome.db")

    # Create a 2-frequency dome with 10 foot radius (120 inches)
    print("\n📐 Step 1: Creating dome geometry...")
    dome = ui.create_dome_from_specs(
        name="Hot Glue 2-Frequency Dome",
        frequency=2,
        radius=120.0  # 10 feet radius = 120 inches
    )
    print(f"✓ Created {dome.name}")
    print(f"  - Frequency: {dome.frequency}")
    print(f"  - Radius: {dome.radius}\" ({dome.radius/12:.1f} feet)")
    print(f"  - Diameter: {dome.diameter}\" ({dome.diameter/12:.1f} feet)")

    # Print strut types and counts
    specs = ui.current_calculator.get_specs()
    print(f"\n🔨 Step 2: Analyzing strut requirements...")
    print(f"  Total unique strut types: {len(specs['strut_types'])}")
    for strut_type, length in sorted(specs['strut_types'].items()):
        count = specs['strut_counts'][strut_type]
        print(f"  - Type {strut_type}: {count} struts @ {length:.2f}\" each = {count * length:.2f}\" total")

    # Assign hot glue material to all strut types
    print(f"\n📦 Step 3: Assigning materials...")
    material_name = "Hot Glue Stick 3/8\""

    # For a 2-frequency dome, typically we have A and B struts
    material_assignments = {}
    for strut_type in specs['strut_types'].keys():
        material_assignments[strut_type] = material_name

    print(f"  Using material: {material_name}")
    ui.assign_strut_materials(material_assignments)
    print(f"✓ Assigned materials to {len(ui.current_dome.frames)} frames")

    # Assign basic panels (for now, clear acrylic)
    print(f"\n🎨 Step 4: Assigning panels...")
    ui.assign_panels_to_frames(panel_template='clear_window')
    print(f"✓ Assigned panels to all frames")

    # Calculate all totals
    print(f"\n🧮 Step 5: Calculating costs and materials...")
    ui.calculate_dome_totals()
    print("✓ Calculations complete")

    # Print comprehensive report
    ui.print_dome_report()

    # Generate shopping list
    print("\n" + "=" * 70)
    print("🛒 SHOPPING LIST (with 10% waste factor)")
    print("=" * 70)
    shopping_list = ui.generate_shopping_list(waste_percentage=10.0)

    print("\n📏 STRUT MATERIALS:")
    for material_name, data in shopping_list['strut_materials'].items():
        print(f"\n  {material_name}:")
        print(f"    Total Length: {data['total_length']:.2f} {data['unit']}")
        print(f"    Count: {data['count']} pieces")
        print(f"    Total Weight: {data['total_weight']:.2f} lbs")
        print(f"    Total Cost: ${data['total_cost']:.2f}")

        # Calculate how many sticks to buy
        # User spec: 24 sticks = 240 inches = $12
        stick_length = 10.0  # inches per stick (240 / 24)
        sticks_needed = data['total_length'] / stick_length
        packs_needed = (sticks_needed / 24) + (1 if sticks_needed % 24 > 0 else 0)
        print(f"    Sticks needed: {sticks_needed:.0f} (buy {int(packs_needed)} packs of 24)")

    print("\n🎨 PANEL MATERIALS:")
    for material_name, data in shopping_list['panel_materials'].items():
        print(f"\n  {material_name}:")
        print(f"    Total Area: {data['total_area']:.2f} sq.in ({data['total_area']/144:.2f} sq.ft)")
        print(f"    Count: {data['count']} panels")
        print(f"    Total Cost: ${data['total_cost']:.2f}")

    print(f"\n💵 TOTAL MATERIAL COST: ${shopping_list['total_material_cost']:.2f}")

    # Time estimates
    print("\n" + "=" * 70)
    print("⏱️  CONSTRUCTION TIME ESTIMATES")
    print("=" * 70)

    # Solo build
    solo_time = ui.time_calculator.calculate_dome_time(ui.current_dome)
    print(f"\n👤 Solo Build:")
    print(f"  Prep Time: {solo_time['prep_time_hours']:.1f} hours")
    print(f"  Assembly Time: {solo_time['assembly_time_hours']:.1f} hours")
    print(f"  Total Time: {solo_time['total_hours']:.1f} hours")
    print(f"  Estimated Days (4 hrs/day): {solo_time['total_days_4hr']:.1f} days")
    print(f"  Estimated Days (8 hrs/day): {solo_time['total_days_8hr']:.1f} days")

    # Team build
    team_time = ui.time_calculator.estimate_team_time(ui.current_dome, team_size=2)
    print(f"\n👥 Team Build (2 people):")
    print(f"  Total Time: {team_time['total_hours']:.1f} hours")
    print(f"  Estimated Days (4 hrs/day): {team_time['total_days_4hr']:.1f} days")
    print(f"  Estimated Days (8 hrs/day): {team_time['total_days_8hr']:.1f} days")

    # Save to database
    print("\n" + "=" * 70)
    print("💾 Saving to database...")
    dome_id = ui.save_dome_to_database()
    print(f"✓ Dome saved with ID: {dome_id}")

    return ui, dome


def visualize_dome(ui: DomeBuilderUI):
    """Create visualizations of the dome."""

    print("\n" + "=" * 70)
    print("📊 Generating visualizations...")
    print("=" * 70)

    try:
        # 3D wireframe colored by strut type
        print("\n1. Creating 3D wireframe (colored by strut type)...")
        ui.visualize_dome(
            mode='wireframe',
            color_by='strut_type',
            save_to='dome_wireframe_strut_types.png'
        )
        print("✓ Saved to: dome_wireframe_strut_types.png")

        # 3D solid with panels
        print("\n2. Creating 3D solid view...")
        ui.visualize_dome(
            mode='solid',
            color_by='strut_type',
            save_to='dome_solid_view.png'
        )
        print("✓ Saved to: dome_solid_view.png")

        # Strut analysis
        print("\n3. Creating strut analysis charts...")
        ui.show_strut_analysis(save_to='dome_strut_analysis.png')
        print("✓ Saved to: dome_strut_analysis.png")

        # Cost breakdown
        print("\n4. Creating cost breakdown chart...")
        ui.show_cost_breakdown(save_to='dome_cost_breakdown.png')
        print("✓ Saved to: dome_cost_breakdown.png")

        print("\n✅ All visualizations generated successfully!")

    except Exception as e:
        print(f"⚠️  Note: Visualization requires display. Error: {e}")
        print("   Run in an environment with display support to generate visualizations.")


def demonstrate_database_operations(ui: DomeBuilderUI):
    """Demonstrate database CRUD operations."""

    print("\n" + "=" * 70)
    print("💾 DATABASE OPERATIONS DEMO")
    print("=" * 70)

    # List all saved domes
    print("\n📋 Listing all saved domes:")
    saved_domes = ui.list_saved_domes()
    for i, dome_info in enumerate(saved_domes, 1):
        print(f"\n  {i}. {dome_info['name']}")
        print(f"     ID: {dome_info['id']}")
        print(f"     Frequency: {dome_info['frequency']}")
        print(f"     Radius: {dome_info['radius']:.2f}\"")
        print(f"     Total Cost: ${dome_info['total_cost']:.2f}")

    return saved_domes


def demonstrate_panel_creator():
    """Demonstrate the panel creator with various templates."""

    print("\n" + "=" * 70)
    print("🎨 PANEL CREATOR DEMO")
    print("=" * 70)

    from dome_builder.ui.panel_creator import PanelCreator

    creator = PanelCreator()

    # Create various panel types
    panel_templates = [
        ('clear_window', 100.0, "Transparent window panel"),
        ('insulated_wall', 100.0, "Insulated wall panel"),
        ('solar_panel', 100.0, "Solar panel with power generation"),
        ('ventilation', 100.0, "Ventilation panel with airflow"),
        ('battery_storage', 100.0, "Battery storage panel")
    ]

    print("\n📦 Creating example panels:")
    for template, area, description in panel_templates:
        panel = creator.create_template_panel(template, area)
        print(f"\n  ✓ {panel.name}")
        print(f"    {description}")
        print(f"    Area: {area} sq.in")
        print(f"    Layers: {len(panel.layers)}")
        print(f"    Material Cost: ${panel.material_cost:.2f}")
        print(f"    Total Cost: ${panel.get_total_cost():.2f}")
        print(f"    Construction Time: {panel.construction_time:.1f} min")

        if panel.has_wiring:
            print(f"    Features: Wiring")
        if panel.electrical_ports > 0:
            print(f"    Electrical Ports: {panel.electrical_ports}")


def main():
    """Main example execution."""

    print("\n")
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 15 + "GEODESIC DOME BUILDER SYSTEM" + " " * 25 + "║")
    print("║" + " " * 12 + "2-Frequency Hot Glue Dome Example" + " " * 22 + "║")
    print("╚" + "═" * 68 + "╝")

    try:
        # Create the main example dome
        ui, dome = create_hot_glue_dome_example()

        # Demonstrate panel creator
        demonstrate_panel_creator()

        # Demonstrate database operations
        demonstrate_database_operations(ui)

        # Generate visualizations (optional, requires display)
        print("\n" + "=" * 70)
        generate_viz = input("\nGenerate visualizations? (y/n): ").strip().lower()
        if generate_viz == 'y':
            visualize_dome(ui)

        print("\n" + "=" * 70)
        print("✅ EXAMPLE COMPLETE!")
        print("=" * 70)
        print("\nNext steps:")
        print("  1. Check the generated database: example_dome.db")
        print("  2. View saved visualizations (if generated)")
        print("  3. Explore the code to customize your own dome")
        print("  4. Try different materials and configurations")
        print("\nFor more information, see the documentation in README.md")
        print("=" * 70 + "\n")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
