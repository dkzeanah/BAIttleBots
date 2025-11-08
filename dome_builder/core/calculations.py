"""
Calculation engines for costs, time, and material requirements.

This module provides utilities for calculating various metrics related to
dome construction, including costs, construction time, and material quantities.
"""

from typing import Dict, List, Tuple
from dome_builder.core.components import Dome, Frame, Strut, Panel
from dome_builder.core.materials import Material


class CostCalculator:
    """Calculates costs for dome components and overall construction."""

    def __init__(self, hourly_labor_rate: float = 25.0):
        """
        Initialize cost calculator.

        Args:
            hourly_labor_rate: Labor cost in dollars per hour
        """
        self.hourly_labor_rate = hourly_labor_rate

    def calculate_strut_cost(self, strut: Strut) -> Dict[str, float]:
        """Calculate detailed cost breakdown for a strut."""
        material_cost = strut.material_cost
        labor_hours = (strut.cut_time + strut.prep_time) / 60.0
        labor_cost = labor_hours * self.hourly_labor_rate

        return {
            'material_cost': material_cost,
            'labor_cost': labor_cost,
            'labor_hours': labor_hours,
            'total_cost': material_cost + labor_cost
        }

    def calculate_panel_cost(self, panel: Panel) -> Dict[str, float]:
        """Calculate detailed cost breakdown for a panel."""
        material_cost = panel.material_cost
        component_cost = panel.component_cost
        labor_hours = panel.construction_time / 60.0
        labor_cost = labor_hours * self.hourly_labor_rate

        return {
            'material_cost': material_cost,
            'component_cost': component_cost,
            'labor_cost': labor_cost,
            'labor_hours': labor_hours,
            'total_cost': material_cost + component_cost + labor_cost
        }

    def calculate_frame_cost(self, frame: Frame) -> Dict[str, float]:
        """Calculate detailed cost breakdown for a frame."""
        strut_costs = sum(self.calculate_strut_cost(s)['total_cost'] for s in frame.struts)

        panel_costs = 0.0
        if frame.exterior_panel:
            panel_costs += self.calculate_panel_cost(frame.exterior_panel)['total_cost']
        if frame.interior_panel:
            panel_costs += self.calculate_panel_cost(frame.interior_panel)['total_cost']
        for panel in frame.separator_panels:
            panel_costs += self.calculate_panel_cost(panel)['total_cost']

        assembly_hours = frame.assembly_time / 60.0
        assembly_cost = assembly_hours * self.hourly_labor_rate

        total = strut_costs + panel_costs + assembly_cost

        return {
            'strut_costs': strut_costs,
            'panel_costs': panel_costs,
            'assembly_cost': assembly_cost,
            'assembly_hours': assembly_hours,
            'total_cost': total
        }

    def calculate_dome_cost(self, dome: Dome) -> Dict[str, float]:
        """Calculate comprehensive cost breakdown for entire dome."""
        material_cost = 0.0
        labor_cost = 0.0
        labor_hours = 0.0

        for frame in dome.frames:
            frame_breakdown = self.calculate_frame_cost(frame)
            # Extract material vs labor from frame
            for strut in frame.struts:
                material_cost += strut.material_cost
                labor_hours += (strut.cut_time + strut.prep_time) / 60.0

            for panel in frame.get_all_panels():
                material_cost += panel.material_cost + panel.component_cost
                labor_hours += panel.construction_time / 60.0

            labor_hours += frame.assembly_time / 60.0

        labor_cost = labor_hours * self.hourly_labor_rate

        # Add foundation
        foundation_cost = dome.foundation_cost
        foundation_hours = dome.foundation_time
        labor_hours += foundation_hours
        labor_cost += foundation_hours * self.hourly_labor_rate

        # Hardware costs
        hardware_cost = dome.total_hardware_cost

        total_cost = material_cost + labor_cost + foundation_cost + hardware_cost

        return {
            'material_cost': material_cost,
            'labor_cost': labor_cost,
            'labor_hours': labor_hours,
            'foundation_cost': foundation_cost,
            'hardware_cost': hardware_cost,
            'total_cost': total_cost,
            'cost_per_sqft': total_cost / (dome.total_surface_area / 144.0) if dome.total_surface_area > 0 else 0
        }

    def estimate_hardware_cost(self, dome: Dome,
                               screw_cost: float = 0.05,
                               bolt_cost: float = 0.15,
                               bracket_cost: float = 1.0) -> float:
        """
        Estimate hardware costs based on dome structure.

        Args:
            dome: The dome to estimate for
            screw_cost: Cost per screw
            bolt_cost: Cost per bolt
            bracket_cost: Cost per bracket

        Returns:
            Estimated hardware cost
        """
        # Estimate: 6 screws per strut connection, 3 connections per frame
        num_frames = len(dome.frames)
        screws_needed = num_frames * 3 * 6  # 3 struts, 6 screws each
        bolts_needed = num_frames * 3  # 1 bolt per strut connection
        brackets_needed = num_frames  # 1 bracket per frame

        total = (screws_needed * screw_cost +
                bolts_needed * bolt_cost +
                brackets_needed * bracket_cost)

        return total


