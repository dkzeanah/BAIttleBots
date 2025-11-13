"""
Information Discriminator

System for categorizing and routing information into appropriate buckets.
"""

import re
from enum import Enum
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from datetime import datetime
import json
from pathlib import Path


class BucketType(Enum):
    """Types of information buckets"""
    CONTEXT = "context"
    INSTRUCTIONS = "instructions"
    PATTERNS = "patterns"
    ANALYSIS = "analysis"
    SETTINGS = "settings"
    SEEDS = "seeds"


@dataclass
class InformationEntry:
    """An entry of information to be categorized"""
    content: str
    timestamp: datetime
    bucket: Optional[BucketType] = None
    metadata: Dict[str, Any] = None
    confidence: float = 0.0
    tags: List[str] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if self.tags is None:
            self.tags = []


class CollectionStrategy:
    """Base class for bucket collection strategies"""

    def collect(self, entry: InformationEntry) -> bool:
        """
        Collect an entry into the bucket

        Returns:
            True if entry was collected, False otherwise
        """
        raise NotImplementedError

    def should_process(self, entry: InformationEntry) -> bool:
        """Determine if entry should be processed immediately"""
        return True


class ContextCollector(CollectionStrategy):
    """Collects contextual information"""

    def __init__(self, max_entries: int = 100):
        self.entries: List[InformationEntry] = []
        self.max_entries = max_entries

    def collect(self, entry: InformationEntry) -> bool:
        self.entries.append(entry)
        # Keep only most recent entries
        if len(self.entries) > self.max_entries:
            self.entries = self.entries[-self.max_entries:]
        return True

    def get_recent_context(self, n: int = 10) -> List[InformationEntry]:
        """Get n most recent context entries"""
        return self.entries[-n:]


class InstructionCollector(CollectionStrategy):
    """Collects sparse instructions for prompting"""

    def __init__(self):
        self.instructions: List[InformationEntry] = []
        self.pending_instructions: List[InformationEntry] = []

    def collect(self, entry: InformationEntry) -> bool:
        # Mark as pending for processing
        self.pending_instructions.append(entry)
        self.instructions.append(entry)
        return True

    def should_process(self, entry: InformationEntry) -> bool:
        # Instructions should be processed to extract intent
        return True

    def get_pending(self) -> List[InformationEntry]:
        """Get instructions pending processing"""
        return self.pending_instructions.copy()

    def mark_processed(self, entry: InformationEntry):
        """Mark an instruction as processed"""
        if entry in self.pending_instructions:
            self.pending_instructions.remove(entry)


class PatternCollector(CollectionStrategy):
    """Collects and identifies patterns"""

    def __init__(self):
        self.patterns: Dict[str, List[InformationEntry]] = {}

    def collect(self, entry: InformationEntry) -> bool:
        # Group by pattern tags
        for tag in entry.tags:
            if tag not in self.patterns:
                self.patterns[tag] = []
            self.patterns[tag].append(entry)
        return True

    def get_pattern_frequency(self) -> Dict[str, int]:
        """Get frequency count for each pattern"""
        return {pattern: len(entries) for pattern, entries in self.patterns.items()}


class AnalysisCollector(CollectionStrategy):
    """Collects analytical results"""

    def __init__(self):
        self.analyses: List[InformationEntry] = []

    def collect(self, entry: InformationEntry) -> bool:
        self.analyses.append(entry)
        return True


class SettingsCollector(CollectionStrategy):
    """Collects settings and configurations"""

    def __init__(self):
        self.settings: Dict[str, InformationEntry] = {}

    def collect(self, entry: InformationEntry) -> bool:
        # Extract setting name from metadata or content
        setting_name = entry.metadata.get('setting_name', f"setting_{len(self.settings)}")
        self.settings[setting_name] = entry
        return True

    def get_setting(self, name: str) -> Optional[InformationEntry]:
        """Get a specific setting"""
        return self.settings.get(name)


class SeedCollector(CollectionStrategy):
    """Collects evergreen foundational information"""

    def __init__(self):
        self.seeds: Dict[str, InformationEntry] = {}

    def collect(self, entry: InformationEntry) -> bool:
        # Seeds are indexed by topic/category
        category = entry.metadata.get('category', 'general')
        self.seeds[category] = entry
        return True

    def get_seed(self, category: str) -> Optional[InformationEntry]:
        """Get seed information for a category"""
        return self.seeds.get(category)


