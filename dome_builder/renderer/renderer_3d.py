"""
3D visualization and rendering for geodesic domes.

This module provides tools to visualize domes, frames, and components
using matplotlib for 3D plotting.
"""

import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Line3DCollection, Poly3DCollection
import numpy as np
from typing import Optional, List, Tuple, Dict
from dome_builder.core.geometry import GeodesicCalculator, Vertex, Edge, Face
from dome_builder.core.components import Dome, Frame, Strut
from dome_builder.renderer.colors import MaterialColors


class DomeRenderer:
    """
    3D renderer for geodesic domes.

    Provides various visualization modes:
    - Wireframe (skeleton only)
    - Solid (with panels)
    - Color-coded by strut type
    - Color-coded by material
    - Selective display (specific frames, struts)
    """

    def __init__(self, figsize: Tuple[int, int] = (12, 10)):
        """
        Initialize the renderer.

        Args:
            figsize: Figure size (width, height) in inches
        """
        self.figsize = figsize
        self.fig: Optional[plt.Figure] = None
        self.ax: Optional[Axes3D] = None

    def setup_plot(self, title: str = "Geodesic Dome") -> Tuple[plt.Figure, Axes3D]:
        """
        Set up the 3D plot.

        Args:
            title: Plot title

        Returns:
            Figure and Axes3D objects
        """
        self.fig = plt.figure(figsize=self.figsize)
        self.ax = self.fig.add_subplot(111, projection='3d')
        self.ax.set_title(title, fontsize=16, fontweight='bold')
        self.ax.set_xlabel('X')
        self.ax.set_ylabel('Y')
        self.ax.set_zlabel('Z')

        # Equal aspect ratio
        self.ax.set_box_aspect([1, 1, 1])

        return self.fig, self.ax

    def render_geodesic_calculator(self, calc: GeodesicCalculator,
                                   mode: str = 'wireframe',
                                   color_by: str = 'strut_type',
                                   show_vertices: bool = True,
                                   show_labels: bool = False) -> None:
        """
        Render a GeodesicCalculator's geometry.

        Args:
            calc: GeodesicCalculator instance
            mode: 'wireframe' or 'solid'
            color_by: 'strut_type', 'uniform', or 'material'
            show_vertices: Whether to show vertex points
            show_labels: Whether to show strut type labels
        """
        self.setup_plot(f"Geodesic Dome (Frequency {calc.frequency}, Radius {calc.radius}\")")

        # Render edges (struts)
        if mode == 'wireframe' or mode == 'solid':
            self._render_edges(calc.edges, color_by, show_labels)

        # Render vertices
        if show_vertices:
            self._render_vertices(calc.vertices)

        # Render faces (panels) if solid mode
        if mode == 'solid':
            self._render_faces(calc.faces, alpha=0.3)

        # Set equal scaling
        self._set_equal_aspect(calc.vertices)

        plt.tight_layout()

    def render_dome(self, dome: Dome,
                   mode: str = 'wireframe',
                   color_by: str = 'material',
                   show_vertices: bool = False,
                   highlight_frames: List[str] = None) -> None:
        """
        Render a complete Dome object with all its components.

        Args:
            dome: Dome instance
            mode: 'wireframe' or 'solid'
            color_by: 'material', 'strut_type', or 'uniform'
            show_vertices: Whether to show vertex points
            highlight_frames: List of frame IDs to highlight
        """
        self.setup_plot(f"{dome.name} - Freq {dome.frequency}, R={dome.radius}\"")

        highlight_frames = highlight_frames or []

        # Collect all edges and faces from frames
        all_edges = []
        all_faces = []
        all_vertices = set()

        for frame in dome.frames:
            is_highlighted = frame.id in highlight_frames

            for strut in frame.struts:
                if strut.edge:
                    all_edges.append((strut, is_highlighted))
                    all_vertices.add(strut.edge.v1)
                    all_vertices.add(strut.edge.v2)

            if frame.face:
                all_faces.append((frame.face, is_highlighted))

        # Render edges
        self._render_struts(all_edges, color_by)

        # Render vertices
        if show_vertices:
            self._render_vertices(list(all_vertices))

        # Render faces if solid mode
        if mode == 'solid':
            for face, highlighted in all_faces:
                alpha = 0.5 if highlighted else 0.2
                self._render_faces([face], alpha=alpha)

        # Set equal scaling
        self._set_equal_aspect(list(all_vertices))

        # Add legend
        self._add_legend(dome, color_by)

        plt.tight_layout()

    def _render_vertices(self, vertices: List[Vertex], color: str = 'red', size: int = 20):
        """Render vertices as points."""
        xs = [v.x for v in vertices]
        ys = [v.y for v in vertices]
        zs = [v.z for v in vertices]

        self.ax.scatter(xs, ys, zs, c=color, marker='o', s=size, alpha=0.6)

    def _render_edges(self, edges: List[Edge], color_by: str = 'strut_type',
                     show_labels: bool = False):
        """Render edges as lines."""
        segments = []
        colors = []

        for edge in edges:
            segment = [
                [edge.v1.x, edge.v1.y, edge.v1.z],
                [edge.v2.x, edge.v2.y, edge.v2.z]
            ]
            segments.append(segment)

            # Determine color
            if color_by == 'strut_type':
                rgb = MaterialColors.get_strut_type_color(edge.strut_type)
                color = MaterialColors.rgb_to_normalized(rgb)
            else:
                color = (0.2, 0.2, 0.2)  # Dark gray

            colors.append(color)

            # Add label if requested
            if show_labels:
                mid_x = (edge.v1.x + edge.v2.x) / 2
                mid_y = (edge.v1.y + edge.v2.y) / 2
                mid_z = (edge.v1.z + edge.v2.z) / 2
                self.ax.text(mid_x, mid_y, mid_z, edge.strut_type, fontsize=8)

        # Create line collection
        lc = Line3DCollection(segments, colors=colors, linewidths=2)
        self.ax.add_collection3d(lc)

    def _render_struts(self, struts_with_highlight: List[Tuple[Strut, bool]],
                      color_by: str = 'material'):
        """Render struts with material-based coloring."""
        segments = []
        colors = []

        for strut, is_highlighted in struts_with_highlight:
            if not strut.edge:
                continue

            segment = [
                [strut.edge.v1.x, strut.edge.v1.y, strut.edge.v1.z],
                [strut.edge.v2.x, strut.edge.v2.y, strut.edge.v2.z]
            ]
            segments.append(segment)

            # Determine color
            if color_by == 'material' and strut.material:
                if len(strut.material.color) == 4:  # RGBA
                    color = MaterialColors.rgba_to_normalized(strut.material.color)[:3]
                else:  # RGB
                    color = MaterialColors.rgb_to_normalized(strut.material.color)
            elif color_by == 'strut_type':
                rgb = MaterialColors.get_strut_type_color(strut.strut_type)
                color = MaterialColors.rgb_to_normalized(rgb)
            else:
                color = (0.3, 0.3, 0.3)

            # Highlight if needed
            if is_highlighted:
                color = (1.0, 0.0, 0.0)  # Red for highlighted

            colors.append(color)

        # Create line collection
        lc = Line3DCollection(segments, colors=colors, linewidths=2.5)
        self.ax.add_collection3d(lc)

    def _render_faces(self, faces: List[Face], alpha: float = 0.3):
        """Render faces as semi-transparent polygons."""
        polygons = []
        colors = []

        for face in faces:
            polygon = [
                [face.v1.x, face.v1.y, face.v1.z],
                [face.v2.x, face.v2.y, face.v2.z],
                [face.v3.x, face.v3.y, face.v3.z]
            ]
            polygons.append(polygon)
            colors.append((0.7, 0.7, 0.9, alpha))  # Light blue with transparency

        # Create polygon collection
        pc = Poly3DCollection(polygons, facecolors=colors, edgecolors='none')
        self.ax.add_collection3d(pc)

    def _set_equal_aspect(self, vertices: List[Vertex]):
        """Set equal aspect ratio for all axes."""
        if not vertices:
            return

        xs = [v.x for v in vertices]
        ys = [v.y for v in vertices]
        zs = [v.z for v in vertices]

        max_range = max(
            max(xs) - min(xs),
            max(ys) - min(ys),
            max(zs) - min(zs)
        ) / 2.0

        mid_x = (max(xs) + min(xs)) / 2.0
        mid_y = (max(ys) + min(ys)) / 2.0
        mid_z = (max(zs) + min(zs)) / 2.0

        self.ax.set_xlim(mid_x - max_range, mid_x + max_range)
        self.ax.set_ylim(mid_y - max_range, mid_y + max_range)
        self.ax.set_zlim(mid_z - max_range, mid_z + max_range)

    def _add_legend(self, dome: Dome, color_by: str):
        """Add legend to the plot."""
        if color_by == 'strut_type':
            # Create legend for strut types
            legend_elements = []
            for strut_type, count in sorted(dome.total_struts_by_type.items()):
                rgb = MaterialColors.get_strut_type_color(strut_type)
                color = MaterialColors.rgb_to_normalized(rgb)
                from matplotlib.lines import Line2D
                legend_elements.append(
                    Line2D([0], [0], color=color, lw=4, label=f'Type {strut_type} ({count})')
                )
            self.ax.legend(handles=legend_elements, loc='upper right')

    def add_info_text(self, dome: Dome):
        """Add informational text to the plot."""
        info_text = (
            f"Vertices: {len(dome.frames) * 3}\n"
            f"Frames: {len(dome.frames)}\n"
            f"Surface Area: {dome.total_surface_area:.2f} sq.in\n"
            f"Total Cost: ${dome.total_cost:.2f}\n"
            f"Est. Time: {dome.total_construction_time:.1f} hrs"
        )

        self.fig.text(0.02, 0.98, info_text, transform=self.fig.transFigure,
                     fontsize=10, verticalalignment='top',
                     bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    def save_figure(self, filename: str, dpi: int = 300):
        """
        Save the figure to file.

        Args:
            filename: Output filename
            dpi: Resolution in dots per inch
        """
        if self.fig:
            self.fig.savefig(filename, dpi=dpi, bbox_inches='tight')
            print(f"Figure saved to {filename}")

    def show(self):
        """Display the plot."""
        if self.fig:
            plt.show()

    def close(self):
        """Close the figure."""
        if self.fig:
            plt.close(self.fig)
            self.fig = None
            self.ax = None

    def render_strut_length_comparison(self, calc: GeodesicCalculator):
        """
        Create a bar chart comparing strut lengths and quantities.

        Args:
            calc: GeodesicCalculator instance
        """
        strut_counts = calc.get_strut_count_by_type()

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # Length comparison
        types = sorted(calc.strut_lengths.keys())
        lengths = [calc.strut_lengths[t] for t in types]
        colors_list = [MaterialColors.rgb_to_normalized(MaterialColors.get_strut_type_color(t))
                      for t in types]

        ax1.bar(types, lengths, color=colors_list)
        ax1.set_xlabel('Strut Type')
        ax1.set_ylabel('Length (inches)')
        ax1.set_title('Strut Lengths by Type')
        ax1.grid(axis='y', alpha=0.3)

        # Quantity comparison
        counts = [strut_counts[t] for t in types]
        ax2.bar(types, counts, color=colors_list)
        ax2.set_xlabel('Strut Type')
        ax2.set_ylabel('Quantity')
        ax2.set_title('Strut Quantities by Type')
        ax2.grid(axis='y', alpha=0.3)

        # Add value labels on bars
        for ax in [ax1, ax2]:
            for i, (t, v) in enumerate(zip(types, ax.containers[0])):
                height = v.get_height()
                ax.text(v.get_x() + v.get_width()/2., height,
                       f'{height:.2f}',
                       ha='center', va='bottom')

        plt.tight_layout()
        return fig

    def render_cost_breakdown(self, dome: Dome):
        """
        Create a pie chart of cost breakdown.

        Args:
            dome: Dome instance
        """
        fig, ax = plt.subplots(figsize=(10, 8))

        costs = {
            'Materials': dome.total_material_cost,
            'Labor': dome.total_labor_cost,
            'Foundation': dome.foundation_cost,
            'Hardware': dome.total_hardware_cost
        }

        # Filter out zero costs
        costs = {k: v for k, v in costs.items() if v > 0}

        if costs:
            labels = list(costs.keys())
            sizes = list(costs.values())
            colors_list = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99']

            ax.pie(sizes, labels=labels, colors=colors_list, autopct='%1.1f%%',
                  startangle=90)
            ax.set_title(f'Cost Breakdown - Total: ${sum(sizes):.2f}', fontsize=14, fontweight='bold')

        plt.tight_layout()
        return fig
