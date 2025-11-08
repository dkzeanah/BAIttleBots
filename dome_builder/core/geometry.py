"""
Geodesic geometry calculations for dome construction.

This module handles the mathematical calculations for generating geodesic domes
of various frequencies, including vertex positions, edge lengths, and face triangulation.
"""

import numpy as np
from typing import List, Tuple, Dict, Set
from dataclasses import dataclass
import math


@dataclass
class Vertex:
    """Represents a 3D vertex in the dome structure."""
    x: float
    y: float
    z: float
    index: int = -1

    def to_array(self) -> np.ndarray:
        """Convert to numpy array."""
        return np.array([self.x, self.y, self.z])

    def distance_to(self, other: 'Vertex') -> float:
        """Calculate Euclidean distance to another vertex."""
        return np.linalg.norm(self.to_array() - other.to_array())

    def normalize(self) -> 'Vertex':
        """Return normalized vertex (unit length from origin)."""
        arr = self.to_array()
        norm = np.linalg.norm(arr)
        if norm > 0:
            arr = arr / norm
        return Vertex(arr[0], arr[1], arr[2], self.index)

    def scale(self, factor: float) -> 'Vertex':
        """Scale vertex by a factor."""
        return Vertex(self.x * factor, self.y * factor, self.z * factor, self.index)

    def __hash__(self):
        # Hash based on rounded coordinates for floating point tolerance
        return hash((round(self.x, 6), round(self.y, 6), round(self.z, 6)))

    def __eq__(self, other):
        if not isinstance(other, Vertex):
            return False
        tolerance = 1e-6
        return (abs(self.x - other.x) < tolerance and
                abs(self.y - other.y) < tolerance and
                abs(self.z - other.z) < tolerance)


@dataclass
class Edge:
    """Represents an edge between two vertices."""
    v1: Vertex
    v2: Vertex
    length: float = 0.0
    strut_type: str = ""  # A, B, C, D, etc.

    def __post_init__(self):
        if self.length == 0.0:
            self.length = self.v1.distance_to(self.v2)

    def __hash__(self):
        # Edges are undirected, so hash should be same regardless of vertex order
        v1_hash = hash(self.v1)
        v2_hash = hash(self.v2)
        return hash(tuple(sorted([v1_hash, v2_hash])))

    def __eq__(self, other):
        if not isinstance(other, Edge):
            return False
        return ((self.v1 == other.v1 and self.v2 == other.v2) or
                (self.v1 == other.v2 and self.v2 == other.v1))


@dataclass
class Face:
    """Represents a triangular face in the dome."""
    v1: Vertex
    v2: Vertex
    v3: Vertex

    def edges(self) -> List[Edge]:
        """Get the three edges of this face."""
        return [
            Edge(self.v1, self.v2),
            Edge(self.v2, self.v3),
            Edge(self.v3, self.v1)
        ]

    def area(self) -> float:
        """Calculate the area of the triangular face."""
        # Using Heron's formula
        a = self.v1.distance_to(self.v2)
        b = self.v2.distance_to(self.v3)
        c = self.v3.distance_to(self.v1)
        s = (a + b + c) / 2  # semi-perimeter
        area_squared = s * (s - a) * (s - b) * (s - c)
        return math.sqrt(max(0, area_squared))

    def centroid(self) -> Vertex:
        """Calculate the centroid of the face."""
        x = (self.v1.x + self.v2.x + self.v3.x) / 3
        y = (self.v1.y + self.v2.y + self.v3.y) / 3
        z = (self.v1.z + self.v2.z + self.v3.z) / 3
        return Vertex(x, y, z)


