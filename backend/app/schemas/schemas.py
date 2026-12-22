from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class TagBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    color: str = "#3b82f6"


class TagCreate(TagBase):
    pass


class TagOut(TagBase):
    id: int
    asset_count: int = 0
    model_config = ConfigDict(from_attributes=True)


class CollectionBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=140)
    description: str = ""
    accent_color: str = "#3b82f6"


class CollectionCreate(CollectionBase):
    pass


class CollectionOut(CollectionBase):
    id: int
    asset_count: int = 0
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class AssetBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=180)
    description: str = ""
    category: str = "Model"
    format: str = "GLB"
    file_size_bytes: int = 0
    vertices: int = 0
    triangles: int = 0
    dimensions: str = ""
    preview_preset: str = "cube"
    is_favorite: bool = False


class AssetCreate(AssetBase):
    tags: list[str] = []


class AssetUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    category: str | None = None
    is_favorite: bool | None = None
    tags: list[str] | None = None


class AssetOut(AssetBase):
    id: int
    file_path: str
    thumbnail_url: str
    created_at: datetime
    updated_at: datetime
    tags: list[TagOut] = []
    collection_ids: list[int] = []
    model_config = ConfigDict(from_attributes=True)


class AssetListResponse(BaseModel):
    items: list[AssetOut]
    total: int
    page: int
    page_size: int


class MaterialBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=140)
    shader_type: str = "PBR Metallic"
    base_color: str = "#64748b"
    roughness: float = Field(default=0.5, ge=0.0, le=1.0)
    metallic: float = Field(default=0.0, ge=0.0, le=1.0)
    description: str = ""


class MaterialCreate(MaterialBase):
    pass


class MaterialOut(MaterialBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class TextureBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=140)
    map_type: str = "Albedo"
    resolution: str = "2048x2048"
    format: str = "PNG"
    file_size_bytes: int = 0
    preview_color: str = "#1e293b"


class TextureCreate(TextureBase):
    pass


class TextureOut(TextureBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class FormatBreakdown(BaseModel):
    format: str
    count: int
    total_size_bytes: int


class CategoryBreakdown(BaseModel):
    category: str
    count: int


class AnalyticsSummary(BaseModel):
    total_assets: int
    total_collections: int
    total_size_bytes: int
    total_formats: int
    total_favorites: int
    total_materials: int
    total_textures: int
    formats: list[FormatBreakdown]
    categories: list[CategoryBreakdown]
