#!/usr/bin/env python3
"""
Geodesic Dome Builder - Main Entry Point

This is the main entry point for the Geodesic Dome Builder system.
It provides an interactive CLI for creating and managing dome designs.

Usage:
    python main.py              # Launch classic menu
    python main.py --enhanced   # Launch enhanced menu with AI features
    python main.py --help       # Show help
"""

import sys
import os
import argparse

# Ensure the dome_builder package is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dome_builder.ui.dome_builder_ui import DomeBuilderUI
from dome_builder.ui.panel_creator import PanelCreator


def print_banner():
    """Print application banner."""
    print("\n")
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 20 + "GEODESIC DOME BUILDER" + " " * 27 + "║")
    print("║" + " " * 12 + "Design, Cost, and Build Geodesic Domes" + " " * 18 + "║")
    print("╚" + "═" * 68 + "╝")
    print()


def print_menu():
    """Print main menu."""
    print("\n" + "=" * 70)
    print("MAIN MENU")
    print("=" * 70)
    print("\n1. Create New Dome")
    print("2. Load Saved Dome")
    print("3. List All Domes")
    print("4. Run Example (2-Frequency Dome)")
    print("5. Panel Creator")
    print("6. Material Library")
    print("7. Help")
    print("8. Exit")
    print()


def create_new_dome_interactive(ui: DomeBuilderUI):
    """Interactive dome creation."""
    print("\n" + "=" * 70)
    print("CREATE NEW DOME")
    print("=" * 70)

    name = input("\nDome name: ").strip()

    frequency = int(input("Frequency (1-5 recommended): "))

    print("\nSpecify dome size by:")
    print("1. Radius")
    print("2. Diameter")
    print("3. Circumference")
    choice = input("Choice (1-3): ").strip()

    radius, diameter, circumference = None, None, None

    if choice == '1':
        radius = float(input("Radius (inches): "))
    elif choice == '2':
        diameter = float(input("Diameter (inches): "))
    elif choice == '3':
        circumference = float(input("Circumference (inches): "))

    print("\nCreating dome geometry...")
    dome = ui.create_dome_from_specs(
        name=name,
        frequency=frequency,
        radius=radius,
        diameter=diameter,
        circumference=circumference
    )

    print(f"✓ Created {dome.name}")

    # Get strut types
    specs = ui.current_calculator.get_specs()
    print(f"\nThis dome requires {len(specs['strut_types'])} different strut types:")
    for strut_type, length in sorted(specs['strut_types'].items()):
        count = specs['strut_counts'][strut_type]
        print(f"  Type {strut_type}: {count} @ {length:.2f}\"")

    # Show available materials
    print("\nAvailable materials:")
    materials = ui.material_library.get_all_materials()
    for i, mat in enumerate(materials[:10], 1):  # Show first 10
        print(f"  {i}. {mat.name} (${mat.cost_per_unit}/{mat.unit})")

    # Assign materials
    print("\nAssign material to struts:")
    material_assignments = {}
    mat_name = input("Material name (or number) for all struts: ").strip()

    # If number, convert to name
    if mat_name.isdigit():
        idx = int(mat_name) - 1
        if 0 <= idx < len(materials):
            mat_name = materials[idx].name

    for strut_type in specs['strut_types'].keys():
        material_assignments[strut_type] = mat_name

    ui.assign_strut_materials(material_assignments)
    print("✓ Materials assigned")

    # Assign panels
    print("\nPanel template:")
    print("1. Basic")
    print("2. Clear Window")
    print("3. Insulated Wall")
    template_choice = input("Choice (1-3): ").strip()
    template_map = {'1': 'basic', '2': 'clear_window', '3': 'insulated_wall'}
    template = template_map.get(template_choice, 'basic')

    ui.assign_panels_to_frames(panel_template=template)
    print("✓ Panels assigned")

    # Calculate
    print("\nCalculating totals...")
    ui.calculate_dome_totals()

    # Show report
    ui.print_dome_report()

    # Save
    save = input("\nSave to database? (y/n): ").strip().lower()
    if save == 'y':
        dome_id = ui.save_dome_to_database()
        print(f"✓ Saved with ID: {dome_id}")

    return dome


