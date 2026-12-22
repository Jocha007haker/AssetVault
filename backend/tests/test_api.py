from pathlib import Path
from app.core.security import safe_resolve_path, sanitize_filename, validate_extension
from app.db.seed import SAMPLE_OBJ


def test_health_check(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_security_helpers(tmp_path: Path):
    assert sanitize_filename("../../evil<script>.glb") == "evil_script_.glb"
    assert validate_extension("model.GLB") == ".glb"
    resolved = safe_resolve_path(tmp_path, "assets/model.glb")
    assert str(resolved).startswith(str(tmp_path.resolve()))


def test_asset_crud_and_upload(client):
    # Upload valid OBJ
    files = {"file": ("cube_test.obj", SAMPLE_OBJ.encode("utf-8"), "text/plain")}
    data = {"name": "Test Cube", "description": "Unit test cube", "category": "Prop", "tags": "Test,Low-Poly"}
    upload_res = client.post("/api/v1/assets/upload", files=files, data=data)
    assert upload_res.status_code == 201
    created = upload_res.json()
    assert created["name"] == "Test Cube"
    assert created["format"] == "OBJ"
    assert created["vertices"] == 8
    assert created["triangles"] == 12
    assert len(created["tags"]) == 2

    asset_id = created["id"]

    # List & filter
    list_res = client.get("/api/v1/assets", params={"q": "Test Cube"})
    assert list_res.status_code == 200
    assert list_res.json()["total"] == 1

    # Toggle favorite
    fav_res = client.post(f"/api/v1/assets/{asset_id}/favorite")
    assert fav_res.status_code == 200
    assert fav_res.json()["is_favorite"] is True

    # Download
    dl_res = client.get(f"/api/v1/assets/{asset_id}/download")
    assert dl_res.status_code == 200
    assert b"v -0.6" in dl_res.content

    # Delete
    del_res = client.delete(f"/api/v1/assets/{asset_id}")
    assert del_res.status_code == 204


def test_reject_unsupported_format(client):
    files = {"file": ("script.exe", b"MZ", "application/octet-stream")}
    data = {"name": "Bad File", "category": "Model"}
    res = client.post("/api/v1/assets/upload", files=files, data=data)
    assert res.status_code == 400


def test_collections_materials_textures_and_analytics(client):
    # Create collection
    col_res = client.post(
        "/api/v1/collections",
        json={"name": "Sci-Fi Pack", "description": "Futuristic assets", "accent_color": "#8b5cf6"},
    )
    assert col_res.status_code == 201
    col_id = col_res.json()["id"]

    # Create asset
    asset_res = client.post(
        "/api/v1/assets",
        json={"name": "Laser Rifle", "category": "Model", "format": "GLB", "file_size_bytes": 1024},
    )
    assert asset_res.status_code == 201
    asset_id = asset_res.json()["id"]

    # Assign asset to collection
    assign_res = client.post(f"/api/v1/collections/{col_id}/assets/{asset_id}")
    assert assign_res.status_code == 200
    assert col_id in assign_res.json()["collection_ids"]

    # Material & texture
    mat_res = client.post(
        "/api/v1/materials",
        json={"name": "Carbon Fiber", "shader_type": "PBR", "roughness": 0.35, "metallic": 0.2},
    )
    assert mat_res.status_code == 201

    tex_res = client.post(
        "/api/v1/textures",
        json={"name": "Carbon_Normal", "map_type": "Normal", "resolution": "2048x2048", "format": "PNG"},
    )
    assert tex_res.status_code == 201

    # Analytics
    ana_res = client.get("/api/v1/analytics/summary")
    assert ana_res.status_code == 200
    summary = ana_res.json()
    assert summary["total_assets"] >= 1
    assert summary["total_collections"] >= 1
    assert summary["total_materials"] >= 1
    assert summary["total_textures"] >= 1
