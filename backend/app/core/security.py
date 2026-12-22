import re
from pathlib import Path

ALLOWED_EXTENSIONS = {".obj", ".fbx", ".gltf", ".glb", ".stl", ".ply"}
ALLOWED_TEXTURE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".tga", ".exr"}


def sanitize_filename(filename: str) -> str:
    """Strip directory components and unsafe characters from a filename."""
    base = Path(filename).name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return cleaned or "asset_file"


def validate_extension(filename: str, allowed: set[str] | None = None) -> str:
    """Validate and return lowercase file extension."""
    allowed_set = allowed or ALLOWED_EXTENSIONS
    ext = Path(filename).suffix.lower()
    if ext not in allowed_set:
        raise ValueError(f"Unsupported file format '{ext}'. Allowed: {', '.join(sorted(allowed_set))}")
    return ext


def safe_resolve_path(root: Path, relative_path: str) -> Path:
    """Resolve a path inside root and prevent directory traversal."""
    root_resolved = root.resolve()
    target = (root_resolved / relative_path).resolve()
    if target != root_resolved and root_resolved not in target.parents:
        raise PermissionError("Path traversal attempt detected")
    return target
