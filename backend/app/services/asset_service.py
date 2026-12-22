from sqlalchemy import asc, desc, func, or_
from sqlalchemy.orm import Session, selectinload

from app.models.entities import Asset, Collection, Material, Tag, Texture
from app.schemas.schemas import (
    AnalyticsSummary,
    AssetOut,
    AssetUpdate,
    CategoryBreakdown,
    CollectionOut,
    FormatBreakdown,
    TagOut,
)


def serialize_asset(asset: Asset) -> AssetOut:
    return AssetOut(
        id=asset.id,
        name=asset.name,
        description=asset.description,
        category=asset.category,
        format=asset.format,
        file_path=asset.file_path,
        thumbnail_url=asset.thumbnail_url,
        file_size_bytes=asset.file_size_bytes,
        vertices=asset.vertices,
        triangles=asset.triangles,
        dimensions=asset.dimensions,
        preview_preset=asset.preview_preset,
        is_favorite=asset.is_favorite,
        created_at=asset.created_at,
        updated_at=asset.updated_at,
        tags=[TagOut(id=t.id, name=t.name, color=t.color, asset_count=len(t.assets)) for t in asset.tags],
        collection_ids=[c.id for c in asset.collections],
    )


def get_or_create_tags(db: Session, tag_names: list[str]) -> list[Tag]:
    tags: list[Tag] = []
    for raw_name in tag_names:
        name = raw_name.strip()
        if not name:
            continue
        existing = db.query(Tag).filter(func.lower(Tag.name) == name.lower()).first()
        if existing:
            tags.append(existing)
        else:
            new_tag = Tag(name=name)
            db.add(new_tag)
            db.flush()
            tags.append(new_tag)
    return tags


def list_assets(
    db: Session,
    q: str | None = None,
    category: str | None = None,
    fmt: str | None = None,
    tag: str | None = None,
    collection_id: int | None = None,
    is_favorite: bool | None = None,
    sort: str = "newest",
    page: int = 1,
    page_size: int = 10,
) -> tuple[list[AssetOut], int]:
    query = db.query(Asset).options(selectinload(Asset.tags), selectinload(Asset.collections))

    if q:
        pattern = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Asset.name.ilike(pattern),
                Asset.description.ilike(pattern),
                Asset.category.ilike(pattern),
                Asset.format.ilike(pattern),
            )
        )
    if category:
        query = query.filter(func.lower(Asset.category) == category.strip().lower())
    if fmt:
        query = query.filter(func.lower(Asset.format) == fmt.strip().lower())
    if is_favorite is not None:
        query = query.filter(Asset.is_favorite == is_favorite)
    if tag:
        query = query.join(Asset.tags).filter(func.lower(Tag.name) == tag.strip().lower())
    if collection_id is not None:
        query = query.join(Asset.collections).filter(Collection.id == collection_id)

    total = query.distinct().count()

    sort_map = {
        "newest": desc(Asset.created_at),
        "oldest": asc(Asset.created_at),
        "name": asc(Asset.name),
        "size_desc": desc(Asset.file_size_bytes),
    }
    order_clause = sort_map.get(sort, desc(Asset.created_at))
    items = (
        query.distinct()
        .order_by(order_clause, desc(Asset.id))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return [serialize_asset(a) for a in items], total


def update_asset(db: Session, asset: Asset, payload: AssetUpdate) -> AssetOut:
    if payload.name is not None:
        asset.name = payload.name
    if payload.description is not None:
        asset.description = payload.description
    if payload.category is not None:
        asset.category = payload.category
    if payload.is_favorite is not None:
        asset.is_favorite = payload.is_favorite
    if payload.tags is not None:
        asset.tags = get_or_create_tags(db, payload.tags)
    db.commit()
    db.refresh(asset)
    return serialize_asset(asset)


def list_collections(db: Session) -> list[CollectionOut]:
    collections = db.query(Collection).options(selectinload(Collection.assets)).order_by(asc(Collection.id)).all()
    return [
        CollectionOut(
            id=c.id,
            name=c.name,
            description=c.description,
            accent_color=c.accent_color,
            asset_count=len(c.assets),
            created_at=c.created_at,
        )
        for c in collections
    ]


def get_analytics_summary(db: Session) -> AnalyticsSummary:
    total_assets = db.query(func.count(Asset.id)).scalar() or 0
    total_collections = db.query(func.count(Collection.id)).scalar() or 0
    total_size_bytes = db.query(func.coalesce(func.sum(Asset.file_size_bytes), 0)).scalar() or 0
    total_favorites = db.query(func.count(Asset.id)).filter(Asset.is_favorite.is_(True)).scalar() or 0
    total_materials = db.query(func.count(Material.id)).scalar() or 0
    total_textures = db.query(func.count(Texture.id)).scalar() or 0

    format_rows = (
        db.query(Asset.format, func.count(Asset.id), func.coalesce(func.sum(Asset.file_size_bytes), 0))
        .group_by(Asset.format)
        .order_by(desc(func.count(Asset.id)))
        .all()
    )
    formats = [
        FormatBreakdown(format=row[0], count=row[1], total_size_bytes=row[2]) for row in format_rows
    ]

    category_rows = (
        db.query(Asset.category, func.count(Asset.id))
        .group_by(Asset.category)
        .order_by(desc(func.count(Asset.id)))
        .all()
    )
    categories = [CategoryBreakdown(category=row[0], count=row[1]) for row in category_rows]

    return AnalyticsSummary(
        total_assets=total_assets,
        total_collections=total_collections,
        total_size_bytes=int(total_size_bytes),
        total_formats=len(formats),
        total_favorites=total_favorites,
        total_materials=total_materials,
        total_textures=total_textures,
        formats=formats,
        categories=categories,
    )
