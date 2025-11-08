"""
CRUD operations for dome builder database.

This module provides high-level Create, Read, Update, Delete operations
for all dome components.
"""

import json
from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime
from dome_builder.database.models import DomeDatabase
from dome_builder.core.materials import Material, MaterialType
from dome_builder.core.components import Dome, Frame, Strut, Panel, AttachmentMethod


class DomeCRUD:
    """CRUD operations for dome components."""

    def __init__(self, database: DomeDatabase):
        """
        Initialize CRUD operations.

        Args:
            database: DomeDatabase instance
        """
        self.db = database

    # ==================== MATERIAL OPERATIONS ====================

    def create_material(self, material: Material) -> int:
        """
        Create a new material in the database.

        Args:
            material: Material object to store

        Returns:
            Material ID
        """
        query = """
            INSERT INTO materials (
                name, material_type, cost_per_unit, unit, weight_per_unit,
                cross_section_type, dimensions, tensile_strength, color, texture,
                properties, construction_time_per_unit, supplier, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        params = (
            material.name,
            material.material_type.value,
            material.cost_per_unit,
            material.unit,
            material.weight_per_unit,
            material.cross_section_type,
            json.dumps(material.dimensions),
            material.tensile_strength,
            json.dumps(material.color),
            material.texture,
            json.dumps(material.properties),
            material.construction_time_per_unit,
            material.supplier,
            material.notes
        )

        self.db.cursor.execute(query, params)
        self.db.conn.commit()
        return self.db.cursor.lastrowid

    def get_material(self, name: str) -> Optional[Material]:
        """Get a material by name."""
        query = "SELECT * FROM materials WHERE name = ?"
        self.db.cursor.execute(query, (name,))
        row = self.db.cursor.fetchone()

        if not row:
            return None

        return Material(
            name=row['name'],
            material_type=MaterialType(row['material_type']),
            cost_per_unit=row['cost_per_unit'],
            unit=row['unit'],
            weight_per_unit=row['weight_per_unit'],
            cross_section_type=row['cross_section_type'],
            dimensions=json.loads(row['dimensions']),
            tensile_strength=row['tensile_strength'],
            color=tuple(json.loads(row['color'])),
            texture=row['texture'],
            properties=json.loads(row['properties']),
            construction_time_per_unit=row['construction_time_per_unit'],
            supplier=row['supplier'],
            notes=row['notes']
        )

    def get_all_materials(self) -> List[Material]:
        """Get all materials from database."""
        query = "SELECT * FROM materials ORDER BY name"
        self.db.cursor.execute(query)
        rows = self.db.cursor.fetchall()

        materials = []
        for row in rows:
            try:
                material = Material(
                    name=row['name'],
                    material_type=MaterialType(row['material_type']),
                    cost_per_unit=row['cost_per_unit'],
                    unit=row['unit'],
                    weight_per_unit=row['weight_per_unit'],
                    cross_section_type=row['cross_section_type'],
                    dimensions=json.loads(row['dimensions']),
                    tensile_strength=row['tensile_strength'],
                    color=tuple(json.loads(row['color'])),
                    texture=row['texture'],
                    properties=json.loads(row['properties']),
                    construction_time_per_unit=row['construction_time_per_unit'],
                    supplier=row['supplier'],
                    notes=row['notes']
                )
                materials.append(material)
            except Exception as e:
                print(f"Error loading material {row['name']}: {e}")
                continue

        return materials

    def update_material(self, name: str, updates: Dict) -> bool:
        """
        Update a material.

        Args:
            name: Material name
            updates: Dict of field: value pairs to update

        Returns:
            True if successful
        """
        # Build dynamic UPDATE query
        set_clauses = []
        params = []

        for field, value in updates.items():
            if field in ['dimensions', 'color', 'properties']:
                value = json.dumps(value)
            elif field == 'material_type' and isinstance(value, MaterialType):
                value = value.value

            set_clauses.append(f"{field} = ?")
            params.append(value)

        set_clauses.append("updated_at = ?")
        params.append(datetime.now())
        params.append(name)

        query = f"UPDATE materials SET {', '.join(set_clauses)} WHERE name = ?"
        self.db.cursor.execute(query, params)
        self.db.conn.commit()

        return self.db.cursor.rowcount > 0

    def delete_material(self, name: str) -> bool:
        """Delete a material."""
        query = "DELETE FROM materials WHERE name = ?"
        self.db.cursor.execute(query, (name,))
        self.db.conn.commit()
        return self.db.cursor.rowcount > 0

    # ==================== DOME OPERATIONS ====================

    def create_dome(self, dome: Dome) -> str:
        """
        Create a new dome in the database.

        Args:
            dome: Dome object to store

        Returns:
            Dome ID
        """
        query = """
            INSERT INTO domes (
                id, name, frequency, radius, diameter, circumference,
                has_foundation, foundation_type, foundation_cost, foundation_time,
                total_struts_by_type, total_panels, total_surface_area,
                materials_needed, total_material_cost, total_labor_cost,
                total_hardware_cost, total_cost, total_construction_time,
                estimated_person_hours, total_weight, specifications, notes, tags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        params = (
            dome.id, dome.name, dome.frequency, dome.radius, dome.diameter, dome.circumference,
            int(dome.has_foundation), dome.foundation_type, dome.foundation_cost, dome.foundation_time,
            json.dumps(dome.total_struts_by_type), dome.total_panels, dome.total_surface_area,
            json.dumps(dome.materials_needed), dome.total_material_cost, dome.total_labor_cost,
            dome.total_hardware_cost, dome.total_cost, dome.total_construction_time,
            dome.estimated_person_hours, dome.total_weight, json.dumps(dome.specifications),
            dome.notes, json.dumps(dome.tags)
        )

        self.db.cursor.execute(query, params)
        self.db.conn.commit()

        # Save frames, struts, and panels
        for frame in dome.frames:
            self.create_frame(frame, dome.id)

        return dome.id

    def get_dome(self, dome_id: str, load_components: bool = True) -> Optional[Dome]:
        """
        Get a dome by ID.

        Args:
            dome_id: Dome ID
            load_components: If True, load all frames, struts, and panels

        Returns:
            Dome object or None
        """
        query = "SELECT * FROM domes WHERE id = ?"
        self.db.cursor.execute(query, (dome_id,))
        row = self.db.cursor.fetchone()

        if not row:
            return None

        dome = Dome(
            id=row['id'],
            name=row['name'],
            frequency=row['frequency'],
            radius=row['radius'],
            diameter=row['diameter'],
            circumference=row['circumference'],
            has_foundation=bool(row['has_foundation']),
            foundation_type=row['foundation_type'],
            foundation_cost=row['foundation_cost'],
            foundation_time=row['foundation_time'],
            total_struts_by_type=json.loads(row['total_struts_by_type']),
            total_panels=row['total_panels'],
            total_surface_area=row['total_surface_area'],
            materials_needed=json.loads(row['materials_needed']),
            total_material_cost=row['total_material_cost'],
            total_labor_cost=row['total_labor_cost'],
            total_hardware_cost=row['total_hardware_cost'],
            total_cost=row['total_cost'],
            total_construction_time=row['total_construction_time'],
            estimated_person_hours=row['estimated_person_hours'],
            total_weight=row['total_weight'],
            specifications=json.loads(row['specifications']),
            notes=row['notes'],
            tags=json.loads(row['tags'])
        )

        if load_components:
            dome.frames = self.get_frames_for_dome(dome_id)

        return dome

    def get_all_domes(self, load_components: bool = False) -> List[Dome]:
        """Get all domes."""
        query = "SELECT * FROM domes ORDER BY created_at DESC"
        self.db.cursor.execute(query)
        rows = self.db.cursor.fetchall()

        domes = []
        for row in rows:
            try:
                dome = self.get_dome(row['id'], load_components=load_components)
                if dome:
                    domes.append(dome)
            except Exception as e:
                print(f"Error loading dome {row['id']}: {e}")
                continue

        return domes

    def update_dome(self, dome_id: str, dome: Dome) -> bool:
        """Update a dome."""
        query = """
            UPDATE domes SET
                name = ?, frequency = ?, radius = ?, diameter = ?, circumference = ?,
                has_foundation = ?, foundation_type = ?, foundation_cost = ?, foundation_time = ?,
                total_struts_by_type = ?, total_panels = ?, total_surface_area = ?,
                materials_needed = ?, total_material_cost = ?, total_labor_cost = ?,
                total_hardware_cost = ?, total_cost = ?, total_construction_time = ?,
                estimated_person_hours = ?, total_weight = ?, specifications = ?,
                notes = ?, tags = ?, updated_at = ?
            WHERE id = ?
        """

        params = (
            dome.name, dome.frequency, dome.radius, dome.diameter, dome.circumference,
            int(dome.has_foundation), dome.foundation_type, dome.foundation_cost, dome.foundation_time,
            json.dumps(dome.total_struts_by_type), dome.total_panels, dome.total_surface_area,
            json.dumps(dome.materials_needed), dome.total_material_cost, dome.total_labor_cost,
            dome.total_hardware_cost, dome.total_cost, dome.total_construction_time,
            dome.estimated_person_hours, dome.total_weight, json.dumps(dome.specifications),
            dome.notes, json.dumps(dome.tags), datetime.now(), dome_id
        )

        self.db.cursor.execute(query, params)
        self.db.conn.commit()

        return self.db.cursor.rowcount > 0

    def delete_dome(self, dome_id: str) -> bool:
        """Delete a dome (cascades to frames, struts, panels)."""
        query = "DELETE FROM domes WHERE id = ?"
        self.db.cursor.execute(query, (dome_id,))
        self.db.conn.commit()
        return self.db.cursor.rowcount > 0

    # ==================== FRAME OPERATIONS ====================

    def create_frame(self, frame: Frame, dome_id: str) -> str:
        """Create a frame."""
        query = """
            INSERT INTO frames (
                id, dome_id, name, has_electrical, has_plumbing,
                has_airflow, has_insulation, assembly_time,
                attachment_hardware, notes, tags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        params = (
            frame.id, dome_id, frame.name, int(frame.has_electrical),
            int(frame.has_plumbing), int(frame.has_airflow), int(frame.has_insulation),
            frame.assembly_time, json.dumps(frame.attachment_hardware),
            frame.notes, json.dumps(frame.tags)
        )

        self.db.cursor.execute(query, params)
        self.db.conn.commit()

        # Save struts and panels
        for strut in frame.struts:
            self.create_strut(strut, frame.id)

        if frame.exterior_panel:
            self.create_panel(frame.exterior_panel, frame.id, 'exterior')
        if frame.interior_panel:
            self.create_panel(frame.interior_panel, frame.id, 'interior')
        for panel in frame.separator_panels:
            self.create_panel(panel, frame.id, 'separator')

        return frame.id

    def get_frames_for_dome(self, dome_id: str) -> List[Frame]:
        """Get all frames for a dome."""
        query = "SELECT * FROM frames WHERE dome_id = ?"
        self.db.cursor.execute(query, (dome_id,))
        rows = self.db.cursor.fetchall()

        frames = []
        for row in rows:
            frame = Frame(
                id=row['id'],
                name=row['name'],
                has_electrical=bool(row['has_electrical']),
                has_plumbing=bool(row['has_plumbing']),
                has_airflow=bool(row['has_airflow']),
                has_insulation=bool(row['has_insulation']),
                assembly_time=row['assembly_time'],
                attachment_hardware=json.loads(row['attachment_hardware']),
                notes=row['notes'],
                tags=json.loads(row['tags'])
            )

            # Load struts and panels
            frame.struts = self.get_struts_for_frame(frame.id)
            panels = self.get_panels_for_frame(frame.id)

            for panel, position in panels:
                if position == 'exterior':
                    frame.exterior_panel = panel
                elif position == 'interior':
                    frame.interior_panel = panel
                elif position == 'separator':
                    frame.separator_panels.append(panel)

            frames.append(frame)

        return frames

    # ==================== STRUT OPERATIONS ====================

    def create_strut(self, strut: Strut, frame_id: str) -> str:
        """Create a strut."""
        query = """
            INSERT INTO struts (
                id, frame_id, material_name, length, strut_type,
                cut_time, prep_time, attachment_methods, material_cost,
                labor_cost, weight, notes, tags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        params = (
            strut.id, frame_id,
            strut.material.name if strut.material else None,
            strut.length, strut.strut_type, strut.cut_time, strut.prep_time,
            json.dumps([m.value for m in strut.attachment_methods]),
            strut.material_cost, strut.labor_cost, strut.weight,
            strut.notes, json.dumps(strut.tags)
        )

        self.db.cursor.execute(query, params)
        self.db.conn.commit()
        return strut.id

    def get_struts_for_frame(self, frame_id: str) -> List[Strut]:
        """Get all struts for a frame."""
        query = "SELECT * FROM struts WHERE frame_id = ?"
        self.db.cursor.execute(query, (frame_id,))
        rows = self.db.cursor.fetchall()

        struts = []
        for row in rows:
            # Get material
            material = None
            if row['material_name']:
                material = self.get_material(row['material_name'])

            strut = Strut(
                id=row['id'],
                material=material,
                length=row['length'],
                strut_type=row['strut_type'],
                cut_time=row['cut_time'],
                prep_time=row['prep_time'],
                attachment_methods=[AttachmentMethod(m) for m in json.loads(row['attachment_methods'])],
                material_cost=row['material_cost'],
                labor_cost=row['labor_cost'],
                weight=row['weight'],
                notes=row['notes'],
                tags=json.loads(row['tags'])
            )
            struts.append(strut)

        return struts

    # ==================== PANEL OPERATIONS ====================

    def create_panel(self, panel: Panel, frame_id: str, position: str) -> str:
        """Create a panel."""
        query = """
            INSERT INTO panels (
                id, frame_id, panel_position, name, area, layers, layer_thicknesses,
                is_monolithic, is_transparent, is_structural, has_wiring,
                has_plumbing, has_insulation, has_battery, internal_components,
                construction_steps, construction_time, attachment_method,
                material_cost, component_cost, labor_cost, weight, insulation_value,
                electrical_ports, plumbing_ports, airflow_ports, tunnel_ports,
                notes, tags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        params = (
            panel.id, frame_id, position, panel.name, panel.area,
            json.dumps([layer.name for layer in panel.layers]),
            json.dumps(panel.layer_thicknesses),
            int(panel.is_monolithic), int(panel.is_transparent), int(panel.is_structural),
            int(panel.has_wiring), int(panel.has_plumbing), int(panel.has_insulation),
            int(panel.has_battery), json.dumps(panel.internal_components),
            json.dumps(panel.construction_steps), panel.construction_time,
            panel.attachment_method.value, panel.material_cost, panel.component_cost,
            panel.labor_cost, panel.weight, panel.insulation_value,
            panel.electrical_ports, panel.plumbing_ports, panel.airflow_ports,
            panel.tunnel_ports, panel.notes, json.dumps(panel.tags)
        )

        self.db.cursor.execute(query, params)
        self.db.conn.commit()
        return panel.id

    def get_panels_for_frame(self, frame_id: str) -> List[Tuple[Panel, str]]:
        """Get all panels for a frame with their positions."""
        query = "SELECT * FROM panels WHERE frame_id = ?"
        self.db.cursor.execute(query, (frame_id,))
        rows = self.db.cursor.fetchall()

        panels = []
        for row in rows:
            # Load materials
            layers = []
            layer_names = json.loads(row['layers'])
            for name in layer_names:
                material = self.get_material(name)
                if material:
                    layers.append(material)

            panel = Panel(
                id=row['id'],
                name=row['name'],
                area=row['area'],
                layers=layers,
                layer_thicknesses=json.loads(row['layer_thicknesses']),
                is_monolithic=bool(row['is_monolithic']),
                is_transparent=bool(row['is_transparent']),
                is_structural=bool(row['is_structural']),
                has_wiring=bool(row['has_wiring']),
                has_plumbing=bool(row['has_plumbing']),
                has_insulation=bool(row['has_insulation']),
                has_battery=bool(row['has_battery']),
                internal_components=json.loads(row['internal_components']),
                construction_steps=json.loads(row['construction_steps']),
                construction_time=row['construction_time'],
                attachment_method=AttachmentMethod(row['attachment_method']),
                material_cost=row['material_cost'],
                component_cost=row['component_cost'],
                labor_cost=row['labor_cost'],
                weight=row['weight'],
                insulation_value=row['insulation_value'],
                electrical_ports=row['electrical_ports'],
                plumbing_ports=row['plumbing_ports'],
                airflow_ports=row['airflow_ports'],
                tunnel_ports=row['tunnel_ports'],
                notes=row['notes'],
                tags=json.loads(row['tags'])
            )

            panels.append((panel, row['panel_position']))

        return panels

    # ==================== CONSTRUCTION LOG OPERATIONS ====================

    def add_construction_log(self, dome_id: str, log_type: str, description: str,
                            time_spent: float = 0.0, cost_incurred: float = 0.0,
                            frame_id: Optional[str] = None, photos: List[str] = None,
                            notes: str = "") -> int:
        """Add a construction log entry."""
        query = """
            INSERT INTO construction_logs (
                dome_id, frame_id, log_type, description, time_spent,
                cost_incurred, photos, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """

        params = (
            dome_id, frame_id, log_type, description, time_spent,
            cost_incurred, json.dumps(photos or []), notes
        )

        self.db.cursor.execute(query, params)
        self.db.conn.commit()
        return self.db.cursor.lastrowid

    def get_construction_logs(self, dome_id: str) -> List[Dict]:
        """Get all construction logs for a dome."""
        query = """
            SELECT * FROM construction_logs
            WHERE dome_id = ?
            ORDER BY logged_at DESC
        """
        self.db.cursor.execute(query, (dome_id,))
        rows = self.db.cursor.fetchall()

        logs = []
        for row in rows:
            logs.append({
                'id': row['id'],
                'dome_id': row['dome_id'],
                'frame_id': row['frame_id'],
                'log_type': row['log_type'],
                'description': row['description'],
                'time_spent': row['time_spent'],
                'cost_incurred': row['cost_incurred'],
                'photos': json.loads(row['photos']),
                'notes': row['notes'],
                'logged_at': row['logged_at']
            })

        return logs
