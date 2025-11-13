"""
Database GUI Controller

Provides a graphical interface for managing database tables, relations,
and performing queries.
"""

import sqlite3
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
import json


class TableSchema:
    """Represents a database table schema"""

    def __init__(self, name: str):
        self.name = name
        self.columns: List[Dict[str, Any]] = []
        self.primary_key: Optional[str] = None
        self.foreign_keys: List[Dict[str, str]] = []
        self.indices: List[Dict[str, Any]] = []

    def add_column(self, name: str, type_: str, nullable: bool = True,
                  default: Optional[Any] = None, unique: bool = False):
        """Add a column to the schema"""
        self.columns.append({
            'name': name,
            'type': type_,
            'nullable': nullable,
            'default': default,
            'unique': unique
        })

    def set_primary_key(self, column: str):
        """Set the primary key column"""
        self.primary_key = column

    def add_foreign_key(self, column: str, ref_table: str, ref_column: str,
                       on_delete: str = 'CASCADE'):
        """Add a foreign key relationship"""
        self.foreign_keys.append({
            'column': column,
            'ref_table': ref_table,
            'ref_column': ref_column,
            'on_delete': on_delete
        })

    def add_index(self, columns: List[str], unique: bool = False):
        """Add an index"""
        self.indices.append({
            'columns': columns,
            'unique': unique
        })

    def to_sql(self) -> str:
        """Generate CREATE TABLE SQL"""
        lines = [f"CREATE TABLE IF NOT EXISTS {self.name} ("]

        # Columns
        col_defs = []
        for col in self.columns:
            parts = [col['name'], col['type']]

            if col['name'] == self.primary_key:
                parts.append('PRIMARY KEY')

            if not col['nullable']:
                parts.append('NOT NULL')

            if col['default'] is not None:
                if isinstance(col['default'], str):
                    parts.append(f"DEFAULT '{col['default']}'")
                else:
                    parts.append(f"DEFAULT {col['default']}")

            if col['unique']:
                parts.append('UNIQUE')

            col_defs.append('  ' + ' '.join(parts))

        lines.extend([f"{col}," for col in col_defs])

        # Foreign keys
        for fk in self.foreign_keys:
            fk_def = (f"  FOREIGN KEY ({fk['column']}) "
                     f"REFERENCES {fk['ref_table']}({fk['ref_column']}) "
                     f"ON DELETE {fk['on_delete']}")
            lines.append(fk_def + ',')

        # Remove trailing comma from last line
        lines[-1] = lines[-1].rstrip(',')

        lines.append(");")

        sql = '\n'.join(lines)

        # Add indices
        for idx, index in enumerate(self.indices):
            index_name = f"idx_{self.name}_{'_'.join(index['columns'])}"
            unique = 'UNIQUE ' if index['unique'] else ''
            cols = ', '.join(index['columns'])
            sql += f"\nCREATE {unique}INDEX IF NOT EXISTS {index_name} ON {self.name} ({cols});"

        return sql


