"""
Pattern Analysis and Databasing System

Analyzes patterns in user behavior, data usage, and system operations,
then stores them for future reference and optimization.
"""

import sqlite3
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from collections import Counter
import json


@dataclass
class Pattern:
    """Represents a detected pattern"""
    id: Optional[int] = None
    pattern_type: str = ""
    name: str = ""
    description: str = ""
    frequency: int = 0
    confidence: float = 0.0
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if self.tags is None:
            self.tags = []


@dataclass
class PatternOccurrence:
    """Represents an occurrence of a pattern"""
    pattern_id: int
    timestamp: datetime
    context: Dict[str, Any]


class PatternDatabase:
    """Database for storing pattern information"""

    def __init__(self, db_path: str = "dome_builder_patterns.db"):
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None
        self._init_database()

    def _init_database(self):
        """Initialize pattern database schema"""
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row

        cursor = self.connection.cursor()

        # Patterns table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pattern_type TEXT NOT NULL,
                name TEXT NOT NULL,
                description TEXT,
                frequency INTEGER DEFAULT 0,
                confidence REAL DEFAULT 0.0,
                first_seen DATETIME,
                last_seen DATETIME,
                metadata TEXT,
                tags TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Pattern occurrences table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pattern_occurrences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pattern_id INTEGER NOT NULL,
                timestamp DATETIME NOT NULL,
                context TEXT,
                FOREIGN KEY (pattern_id) REFERENCES patterns(id) ON DELETE CASCADE
            );
        """)

        # Indices
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_patterns_type ON patterns(pattern_type);
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_patterns_frequency ON patterns(frequency);
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_occurrences_pattern ON pattern_occurrences(pattern_id);
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_occurrences_timestamp ON pattern_occurrences(timestamp);
        """)

        self.connection.commit()

    def save_pattern(self, pattern: Pattern) -> int:
        """Save a pattern to the database"""
        cursor = self.connection.cursor()

        metadata_json = json.dumps(pattern.metadata) if pattern.metadata else None
        tags_json = json.dumps(pattern.tags) if pattern.tags else None

        if pattern.id is None:
            # Insert new pattern
            cursor.execute("""
                INSERT INTO patterns (pattern_type, name, description, frequency, confidence,
                                     first_seen, last_seen, metadata, tags)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                pattern.pattern_type, pattern.name, pattern.description,
                pattern.frequency, pattern.confidence,
                pattern.first_seen, pattern.last_seen,
                metadata_json, tags_json
            ))
            pattern_id = cursor.lastrowid
        else:
            # Update existing pattern
            cursor.execute("""
                UPDATE patterns
                SET pattern_type=?, name=?, description=?, frequency=?, confidence=?,
                    first_seen=?, last_seen=?, metadata=?, tags=?
                WHERE id=?
            """, (
                pattern.pattern_type, pattern.name, pattern.description,
                pattern.frequency, pattern.confidence,
                pattern.first_seen, pattern.last_seen,
                metadata_json, tags_json, pattern.id
            ))
            pattern_id = pattern.id

        self.connection.commit()
        return pattern_id

    def get_pattern(self, pattern_id: int) -> Optional[Pattern]:
        """Get a pattern by ID"""
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM patterns WHERE id=?", (pattern_id,))
        row = cursor.fetchone()

        if not row:
            return None

        return self._row_to_pattern(row)

    def find_patterns(self, pattern_type: Optional[str] = None,
                     min_frequency: int = 0,
                     min_confidence: float = 0.0) -> List[Pattern]:
        """Find patterns matching criteria"""
        cursor = self.connection.cursor()

        query = "SELECT * FROM patterns WHERE frequency >= ? AND confidence >= ?"
        params = [min_frequency, min_confidence]

        if pattern_type:
            query += " AND pattern_type = ?"
            params.append(pattern_type)

        query += " ORDER BY frequency DESC, confidence DESC"

        cursor.execute(query, params)
        return [self._row_to_pattern(row) for row in cursor.fetchall()]

    def record_occurrence(self, pattern_id: int, context: Optional[Dict[str, Any]] = None):
        """Record an occurrence of a pattern"""
        cursor = self.connection.cursor()

        context_json = json.dumps(context) if context else None

        cursor.execute("""
            INSERT INTO pattern_occurrences (pattern_id, timestamp, context)
            VALUES (?, ?, ?)
        """, (pattern_id, datetime.now(), context_json))

        # Update pattern frequency and last_seen
        cursor.execute("""
            UPDATE patterns
            SET frequency = frequency + 1,
                last_seen = ?
            WHERE id = ?
        """, (datetime.now(), pattern_id))

        self.connection.commit()

    def get_occurrences(self, pattern_id: int, limit: int = 100) -> List[PatternOccurrence]:
        """Get occurrences of a pattern"""
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT * FROM pattern_occurrences
            WHERE pattern_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        """, (pattern_id, limit))

        occurrences = []
        for row in cursor.fetchall():
            context = json.loads(row['context']) if row['context'] else {}
            occurrences.append(PatternOccurrence(
                pattern_id=row['pattern_id'],
                timestamp=datetime.fromisoformat(row['timestamp']),
                context=context
            ))

        return occurrences

    def _row_to_pattern(self, row: sqlite3.Row) -> Pattern:
        """Convert database row to Pattern object"""
        metadata = json.loads(row['metadata']) if row['metadata'] else {}
        tags = json.loads(row['tags']) if row['tags'] else []

        first_seen = datetime.fromisoformat(row['first_seen']) if row['first_seen'] else None
        last_seen = datetime.fromisoformat(row['last_seen']) if row['last_seen'] else None

        return Pattern(
            id=row['id'],
            pattern_type=row['pattern_type'],
            name=row['name'],
            description=row['description'],
            frequency=row['frequency'],
            confidence=row['confidence'],
            first_seen=first_seen,
            last_seen=last_seen,
            metadata=metadata,
            tags=tags
        )

    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()