class TimeCalculator:
    """Calculates construction time estimates."""

    def __init__(self, efficiency_factor: float = 1.0):
        """
        Initialize time calculator.

        Args:
            efficiency_factor: Multiplier for time estimates (1.0 = normal, >1.0 = slower, <1.0 = faster)
        """
        self.efficiency_factor = efficiency_factor

    def calculate_strut_time(self, strut: Strut) -> float:
        """Calculate time to construct a strut (in minutes)."""
        return (strut.cut_time + strut.prep_time) * self.efficiency_factor

    def calculate_panel_time(self, panel: Panel) -> float:
        """Calculate time to construct a panel (in minutes)."""
        return panel.construction_time * self.efficiency_factor

    def calculate_frame_time(self, frame: Frame) -> float:
        """Calculate time to assemble a frame (in minutes)."""
        strut_time = sum(self.calculate_strut_time(s) for s in frame.struts)
        panel_time = sum(self.calculate_panel_time(p) for p in frame.get_all_panels())
        assembly_time = frame.assembly_time * self.efficiency_factor

        return strut_time + panel_time + assembly_time

    def calculate_dome_time(self, dome: Dome) -> Dict[str, float]:
        """Calculate comprehensive time breakdown for dome construction."""
        prep_time = 0.0  # Time for all struts and panels
        assembly_time = 0.0  # Time for frame assembly
        foundation_time = dome.foundation_time * self.efficiency_factor

        for frame in dome.frames:
            for strut in frame.struts:
                prep_time += self.calculate_strut_time(strut)

            for panel in frame.get_all_panels():
                prep_time += self.calculate_panel_time(panel)

            assembly_time += frame.assembly_time * self.efficiency_factor

        # Convert to hours
        prep_hours = prep_time / 60.0
        assembly_hours = assembly_time / 60.0
        total_hours = prep_hours + assembly_hours + foundation_time

        return {
            'prep_time_hours': prep_hours,
            'assembly_time_hours': assembly_hours,
            'foundation_time_hours': foundation_time,
            'total_hours': total_hours,
            'total_days_8hr': total_hours / 8.0,
            'total_days_4hr': total_hours / 4.0,  # Part-time work
        }

    def estimate_team_time(self, dome: Dome, team_size: int = 2) -> Dict[str, float]:
        """
        Estimate construction time with a team.

        Args:
            dome: The dome to build
            team_size: Number of people working

        Returns:
            Time estimates considering team efficiency
        """
        solo_time = self.calculate_dome_time(dome)

        # Team efficiency: not perfectly linear (communication overhead)
        # 2 people = 0.6x time, 3 people = 0.45x time, 4 people = 0.35x time
        if team_size == 1:
            efficiency = 1.0
        elif team_size == 2:
            efficiency = 0.6
        elif team_size == 3:
            efficiency = 0.45
        elif team_size >= 4:
            efficiency = 0.35
        else:
            efficiency = 1.0

        team_total_hours = solo_time['total_hours'] * efficiency

        return {
            'team_size': team_size,
            'total_hours': team_total_hours,
            'hours_per_person': team_total_hours,  # Clock hours
            'total_person_hours': solo_time['total_hours'],  # Person-hours of work
            'total_days_8hr': team_total_hours / 8.0,
            'total_days_4hr': team_total_hours / 4.0,
        }


