import uuid
from pathlib import Path

from app.core.config import settings
from app.core.security import safe_resolve_path, sanitize_filename, validate_extension


class LocalStorageManager:
    def __init__(self, root: str | None = None):
        self.root = Path(root or settings.storage_root).resolve()
        self.assets_dir = self.root / "assets"
        self.thumbnails_dir = self.root / "thumbnails"
        self.materials_dir = self.root / "materials"
        self.textures_dir = self.root / "textures"
        self.ensure_directories()

    def ensure_directories(self) -> None:
        for directory in (self.assets_dir, self.thumbnails_dir, self.materials_dir, self.textures_dir):
            directory.mkdir(parents=True, exist_ok=True)

    def save_asset_bytes(self, filename: str, content: bytes) -> tuple[str, int]:
        if len(content) > settings.max_upload_bytes:
            raise ValueError(f"File exceeds max upload limit of {settings.max_upload_size_mb} MB")

        ext = validate_extension(filename)
        safe_name = sanitize_filename(filename)
        unique_name = f"{uuid.uuid4().hex[:12]}_{safe_name}"
        relative_path = f"assets/{unique_name}"
        target_path = safe_resolve_path(self.root, relative_path)
        target_path.write_bytes(content)
        return relative_path, len(content)

    def resolve_asset_path(self, relative_path: str) -> Path:
        return safe_resolve_path(self.root, relative_path)

    def delete_asset_file(self, relative_path: str) -> None:
        if not relative_path:
            return
        try:
            target = safe_resolve_path(self.root, relative_path)
            if target.exists() and target.is_file():
                target.unlink()
        except PermissionError:
            pass


storage_manager = LocalStorageManager()
