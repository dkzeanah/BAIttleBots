"""
Menu System Package

Profile-based menu system with information bucketing and dynamic configuration.
"""

from .profile_manager import ProfileManager
from .discriminator import InformationDiscriminator, BucketType
from .sparse_input_handler import SparseInputHandler
from .sequencer import DynamicSequencer

__all__ = [
    'ProfileManager',
    'InformationDiscriminator',
    'BucketType',
    'SparseInputHandler',
    'DynamicSequencer'
]
