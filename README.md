# 🏗️ Geodesic Dome Builder

A comprehensive Python system for designing, costing, and planning geodesic dome construction with advanced material tracking, parametric design, and 3D visualization.

## 📋 Overview

The Geodesic Dome Builder is a modular Python application that enables you to:

- **Design** geodesic domes of any frequency with parametric specifications
- **Calculate** precise material requirements, costs, and construction time
- **Visualize** dome structures in 3D with interactive rendering
- **Create** custom hybrid material panels with complex internal features
- **Track** all construction details from first principles
- **Database** persistent storage for all designs and components
- **Analyze** cost breakdowns, material quantities, and labor requirements

## 🎯 Key Features

### Parametric Dome Design
- Specify domes by radius, diameter, or circumference
- Support for multiple geodesic frequencies (1, 2, 3, 4, 5+)
- Automatic calculation of strut types (A, B, C, etc.) and quantities
- Dynamic geometry generation with precise vertex and edge calculations

### Material System
- Extensive material library (wood, metal, PVC, acrylic, polycarbonate, bamboo, etc.)
- Hybrid material composition for panels
- Material properties: cost, weight, strength, dimensions
- Custom material creation and management

### Advanced Panel System
- Monolithic or multi-layer panel construction
- Internal features: wiring, plumbing, insulation, batteries
- Connection ports: electrical, plumbing, airflow, tunnels
- Panel templates: windows, walls, solar panels, ventilation, battery storage
- Custom construction step tracking

### Frame & Skeleton Management
- 3-strut triangular frame construction
- Multiple attachment methods (screws, glue, bolts, zip ties, etc.)
- Frame-to-frame connections (electrical, plumbing, structural)
- Modular design for maximum flexibility

### Cost & Time Calculations
- Material cost tracking
- Labor cost estimation with adjustable hourly rates
- Hardware cost calculation
- Construction time estimates (solo and team builds)
- Waste factor inclusion
- Shopping list generation

### 3D Visualization
- Wireframe and solid rendering modes
- Color-coding by strut type or material
- Strut length and quantity analysis charts
- Cost breakdown pie charts
- Export to PNG/SVG

### Database Persistence
- SQLite database for all components
- CRUD operations for domes, materials, frames, struts, panels
- Construction log tracking
- Project management
- Backup and restore capabilities

## 🚀 Quick Start

### Installation

1. Clone or download this repository:
```bash
cd BAIttleBots
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Run the Example

The easiest way to get started is to run the included 2-frequency dome example:

```bash
python dome_builder/examples/basic_2freq_dome.py
```

This example demonstrates:
- Creating a 2-frequency geodesic dome
- Using hot glue stick materials (per user specification: 24 sticks for $12, 240" total)
- Calculating all costs and material requirements
- Generating visualizations
- Saving to database

### Interactive Mode

Launch the interactive UI:

```bash
python main.py
```

This provides a menu-driven interface for:
- Creating new domes
- Loading saved designs
- Exploring the material library
- Running examples

## 📖 Usage Examples

### Example 1: Create a Simple Dome

```python
from dome_builder.ui.dome_builder_ui import DomeBuilderUI

# Initialize
ui = DomeBuilderUI()

# Create a 2-frequency dome with 10-foot radius
dome = ui.create_dome_from_specs(
    name="My First Dome",
    frequency=2,
    radius=120.0  # inches
)

# Assign materials to all struts
ui.assign_strut_materials({
    'A': 'Pine Wooden Dowel 3/8"',
    'B': 'Pine Wooden Dowel 3/8"'
})

# Add panels
ui.assign_panels_to_frames(panel_template='clear_window')

# Calculate totals
ui.calculate_dome_totals()

# Print report
ui.print_dome_report()

# Save to database
dome_id = ui.save_dome_to_database()
```

### Example 2: Create Custom Panel

```python
from dome_builder.ui.panel_creator import PanelCreator

creator = PanelCreator()

# Create basic panel
panel = creator.create_basic_panel("My Solar Panel", area=100.0)

# Add layers
creator.add_layer("Polycarbonate Panel 1/4\"", thickness=0.25)

