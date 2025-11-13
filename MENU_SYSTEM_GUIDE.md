# Enhanced Menu System Guide

## Overview

The Geodesic Dome Builder now features a comprehensive, AI-powered menu system with advanced features for configuration management, information organization, and pattern analysis.

## Getting Started

### Launch Options

```bash
# Classic menu (simple, streamlined)
python main.py

# Enhanced menu (full features)
python main.py --enhanced

# Show help
python main.py --help
```

## Core Features

### 1. Profile-Based Configuration

**Profiles** allow you to save and load different configurations for various use cases.

#### Default Profile Structure
Located in `custommenufiles/profiles/default.json`:

```json
{
  "profile_name": "default",
  "settings": {
    "db_path": "dome_builder.db",
    "hourly_labor_rate": 25.0,
    "efficiency_factor": 1.0,
    "auto_save": true,
    "default_material": "Pine Wooden Dowel"
  },
  "menu_behavior": {
    "show_help_on_start": false,
    "auto_load_last_dome": false,
    "enable_quick_commands": true
  }
}
```

#### Creating Custom Profiles

1. Navigate to **Profile Management** (menu option 5)
2. Modify settings as needed
3. Save as new profile with a descriptive name
4. Switch between profiles instantly

**Example Use Cases:**
- **"quick_build"** - Fast dome creation with defaults
- **"precise"** - Detailed configuration, confirmations enabled
- **"experimental"** - Custom materials, advanced features

### 2. Information Bucketing System

The system automatically categorizes information into specialized "buckets" for organization and retrieval.

#### Bucket Types

| Bucket | Purpose | Auto-Processing |
|--------|---------|----------------|
| **Context** | Session history, runtime state | ✓ |
| **Instructions** | Sparse user commands, prompts | ✓ |
| **Patterns** | Detected usage patterns | ✓ |
| **Analysis** | Analytical results, insights | ✓ |
| **Settings** | Configuration overrides | Manual |
| **Seeds** | Evergreen foundational info | Manual |

#### Accessing Buckets

- **Menu Option 6**: View all buckets with recent entries
- **Win+B** (AutoHotkey): Open buckets folder in explorer
- **API**: Use `InformationDiscriminator` class programmatically

#### How It Works

```python
from dome_builder.menu_system.discriminator import InformationDiscriminator

discriminator = InformationDiscriminator()

# Automatically routes to appropriate bucket
entry = discriminator.route(
    "Create a 3-frequency dome with 10ft diameter",
    metadata={'source': 'user_input'}
)

# Entry is now stored in the INSTRUCTIONS bucket
# and can be retrieved later
```

### 3. Sparse Input Handling

The system intelligently interprets partial or incomplete commands.

#### Examples

| Your Input | System Interpretation |
|------------|----------------------|
| "dome frequency 3" | Create dome → frequency=3 → prompts for size |
| "show materials wood" | Query materials → filter by type=wood |
| "set labor rate 30" | Configure settings → hourly_labor_rate=30 |

#### Sparse Input Mode

Access via **Menu Option 7** for interactive testing:

```
sparse> create dome
--- Analysis ---
Intent: create
Context: dome
Completeness: sparse (50%)
Missing: frequency, size
Suggested: Create a dome (need to specify: frequency, size)
```

#### How It Works

```python
from dome_builder.menu_system.sparse_input_handler import SparseInputHandler

handler = SparseInputHandler()
parsed = handler.parse_sparse_input("dome 3 freq")

# Extracts:
# - intent: "create"
# - context: "dome"
# - extracted_params: {'numbers': [3], frequency: 3}
# - missing_fields: ['size']
```

### 4. Dynamic Sequencing & Background Processing

Process tasks asynchronously without blocking the main interface.

#### Ghost Processor

Background tasks that don't steal focus or interrupt workflow:

```python
from dome_builder.menu_system.sequencer import DynamicSequencer, TaskPriority

sequencer = DynamicSequencer()
sequencer.start()

# Submit background task
task_id = sequencer.add_background_task(
    name="Calculate all material costs",
    callback=calculate_costs_function,
    priority=TaskPriority.HIGH
)

# Check later (non-blocking)
if sequencer.ghost_processor.is_complete(task_id):
    result = sequencer.ghost_processor.get_result(task_id)
```

#### Information Fragments

Build bigger-picture understanding over time:

```python
# Add fragments throughout session
sequencer.add_fragment(
    category="user_preferences",
    content={"preferred_material": "Oak"},
    priority=TaskPriority.NORMAL
)

sequencer.add_fragment(
    category="user_preferences",
    content={"typical_dome_size": "10ft"},
    priority=TaskPriority.NORMAL
)

# Get composite view
big_picture = sequencer.get_big_picture()
# Returns organized view of all collected information
```

### 5. Pattern Analysis & Recommendations

The system learns from your usage and provides intelligent recommendations.

#### Tracked Patterns