def list_domes(ui: DomeBuilderUI):
    """List all saved domes."""
    print("\n" + "=" * 70)
    print("SAVED DOMES")
    print("=" * 70)

    domes = ui.list_saved_domes()

    if not domes:
        print("\nNo domes saved yet.")
        return

    for i, dome_info in enumerate(domes, 1):
        print(f"\n{i}. {dome_info['name']}")
        print(f"   ID: {dome_info['id']}")
        print(f"   Frequency: {dome_info['frequency']}")
        print(f"   Radius: {dome_info['radius']:.2f}\"")
        print(f"   Cost: ${dome_info['total_cost']:.2f}")


def run_example():
    """Run the example dome."""
    print("\nRunning example...")
    from dome_builder.examples.basic_2freq_dome import main as example_main
    example_main()


def show_help():
    """Show help information."""
    print("\n" + "=" * 70)
    print("HELP")
    print("=" * 70)
    print("\nGeodesic Dome Builder helps you:")
    print("  • Design geodesic domes of various frequencies")
    print("  • Calculate material requirements and costs")
    print("  • Estimate construction time and labor")
    print("  • Visualize dome structures in 3D")
    print("  • Create custom panels with hybrid materials")
    print("  • Track construction progress")
    print("\nKey Concepts:")
    print("  • Frequency: Higher frequency = more triangles, smoother sphere")
    print("  • Strut Types: Different lengths (A, B, C, etc.)")
    print("  • Panels: Triangular surfaces that fill frames")
    print("  • Frames: 3-strut triangular structures")
    print("\nFor more information, see README.md")


def main_classic():
    """Classic main application loop."""
    print_banner()

    # Initialize UI
    ui = DomeBuilderUI()

    while True:
        print_menu()
        choice = input("Choice: ").strip()

        if choice == '1':
            try:
                create_new_dome_interactive(ui)
            except Exception as e:
                print(f"Error: {e}")

        elif choice == '2':
            dome_id = input("\nEnter dome ID: ").strip()
            dome = ui.load_dome_from_database(dome_id)
            if dome:
                print(f"✓ Loaded {dome.name}")
                ui.print_dome_report()
            else:
                print("Dome not found.")

        elif choice == '3':
            list_domes(ui)

        elif choice == '4':
            run_example()

        elif choice == '5':
            print("\nPanel Creator - see examples/basic_2freq_dome.py for usage")

        elif choice == '6':
            print("\nMaterial Library:")
            for mat in ui.material_library.get_all_materials():
                print(f"  • {mat.name}: ${mat.cost_per_unit}/{mat.unit}")

        elif choice == '7':
            show_help()

        elif choice == '8':
            print("\nGoodbye!")
            break

        else:
            print("Invalid choice. Please try again.")

    return 0


def main_enhanced():
    """Enhanced menu system with AI features."""
    try:
        from dome_builder.menu_system.enhanced_menu import main as enhanced_main
        return enhanced_main()
    except ImportError as e:
        print(f"Error loading enhanced menu system: {e}")
        print("Falling back to classic menu...")
        return main_classic()


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Geodesic Dome Builder - Design and cost geodesic dome structures',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                  Launch classic menu interface
  %(prog)s --enhanced       Launch enhanced menu with AI features
  %(prog)s --version        Show version information

Enhanced Menu Features:
  • Profile-based configuration management
  • Sparse input handling (natural language commands)
  • Information bucketing and categorization
  • Pattern analysis and recommendations
  • GUI database controls
  • Evergreen seed information system
  • Dynamic background processing

For more information, see README.md
        """
    )

    parser.add_argument(
        '--enhanced',
        action='store_true',
        help='Launch enhanced menu system with AI features'
    )

    parser.add_argument(
        '--classic',
        action='store_true',
        help='Launch classic menu system (default)'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='Geodesic Dome Builder v2.0'
    )

    return parser.parse_args()


def main():
    """Main entry point."""
    args = parse_arguments()

    # Choose menu system
    if args.enhanced:
        return main_enhanced()
    else:
        # Default to classic menu
        return main_classic()


if __name__ == "__main__":
    sys.exit(main())