class DatabaseGUIController:
    """
    GUI Controller for database management.

    Provides methods to create, modify, and query database structures
    through a programmatic interface.
    """

    def __init__(self, db_path: str = "dome_builder.db"):
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None

    def connect(self) -> bool:
        """Connect to the database"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            return True
        except Exception as e:
            print(f"Error connecting to database: {e}")
            return False

    def disconnect(self):
        """Disconnect from the database"""
        if self.connection:
            self.connection.close()
            self.connection = None

    def list_tables(self) -> List[str]:
        """List all tables in the database"""
        if not self.connection:
            return []

        cursor = self.connection.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
        return [row[0] for row in cursor.fetchall()]

    def get_table_schema(self, table_name: str) -> Optional[Dict[str, Any]]:
        """Get detailed schema information for a table"""
        if not self.connection:
            return None

        cursor = self.connection.cursor()

        # Get columns
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = []
        for row in cursor.fetchall():
            columns.append({
                'id': row[0],
                'name': row[1],
                'type': row[2],
                'nullable': not row[3],
                'default': row[4],
                'primary_key': bool(row[5])
            })

        # Get foreign keys
        cursor.execute(f"PRAGMA foreign_key_list({table_name});")
        foreign_keys = []
        for row in cursor.fetchall():
            foreign_keys.append({
                'id': row[0],
                'seq': row[1],
                'table': row[2],
                'from': row[3],
                'to': row[4],
                'on_update': row[5],
                'on_delete': row[6]
            })

        # Get indices
        cursor.execute(f"PRAGMA index_list({table_name});")
        indices = []
        for row in cursor.fetchall():
            index_name = row[1]
            cursor.execute(f"PRAGMA index_info({index_name});")
            index_columns = [col[2] for col in cursor.fetchall()]
            indices.append({
                'name': index_name,
                'unique': bool(row[2]),
                'columns': index_columns
            })

        return {
            'name': table_name,
            'columns': columns,
            'foreign_keys': foreign_keys,
            'indices': indices
        }

    def create_table(self, schema: TableSchema) -> bool:
        """Create a new table from schema"""
        if not self.connection:
            return False

        try:
            sql = schema.to_sql()
            self.connection.executescript(sql)
            self.connection.commit()
            print(f"Created table: {schema.name}")
            return True
        except Exception as e:
            print(f"Error creating table {schema.name}: {e}")
            return False

    def drop_table(self, table_name: str, confirm: bool = False) -> bool:
        """Drop a table"""
        if not self.connection or not confirm:
            return False

        try:
            cursor = self.connection.cursor()
            cursor.execute(f"DROP TABLE IF EXISTS {table_name};")
            self.connection.commit()
            print(f"Dropped table: {table_name}")
            return True
        except Exception as e:
            print(f"Error dropping table {table_name}: {e}")
            return False

    def add_column(self, table_name: str, column_name: str, column_type: str,
                   default: Optional[Any] = None) -> bool:
        """Add a column to an existing table"""
        if not self.connection:
            return False

        try:
            default_clause = ""
            if default is not None:
                if isinstance(default, str):
                    default_clause = f" DEFAULT '{default}'"
                else:
                    default_clause = f" DEFAULT {default}"

            sql = f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}{default_clause};"
            cursor = self.connection.cursor()
            cursor.execute(sql)
            self.connection.commit()
            print(f"Added column {column_name} to {table_name}")
            return True
        except Exception as e:
            print(f"Error adding column: {e}")
            return False

    def query(self, sql: str, params: Optional[Tuple] = None) -> List[Dict[str, Any]]:
        """Execute a query and return results"""
        if not self.connection:
            return []

        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)

            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error executing query: {e}")
            return []

    def execute(self, sql: str, params: Optional[Tuple] = None) -> bool:
        """Execute a SQL statement (INSERT, UPDATE, DELETE)"""
        if not self.connection:
            return False

        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Error executing statement: {e}")
            return False

    def get_table_relationships(self) -> Dict[str, List[Dict[str, str]]]:
        """Get all foreign key relationships in the database"""
        if not self.connection:
            return {}

        relationships = {}
        tables = self.list_tables()

        for table in tables:
            schema = self.get_table_schema(table)
            if schema and schema['foreign_keys']:
                relationships[table] = schema['foreign_keys']

        return relationships

    def export_schema_to_json(self, output_path: str) -> bool:
        """Export database schema to JSON"""
        try:
            tables = self.list_tables()
            schema_data = {}

            for table in tables:
                schema_data[table] = self.get_table_schema(table)

            with open(output_path, 'w') as f:
                json.dump(schema_data, f, indent=2)

            print(f"Exported schema to {output_path}")
            return True
        except Exception as e:
            print(f"Error exporting schema: {e}")
            return False

    def get_table_stats(self, table_name: str) -> Optional[Dict[str, Any]]:
        """Get statistics about a table"""
        if not self.connection:
            return None

        try:
            cursor = self.connection.cursor()

            # Row count
            cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
            row_count = cursor.fetchone()[0]

            # Get table size (approximate)
            cursor.execute(f"SELECT SUM(pgsize) FROM dbstat WHERE name='{table_name}';")
            size_result = cursor.fetchone()
            size_bytes = size_result[0] if size_result[0] else 0

            return {
                'table': table_name,
                'row_count': row_count,
                'size_bytes': size_bytes,
                'size_kb': size_bytes / 1024 if size_bytes else 0
            }
        except Exception as e:
            print(f"Error getting table stats: {e}")
            return None

    def backup_database(self, backup_path: str) -> bool:
        """Create a backup of the database"""
        if not self.connection:
            return False

        try:
            backup_conn = sqlite3.connect(backup_path)
            self.connection.backup(backup_conn)
            backup_conn.close()
            print(f"Database backed up to {backup_path}")
            return True
        except Exception as e:
            print(f"Error backing up database: {e}")
            return False

    def vacuum(self) -> bool:
        """Optimize database (VACUUM)"""
        if not self.connection:
            return False

        try:
            self.connection.execute("VACUUM;")
            print("Database vacuumed successfully")
            return True
        except Exception as e:
            print(f"Error vacuuming database: {e}")
            return False


class InteractiveDatabaseBuilder:
    """
    Interactive interface for building database schemas.

    Provides a conversational way to create tables and relations.
    """

    def __init__(self, controller: DatabaseGUIController):
        self.controller = controller
        self.current_schema: Optional[TableSchema] = None

    def start_table(self, name: str):
        """Start defining a new table"""
        self.current_schema = TableSchema(name)
        print(f"Started defining table: {name}")

    def add_column_interactive(self):
        """Add a column through interactive prompts"""
        if not self.current_schema:
            print("No table schema in progress. Call start_table() first.")
            return

        print("\n--- Add Column ---")
        name = input("Column name: ").strip()
        print("\nColumn types:")
        print("  1. INTEGER")
        print("  2. TEXT")
        print("  3. REAL")
        print("  4. BLOB")
        print("  5. DATETIME")

        type_choice = input("Select type (1-5): ").strip()
        type_map = {
            '1': 'INTEGER',
            '2': 'TEXT',
            '3': 'REAL',
            '4': 'BLOB',
            '5': 'DATETIME'
        }
        col_type = type_map.get(type_choice, 'TEXT')

        nullable = input("Nullable? (y/n): ").lower() == 'y'
        unique = input("Unique? (y/n): ").lower() == 'y'
        is_pk = input("Primary key? (y/n): ").lower() == 'y'

        default = input("Default value (press Enter for none): ").strip()
        default_val = default if default else None

        self.current_schema.add_column(name, col_type, nullable, default_val, unique)

        if is_pk:
            self.current_schema.set_primary_key(name)

        print(f"Added column: {name} ({col_type})")

    def add_foreign_key_interactive(self):
        """Add a foreign key through interactive prompts"""
        if not self.current_schema:
            print("No table schema in progress.")
            return

        print("\n--- Add Foreign Key ---")
        column = input("Column name in this table: ").strip()
        ref_table = input("Referenced table: ").strip()
        ref_column = input("Referenced column: ").strip()
        on_delete = input("On delete action (CASCADE/SET NULL/RESTRICT): ").upper()

        if on_delete not in ['CASCADE', 'SET NULL', 'RESTRICT']:
            on_delete = 'CASCADE'

        self.current_schema.add_foreign_key(column, ref_table, ref_column, on_delete)
        print(f"Added foreign key: {column} -> {ref_table}.{ref_column}")

    def create_current_table(self) -> bool:
        """Create the table currently being defined"""
        if not self.current_schema:
            print("No table schema in progress.")
            return False

        success = self.controller.create_table(self.current_schema)
        if success:
            self.current_schema = None

        return success

    def show_current_schema(self):
        """Display the current schema being built"""
        if not self.current_schema:
            print("No table schema in progress.")
            return

        print(f"\n--- Table: {self.current_schema.name} ---")
        print("\nColumns:")
        for col in self.current_schema.columns:
            pk = " (PK)" if col['name'] == self.current_schema.primary_key else ""
            unique = " UNIQUE" if col['unique'] else ""
            nullable = " NULL" if col['nullable'] else " NOT NULL"
            print(f"  - {col['name']} {col['type']}{pk}{unique}{nullable}")

        if self.current_schema.foreign_keys:
            print("\nForeign Keys:")
            for fk in self.current_schema.foreign_keys:
                print(f"  - {fk['column']} -> {fk['ref_table']}.{fk['ref_column']}")
