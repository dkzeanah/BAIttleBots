"""
Evergreen Seed Information System

Manages foundational, persistent information that serves as a base
for all operations. Seeds are condensed, injectable knowledge that
remains relevant over time.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class Seed:
    """Evergreen foundational information"""
    id: str
    category: str
    title: str
    content: Any
    version: str
    created_at: datetime
    updated_at: datetime
    priority: int = 0
    dependencies: List[str] = None
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []
        if self.metadata is None:
            self.metadata = {}


class SeedManager:
    """
    Manages evergreen seed information.

    Seeds are foundational pieces of information that:
    - Remain relevant over time
    - Serve as a base for operations
    - Can be injected into contexts
    - Are condensed and essential
    """

    def __init__(self, seeds_dir: str = "custommenufiles/buckets/seeds"):
        self.seeds_dir = Path(seeds_dir)
        self.seeds_dir.mkdir(parents=True, exist_ok=True)

        self.seeds: Dict[str, Seed] = {}
        self._load_all_seeds()
        self._initialize_core_seeds()

    def _initialize_core_seeds(self):
        """Initialize core foundational seeds if they don't exist"""
        core_seeds = [
            {
                'id': 'core_geodesic_principles',
                'category': 'geometry',
                'title': 'Core Geodesic Principles',
                'content': {
                    'description': 'Foundational principles of geodesic dome construction',
                    'key_concepts': [
                        'Geodesic domes distribute stress evenly across structure',
                        'Frequency determines subdivision complexity',
                        'Higher frequency = more triangles, smoother curve',
                        'Strut types (A, B, C) have different lengths',
                        'Icosahedron is the base platonic solid'
                    ],
                    'formulas': {
                        'surface_area': '2 * pi * r^2 * (hemisphere)',
                        'volume': '(2/3) * pi * r^3 * (hemisphere)'
                    }
                },
                'version': '1.0',
                'priority': 100
            },
            {
                'id': 'material_selection_guide',
                'category': 'materials',
                'title': 'Material Selection Guidelines',
                'content': {
                    'description': 'Guidelines for selecting appropriate materials',
                    'considerations': [
                        'Load-bearing requirements',
                        'Weather resistance needed',
                        'Budget constraints',
                        'Aesthetic preferences',
                        'Assembly complexity'
                    ],
                    'material_properties': {
                        'wood': 'Natural, moderate strength, requires weatherproofing',
                        'metal': 'High strength, durable, may rust without coating',
                        'pvc': 'Lightweight, weather-resistant, lower strength',
                        'composite': 'Balanced properties, higher cost'
                    }
                },
                'version': '1.0',
                'priority': 90
            },
            {
                'id': 'safety_guidelines',
                'category': 'construction',
                'title': 'Safety Guidelines',
                'content': {
                    'description': 'Essential safety information for dome construction',
                    'guidelines': [
                        'Always use appropriate safety equipment',
                        'Verify structural calculations before building',
                        'Consider local building codes and permits',
                        'Have adequate support when assembling',
                        'Test materials before full construction'
                    ],
                    'equipment': [
                        'Safety glasses',
                        'Work gloves',
                        'Measuring tools',
                        'Level and plumb bob',
                        'Appropriate fasteners'
                    ]
                },
                'version': '1.0',
                'priority': 100
            },
            {
                'id': 'cost_estimation_basics',
                'category': 'planning',
                'title': 'Cost Estimation Basics',
                'content': {
                    'description': 'Foundational approach to cost estimation',
                    'components': {
                        'materials': 'Struts, connectors, panels, fasteners',
                        'labor': 'Hours * hourly_rate * efficiency_factor',
                        'overhead': 'Tools, equipment rental, unexpected costs'
                    },
                    'best_practices': [
                        'Add 10-15% waste factor for materials',
                        'Include contingency budget (15-20%)',
                        'Track actual costs vs estimates',
                        'Consider bulk purchase discounts'
                    ]
                },
                'version': '1.0',
                'priority': 85
            },
            {
                'id': 'design_patterns',
                'category': 'design',
                'title': 'Common Design Patterns',
                'content': {
                    'description': 'Proven design patterns for dome structures',
                    'patterns': {
                        'entry_design': 'Use pentagonal or hexagonal frame for door',
                        'window_placement': 'Place on south-facing panels for light',
                        'ventilation': 'Top and bottom vents for air circulation',
                        'reinforcement': 'Double struts on high-stress areas'
                    }
                },
                'version': '1.0',
                'priority': 75
            },
            {
                'id': 'menu_system_help',
                'category': 'system',
                'title': 'Menu System Help',
                'content': {
                    'description': 'How to use the menu system',
                    'features': [
                        'Loadable profiles for different use cases',
                        'Information bucketing for organized data',
                        'Sparse input handling for partial commands',
                        'Pattern analysis for personalization',
                        'Database GUI for data management'
                    ],
                    'tips': [
                        'Use profiles to save configurations',
                        'Sparse inputs are automatically interpreted',
                        'System learns from your usage patterns',
                        'Database can be queried and backed up'
                    ]
                },
                'version': '1.0',
                'priority': 80
            }
        ]

        for seed_data in core_seeds:
            if seed_data['id'] not in self.seeds:
                seed = Seed(
                    id=seed_data['id'],
                    category=seed_data['category'],
                    title=seed_data['title'],
                    content=seed_data['content'],
                    version=seed_data['version'],
                    created_at=datetime.now(),
                    updated_at=datetime.now(),
                    priority=seed_data.get('priority', 50)
                )
                self.add_seed(seed)

    def add_seed(self, seed: Seed) -> bool:
        """Add or update a seed"""
        self.seeds[seed.id] = seed
        return self._save_seed(seed)

    def get_seed(self, seed_id: str) -> Optional[Seed]:
        """Get a seed by ID"""
        return self.seeds.get(seed_id)

    def get_seeds_by_category(self, category: str) -> List[Seed]:
        """Get all seeds in a category"""
        return [seed for seed in self.seeds.values() if seed.category == category]

    def get_all_seeds(self, sort_by_priority: bool = True) -> List[Seed]:
        """Get all seeds"""
        seeds = list(self.seeds.values())
        if sort_by_priority:
            seeds.sort(key=lambda s: s.priority, reverse=True)
        return seeds

    def inject_seeds(self, categories: Optional[List[str]] = None) -> str:
        """
        Inject seed information as a formatted string for use in prompts

        Args:
            categories: Optional list of categories to inject (all if None)

        Returns:
            Formatted string with seed information
        """
        if categories:
            seeds = []
            for category in categories:
                seeds.extend(self.get_seeds_by_category(category))
        else:
            seeds = self.get_all_seeds()

        if not seeds:
            return ""

        lines = ["# Foundational Information (Seeds)\n"]

        current_category = None
        for seed in sorted(seeds, key=lambda s: (s.category, -s.priority)):
            if seed.category != current_category:
                current_category = seed.category
                lines.append(f"\n## {current_category.upper()}\n")

            lines.append(f"### {seed.title}")

            if isinstance(seed.content, dict):
                lines.append(self._format_dict(seed.content, indent=0))
            else:
                lines.append(str(seed.content))

            lines.append("")

        return "\n".join(lines)

    def _format_dict(self, data: Dict[str, Any], indent: int = 0) -> str:
        """Format dictionary content for display"""
        lines = []
        indent_str = "  " * indent

        for key, value in data.items():
            if isinstance(value, dict):
                lines.append(f"{indent_str}**{key}:**")
                lines.append(self._format_dict(value, indent + 1))
            elif isinstance(value, list):
                lines.append(f"{indent_str}**{key}:**")
                for item in value:
                    lines.append(f"{indent_str}  - {item}")
            else:
                lines.append(f"{indent_str}**{key}:** {value}")

        return "\n".join(lines)

    def create_seed_from_template(self, category: str, title: str,
                                  template_type: str = "basic") -> Seed:
        """
        Create a seed from a template

        Args:
            category: Seed category
            title: Seed title
            template_type: Type of template (basic, guide, reference)

        Returns:
            Created Seed object
        """
        templates = {
            'basic': {
                'description': '',
                'key_points': []
            },
            'guide': {
                'description': '',
                'steps': [],
                'tips': [],
                'common_mistakes': []
            },
            'reference': {
                'description': '',
                'data': {},
                'formulas': {},
                'examples': []
            }
        }

        content = templates.get(template_type, templates['basic'])

        seed_id = f"{category}_{title.lower().replace(' ', '_')}"

        return Seed(
            id=seed_id,
            category=category,
            title=title,
            content=content,
            version='1.0',
            created_at=datetime.now(),
            updated_at=datetime.now(),
            priority=50
        )

    def update_seed_content(self, seed_id: str, content: Any) -> bool:
        """Update the content of a seed"""
        seed = self.get_seed(seed_id)
        if not seed:
            return False

        seed.content = content
        seed.updated_at = datetime.now()
        return self._save_seed(seed)

    def delete_seed(self, seed_id: str) -> bool:
        """Delete a seed"""
        if seed_id not in self.seeds:
            return False

        seed = self.seeds[seed_id]
        filepath = self._get_seed_filepath(seed)

        if filepath.exists():
            filepath.unlink()

        del self.seeds[seed_id]
        return True

    def _save_seed(self, seed: Seed) -> bool:
        """Save seed to disk"""
        try:
            filepath = self._get_seed_filepath(seed)
            filepath.parent.mkdir(parents=True, exist_ok=True)

            data = {
                'id': seed.id,
                'category': seed.category,
                'title': seed.title,
                'content': seed.content,
                'version': seed.version,
                'created_at': seed.created_at.isoformat(),
                'updated_at': seed.updated_at.isoformat(),
                'priority': seed.priority,
                'dependencies': seed.dependencies,
                'metadata': seed.metadata
            }

            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)

            return True
        except Exception as e:
            print(f"Error saving seed {seed.id}: {e}")
            return False

    def _load_all_seeds(self):
        """Load all seeds from disk"""
        if not self.seeds_dir.exists():
            return

        for filepath in self.seeds_dir.rglob("*.json"):
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)

                seed = Seed(
                    id=data['id'],
                    category=data['category'],
                    title=data['title'],
                    content=data['content'],
                    version=data['version'],
                    created_at=datetime.fromisoformat(data['created_at']),
                    updated_at=datetime.fromisoformat(data['updated_at']),
                    priority=data.get('priority', 50),
                    dependencies=data.get('dependencies', []),
                    metadata=data.get('metadata', {})
                )

                self.seeds[seed.id] = seed

            except Exception as e:
                print(f"Error loading seed from {filepath}: {e}")

    def _get_seed_filepath(self, seed: Seed) -> Path:
        """Get filepath for a seed"""
        category_dir = self.seeds_dir / seed.category
        return category_dir / f"{seed.id}.json"

    def export_seeds_to_markdown(self, output_path: str) -> bool:
        """Export all seeds to a markdown file"""
        try:
            with open(output_path, 'w') as f:
                f.write("# Evergreen Seed Information\n\n")
                f.write(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

                seeds_by_category = {}
                for seed in self.get_all_seeds(sort_by_priority=True):
                    if seed.category not in seeds_by_category:
                        seeds_by_category[seed.category] = []
                    seeds_by_category[seed.category].append(seed)

                for category, seeds in sorted(seeds_by_category.items()):
                    f.write(f"## {category.upper()}\n\n")

                    for seed in seeds:
                        f.write(f"### {seed.title}\n\n")
                        f.write(f"**ID:** {seed.id}  \n")
                        f.write(f"**Version:** {seed.version}  \n")
                        f.write(f"**Priority:** {seed.priority}  \n\n")

                        if isinstance(seed.content, dict):
                            f.write(self._format_dict_markdown(seed.content))
                        else:
                            f.write(f"{seed.content}\n")

                        f.write("\n---\n\n")

            return True
        except Exception as e:
            print(f"Error exporting seeds: {e}")
            return False

    def _format_dict_markdown(self, data: Dict[str, Any], level: int = 0) -> str:
        """Format dictionary for markdown output"""
        lines = []
        indent = "  " * level

        for key, value in data.items():
            if isinstance(value, dict):
                lines.append(f"{indent}**{key}:**\n")
                lines.append(self._format_dict_markdown(value, level + 1))
            elif isinstance(value, list):
                lines.append(f"{indent}**{key}:**\n")
                for item in value:
                    lines.append(f"{indent}- {item}\n")
            else:
                lines.append(f"{indent}**{key}:** {value}\n")

        return "".join(lines)
