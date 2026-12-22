from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session, selectinload

from app.db.database import get_db
from app.models.entities import Asset, Collection, Material, Tag, Texture
from app.processing.mesh_extractor import extract_mesh_metadata
from app.schemas.schemas import (
    AnalyticsSummary,
    AssetCreate,
    AssetListResponse,
    AssetOut,
    AssetUpdate,
    CollectionCreate,
    CollectionOut,
    MaterialCreate,
    MaterialOut,
    TagCreate,
    TagOut,
    TextureCreate,
    TextureOut,
)
from app.services import asset_service
from app.storage.local_storage import storage_manager

router = APIRouter(prefix="/api/v1")


@router.get("/assets", response_model=AssetListResponse)
def list_assets(
    q: str | None = None,
    category: str | None = None,
    format: str | None = None,
    tag: str | None = None,
    collection_id: int | None = None,
    is_favorite: bool | None = None,
    sort: str = Query(default="newest"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    items, total = asset_service.list_assets(
        db=db,
        q=q,
        category=category,
        fmt=format,
        tag=tag,
        collection_id=collection_id,
        is_favorite=is_favorite,
        sort=sort,
        page=page,
        page_size=page_size,
    )
    return AssetListResponse(items=items, total=total, page=page, page_size=page_size)


@router.post("/assets", response_model=AssetOut, status_code=status.HTTP_201_CREATED)
def create_asset(payload: AssetCreate, db: Session = Depends(get_db)):
    tags = asset_service.get_or_create_tags(db, payload.tags)
    asset = Asset(
        name=payload.name,
        description=payload.description,
        category=payload.category,
        format=payload.format.upper(),
        file_size_bytes=payload.file_size_bytes,
        vertices=payload.vertices,
        triangles=payload.triangles,
        dimensions=payload.dimensions,
        preview_preset=payload.preview_preset,
        is_favorite=payload.is_favorite,
        tags=tags,
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset_service.serialize_asset(asset)


@router.post("/assets/upload", response_model=AssetOut, status_code=status.HTTP_201_CREATED)
async def upload_asset(
    file: UploadFile = File(...),
    name: str = Form(...),
    description: str = Form(""),
    category: str = Form("Model"),
    tags: str = Form(""),
    db: Session = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename")

    content = await file.read()
    try:
        rel_path, size_bytes = storage_manager.save_asset_bytes(file.filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    resolved_path = storage_manager.resolve_asset_path(rel_path)
    mesh_meta = extract_mesh_metadata(resolved_path)
    fmt = resolved_path.suffix.lstrip(".").upper()
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []

    asset = Asset(
        name=name.strip(),
        description=description.strip(),
        category=category.strip() or "Model",
        format=fmt,
        file_path=rel_path,
        file_size_bytes=size_bytes,
        vertices=mesh_meta.vertices,
        triangles=mesh_meta.triangles,
        dimensions=mesh_meta.dimensions,
        preview_preset="cube",
        tags=asset_service.get_or_create_tags(db, tag_list),
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset_service.serialize_asset(asset)


@router.get("/assets/{asset_id}", response_model=AssetOut)
def get_asset(asset_id: int, db: Session = Depends(get_db)):
    asset = (
        db.query(Asset)
        .options(selectinload(Asset.tags), selectinload(Asset.collections))
        .filter(Asset.id == asset_id)
        .first()
    )
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset_service.serialize_asset(asset)


@router.patch("/assets/{asset_id}", response_model=AssetOut)
def update_asset(asset_id: int, payload: AssetUpdate, db: Session = Depends(get_db)):
    asset = (
        db.query(Asset)
        .options(selectinload(Asset.tags), selectinload(Asset.collections))
        .filter(Asset.id == asset_id)
        .first()
    )
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset_service.update_asset(db, asset, payload)


@router.post("/assets/{asset_id}/favorite", response_model=AssetOut)
def toggle_favorite(asset_id: int, db: Session = Depends(get_db)):
    asset = (
        db.query(Asset)
        .options(selectinload(Asset.tags), selectinload(Asset.collections))
        .filter(Asset.id == asset_id)
        .first()
    )
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    asset.is_favorite = not asset.is_favorite
    db.commit()
    db.refresh(asset)
    return asset_service.serialize_asset(asset)


@router.delete("/assets/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset(asset_id: int, db: Session = Depends(get_db)):
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    if asset.file_path and "demo_sample_mesh" not in asset.file_path:
        storage_manager.delete_asset_file(asset.file_path)
    db.delete(asset)
    db.commit()


@router.get("/assets/{asset_id}/download")
def download_asset(asset_id: int, db: Session = Depends(get_db)):
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset or not asset.file_path:
        raise HTTPException(status_code=404, detail="Asset file not found")
    try:
        file_path = storage_manager.resolve_asset_path(asset.file_path)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Stored file missing on disk")
    download_name = f"{asset.name.replace(' ', '_')}{file_path.suffix}"
    return FileResponse(path=file_path, filename=download_name, media_type="application/octet-stream")


@router.get("/collections", response_model=list[CollectionOut])
def list_collections(db: Session = Depends(get_db)):
    return asset_service.list_collections(db)


@router.post("/collections", response_model=CollectionOut, status_code=status.HTTP_201_CREATED)
def create_collection(payload: CollectionCreate, db: Session = Depends(get_db)):
    collection = Collection(
        name=payload.name.strip(),
        description=payload.description.strip(),
        accent_color=payload.accent_color,
    )
    db.add(collection)
    db.commit()
    db.refresh(collection)
    return CollectionOut(
        id=collection.id,
        name=collection.name,
        description=collection.description,
        accent_color=collection.accent_color,
        asset_count=0,
        created_at=collection.created_at,
    )


@router.delete("/collections/{collection_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_collection(collection_id: int, db: Session = Depends(get_db)):
    collection = db.query(Collection).filter(Collection.id == collection_id).first()
    if not collection:
        raise HTTPException(status_code=404, detail="Collection not found")
    db.delete(collection)
    db.commit()


@router.post("/collections/{collection_id}/assets/{asset_id}", response_model=AssetOut)
def add_asset_to_collection(collection_id: int, asset_id: int, db: Session = Depends(get_db)):
    collection = db.query(Collection).filter(Collection.id == collection_id).first()
    asset = (
        db.query(Asset)
        .options(selectinload(Asset.tags), selectinload(Asset.collections))
        .filter(Asset.id == asset_id)
        .first()
    )
    if not collection or not asset:
        raise HTTPException(status_code=404, detail="Collection or asset not found")
    if collection not in asset.collections:
        asset.collections.append(collection)
        db.commit()
        db.refresh(asset)
    return asset_service.serialize_asset(asset)


@router.get("/tags", response_model=list[TagOut])
def list_tags(db: Session = Depends(get_db)):
    tags = db.query(Tag).options(selectinload(Tag.assets)).order_by(Tag.name).all()
    return [TagOut(id=t.id, name=t.name, color=t.color, asset_count=len(t.assets)) for t in tags]


@router.post("/tags", response_model=TagOut, status_code=status.HTTP_201_CREATED)
def create_tag(payload: TagCreate, db: Session = Depends(get_db)):
    tag = Tag(name=payload.name.strip(), color=payload.color)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return TagOut(id=tag.id, name=tag.name, color=tag.color, asset_count=0)


@router.delete("/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(tag_id: int, db: Session = Depends(get_db)):
    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    db.delete(tag)
    db.commit()


@router.get("/materials", response_model=list[MaterialOut])
def list_materials(db: Session = Depends(get_db)):
    return db.query(Material).order_by(Material.id.desc()).all()


@router.post("/materials", response_model=MaterialOut, status_code=status.HTTP_201_CREATED)
def create_material(payload: MaterialCreate, db: Session = Depends(get_db)):
    mat = Material(**payload.model_dump())
    db.add(mat)
    db.commit()
    db.refresh(mat)
    return mat


@router.delete("/materials/{material_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_material(material_id: int, db: Session = Depends(get_db)):
    mat = db.query(Material).filter(Material.id == material_id).first()
    if not mat:
        raise HTTPException(status_code=404, detail="Material not found")
    db.delete(mat)
    db.commit()


@router.get("/textures", response_model=list[TextureOut])
def list_textures(db: Session = Depends(get_db)):
    return db.query(Texture).order_by(Texture.id.desc()).all()


@router.post("/textures", response_model=TextureOut, status_code=status.HTTP_201_CREATED)
def create_texture(payload: TextureCreate, db: Session = Depends(get_db)):
    tex = Texture(**payload.model_dump())
    db.add(tex)
    db.commit()
    db.refresh(tex)
    return tex


@router.delete("/textures/{texture_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_texture(texture_id: int, db: Session = Depends(get_db)):
    tex = db.query(Texture).filter(Texture.id == texture_id).first()
    if not tex:
        raise HTTPException(status_code=404, detail="Texture not found")
    db.delete(tex)
    db.commit()


@router.get("/analytics/summary", response_model=AnalyticsSummary)
def analytics_summary(db: Session = Depends(get_db)):
    return asset_service.get_analytics_summary(db)
