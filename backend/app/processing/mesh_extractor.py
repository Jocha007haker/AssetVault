from dataclasses import dataclass
from pathlib import Path
import trimesh


@dataclass
class MeshMetadata:
    vertices: int = 0
    triangles: int = 0
    dimensions: str = ""


def extract_mesh_metadata(file_path: Path) -> MeshMetadata:
    """Extract vertex count, triangle count, and bounding box dimensions using trimesh."""
    ext = file_path.suffix.lower()
    if ext not in {".obj", ".glb", ".gltf", ".stl", ".ply"}:
        return MeshMetadata()

    try:
        loaded = trimesh.load(file_path, force="mesh")
        if isinstance(loaded, trimesh.Scene):
            geometries = list(loaded.geometry.values())
            if not geometries:
                return MeshMetadata()
            mesh = trimesh.util.concatenate(geometries)
        else:
            mesh = loaded

        if not hasattr(mesh, "vertices") or not hasattr(mesh, "faces"):
            return MeshMetadata()

        vertices = int(len(mesh.vertices))
        triangles = int(len(mesh.faces))
        extents = mesh.extents if hasattr(mesh, "extents") and mesh.extents is not None else [0, 0, 0]
        dims = f"{extents[0]:.2f} x {extents[1]:.2f} x {extents[2]:.2f} m"
        return MeshMetadata(vertices=vertices, triangles=triangles, dimensions=dims)
    except Exception:
        return MeshMetadata()
