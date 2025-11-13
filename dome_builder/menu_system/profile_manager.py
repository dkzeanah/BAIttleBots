"""
Profile Manager

Handles loading, saving, and managing menu configuration profiles.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict


@dataclass
class ProfileSettings:
    """Settings configuration for a profile"""
    db_path: str = "dome_builder.db"
    hourly_labor_rate: float = 25.0
    efficiency_factor: float = 1.0
    auto_save: bool = True
    default_material: str = "Pine Wooden Dowel"
    ghost_input_enabled: bool = True
    background_processing: bool = True


@dataclass
class MenuBehavior:
    """Menu behavior configuration"""
    show_help_on_start: bool = False
    auto_load_last_dome: bool = False
    enable_quick_commands: bool = True
    confirmation_prompts: bool = True


@dataclass
class BucketConfig:
    """Configuration for an information bucket"""
    enabled: bool = True
    max_entries: int = 100
    retention_days: int = 30
    auto_process: bool = True
    auto_analyze: bool = True
    auto_save: bool = True


class ProfileManager:
    """
    Manages loadable configuration profiles for the menu system.

    Profiles define behavior, settings, and bucket configurations that can be
    loaded from JSON files in the profiles directory.
    """

    def __init__(self, profiles_dir: str = "custommenufiles/profiles"):
        self.profiles_dir = Path(profiles_dir)
        self.profiles_dir.mkdir(parents=True, exist_ok=True)

        self.current_profile: Optional[str] = None
        self.settings: ProfileSettings = ProfileSettings()
        self.menu_behavior: MenuBehavior = MenuBehavior()
        self.bucket_configs: Dict[str, BucketConfig] = {}
        self.profile_metadata: Dict[str, Any] = {}

    def list_profiles(self) -> List[str]:
        """List all available profiles"""
        if not self.profiles_dir.exists():
            return []

        profiles = []
        for file in self.profiles_dir.glob("*.json"):
            profiles.append(file.stem)
        return sorted(profiles)

    def load_profile(self, profile_name: str) -> bool:
        """
        Load a profile from JSON file

        Args:
            profile_name: Name of the profile (without .json extension)

        Returns:
            True if loaded successfully, False otherwise
        """
        profile_path = self.profiles_dir / f"{profile_name}.json"

        if not profile_path.exists():
            print(f"Profile '{profile_name}' not found at {profile_path}")
            return False

        try:
            with open(profile_path, 'r') as f:
                data = json.load(f)

            # Load settings
            if 'settings' in data:
                self.settings = ProfileSettings(**data['settings'])

            # Load menu behavior
            if 'menu_behavior' in data:
                self.menu_behavior = MenuBehavior(**data['menu_behavior'])

            # Load bucket configurations
            if 'buckets' in data:
                self.bucket_configs = {}
                for bucket_name, config in data['buckets'].items():
                    self.bucket_configs[bucket_name] = BucketConfig(**config)

            # Store metadata
            self.profile_metadata = {
                'name': data.get('profile_name', profile_name),
                'description': data.get('description', ''),
                'version': data.get('version', '1.0')
            }

            self.current_profile = profile_name
            print(f"Loaded profile: {self.profile_metadata['name']}")
            return True

        except Exception as e:
            print(f"Error loading profile '{profile_name}': {e}")
            return False

    def save_profile(self, profile_name: str, overwrite: bool = False) -> bool:
        """
        Save current configuration as a profile

        Args:
            profile_name: Name for the profile
            overwrite: Whether to overwrite existing profile

        Returns:
            True if saved successfully, False otherwise
        """
        profile_path = self.profiles_dir / f"{profile_name}.json"

        if profile_path.exists() and not overwrite:
            print(f"Profile '{profile_name}' already exists. Use overwrite=True to replace.")
            return False

        try:
            data = {
                'profile_name': profile_name,
                'description': self.profile_metadata.get('description', f'Profile: {profile_name}'),
                'version': self.profile_metadata.get('version', '1.0'),
                'settings': asdict(self.settings),
                'menu_behavior': asdict(self.menu_behavior),
                'buckets': {
                    name: asdict(config)
                    for name, config in self.bucket_configs.items()
                }
            }

            with open(profile_path, 'w') as f:
                json.dump(data, f, indent=2)

            print(f"Saved profile: {profile_name}")
            return True

        except Exception as e:
            print(f"Error saving profile '{profile_name}': {e}")
            return False

    def create_default_profile(self) -> bool:
        """Create the default profile if it doesn't exist"""
        default_path = self.profiles_dir / "default.json"

        if default_path.exists():
            return True

        # Set up default configurations
        self.settings = ProfileSettings()
        self.menu_behavior = MenuBehavior()
        self.bucket_configs = {
            'context': BucketConfig(max_entries=100, retention_days=30),
            'instructions': BucketConfig(auto_process=True),
            'patterns': BucketConfig(auto_analyze=True),
            'analysis': BucketConfig(auto_save=True),
            'settings': BucketConfig(max_entries=50),
            'seeds': BucketConfig(retention_days=365)
        }
        self.profile_metadata = {
            'description': 'Default menu profile for Geodesic Dome Builder',
            'version': '1.0'
        }

        return self.save_profile('default', overwrite=True)

    def get_bucket_config(self, bucket_name: str) -> Optional[BucketConfig]:
        """Get configuration for a specific bucket"""
        return self.bucket_configs.get(bucket_name)

    def update_setting(self, key: str, value: Any) -> bool:
        """Update a specific setting"""
        if hasattr(self.settings, key):
            setattr(self.settings, key, value)
            return True
        return False

    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get a specific setting value"""
        return getattr(self.settings, key, default)

    def reload_current_profile(self) -> bool:
        """Reload the currently active profile"""
        if self.current_profile:
            return self.load_profile(self.current_profile)
        return False
