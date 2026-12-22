from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


asset_tags = Table(
    "asset_tags",
    Base.metadata,
    Column("asset_id", Integer, ForeignKey("assets.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)

collection_assets = Table(
    "collection_assets",
    Base.metadata,
    Column("collection_id", Integer, ForeignKey("collections.id", ondelete="CASCADE"), primary_key=True),
    Column("asset_id", Integer, ForeignKey("assets.id", ondelete="CASCADE"), primary_key=True),
)


class Asset(Base):
    __tablename__ = "assets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    category: Mapped[str] = mapped_column(String(80), default="Model", nullable=False, index=True)
    format: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    file_path: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    thumbnail_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    vertices: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    triangles: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    dimensions: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    preview_preset: Mapped[str] = mapped_column(String(60), default="cube", nullable=False)
    is_favorite: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    tags: Mapped[list["Tag"]] = relationship("Tag", secondary=asset_tags, back_populates="assets")
    collections: Mapped[list["Collection"]] = relationship(
        "Collection", secondary=collection_assets, back_populates="assets"
    )


class Collection(Base):
    __tablename__ = "collections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(140), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    accent_color: Mapped[str] = mapped_column(String(20), default="#3b82f6", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    assets: Mapped[list["Asset"]] = relationship(
        "Asset", secondary=collection_assets, back_populates="collections"
    )


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    color: Mapped[str] = mapped_column(String(20), default="#3b82f6", nullable=False)

    assets: Mapped[list["Asset"]] = relationship("Asset", secondary=asset_tags, back_populates="tags")


class Material(Base):
    __tablename__ = "materials"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    shader_type: Mapped[str] = mapped_column(String(80), default="PBR Metallic", nullable=False)
    base_color: Mapped[str] = mapped_column(String(20), default="#64748b", nullable=False)
    roughness: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    metallic: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Texture(Base):
    __tablename__ = "textures"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    map_type: Mapped[str] = mapped_column(String(60), default="Albedo", nullable=False)
    resolution: Mapped[str] = mapped_column(String(40), default="2048x2048", nullable=False)
    format: Mapped[str] = mapped_column(String(20), default="PNG", nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    preview_color: Mapped[str] = mapped_column(String(20), default="#1e293b", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