class GeodesicCalculator:
    """
    Calculates geodesic dome geometry for various frequencies and configurations.

    Supports multiple subdivision methods and can generate domes of varying complexity.
    """

    def __init__(self, frequency: int = 2, radius: float = 1.0):
        """
        Initialize the geodesic calculator.

        Args:
            frequency: Subdivision frequency (1, 2, 3, 4, etc.)
            radius: Dome radius in desired units
        """
        self.frequency = frequency
        self.radius = radius
        self.vertices: List[Vertex] = []
        self.edges: List[Edge] = []
        self.faces: List[Face] = []
        self.strut_lengths: Dict[str, float] = {}

    def generate_icosahedron(self) -> Tuple[List[Vertex], List[Face]]:
        """
        Generate the base icosahedron (20 faces, 12 vertices).

        Returns:
            Tuple of (vertices, faces)
        """
        # Golden ratio
        phi = (1.0 + math.sqrt(5.0)) / 2.0

        # Icosahedron vertices (12 vertices)
        vertices = [
            Vertex(-1, phi, 0),
            Vertex(1, phi, 0),
            Vertex(-1, -phi, 0),
            Vertex(1, -phi, 0),

            Vertex(0, -1, phi),
            Vertex(0, 1, phi),
            Vertex(0, -1, -phi),
            Vertex(0, 1, -phi),

            Vertex(phi, 0, -1),
            Vertex(phi, 0, 1),
            Vertex(-phi, 0, -1),
            Vertex(-phi, 0, 1),
        ]

        # Normalize to unit sphere
        vertices = [v.normalize() for v in vertices]

        # Add indices
        for i, v in enumerate(vertices):
            v.index = i

        # Icosahedron faces (20 triangular faces)
        faces = [
            # 5 faces around point 0
            Face(vertices[0], vertices[11], vertices[5]),
            Face(vertices[0], vertices[5], vertices[1]),
            Face(vertices[0], vertices[1], vertices[7]),
            Face(vertices[0], vertices[7], vertices[10]),
            Face(vertices[0], vertices[10], vertices[11]),

            # 5 adjacent faces
            Face(vertices[1], vertices[5], vertices[9]),
            Face(vertices[5], vertices[11], vertices[4]),
            Face(vertices[11], vertices[10], vertices[2]),
            Face(vertices[10], vertices[7], vertices[6]),
            Face(vertices[7], vertices[1], vertices[8]),

            # 5 faces around point 3
            Face(vertices[3], vertices[9], vertices[4]),
            Face(vertices[3], vertices[4], vertices[2]),
            Face(vertices[3], vertices[2], vertices[6]),
            Face(vertices[3], vertices[6], vertices[8]),
            Face(vertices[3], vertices[8], vertices[9]),

            # 5 adjacent faces
            Face(vertices[4], vertices[9], vertices[5]),
            Face(vertices[2], vertices[4], vertices[11]),
            Face(vertices[6], vertices[2], vertices[10]),
            Face(vertices[8], vertices[6], vertices[7]),
            Face(vertices[9], vertices[8], vertices[1]),
        ]

        return vertices, faces

    def subdivide_face(self, face: Face, frequency: int) -> List[Face]:
        """
        Subdivide a triangular face into smaller faces based on frequency.

        Args:
            face: The face to subdivide
            frequency: Number of subdivisions per edge

        Returns:
            List of subdivided faces
        """
        if frequency == 1:
            return [face]

        # Create a grid of vertices on the face
        vertices_grid = []

        for i in range(frequency + 1):
            row = []
            for j in range(frequency + 1 - i):
                # Barycentric coordinates
                u = i / frequency
                v = j / frequency
                w = 1.0 - u - v

                # Interpolate position
                x = w * face.v1.x + u * face.v2.x + v * face.v3.x
                y = w * face.v1.y + u * face.v2.y + v * face.v3.y
                z = w * face.v1.z + u * face.v2.z + v * face.v3.z

                # Project onto sphere (normalize and scale by radius)
                vertex = Vertex(x, y, z).normalize()
                row.append(vertex)
            vertices_grid.append(row)

        # Create faces from the grid
        new_faces = []
        for i in range(frequency):
            for j in range(frequency - i):
                # Upward pointing triangle
                v1 = vertices_grid[i][j]
                v2 = vertices_grid[i + 1][j]
                v3 = vertices_grid[i][j + 1]
                new_faces.append(Face(v1, v2, v3))

                # Downward pointing triangle (if not at edge)
                if j < frequency - i - 1:
                    v1 = vertices_grid[i][j + 1]
                    v2 = vertices_grid[i + 1][j]
                    v3 = vertices_grid[i + 1][j + 1]
                    new_faces.append(Face(v1, v2, v3))

        return new_faces

    def generate_dome(self, hemisphere_only: bool = True) -> None:
        """
        Generate the complete dome structure.

        Args:
            hemisphere_only: If True, only generate upper hemisphere
        """
        # Generate base icosahedron
        base_vertices, base_faces = self.generate_icosahedron()

        # Subdivide all faces
        all_faces = []
        for face in base_faces:
            subdivided = self.subdivide_face(face, self.frequency)
            all_faces.extend(subdivided)

        # Filter to hemisphere if requested
        if hemisphere_only:
            all_faces = [f for f in all_faces if
                        (f.v1.z >= -0.01 or f.v2.z >= -0.01 or f.v3.z >= -0.01)]

        # Scale vertices to desired radius
        vertex_set = set()
        for face in all_faces:
            vertex_set.add(face.v1)
            vertex_set.add(face.v2)
            vertex_set.add(face.v3)

        # Create scaled vertices and assign indices
        self.vertices = []
        vertex_map = {}
        for i, v in enumerate(sorted(vertex_set, key=lambda x: (x.x, x.y, x.z))):
            scaled = v.scale(self.radius)
            scaled.index = i
            self.vertices.append(scaled)
            vertex_map[v] = scaled

        # Update faces with scaled vertices
        self.faces = []
        for face in all_faces:
            new_face = Face(
                vertex_map[face.v1],
                vertex_map[face.v2],
                vertex_map[face.v3]
            )
            self.faces.append(new_face)

        # Extract unique edges
        edge_set = set()
        for face in self.faces:
            for edge in face.edges():
                edge_set.add(edge)

        self.edges = list(edge_set)

        # Classify strut types by length
        self._classify_struts()

    def _classify_struts(self) -> None:
        """Classify struts into types (A, B, C, etc.) based on length."""
        # Group edges by length (with tolerance)
        length_groups = {}
        tolerance = 0.001

        for edge in self.edges:
            found_group = False
            for length in length_groups:
                if abs(edge.length - length) < tolerance:
                    length_groups[length].append(edge)
                    found_group = True
                    break
            if not found_group:
                length_groups[edge.length] = [edge]

        # Sort lengths and assign types
        sorted_lengths = sorted(length_groups.keys())
        type_labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']

        for i, length in enumerate(sorted_lengths):
            if i < len(type_labels):
                type_label = type_labels[i]
            else:
                type_label = f"TYPE_{i}"

            self.strut_lengths[type_label] = length
            for edge in length_groups[length]:
                edge.strut_type = type_label

    def get_strut_count_by_type(self) -> Dict[str, int]:
        """Get the count of struts needed for each type."""
        counts = {}
        for edge in self.edges:
            counts[edge.strut_type] = counts.get(edge.strut_type, 0) + 1
        return counts

    def get_total_surface_area(self) -> float:
        """Calculate total surface area of the dome."""
        return sum(face.area() for face in self.faces)

    def get_specs(self) -> Dict:
        """Get comprehensive dome specifications."""
        strut_counts = self.get_strut_count_by_type()

        return {
            'frequency': self.frequency,
            'radius': self.radius,
            'diameter': self.radius * 2,
            'circumference': 2 * math.pi * self.radius,
            'vertex_count': len(self.vertices),
            'edge_count': len(self.edges),
            'face_count': len(self.faces),
            'surface_area': self.get_total_surface_area(),
            'strut_types': self.strut_lengths,
            'strut_counts': strut_counts,
        }

    @staticmethod
    def radius_from_diameter(diameter: float) -> float:
        """Convert diameter to radius."""
        return diameter / 2.0

    @staticmethod
    def radius_from_circumference(circumference: float) -> float:
        """Convert circumference to radius."""
        return circumference / (2 * math.pi)
