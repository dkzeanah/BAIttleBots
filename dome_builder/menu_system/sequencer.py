"""
Dynamic Sequencer

Handles dynamic and asynchronous sequencing of information collection
and processing. Allows for additive placement of bigger picture information
over time.
"""

import asyncio
import threading
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import queue
import json
from pathlib import Path


class TaskPriority(Enum):
    """Priority levels for sequenced tasks"""
    LOW = 0
    NORMAL = 1
    HIGH = 2
    CRITICAL = 3


class TaskStatus(Enum):
    """Status of sequenced tasks"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class SequencedTask:
    """A task in the sequence"""
    id: str
    name: str
    callback: Callable
    priority: TaskPriority = TaskPriority.NORMAL
    status: TaskStatus = TaskStatus.PENDING
    dependencies: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Any = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class InformationFragment:
    """A fragment of information being collected"""
    id: str
    category: str
    content: Any
    timestamp: datetime
    priority: TaskPriority
    related_fragments: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class GhostProcessor:
    """
    Background processor that doesn't steal focus.

    Runs tasks in a separate thread and can be queried for results
    without interrupting the main flow.
    """

    def __init__(self):
        self.tasks: Dict[str, SequencedTask] = {}
        self.queue = queue.PriorityQueue()
        self.running = False
        self.worker_thread: Optional[threading.Thread] = None

    def start(self):
        """Start the ghost processor"""
        if self.running:
            return

        self.running = True
        self.worker_thread = threading.Thread(target=self._process_loop, daemon=True)
        self.worker_thread.start()

    def stop(self):
        """Stop the ghost processor"""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=5.0)

    def submit(self, task: SequencedTask):
        """Submit a task for background processing"""
        self.tasks[task.id] = task
        # Use negative priority value for priority queue (higher priority = lower number)
        priority_value = -task.priority.value
        self.queue.put((priority_value, task.id))

    def _process_loop(self):
        """Main processing loop (runs in background thread)"""
        while self.running:
            try:
                # Get next task with timeout to allow checking running flag
                priority, task_id = self.queue.get(timeout=0.5)

                task = self.tasks.get(task_id)
                if not task or task.status != TaskStatus.PENDING:
                    continue

                # Check dependencies
                if not self._check_dependencies(task):
                    # Re-queue if dependencies not met
                    self.queue.put((priority, task_id))
                    continue

                # Execute task
                task.status = TaskStatus.RUNNING
                task.started_at = datetime.now()

                try:
                    task.result = task.callback()
                    task.status = TaskStatus.COMPLETED
                except Exception as e:
                    task.status = TaskStatus.FAILED
                    task.error = str(e)
                finally:
                    task.completed_at = datetime.now()

            except queue.Empty:
                continue
            except Exception as e:
                print(f"Error in ghost processor: {e}")

    def _check_dependencies(self, task: SequencedTask) -> bool:
        """Check if all task dependencies are completed"""
        for dep_id in task.dependencies:
            dep_task = self.tasks.get(dep_id)
            if not dep_task or dep_task.status != TaskStatus.COMPLETED:
                return False
        return True

    def get_status(self, task_id: str) -> Optional[TaskStatus]:
        """Get status of a task"""
        task = self.tasks.get(task_id)
        return task.status if task else None

    def get_result(self, task_id: str) -> Optional[Any]:
        """Get result of a completed task"""
        task = self.tasks.get(task_id)
        if task and task.status == TaskStatus.COMPLETED:
            return task.result
        return None

    def is_complete(self, task_id: str) -> bool:
        """Check if a task is complete"""
        status = self.get_status(task_id)
        return status == TaskStatus.COMPLETED


class DynamicSequencer:
    """
    Dynamic sequencing system for asynchronous information collection.

    Manages the flow of information gathering and processing over time,
    allowing for additive composition of bigger picture understanding.
    """

    def __init__(self, cache_dir: str = "custommenufiles/sequence_cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        # Information fragments being collected
        self.fragments: Dict[str, InformationFragment] = {}

        # Sequences of related fragments
        self.sequences: Dict[str, List[str]] = {}

        # Ghost processor for background tasks
        self.ghost_processor = GhostProcessor()

        # Task counter for unique IDs
        self._task_counter = 0
        self._fragment_counter = 0

    def start(self):
        """Start the sequencer"""
        self.ghost_processor.start()

    def stop(self):
        """Stop the sequencer"""
        self.ghost_processor.stop()

    def add_fragment(self, category: str, content: Any,
                    priority: TaskPriority = TaskPriority.NORMAL,
                    metadata: Optional[Dict] = None) -> str:
        """
        Add a fragment of information to be collected

        Args:
            category: Category of the information
            content: The information content
            priority: Priority level
            metadata: Optional metadata

        Returns:
            Fragment ID
        """
        if metadata is None:
            metadata = {}

        fragment_id = f"frag_{self._fragment_counter}"
        self._fragment_counter += 1

        fragment = InformationFragment(
            id=fragment_id,
            category=category,
            content=content,
            timestamp=datetime.now(),
            priority=priority,
            metadata=metadata
        )

        self.fragments[fragment_id] = fragment

        # Add to category sequence
        if category not in self.sequences:
            self.sequences[category] = []
        self.sequences[category].append(fragment_id)

        # Save to cache
        self._save_fragment(fragment)

        return fragment_id

    def add_background_task(self, name: str, callback: Callable,
                           priority: TaskPriority = TaskPriority.NORMAL,
                           dependencies: Optional[List[str]] = None) -> str:
        """
        Add a task to be processed in the background

        Args:
            name: Name of the task
            callback: Function to execute
            priority: Priority level
            dependencies: List of task IDs that must complete first

        Returns:
            Task ID
        """
        if dependencies is None:
            dependencies = []

        task_id = f"task_{self._task_counter}"
        self._task_counter += 1

        task = SequencedTask(
            id=task_id,
            name=name,
            callback=callback,
            priority=priority,
            dependencies=dependencies
        )

        self.ghost_processor.submit(task)

        return task_id

    def get_sequence(self, category: str, limit: Optional[int] = None) -> List[InformationFragment]:
        """
        Get fragments in a sequence for a category

        Args:
            category: Category to retrieve
            limit: Optional limit on number of fragments

        Returns:
            List of fragments in chronological order
        """
        fragment_ids = self.sequences.get(category, [])

        if limit:
            fragment_ids = fragment_ids[-limit:]

        return [self.fragments[fid] for fid in fragment_ids if fid in self.fragments]

    def build_composite(self, categories: List[str]) -> Dict[str, Any]:
        """
        Build a composite view from multiple categories

        Args:
            categories: List of categories to include

        Returns:
            Dictionary with fragments organized by category
        """
        composite = {}

        for category in categories:
            fragments = self.get_sequence(category)
            composite[category] = [
                {
                    'id': f.id,
                    'content': f.content,
                    'timestamp': f.timestamp.isoformat(),
                    'metadata': f.metadata
                }
                for f in fragments
            ]

        return composite

    def link_fragments(self, fragment_id1: str, fragment_id2: str):
        """
        Link two fragments as related

        Args:
            fragment_id1: First fragment ID
            fragment_id2: Second fragment ID
        """
        if fragment_id1 in self.fragments:
            self.fragments[fragment_id1].related_fragments.append(fragment_id2)

        if fragment_id2 in self.fragments:
            self.fragments[fragment_id2].related_fragments.append(fragment_id1)

    def get_related_fragments(self, fragment_id: str, depth: int = 1) -> List[InformationFragment]:
        """
        Get fragments related to a given fragment

        Args:
            fragment_id: Starting fragment ID
            depth: How many levels deep to traverse

        Returns:
            List of related fragments
        """
        if fragment_id not in self.fragments:
            return []

        related = []
        visited = set()
        to_visit = [(fragment_id, 0)]

        while to_visit:
            current_id, current_depth = to_visit.pop(0)

            if current_id in visited or current_depth > depth:
                continue

            visited.add(current_id)

            fragment = self.fragments.get(current_id)
            if fragment and current_id != fragment_id:
                related.append(fragment)

            if current_depth < depth:
                for related_id in fragment.related_fragments:
                    if related_id not in visited:
                        to_visit.append((related_id, current_depth + 1))

        return related

    def get_big_picture(self, min_priority: TaskPriority = TaskPriority.NORMAL) -> Dict[str, Any]:
        """
        Build a big picture view from all collected information

        Args:
            min_priority: Minimum priority level to include

        Returns:
            Comprehensive view of collected information
        """
        big_picture = {
            'timestamp': datetime.now().isoformat(),
            'categories': {},
            'summary': {
                'total_fragments': len(self.fragments),
                'categories': list(self.sequences.keys()),
                'priority_distribution': {}
            }
        }

        # Organize by category
        for category, fragment_ids in self.sequences.items():
            category_fragments = []

            for fid in fragment_ids:
                fragment = self.fragments.get(fid)
                if fragment and fragment.priority.value >= min_priority.value:
                    category_fragments.append({
                        'id': fragment.id,
                        'content': fragment.content,
                        'timestamp': fragment.timestamp.isoformat(),
                        'priority': fragment.priority.name,
                        'metadata': fragment.metadata
                    })

            if category_fragments:
                big_picture['categories'][category] = category_fragments

        # Calculate priority distribution
        priority_counts = {}
        for fragment in self.fragments.values():
            priority_name = fragment.priority.name
            priority_counts[priority_name] = priority_counts.get(priority_name, 0) + 1

        big_picture['summary']['priority_distribution'] = priority_counts

        return big_picture

    def _save_fragment(self, fragment: InformationFragment):
        """Save a fragment to cache"""
        category_dir = self.cache_dir / fragment.category
        category_dir.mkdir(parents=True, exist_ok=True)

        filepath = category_dir / f"{fragment.id}.json"

        data = {
            'id': fragment.id,
            'category': fragment.category,
            'content': fragment.content,
            'timestamp': fragment.timestamp.isoformat(),
            'priority': fragment.priority.name,
            'related_fragments': fragment.related_fragments,
            'metadata': fragment.metadata
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

    def load_from_cache(self):
        """Load fragments from cache directory"""
        if not self.cache_dir.exists():
            return

        for category_dir in self.cache_dir.iterdir():
            if not category_dir.is_dir():
                continue

            category = category_dir.name

            for filepath in category_dir.glob("*.json"):
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)

                    fragment = InformationFragment(
                        id=data['id'],
                        category=data['category'],
                        content=data['content'],
                        timestamp=datetime.fromisoformat(data['timestamp']),
                        priority=TaskPriority[data['priority']],
                        related_fragments=data.get('related_fragments', []),
                        metadata=data.get('metadata', {})
                    )

                    self.fragments[fragment.id] = fragment

                    if category not in self.sequences:
                        self.sequences[category] = []
                    self.sequences[category].append(fragment.id)

                except Exception as e:
                    print(f"Error loading fragment from {filepath}: {e}")

    def clear_old_fragments(self, days: int = 30):
        """Clear fragments older than specified days"""
        cutoff = datetime.now().timestamp() - (days * 24 * 60 * 60)

        to_remove = []
        for fid, fragment in self.fragments.items():
            if fragment.timestamp.timestamp() < cutoff:
                to_remove.append(fid)

        for fid in to_remove:
            fragment = self.fragments[fid]

            # Remove from sequences
            if fragment.category in self.sequences:
                if fid in self.sequences[fragment.category]:
                    self.sequences[fragment.category].remove(fid)

            # Remove file
            filepath = self.cache_dir / fragment.category / f"{fid}.json"
            if filepath.exists():
                filepath.unlink()

            # Remove from memory
            del self.fragments[fid]

        return len(to_remove)