- **Event Frequency**: How often you use specific features
- **Sequences**: Common workflows (e.g., create → assign materials → save)
- **Time Patterns**: When you're most active
- **Material Preferences**: Which materials you use most

#### Viewing Patterns

**Menu Option 10**: Pattern Analysis

```
Detected 5 patterns:

• Frequent dome creation
  Type: event_frequency | Frequency: 15 | Confidence: 85%
  User frequently triggers dome creation events

• Sequence: create_dome->assign_materials
  Type: sequence | Frequency: 12 | Confidence: 80%
  User often performs create_dome followed by assign_materials
```

#### Getting Recommendations

**Menu Option 11**: Show Recommendations

```
Based on your usage patterns:

1. You frequently use 'create_dome'. Consider creating a shortcut or preset.
2. Detected common workflow: create_dome->assign_materials.
   Consider combining these steps.
3. You're often active around 14:00. System optimizations could be
   scheduled for off-peak hours.
```

### 6. Database Control Panel

Graphical interface for managing the database without SQL knowledge.

#### Features

**Menu Option 9**: Database Control Panel

1. **List Tables** - View all tables with row counts and sizes
2. **View Schema** - Inspect table structures, columns, and relationships
3. **Create Table** - Interactive table builder (no SQL required)
4. **Query Data** - Execute custom queries
5. **Backup** - Create timestamped backups
6. **Export Schema** - Export to JSON for documentation

#### Interactive Table Creation

```
Table name: custom_notes
Add column? (y/n): y

--- Add Column ---
Column name: note_id
Column types:
  1. INTEGER
  2. TEXT
  3. REAL
  4. BLOB
  5. DATETIME
Select type (1-5): 1
Nullable? (y/n): n
Unique? (y/n): n
Primary key? (y/n): y

✓ Added column: note_id (INTEGER)
```

### 7. Evergreen Seed Information

Foundational knowledge that's always available and can be injected into contexts.

#### Core Seeds

The system includes these built-in seeds:

- **Core Geodesic Principles** - Fundamental geometry concepts
- **Material Selection Guidelines** - How to choose materials
- **Safety Guidelines** - Essential safety information
- **Cost Estimation Basics** - Approach to budgeting
- **Design Patterns** - Proven design approaches
- **Menu System Help** - How to use the system

#### Viewing Seeds

**Menu Option 8**: View Seed Information

```
GEOMETRY

### Core Geodesic Principles
**description:** Foundational principles of geodesic dome construction
**key_concepts:**
  - Geodesic domes distribute stress evenly across structure
  - Frequency determines subdivision complexity
  - Higher frequency = more triangles, smoother curve
```

#### Creating Custom Seeds

```python
from dome_builder.menu_system.seed_system import SeedManager

seed_manager = SeedManager()

# Create from template
seed = seed_manager.create_seed_from_template(
    category="materials",
    title="Aluminum Specifications",
    template_type="reference"
)

# Add content
seed.content = {
    'description': 'Detailed aluminum specifications',
    'formulas': {'strength': 'tensile_strength * cross_section'},
    'examples': ['6061-T6', '7075-T6']
}

seed_manager.add_seed(seed)
```

#### Injecting Seeds into Prompts

```python
# Get specific categories
relevant_info = seed_manager.inject_seeds(
    categories=['geometry', 'materials']
)

# Use in prompt
prompt = f"{relevant_info}\n\nNow create a dome with..."
```

### 8. AutoHotkey Integration

Windows users can use the included AutoHotkey script for system-wide control.

**File**: `gc_menu_tracker.ahk`

#### Hotkeys

- **Win+G**: Launch Geodesic Dome Builder
- **Win+Shift+G**: Launch with profile selection
- **Win+Alt+G**: Show tracking statistics
- **Win+Ctrl+G**: Reset tracking data
- **Win+P**: Quick profile switch
- **Win+B**: Show information buckets
- **Win+H**: Show help

#### Features

- Session tracking and statistics
- Event logging
- Profile switching
- Quick access to buckets
- Non-intrusive notifications

## Advanced Usage

### Combining Features

#### Example: Smart Dome Creation Workflow

1. **Set up profile** for your project type
2. **Use sparse input** to quickly specify requirements
3. **System learns patterns** from your choices
4. **Background processing** calculates optimizations
5. **Seeds provide** relevant reference information
6. **Recommendations suggest** improvements based on patterns

```python
# This all happens automatically in enhanced mode
menu = EnhancedMenuSystem()
menu.run()

# User types: "dome 3 freq 10ft oak"
# System:
# 1. Parses sparse input
# 2. Routes to instructions bucket
# 3. Extracts: frequency=3, size=10ft, material=oak
# 4. Creates dome in background
# 5. Records pattern for future recommendations
# 6. Injects relevant seed information
# 7. Presents result
```

### Programmatic API

All components can be used programmatically:

```python
from dome_builder.menu_system import (
    ProfileManager,
    InformationDiscriminator,
    SparseInputHandler,
    DynamicSequencer,
    SeedManager
)

# Initialize components
profile_mgr = ProfileManager()
profile_mgr.load_profile('default')

discriminator = InformationDiscriminator()
sparse_handler = SparseInputHandler()
sequencer = DynamicSequencer()
seed_mgr = SeedManager()

# Use in your application
user_input = get_user_input()
parsed = sparse_handler.parse_sparse_input(user_input)
discriminator.route(parsed.original)
# ...
```

## File Structure

```
BAIttleBots/
├── custommenufiles/
│   ├── profiles/           # Configuration profiles
│   │   ├── default.json
│   │   └── *.json
│   ├── buckets/            # Information buckets
│   │   ├── context/
│   │   ├── instructions/
│   │   ├── patterns/
│   │   ├── analysis/
│   │   ├── settings/
│   │   └── seeds/
│   ├── menus/              # Menu definitions
│   ├── templates/          # Reusable templates
│   └── sequence_cache/     # Dynamic sequencer cache
├── dome_builder/
│   ├── menu_system/        # Menu system components
│   │   ├── __init__.py
│   │   ├── profile_manager.py
│   │   ├── discriminator.py
│   │   ├── sparse_input_handler.py
│   │   ├── sequencer.py
│   │   ├── seed_system.py
│   │   └── enhanced_menu.py
│   ├── database/
│   │   ├── gui_controller.py      # Database GUI
│   │   └── pattern_analyzer.py    # Pattern analysis
│   └── ...
├── gc_menu_tracker.ahk     # AutoHotkey script
├── main.py                 # Entry point
└── MENU_SYSTEM_GUIDE.md    # This file
```

## Configuration

### Environment Variables

```bash
# Optional overrides
export GC_PROFILE=advanced
export GC_DB_PATH=/custom/path/dome_builder.db
export GC_AUTO_SAVE=true
```

### Profile Locations

Profiles can be stored in:
1. `custommenufiles/profiles/` (default)
2. `~/.config/gc/profiles/` (user-specific)
3. Custom path via environment variable

## Troubleshooting

### Enhanced Menu Won't Load

```bash
# Check imports
python -c "from dome_builder.menu_system import ProfileManager"

# If import fails, check Python path
export PYTHONPATH=/path/to/BAIttleBots:$PYTHONPATH
```

### Buckets Not Saving

Ensure directory permissions:
```bash
chmod -R 755 custommenufiles/
```

### Pattern Analysis Empty

Patterns require usage data. Use the system for several sessions, then check:
```bash
python main.py --enhanced
# Select option 10: Pattern Analysis
```

## Best Practices

### 1. Use Profiles for Different Contexts

- **production**: Tested materials, safety checks enabled
- **testing**: Experimental materials, quick iterations
- **education**: Detailed help, seed information displayed

### 2. Review Buckets Regularly

Check instruction and pattern buckets to understand how the system is learning.

### 3. Create Custom Seeds

Document your organization's specific knowledge as seeds for consistent reference.

### 4. Monitor Patterns

Use pattern analysis to identify inefficiencies in your workflow.

### 5. Backup Database

Use the database control panel to create regular backups:
```
Menu → 9 (Database) → 5 (Backup)
```

## API Reference

### ProfileManager

```python
manager = ProfileManager()
manager.load_profile('name')
manager.save_profile('name')
manager.get_setting('key')
manager.update_setting('key', value)
```

### InformationDiscriminator

```python
disc = InformationDiscriminator()
entry = disc.route(content, metadata, tags)
collector = disc.get_collector(BucketType.CONTEXT)
entries = disc.load_bucket_entries(BucketType.INSTRUCTIONS)
```

### SparseInputHandler

```python
handler = SparseInputHandler()
parsed = handler.parse_sparse_input(text)
suggestions = handler.suggest_completions(parsed)
formatted = handler.format_for_llm(parsed)
```

### DynamicSequencer

```python
seq = DynamicSequencer()
seq.start()
frag_id = seq.add_fragment(category, content, priority)
task_id = seq.add_background_task(name, callback, priority)
big_picture = seq.get_big_picture()
seq.stop()
```

### SeedManager

```python
seeds = SeedManager()
seed = seeds.get_seed('seed_id')
seeds_list = seeds.get_seeds_by_category('geometry')
injected = seeds.inject_seeds(categories=['geometry', 'materials'])
```

## Contributing

To add new features to the menu system:

1. Create component in `dome_builder/menu_system/`
2. Update `__init__.py` exports
3. Integrate into `enhanced_menu.py`
4. Add tests
5. Update this documentation

## Support

- **Issues**: Report at the project repository
- **Questions**: See main README.md
- **Feature Requests**: Open an issue with the enhancement label

---

**Version**: 2.0
**Last Updated**: 2025-11-13
**Author**: BAIttleBots Development Team
