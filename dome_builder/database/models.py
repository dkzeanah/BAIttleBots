"""
Database models for dome builder system.

Uses SQLite for local persistence with JSON storage for complex objects.
"""

import sqlite3
import json
from typing import Optional, List, Dict
from pathlib import Path
from datetime import datetime


class DomeDatabase:
    """
    SQLite database for storing dome designs, materials, and construction data.

    Tables:
    - materials: Material definitions
    - domes: Dome designs
    - frames: Frame components
    - struts: Strut components
    - panels: Panel components
    - construction_logs: Timeline and progress tracking
    """

    def __init__(self, db_path: str = "dome_builder.db"):
        """
        Initialize database connection.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        self.cursor: Optional[sqlite3.Cursor] = None

    def connect(self):
        """Establish database connection."""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
        self.cursor = self.conn.cursor()

    def disconnect(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
            self.cursor = None

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if self.conn:
            if exc_type is None:
                self.conn.commit()
            else:
                self.conn.rollback()
        self.disconnect()

    def initialize_schema(self):
        """Create database tables if they don't exist."""

        # Materials table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS materials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                material_type TEXT NOT NULL,
                cost_per_unit REAL NOT NULL,
                unit TEXT NOT NULL,
                weight_per_unit REAL,
                cross_section_type TEXT,
                dimensions TEXT,  -- JSON
                tensile_strength REAL,
                color TEXT,  -- JSON tuple
                texture TEXT,
                properties TEXT,  -- JSON
                construction_time_per_unit REAL,
                supplier TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Domes table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS domes (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                frequency INTEGER NOT NULL,
                radius REAL NOT NULL,
                diameter REAL NOT NULL,
                circumference REAL NOT NULL,
                has_foundation INTEGER DEFAULT 1,
                foundation_type TEXT,
                foundation_cost REAL,
                foundation_time REAL,
                total_struts_by_type TEXT,  -- JSON
                total_panels INTEGER,
                total_surface_area REAL,
                materials_needed TEXT,  -- JSON
                total_material_cost REAL,
                total_labor_cost REAL,
                total_hardware_cost REAL,
                total_cost REAL,
                total_construction_time REAL,
                estimated_person_hours REAL,
                total_weight REAL,
                specifications TEXT,  -- JSON
                notes TEXT,
                tags TEXT,  -- JSON array
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Frames table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS frames (
                id TEXT PRIMARY KEY,
                dome_id TEXT NOT NULL,
                name TEXT,
                has_electrical INTEGER DEFAULT 0,
                has_plumbing INTEGER DEFAULT 0,
                has_airflow INTEGER DEFAULT 0,
                has_insulation INTEGER DEFAULT 0,
                assembly_time REAL,
                attachment_hardware TEXT,  -- JSON
                notes TEXT,
                tags TEXT,  -- JSON
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (dome_id) REFERENCES domes(id) ON DELETE CASCADE
            )
        """)

        # Struts table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS struts (
                id TEXT PRIMARY KEY,
                frame_id TEXT NOT NULL,
                material_name TEXT,
                length REAL NOT NULL,
                strut_type TEXT,
                cut_time REAL,
                prep_time REAL,
                attachment_methods TEXT,  -- JSON
                material_cost REAL,
                labor_cost REAL,
                weight REAL,
                notes TEXT,
                tags TEXT,  -- JSON
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (frame_id) REFERENCES frames(id) ON DELETE CASCADE
            )
        """)

        # Panels table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS panels (
                id TEXT PRIMARY KEY,
                frame_id TEXT NOT NULL,
                panel_position TEXT,  -- 'exterior', 'interior', 'separator'
                name TEXT,
                area REAL,
                layers TEXT,  -- JSON array of material names
                layer_thicknesses TEXT,  -- JSON array
                is_monolithic INTEGER DEFAULT 1,
                is_transparent INTEGER DEFAULT 0,
                is_structural INTEGER DEFAULT 0,
                has_wiring INTEGER DEFAULT 0,
                has_plumbing INTEGER DEFAULT 0,
                has_insulation INTEGER DEFAULT 0,
                has_battery INTEGER DEFAULT 0,
                internal_components TEXT,  -- JSON
                construction_steps TEXT,  -- JSON
                construction_time REAL,
                attachment_method TEXT,
                material_cost REAL,
                component_cost REAL,
                labor_cost REAL,
                weight REAL,
                insulation_value REAL,
                electrical_ports INTEGER DEFAULT 0,
                plumbing_ports INTEGER DEFAULT 0,
                airflow_ports INTEGER DEFAULT 0,
                tunnel_ports INTEGER DEFAULT 0,
                notes TEXT,
                tags TEXT,  -- JSON
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (frame_id) REFERENCES frames(id) ON DELETE CASCADE
            )
        """)

        # Construction logs table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS construction_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dome_id TEXT,
                frame_id TEXT,
                log_type TEXT,  -- 'start', 'progress', 'complete', 'issue'
                description TEXT,
                time_spent REAL,  -- hours
                cost_incurred REAL,
                photos TEXT,  -- JSON array of file paths
                notes TEXT,
                logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (dome_id) REFERENCES domes(id) ON DELETE CASCADE,
                FOREIGN KEY (frame_id) REFERENCES frames(id) ON DELETE SET NULL
            )
        """)

        # Projects/designs tracking
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                dome_id TEXT,
                status TEXT DEFAULT 'planning',  -- planning, in_progress, completed, on_hold
                start_date DATE,
                target_completion_date DATE,
                actual_completion_date DATE,
                budget REAL,
                actual_cost REAL,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (dome_id) REFERENCES domes(id)
            )
        """)

        self.conn.commit()

    def create_indices(self):
        """Create database indices for better query performance."""
        indices = [
            "CREATE INDEX IF NOT EXISTS idx_domes_name ON domes(name)",
            "CREATE INDEX IF NOT EXISTS idx_domes_frequency ON domes(frequency)",
            "CREATE INDEX IF NOT EXISTS idx_frames_dome_id ON frames(dome_id)",
            "CREATE INDEX IF NOT EXISTS idx_struts_frame_id ON struts(frame_id)",
            "CREATE INDEX IF NOT EXISTS idx_struts_type ON struts(strut_type)",
            "CREATE INDEX IF NOT EXISTS idx_panels_frame_id ON panels(frame_id)",
            "CREATE INDEX IF NOT EXISTS idx_materials_type ON materials(material_type)",
            "CREATE INDEX IF NOT EXISTS idx_construction_logs_dome_id ON construction_logs(dome_id)",
            "CREATE INDEX IF NOT EXISTS idx_projects_status ON projects(status)",
        ]

        for index_sql in indices:
            self.cursor.execute(index_sql)

        self.conn.commit()

    def setup(self):
        """Initialize database schema and indices."""
        self.connect()
        self.initialize_schema()
        self.create_indices()
        self.disconnect()

    def backup(self, backup_path: str):
        """
        Create a backup of the database.

        Args:
            backup_path: Path for backup file
        """
        if not self.conn:
            self.connect()

        backup_conn = sqlite3.connect(backup_path)
        self.conn.backup(backup_conn)
        backup_conn.close()

    def get_stats(self) -> Dict:
        """Get database statistics."""
        if not self.conn:
            self.connect()

        stats = {}

        # Count records in each table
        tables = ['materials', 'domes', 'frames', 'struts', 'panels', 'construction_logs', 'projects']
        for table in tables:
            self.cursor.execute(f"SELECT COUNT(*) FROM {table}")
            stats[f'{table}_count'] = self.cursor.fetchone()[0]

        # Database file size
        db_path = Path(self.db_path)
        if db_path.exists():
            stats['database_size_mb'] = db_path.stat().st_size / (1024 * 1024)

        return stats

    def vacuum(self):
        """Optimize database (reclaim unused space)."""
        if not self.conn:
            self.connect()
        self.cursor.execute("VACUUM")
        self.conn.commit()

    def execute_query(self, query: str, params: tuple = ()) -> List[sqlite3.Row]:
        """
        Execute a custom SQL query.

        Args:
            query: SQL query string
            params: Query parameters

        Returns:
            List of result rows
        """
        if not self.conn:
            self.connect()

        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def execute_update(self, query: str, params: tuple = ()) -> int:
        """
        Execute an UPDATE/INSERT/DELETE query.

        Args:
            query: SQL query string
            params: Query parameters

        Returns:
            Number of affected rows
        """
        if not self.conn:
            self.connect()

        self.cursor.execute(query, params)
        self.conn.commit()
        return self.cursor.rowcount