class MaterialCalculator:
    """Calculates material quantities and requirements."""

    def calculate_strut_materials(self, dome: Dome) -> Dict[str, Dict[str, float]]:
        """
        Calculate material requirements for all struts.

        Returns:
            Dict mapping material names to their requirements:
            {
                'material_name': {
                    'total_length': float,
                    'total_weight': float,
                    'total_cost': float,
                    'count': int
                }
            }
        """
        materials = {}

        for frame in dome.frames:
            for strut in frame.struts:
                if not strut.material:
                    continue

                mat_name = strut.material.name
                if mat_name not in materials:
                    materials[mat_name] = {
                        'total_length': 0.0,
                        'total_weight': 0.0,
                        'total_cost': 0.0,
                        'count': 0,
                        'unit': strut.material.unit
                    }

                materials[mat_name]['total_length'] += strut.length
                materials[mat_name]['total_weight'] += strut.weight
                materials[mat_name]['total_cost'] += strut.material_cost
                materials[mat_name]['count'] += 1

        return materials

    def calculate_panel_materials(self, dome: Dome) -> Dict[str, Dict[str, float]]:
        """Calculate material requirements for all panels."""
        materials = {}

        for frame in dome.frames:
            for panel in frame.get_all_panels():
                for i, layer in enumerate(panel.layers):
                    mat_name = layer.name
                    thickness = panel.layer_thicknesses[i] if i < len(panel.layer_thicknesses) else 0

                    if mat_name not in materials:
                        materials[mat_name] = {
                            'total_area': 0.0,
                            'total_volume': 0.0,
                            'total_weight': 0.0,
                            'total_cost': 0.0,
                            'count': 0,
                            'unit': layer.unit
                        }

                    materials[mat_name]['total_area'] += panel.area
                    materials[mat_name]['total_volume'] += panel.area * thickness
                    materials[mat_name]['total_cost'] += layer.get_cost_for_length(panel.area)
                    materials[mat_name]['total_weight'] += layer.get_weight_for_length(panel.area)
                    materials[mat_name]['count'] += 1

        return materials

    def calculate_waste_factor(self, materials: Dict, waste_percentage: float = 10.0) -> Dict:
        """
        Add waste factor to material calculations.

        Args:
            materials: Material requirements dict
            waste_percentage: Percentage to add for waste/mistakes

        Returns:
            Updated materials dict with waste factored in
        """
        waste_factor = 1.0 + (waste_percentage / 100.0)

        for mat_name, data in materials.items():
            for key in ['total_length', 'total_area', 'total_volume', 'total_cost']:
                if key in data:
                    data[key] = data[key] * waste_factor
                    data[f'{key}_no_waste'] = data[key] / waste_factor

        return materials

    def generate_shopping_list(self, dome: Dome, waste_percentage: float = 10.0) -> Dict:
        """
        Generate a comprehensive shopping list for dome construction.

        Returns:
            Dict with all materials needed, quantities, and costs
        """
        strut_materials = self.calculate_strut_materials(dome)
        panel_materials = self.calculate_panel_materials(dome)

        # Apply waste factor
        strut_materials = self.calculate_waste_factor(strut_materials, waste_percentage)
        panel_materials = self.calculate_waste_factor(panel_materials, waste_percentage)

        return {
            'strut_materials': strut_materials,
            'panel_materials': panel_materials,
            'waste_percentage': waste_percentage,
            'total_material_cost': (
                sum(m['total_cost'] for m in strut_materials.values()) +
                sum(m['total_cost'] for m in panel_materials.values())
            )
        }

    def estimate_raw_resources(self, material_name: str, total_length: float,
                              stock_length: float = 96.0) -> Dict:
        """
        Estimate raw resource needs (e.g., how many boards to buy).

        Args:
            material_name: Name of material
            total_length: Total length needed
            stock_length: Standard length available (e.g., 96" for 8ft board)

        Returns:
            Dict with pieces needed and waste
        """
        pieces_needed = int(total_length / stock_length) + (1 if total_length % stock_length > 0 else 0)
        total_stock = pieces_needed * stock_length
        waste = total_stock - total_length
        waste_percentage = (waste / total_stock * 100.0) if total_stock > 0 else 0

        return {
            'material': material_name,
            'total_needed': total_length,
            'stock_length': stock_length,
            'pieces_to_buy': pieces_needed,
            'total_stock_length': total_stock,
            'waste_length': waste,
            'waste_percentage': waste_percentage
        }