# Add features
creator.add_internal_feature('wiring')
creator.add_ports('electrical', 2)
creator.set_component_cost(150.0)  # Solar cells

# Finalize
panel = creator.finalize_panel()
```

### Example 3: Visualize Dome

```python
# Visualize in 3D (wireframe, colored by strut type)
ui.visualize_dome(
    mode='wireframe',
    color_by='strut_type',
    save_to='my_dome.png'
)

# Show cost breakdown
ui.show_cost_breakdown(save_to='costs.png')

# Show strut analysis
ui.show_strut_analysis(save_to='struts.png')
```

### Example 4: Generate Shopping List

```python
# Get detailed shopping list with waste factor
shopping_list = ui.generate_shopping_list(waste_percentage=10.0)

# Access strut materials
for material_name, data in shopping_list['strut_materials'].items():
    print(f"{material_name}:")
    print(f"  Total Length: {data['total_length']:.2f} {data['unit']}")
    print(f"  Count: {data['count']}")
    print(f"  Cost: ${data['total_cost']:.2f}")
```

## 🏗️ Architecture

### Module Structure

```
dome_builder/
├── core/                    # Core functionality
│   ├── geometry.py          # Geodesic calculations
│   ├── materials.py         # Material definitions
│   ├── components.py        # Strut, Panel, Frame, Dome classes
│   └── calculations.py      # Cost, time, material calculations
├── database/                # Persistence layer
│   ├── models.py            # Database schema
│   └── operations.py        # CRUD operations
├── renderer/                # 3D visualization
│   ├── renderer_3d.py       # Main renderer
│   └── colors.py            # Material colors
├── ui/                      # User interfaces
│   ├── panel_creator.py     # Panel creation interface
│   └── dome_builder_ui.py   # Main UI
├── utils/                   # Utilities
└── examples/                # Example scripts
    └── basic_2freq_dome.py  # 2-frequency dome example
```

### Component Hierarchy

```
Dome
├── Frame (multiple)
│   ├── Strut (3 per frame)
│   │   └── Material
│   ├── Exterior Panel
│   │   └── Material Layers (1+)
│   ├── Interior Panel
│   │   └── Material Layers (1+)
│   └── Separator Panels
│       └── Material Layers (1+)
└── Foundation
```

## 🔧 Advanced Features

### Hybrid Material Panels

Create panels with multiple material layers:

```python
creator.create_basic_panel("Insulated Panel", 100.0)
creator.add_layer("Clear Acrylic Sheet 1/8\"", 0.125)  # Outer
creator.add_layer("Clear Acrylic Sheet 1/8\"", 0.125)  # Inner
creator.add_internal_feature('insulation')
panel = creator.finalize_panel()
```

### Frame Features

Frames can contain complex internal systems:

```python
frame.has_electrical = True
frame.has_plumbing = True
frame.electrical_connections = ['frame_id_1', 'frame_id_2']
```

### Panel Ports

Panels can have connection ports for adjacent panels:

```python
panel.electrical_ports = 4  # 4 electrical connection points
panel.plumbing_ports = 2    # 2 plumbing connections
panel.airflow_ports = 2     # 2 air circulation ports
panel.tunnel_ports = 1      # 1 physical pass-through
```

### Construction Tracking

Track construction progress:

```python
with ui.database:
    ui.crud.add_construction_log(
        dome_id=dome.id,
        log_type='progress',
        description='Completed 10 frames',
        time_spent=4.0,  # hours
        cost_incurred=50.0
    )
```

## 📊 Example Output

When you run the example, you'll see detailed output including:

### Dome Specifications
```
📐 SPECIFICATIONS:
  Frequency: 2
  Radius: 120.00"
  Diameter: 240.00"
  Circumference: 754.00"
```

### Structure Details
```
🏗️  STRUCTURE:
  Total Frames: 30
  Total Panels: 30
  Surface Area: 15000.00 sq.in
```

### Strut Requirements
```
🔨 STRUTS BY TYPE:
  Type A: 30 struts @ 38.20" each
  Type B: 40 struts @ 36.50" each
```

### Cost Breakdown
```
💰 COSTS:
  Material Cost: $450.00
  Labor Cost: $325.00
  Foundation Cost: $0.00
  Hardware Cost: $125.00
  ─────────────────────
  TOTAL COST: $900.00
