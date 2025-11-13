"""
Enhanced Menu System

Comprehensive menu system with profile management, sparse input handling,
information bucketing, and database controls.
"""

import sys
import os
from typing import Optional, Dict, Any, Callable
from datetime import datetime

# Import menu system components
from .profile_manager import ProfileManager
from .discriminator import InformationDiscriminator, BucketType
from .sparse_input_handler import SparseInputHandler, InputCompleteness
from .sequencer import DynamicSequencer, TaskPriority
from .seed_system import SeedManager

# Import database components
from ..database.gui_controller import DatabaseGUIController, InteractiveDatabaseBuilder, TableSchema
from ..database.pattern_analyzer import PatternAnalyzer, PatternDatabase

# Import UI components
from ..ui.dome_builder_ui import DomeBuilderUI


class EnhancedMenuSystem:
    """
    Enhanced menu system with all advanced features.

    Integrates:
    - Profile management
    - Sparse input handling
    - Information bucketing
    - Pattern analysis
    - Database GUI controls
    - Seed information system
    - Dynamic sequencing
    """

    def __init__(self):
        # Core components
        self.profile_manager = ProfileManager()
        self.discriminator = InformationDiscriminator()
        self.sparse_handler = SparseInputHandler()
        self.sequencer = DynamicSequencer()
        self.seed_manager = SeedManager()

        # Database components
        self.db_controller = DatabaseGUIController()
        self.pattern_db = PatternDatabase()
        self.pattern_analyzer = PatternAnalyzer(self.pattern_db)

        # Dome builder UI
        self.dome_ui: Optional[DomeBuilderUI] = None

        # State
        self.running = True
        self.session_start = datetime.now()

        # Initialize
        self._initialize()

    def _initialize(self):
        """Initialize the menu system"""
        # Load default profile
        if not self.profile_manager.load_profile('default'):
            self.profile_manager.create_default_profile()
            self.profile_manager.load_profile('default')

        # Start sequencer
        self.sequencer.start()

        # Connect to database
        self.db_controller.connect()

        # Initialize dome UI with profile settings
        db_path = self.profile_manager.get_setting('db_path', 'dome_builder.db')
        self.dome_ui = DomeBuilderUI(db_path=db_path)

        # Record initialization
        self.pattern_analyzer.record_event('system_start', {
            'profile': self.profile_manager.current_profile,
            'timestamp': datetime.now().isoformat()
        })

    def print_banner(self):
        """Print application banner"""
        print("\n")
        print("╔" + "═" * 78 + "╗")
        print("║" + " " * 22 + "GEODESIC DOME BUILDER" + " " * 35 + "║")
        print("║" + " " * 15 + "Enhanced Menu System with AI Integration" + " " * 22 + "║")
        print("║" + " " * 28 + f"Profile: {self.profile_manager.current_profile:^20}" + " " * 2 + "║")
        print("╚" + "═" * 78 + "╝")
        print()

    def print_main_menu(self):
        """Print main menu"""
        print("\n" + "=" * 80)
        print("MAIN MENU")
        print("=" * 80)
        print("\n┌─ Dome Operations")
        print("│  1. Create New Dome")
        print("│  2. Load Saved Dome")
        print("│  3. List All Domes")
        print("│  4. Run Example")
        print("│")
        print("├─ Menu System Features")
        print("│  5. Profile Management")
        print("│  6. Information Buckets")
        print("│  7. Sparse Input Mode")
        print("│  8. View Seed Information")
        print("│")
        print("├─ Database & Analysis")
        print("│  9. Database Control Panel")
        print("│  10. Pattern Analysis")
        print("│  11. Show Recommendations")
        print("│")
        print("├─ Utilities")
        print("│  12. Material Library")
        print("│  13. Settings")
        print("│  14. Help")
        print("│")
        print("└─ 0. Exit")
        print()

    def handle_input(self, user_input: str) -> bool:
        """
        Handle user input with sparse input processing

        Returns:
            True if command was handled, False to exit
        """
        user_input = user_input.strip()

        if not user_input:
            return True

        # Record event
        self.pattern_analyzer.record_event('menu_input', {'input': user_input})

        # Route information
        self.discriminator.route(user_input, metadata={'source': 'menu_input'})

        # Parse sparse input
        parsed = self.sparse_handler.parse_sparse_input(user_input)

        # Handle based on completeness
        if parsed.completeness == InputCompleteness.FRAGMENT:
            suggestions = self.sparse_handler.suggest_completions(parsed)
            if suggestions:
                print("\nSuggestions:")
                for suggestion in suggestions:
                    print(f"  • {suggestion}")

        # Handle numeric menu choices
        if user_input.isdigit():
            return self._handle_menu_choice(user_input)

        # Handle text commands
        if parsed.intent in ['query', 'create', 'configure']:
            print(f"\nInterpreted as: {parsed.suggested_prompt}")
            confirm = input("Execute? (y/n): ").strip().lower()
            if confirm == 'y':
                return self._execute_parsed_command(parsed)

        return True

    def _handle_menu_choice(self, choice: str) -> bool:
        """Handle numeric menu choices"""
        handlers: Dict[str, Callable] = {
            '0': lambda: False,  # Exit
            '1': self.create_dome_menu,
            '2': self.load_dome_menu,
            '3': self.list_domes_menu,
            '4': self.run_example_menu,
            '5': self.profile_menu,
            '6': self.buckets_menu,
            '7': self.sparse_input_mode,
            '8': self.view_seeds_menu,
            '9': self.database_control_menu,
            '10': self.pattern_analysis_menu,
            '11': self.recommendations_menu,
            '12': self.material_library_menu,
            '13': self.settings_menu,
            '14': self.help_menu
        }

        handler = handlers.get(choice)
        if handler:
            result = handler()
            return result if result is not None else True
        else:
            print("Invalid choice. Please try again.")
            return True

    def _execute_parsed_command(self, parsed) -> bool:
        """Execute a parsed command"""
        # Route to appropriate handler based on context
        context_handlers = {
            'dome': self.create_dome_menu,
            'material': self.material_library_menu,
            'database': self.database_control_menu,
            'settings': self.settings_menu
        }

        handler = context_handlers.get(parsed.context)
        if handler:
            handler()
        else:
            print(f"Context '{parsed.context}' not yet implemented")

        return True

    # ===========================
    # Menu Handlers
    # ===========================

    def create_dome_menu(self):
        """Create new dome menu"""
        print("\n" + "=" * 80)
        print("CREATE NEW DOME")
        print("=" * 80)

        # Use sparse input for dome creation
        name = input("\nDome name: ").strip()

        parsed_freq = self.sparse_handler.parse_sparse_input(input("Frequency (or describe): ").strip())
        frequency = int(parsed_freq.extracted_params.get('numbers', [3])[0])

        parsed_size = self.sparse_handler.parse_sparse_input(input("Size (e.g., '10 ft diameter'): ").strip())

        # Extract size
        radius = None
        if 'size' in parsed_size.extracted_params:
            radius = parsed_size.extracted_params['size'] * 12  # Convert to inches

        print("\nCreating dome...")
        try:
            dome = self.dome_ui.create_dome_from_specs(
                name=name,
                frequency=frequency,
                radius=radius
            )
            print(f"✓ Created {dome.name}")

            # Continue with material assignment...
            self._complete_dome_creation(dome)

        except Exception as e:
            print(f"Error: {e}")

        self.pattern_analyzer.record_event('dome_created', {'name': name, 'frequency': frequency})

    def _complete_dome_creation(self, dome):
        """Complete dome creation with materials and panels"""
        specs = self.dome_ui.current_calculator.get_specs()

        print(f"\nStrut types required: {len(specs['strut_types'])}")
        for strut_type, length in sorted(specs['strut_types'].items()):
            count = specs['strut_counts'][strut_type]
            print(f"  Type {strut_type}: {count} @ {length:.2f}\"")

        # Use default material from profile
        default_material = self.profile_manager.get_setting('default_material', 'Pine Wooden Dowel')

        material_assignments = {}
        for strut_type in specs['strut_types'].keys():
            material_assignments[strut_type] = default_material

        self.dome_ui.assign_strut_materials(material_assignments)
        self.dome_ui.assign_panels_to_frames(panel_template='basic')
        self.dome_ui.calculate_dome_totals()

        print("\n")
        self.dome_ui.print_dome_report()

        if self.profile_manager.settings.auto_save:
            dome_id = self.dome_ui.save_dome_to_database()
            print(f"\n✓ Auto-saved with ID: {dome_id}")

    def load_dome_menu(self):
        """Load dome menu"""
        print("\n" + "=" * 80)
        print("LOAD DOME")
        print("=" * 80)

        dome_id = input("\nEnter dome ID or name: ").strip()

        dome = self.dome_ui.load_dome_from_database(dome_id)
        if dome:
            print(f"✓ Loaded {dome.name}")
            self.dome_ui.print_dome_report()
        else:
            print("Dome not found.")

        self.pattern_analyzer.record_event('dome_loaded', {'dome_id': dome_id})

    def list_domes_menu(self):
        """List all domes"""
        print("\n" + "=" * 80)
        print("SAVED DOMES")
        print("=" * 80)

        domes = self.dome_ui.list_saved_domes()

        if not domes:
            print("\nNo domes saved yet.")
            return

        for i, dome_info in enumerate(domes, 1):
            print(f"\n{i}. {dome_info['name']}")
            print(f"   ID: {dome_info['id']} | Frequency: {dome_info['frequency']} | "
                  f"Radius: {dome_info['radius']:.2f}\" | Cost: ${dome_info['total_cost']:.2f}")

    def run_example_menu(self):
        """Run example dome"""
        print("\nRunning 2-frequency dome example...")
        from ..examples.basic_2freq_dome import main as example_main
        example_main()

    def profile_menu(self):
        """Profile management menu"""
        print("\n" + "=" * 80)
        print("PROFILE MANAGEMENT")
        print("=" * 80)

        profiles = self.profile_manager.list_profiles()
        print(f"\nCurrent profile: {self.profile_manager.current_profile}")
        print("\nAvailable profiles:")
        for profile in profiles:
            marker = " (active)" if profile == self.profile_manager.current_profile else ""
            print(f"  • {profile}{marker}")

        print("\n1. Load profile")
        print("2. Save current as new profile")
        print("3. Back")

        choice = input("\nChoice: ").strip()

        if choice == '1':
            profile_name = input("Profile name: ").strip()
            if self.profile_manager.load_profile(profile_name):
                print(f"✓ Loaded profile: {profile_name}")
                # Reinitialize UI with new settings
                db_path = self.profile_manager.get_setting('db_path')
                self.dome_ui = DomeBuilderUI(db_path=db_path)

        elif choice == '2':
            profile_name = input("New profile name: ").strip()
            if self.profile_manager.save_profile(profile_name):
                print(f"✓ Saved profile: {profile_name}")

    def buckets_menu(self):
        """Information buckets menu"""
        print("\n" + "=" * 80)
        print("INFORMATION BUCKETS")
        print("=" * 80)

        for bucket_type in BucketType:
            entries = self.discriminator.load_bucket_entries(bucket_type, limit=5)
            print(f"\n{bucket_type.value.upper()} ({len(entries)} recent entries)")
            for entry in entries[:3]:
                timestamp = entry.timestamp.strftime('%Y-%m-%d %H:%M')
                content_preview = entry.content[:60] + "..." if len(entry.content) > 60 else entry.content
                print(f"  [{timestamp}] {content_preview}")

        input("\nPress Enter to continue...")

    def sparse_input_mode(self):
        """Interactive sparse input mode"""
        print("\n" + "=" * 80)
        print("SPARSE INPUT MODE")
        print("=" * 80)
        print("\nEnter partial commands or descriptions. Type 'exit' to return.")
        print("Examples: 'create dome', 'show materials', 'frequency 3'\n")

        while True:
            user_input = input("sparse> ").strip()

            if user_input.lower() in ['exit', 'quit', 'back']:
                break

            parsed = self.sparse_handler.parse_sparse_input(user_input)

            print(f"\n--- Analysis ---")
            print(f"Intent: {parsed.intent}")
            print(f"Context: {parsed.context}")
            print(f"Completeness: {parsed.completeness.value} ({parsed.confidence:.0%})")

            if parsed.extracted_params:
                print(f"Extracted: {parsed.extracted_params}")

            if parsed.missing_fields:
                print(f"Missing: {', '.join(parsed.missing_fields)}")

            print(f"\nSuggested: {parsed.suggested_prompt.split('[Metadata]')[0]}")
            print()

    def view_seeds_menu(self):
        """View seed information"""
        print("\n" + "=" * 80)
        print("EVERGREEN SEED INFORMATION")
        print("=" * 80)

        categories = set(seed.category for seed in self.seed_manager.get_all_seeds())

        print("\nCategories:")
        for i, category in enumerate(sorted(categories), 1):
            seeds = self.seed_manager.get_seeds_by_category(category)
            print(f"  {i}. {category.upper()} ({len(seeds)} seeds)")

        print("\n0. View all")
        choice = input("\nChoice: ").strip()

        if choice == '0':
            print("\n" + self.seed_manager.inject_seeds())
        elif choice.isdigit():
            idx = int(choice) - 1
            cats = sorted(categories)
            if 0 <= idx < len(cats):
                print("\n" + self.seed_manager.inject_seeds(categories=[cats[idx]]))

        input("\nPress Enter to continue...")

    def database_control_menu(self):
        """Database control panel"""
        print("\n" + "=" * 80)
        print("DATABASE CONTROL PANEL")
        print("=" * 80)

        print("\n1. List tables")
        print("2. View table schema")
        print("3. Create new table")
        print("4. Query data")
        print("5. Backup database")
        print("6. Export schema")
        print("7. Back")

        choice = input("\nChoice: ").strip()

        if choice == '1':
            tables = self.db_controller.list_tables()
            print(f"\nTables ({len(tables)}):")
            for table in tables:
                stats = self.db_controller.get_table_stats(table)
                if stats:
                    print(f"  • {table}: {stats['row_count']} rows, {stats['size_kb']:.1f} KB")

        elif choice == '2':
            table_name = input("Table name: ").strip()
            schema = self.db_controller.get_table_schema(table_name)
            if schema:
                print(f"\nSchema for '{table_name}':")
                print(f"\nColumns ({len(schema['columns'])}):")
                for col in schema['columns']:
                    pk = " PRIMARY KEY" if col['primary_key'] else ""
                    nullable = " NULL" if col['nullable'] else " NOT NULL"
                    print(f"  • {col['name']} {col['type']}{pk}{nullable}")

        elif choice == '3':
            builder = InteractiveDatabaseBuilder(self.db_controller)
            table_name = input("Table name: ").strip()
            builder.start_table(table_name)

            while True:
                add_more = input("Add column? (y/n): ").strip().lower()
                if add_more != 'y':
                    break
                builder.add_column_interactive()

            builder.create_current_table()

        elif choice == '5':
            backup_path = f"dome_builder_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            if self.db_controller.backup_database(backup_path):
                print(f"✓ Backup created: {backup_path}")

        elif choice == '6':
            output_path = "database_schema.json"
            if self.db_controller.export_schema_to_json(output_path):
                print(f"✓ Schema exported to: {output_path}")

        input("\nPress Enter to continue...")

    def pattern_analysis_menu(self):
        """Pattern analysis menu"""
        print("\n" + "=" * 80)
        print("PATTERN ANALYSIS")
        print("=" * 80)

        patterns = self.pattern_db.find_patterns(min_frequency=3, min_confidence=0.5)

        if not patterns:
            print("\nNo significant patterns detected yet.")
            return

        print(f"\nDetected {len(patterns)} patterns:\n")
        for pattern in patterns[:10]:
            print(f"• {pattern.name}")
            print(f"  Type: {pattern.pattern_type} | Frequency: {pattern.frequency} | "
                  f"Confidence: {pattern.confidence:.0%}")
            print(f"  {pattern.description}")
            print()

        input("Press Enter to continue...")

    def recommendations_menu(self):
        """Show recommendations based on patterns"""
        print("\n" + "=" * 80)
        print("RECOMMENDATIONS")
        print("=" * 80)

        recommendations = self.pattern_analyzer.get_recommendations()

        if not recommendations:
            print("\nNo recommendations yet. Keep using the system to generate insights!")
        else:
            print("\nBased on your usage patterns:\n")
            for i, rec in enumerate(recommendations, 1):
                print(f"{i}. {rec}\n")

        input("Press Enter to continue...")

    def material_library_menu(self):
        """Material library"""
        print("\n" + "=" * 80)
        print("MATERIAL LIBRARY")
        print("=" * 80)

        materials = self.dome_ui.material_library.get_all_materials()

        print(f"\nAvailable materials ({len(materials)}):\n")
        for mat in materials:
            print(f"• {mat.name}")
            print(f"  Type: {mat.material_type.value} | Cost: ${mat.cost_per_unit}/{mat.unit} | "
                  f"Weight: {mat.weight_per_unit}/{mat.unit}")

        input("\nPress Enter to continue...")

    def settings_menu(self):
        """Settings menu"""
        print("\n" + "=" * 80)
        print("SETTINGS")
        print("=" * 80)

        settings = self.profile_manager.settings

        print(f"\nCurrent settings:")
        print(f"  Database Path: {settings.db_path}")
        print(f"  Hourly Labor Rate: ${settings.hourly_labor_rate}")
        print(f"  Efficiency Factor: {settings.efficiency_factor}")
        print(f"  Auto Save: {settings.auto_save}")
        print(f"  Default Material: {settings.default_material}")
        print(f"  Ghost Input: {settings.ghost_input_enabled}")

        print("\n1. Modify setting")
        print("2. Reset to defaults")
        print("3. Back")

        choice = input("\nChoice: ").strip()

        if choice == '1':
            setting = input("Setting name: ").strip()
            value = input("New value: ").strip()

            # Convert value to appropriate type
            if value.lower() in ['true', 'false']:
                value = value.lower() == 'true'
            elif value.replace('.', '').isdigit():
                value = float(value) if '.' in value else int(value)

            if self.profile_manager.update_setting(setting, value):
                print(f"✓ Updated {setting}")

    def help_menu(self):
        """Help menu"""
        print("\n" + "=" * 80)
        print("HELP")
        print("=" * 80)

        # Inject relevant seed information
        help_seeds = self.seed_manager.inject_seeds(categories=['system'])
        print(help_seeds)

        input("\nPress Enter to continue...")

    def cleanup(self):
        """Cleanup on exit"""
        self.sequencer.stop()
        self.db_controller.disconnect()
        self.pattern_db.close()

        # Analyze final buffer
        self.pattern_analyzer.analyze_buffer()

        print("\nSession statistics:")
        duration = (datetime.now() - self.session_start).total_seconds() / 60
        print(f"  Duration: {duration:.1f} minutes")
        print(f"  Profile: {self.profile_manager.current_profile}")

    def run(self):
        """Main menu loop"""
        self.print_banner()

        while self.running:
            try:
                self.print_main_menu()
                user_input = input("Choice or command: ").strip()

                if not user_input:
                    continue

                if user_input == '0':
                    break

                self.running = self.handle_input(user_input)

            except KeyboardInterrupt:
                print("\n\nInterrupted. Exiting...")
                break
            except Exception as e:
                print(f"\nError: {e}")

        self.cleanup()
        print("\nGoodbye!")


def main():
    """Entry point for enhanced menu system"""
    menu = EnhancedMenuSystem()
    menu.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