class InformationDiscriminator:
    """
    Discriminator system that routes information to appropriate buckets.

    Uses pattern matching, keyword analysis, and heuristics to determine
    the best bucket for each piece of information.
    """

    def __init__(self, buckets_dir: str = "custommenufiles/buckets"):
        self.buckets_dir = Path(buckets_dir)
        self.buckets_dir.mkdir(parents=True, exist_ok=True)

        # Initialize collectors for each bucket type
        self.collectors: Dict[BucketType, CollectionStrategy] = {
            BucketType.CONTEXT: ContextCollector(),
            BucketType.INSTRUCTIONS: InstructionCollector(),
            BucketType.PATTERNS: PatternCollector(),
            BucketType.ANALYSIS: AnalysisCollector(),
            BucketType.SETTINGS: SettingsCollector(),
            BucketType.SEEDS: SeedCollector()
        }

        # Classification patterns
        self.patterns: Dict[BucketType, List[str]] = {
            BucketType.CONTEXT: [
                r'\b(current|session|state|status)\b',
                r'\b(working on|currently|now)\b',
                r'\b(context|background|history)\b'
            ],
            BucketType.INSTRUCTIONS: [
                r'\b(instruction|prompt|pertaining to|regarding)\b',
                r'\b(should|must|need to|want to)\b',
                r'\b(command|directive|specify|configure)\b',
                r'\b(sparse|partial|incomplete)\b'
            ],
            BucketType.PATTERNS: [
                r'\b(pattern|recurring|frequent|often)\b',
                r'\b(behavior|trend|habit)\b',
                r'\b(recognize|identify|detect)\b'
            ],
            BucketType.ANALYSIS: [
                r'\b(analysis|analyze|result|conclusion)\b',
                r'\b(metric|statistic|performance)\b',
                r'\b(insight|finding|observation)\b'
            ],
            BucketType.SETTINGS: [
                r'\b(setting|config|preference|option)\b',
                r'\b(parameter|value|default)\b',
                r'\b(enable|disable|set|adjust)\b'
            ],
            BucketType.SEEDS: [
                r'\b(evergreen|foundational|base|core)\b',
                r'\b(seed|template|reference)\b',
                r'\b(fundamental|essential|key)\b'
            ]
        }

    def classify(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> BucketType:
        """
        Classify content into the most appropriate bucket type

        Args:
            content: The information content to classify
            metadata: Optional metadata about the content

        Returns:
            The most appropriate BucketType
        """
        if metadata is None:
            metadata = {}

        # Check for explicit bucket hint in metadata
        if 'bucket_hint' in metadata:
            try:
                return BucketType(metadata['bucket_hint'])
            except ValueError:
                pass

        # Score each bucket type based on pattern matches
        scores: Dict[BucketType, float] = {bucket: 0.0 for bucket in BucketType}

        content_lower = content.lower()
        for bucket_type, patterns in self.patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, content_lower, re.IGNORECASE)
                scores[bucket_type] += len(matches)

        # Get bucket with highest score
        if max(scores.values()) > 0:
            return max(scores, key=scores.get)

        # Default to context if no clear match
        return BucketType.CONTEXT

    def route(self, content: str, metadata: Optional[Dict[str, Any]] = None,
              tags: Optional[List[str]] = None) -> InformationEntry:
        """
        Route information to the appropriate bucket

        Args:
            content: The information content
            metadata: Optional metadata
            tags: Optional tags for the entry

        Returns:
            The created InformationEntry with assigned bucket
        """
        if metadata is None:
            metadata = {}
        if tags is None:
            tags = []

        # Classify the content
        bucket_type = self.classify(content, metadata)

        # Create entry
        entry = InformationEntry(
            content=content,
            timestamp=datetime.now(),
            bucket=bucket_type,
            metadata=metadata,
            tags=tags,
            confidence=1.0  # Could be calculated based on pattern match strength
        )

        # Collect in appropriate bucket
        collector = self.collectors[bucket_type]
        if collector.collect(entry):
            # Optionally save to disk
            self._save_entry(entry)

        return entry

    def _save_entry(self, entry: InformationEntry):
        """Save an entry to disk in its bucket directory"""
        if entry.bucket is None:
            return

        bucket_dir = self.buckets_dir / entry.bucket.value
        bucket_dir.mkdir(parents=True, exist_ok=True)

        # Create filename from timestamp
        filename = f"{entry.timestamp.strftime('%Y%m%d_%H%M%S')}.json"
        filepath = bucket_dir / filename

        # Serialize entry
        data = {
            'content': entry.content,
            'timestamp': entry.timestamp.isoformat(),
            'bucket': entry.bucket.value,
            'metadata': entry.metadata,
            'tags': entry.tags,
            'confidence': entry.confidence
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

    def get_collector(self, bucket_type: BucketType) -> CollectionStrategy:
        """Get the collector for a specific bucket type"""
        return self.collectors[bucket_type]

    def load_bucket_entries(self, bucket_type: BucketType, limit: int = 100) -> List[InformationEntry]:
        """Load entries from a bucket directory"""
        bucket_dir = self.buckets_dir / bucket_type.value
        if not bucket_dir.exists():
            return []

        entries = []
        for filepath in sorted(bucket_dir.glob("*.json"))[:limit]:
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)

                entry = InformationEntry(
                    content=data['content'],
                    timestamp=datetime.fromisoformat(data['timestamp']),
                    bucket=BucketType(data['bucket']),
                    metadata=data.get('metadata', {}),
                    tags=data.get('tags', []),
                    confidence=data.get('confidence', 0.0)
                )
                entries.append(entry)
            except Exception as e:
                print(f"Error loading entry from {filepath}: {e}")

        return entries