```

### Time Estimates
```
⏱️  CONSTRUCTION TIME:
  Total Hours: 13.0
  Person-Hours: 13.0
  Estimated Days (8hr/day): 1.6
```

## 🎨 Customization

### Add Custom Materials

```python
from dome_builder.core.materials import Material, MaterialType

custom_material = Material(
    name="Custom Carbon Fiber Rod",
    material_type=MaterialType.CARBON_FIBER,
    cost_per_unit=1.50,  # $ per inch
    unit="inches",
    weight_per_unit=0.005,  # lbs per inch
    cross_section_type="circular",
    dimensions={"diameter": 0.5},
    tensile_strength=500000,  # PSI
    color=(50, 50, 50),
    construction_time_per_unit=0.3
)

ui.material_library.add_material(custom_material)
```

### Create Panel Templates

```python
def create_my_template(creator, area):
    creator.create_basic_panel("My Template", area)
    creator.add_layer("My Material", 0.25)
    creator.add_internal_feature('custom_feature')
    return creator.finalize_panel()
```

## 🗃️ Database Schema

The system uses SQLite with the following main tables:

- **materials**: Material definitions
- **domes**: Dome designs and specifications
- **frames**: Frame components
- **struts**: Individual struts
- **panels**: Panel components
- **construction_logs**: Progress tracking
- **projects**: Project management

All tables support full CRUD operations through the `DomeCRUD` interface.

## 📈 Calculations

### Cost Calculations
- Material costs based on quantity and unit price
- Labor costs calculated from construction time and hourly rate
- Hardware costs estimated based on structure complexity
- Waste factor included (default 10%)

### Time Calculations
- Prep time: cutting, drilling, sanding
- Assembly time: frame construction
- Panel installation time
- Team efficiency factors

### Material Calculations
- Total length requirements
- Volume calculations for sheet materials
- Weight calculations
- Shopping list generation with stock length optimization

## 🧪 Testing

Run tests (when implemented):

```bash
pytest tests/
```

## 🤝 Contributing

This is a modular system designed for extension. Key extension points:

1. **New Materials**: Add to `MaterialLibrary`
2. **Panel Templates**: Add to `PanelCreator`
3. **Calculation Methods**: Extend calculator classes
4. **Renderers**: Add to `renderer/` module
5. **Database Tables**: Extend schema in `models.py`

## 📝 Notes

### Geodesic Dome Frequencies

- **Frequency 1**: 30 triangles (very coarse)
- **Frequency 2**: 120 triangles (example used here)
- **Frequency 3**: 270 triangles
- **Frequency 4**: 480 triangles
- Higher frequencies = smoother sphere, more complex construction

### Material Specifications

The example uses hot glue sticks per user specification:
- 24 sticks for $12
- 240 inches total length
- ~3/8" diameter
- Covers 20 linear feet

### Construction Methods

The system supports multiple attachment methods:
- Screws
- Glue
- Bolts
- Zip ties
- Paracord
- Staples
- Mechanical snaps
- Clamps
- Welding

## 🐛 Troubleshooting

### Visualization Issues

If visualizations don't display:
- Ensure matplotlib is installed: `pip install matplotlib`
- Use `save_to` parameter to save to file instead of displaying
- Check that you have display support (may not work in headless environments)

### Database Issues

If database errors occur:
- Check file permissions
- Ensure database path is writable
- Use `database.backup()` to create backups

## 📚 Additional Resources

### Geodesic Geometry
- Learn about geodesic domes: [Wikipedia - Geodesic Dome](https://en.wikipedia.org/wiki/Geodesic_dome)
- Frequency calculations: [Desert Domes](https://www.desertdomes.com/)

### Construction Guides
- [Geodesic Dome Notes](http://www.geodesichelp.com/)
- [Dome Calculator](https://www.domerama.com/calculators/)

## 📄 License

This project is provided as-is for educational and personal use.

## 🙏 Acknowledgments

Built with modern Python best practices and modular design principles for maximum extensibility and maintainability.

---

**Happy Dome Building! 🏗️✨**