class PatternAnalyzer:
    """
    Analyzes patterns in system usage and behavior.

    Detects recurring patterns, frequencies, and relationships to help
    optimize and personalize the user experience.
    """

    def __init__(self, db: PatternDatabase):
        self.db = db
        self.event_buffer: List[Dict[str, Any]] = []
        self.buffer_size = 100

    def record_event(self, event_type: str, data: Dict[str, Any]):
        """Record an event for pattern analysis"""
        event = {
            'type': event_type,
            'timestamp': datetime.now(),
            'data': data
        }
        self.event_buffer.append(event)

        # Analyze when buffer is full
        if len(self.event_buffer) >= self.buffer_size:
            self.analyze_buffer()

    def analyze_buffer(self):
        """Analyze events in the buffer for patterns"""
        if not self.event_buffer:
            return

        # Analyze event type frequency
        self._analyze_event_frequency()

        # Analyze sequences
        self._analyze_sequences()

        # Analyze time-based patterns
        self._analyze_time_patterns()

        # Clear buffer after analysis
        self.event_buffer.clear()

    def _analyze_event_frequency(self):
        """Analyze frequency of event types"""
        event_counts = Counter(event['type'] for event in self.event_buffer)

        for event_type, count in event_counts.items():
            if count >= 3:  # Threshold for pattern
                # Check if pattern already exists
                existing = self.db.find_patterns(
                    pattern_type='event_frequency',
                    min_frequency=0
                )

                existing_pattern = None
                for p in existing:
                    if p.metadata.get('event_type') == event_type:
                        existing_pattern = p
                        break

                if existing_pattern:
                    # Update existing pattern
                    existing_pattern.frequency += count
                    existing_pattern.last_seen = datetime.now()
                    existing_pattern.confidence = min(1.0, existing_pattern.confidence + 0.1)
                    self.db.save_pattern(existing_pattern)
                    self.db.record_occurrence(existing_pattern.id, {'count': count})
                else:
                    # Create new pattern
                    pattern = Pattern(
                        pattern_type='event_frequency',
                        name=f"Frequent {event_type}",
                        description=f"User frequently triggers {event_type} events",
                        frequency=count,
                        confidence=0.5,
                        first_seen=datetime.now(),
                        last_seen=datetime.now(),
                        metadata={'event_type': event_type},
                        tags=['frequency', event_type]
                    )
                    pattern_id = self.db.save_pattern(pattern)
                    self.db.record_occurrence(pattern_id, {'count': count})

    def _analyze_sequences(self):
        """Analyze sequences of events"""
        if len(self.event_buffer) < 2:
            return

        # Look for event pairs
        for i in range(len(self.event_buffer) - 1):
            event1 = self.event_buffer[i]
            event2 = self.event_buffer[i + 1]

            sequence_key = f"{event1['type']}->{event2['type']}"

            # Check if this sequence exists as a pattern
            existing = self.db.find_patterns(pattern_type='sequence')
            existing_pattern = None
            for p in existing:
                if p.metadata.get('sequence') == sequence_key:
                    existing_pattern = p
                    break

            if existing_pattern:
                # Update existing sequence pattern
                existing_pattern.frequency += 1
                existing_pattern.last_seen = datetime.now()
                existing_pattern.confidence = min(1.0, existing_pattern.confidence + 0.05)
                self.db.save_pattern(existing_pattern)
                self.db.record_occurrence(existing_pattern.id)
            else:
                # Create new sequence pattern if it appears multiple times
                pattern = Pattern(
                    pattern_type='sequence',
                    name=f"Sequence: {sequence_key}",
                    description=f"User often performs {event1['type']} followed by {event2['type']}",
                    frequency=1,
                    confidence=0.3,
                    first_seen=datetime.now(),
                    last_seen=datetime.now(),
                    metadata={'sequence': sequence_key},
                    tags=['sequence', event1['type'], event2['type']]
                )
                self.db.save_pattern(pattern)

    def _analyze_time_patterns(self):
        """Analyze time-based patterns (time of day, day of week)"""
        if not self.event_buffer:
            return

        hour_counts = Counter(event['timestamp'].hour for event in self.event_buffer)

        for hour, count in hour_counts.items():
            if count >= 5:  # Threshold
                pattern_name = f"active_hour_{hour}"

                existing = self.db.find_patterns(pattern_type='time_pattern')
                existing_pattern = None
                for p in existing:
                    if p.metadata.get('hour') == hour:
                        existing_pattern = p
                        break

                if existing_pattern:
                    existing_pattern.frequency += count
                    existing_pattern.last_seen = datetime.now()
                    self.db.save_pattern(existing_pattern)
                else:
                    pattern = Pattern(
                        pattern_type='time_pattern',
                        name=f"Active at hour {hour}",
                        description=f"User is frequently active around {hour}:00",
                        frequency=count,
                        confidence=0.6,
                        first_seen=datetime.now(),
                        last_seen=datetime.now(),
                        metadata={'hour': hour},
                        tags=['time', f'hour_{hour}']
                    )
                    self.db.save_pattern(pattern)

    def get_recommendations(self) -> List[str]:
        """Get recommendations based on detected patterns"""
        recommendations = []

        # Get most frequent patterns
        patterns = self.db.find_patterns(min_frequency=5, min_confidence=0.5)

        for pattern in patterns[:5]:  # Top 5 patterns
            if pattern.pattern_type == 'event_frequency':
                event_type = pattern.metadata.get('event_type')
                recommendations.append(
                    f"You frequently use '{event_type}'. Consider creating a shortcut or preset."
                )

            elif pattern.pattern_type == 'sequence':
                sequence = pattern.metadata.get('sequence')
                recommendations.append(
                    f"Detected common workflow: {sequence}. Consider combining these steps."
                )

            elif pattern.pattern_type == 'time_pattern':
                hour = pattern.metadata.get('hour')
                recommendations.append(
                    f"You're often active around {hour}:00. System optimizations could be scheduled for off-peak hours."
                )

        return recommendations

    def export_patterns_to_json(self, output_path: str) -> bool:
        """Export detected patterns to JSON file"""
        try:
            patterns = self.db.find_patterns()

            data = {
                'exported_at': datetime.now().isoformat(),
                'pattern_count': len(patterns),
                'patterns': []
            }

            for pattern in patterns:
                pattern_dict = asdict(pattern)
                if pattern.first_seen:
                    pattern_dict['first_seen'] = pattern.first_seen.isoformat()
                if pattern.last_seen:
                    pattern_dict['last_seen'] = pattern.last_seen.isoformat()

                data['patterns'].append(pattern_dict)

            with open(output_path, 'w') as f:
                json.dump(data, f, indent=2)

            return True
        except Exception as e:
            print(f"Error exporting patterns: {e}")
            return False
