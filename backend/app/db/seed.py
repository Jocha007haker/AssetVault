from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.models.entities import Asset, Collection, Material, Tag, Texture
from app.storage.local_storage import storage_manager


SAMPLE_OBJ = """# AssetVault Procedural Sample Mesh
v -0.6 -0.6  0.6
v  0.6 -0.6  0.6
v  0.6  0.6  0.6
v -0.6  0.6  0.6
v -0.6 -0.6 -0.6
v  0.6 -0.6 -0.6
v  0.6  0.6 -0.6
v -0.6  0.6 -0.6
f 1 2 3
f 1 3 4
f 2 6 7
f 2 7 3
f 6 5 8
f 6 8 7
f 5 1 4
f 5 4 8
f 4 3 7
f 4 7 8
f 5 6 2
f 5 2 1
"""


def _ensure_sample_obj(filename: str) -> str:
    rel = f"assets/{filename}"
    target = storage_manager.resolve_asset_path(rel)
    if not target.exists():
        target.write_text(SAMPLE_OBJ, encoding="utf-8")
    return rel


def seed_demo_data(db: Session) -> None:
    if db.query(Asset).count() > 0:
        return

    now = datetime.now(timezone.utc)

    tags = {
        "Sci-Fi": Tag(name="Sci-Fi", color="#8b5cf6"),
        "Military": Tag(name="Military", color="#3b82f6"),
        "PBR": Tag(name="PBR", color="#10b981"),
        "Low-Poly": Tag(name="Low-Poly", color="#f59e0b"),
        "Game-Ready": Tag(name="Game-Ready", color="#06b6d4"),
        "Foliage": Tag(name="Foliage", color="#22c55e"),
        "Architecture": Tag(name="Architecture", color="#ec4899"),
    }
    db.add_all(tags.values())
    db.flush()

    collections = [
        Collection(
            name="Combat & Tactical",
            description="Military gear, helmets, and tactical equipment.",
            accent_color="#3b82f6",
        ),
        Collection(
            name="Sci-Fi Hangar",
            description="Spaceships, tech crates, and futuristic props.",
            accent_color="#8b5cf6",
        ),
        Collection(
            name="Natural Environments",
            description="Trees, rocks, ruins, and outdoor scenery.",
            accent_color="#10b981",
        ),
        Collection(
            name="Interior Props",
            description="Lanterns, crates, and indoor decorative assets.",
            accent_color="#f59e0b",
        ),
    ]
    db.add_all(collections)
    db.flush()

    sample_file = _ensure_sample_obj("demo_sample_mesh.obj")

    demo_assets = [
        Asset(
            name="Tactical Helmet",
            description="High-quality tactical helmet for modern warfare scenarios.",
            category="Model",
            format="GLB",
            file_path=sample_file,
            file_size_bytes=2_516_582,
            vertices=48_320,
            triangles=95_210,
            dimensions="0.28 x 0.24 x 0.31 m",
            preview_preset="helmet",
            is_favorite=True,
            created_at=now - timedelta(days=2),
            updated_at=now,
            tags=[tags["Military"], tags["PBR"], tags["Game-Ready"]],
            collections=[collections[0]],
        ),
        Asset(
            name="Spaceship X1",
            description="Interstellar reconnaissance fighter with modular hull panels.",
            category="Model",
            format="GLTF",
            file_path=sample_file,
            file_size_bytes=9_122_611,
            vertices=112_400,
            triangles=218_900,
            dimensions="14.20 x 4.10 x 18.50 m",
            preview_preset="spaceship",
            is_favorite=True,
            created_at=now - timedelta(days=3),
            updated_at=now - timedelta(days=1),
            tags=[tags["Sci-Fi"], tags["PBR"]],
            collections=[collections[1]],
        ),
        Asset(
            name="Fantasy Sword",
            description="Engraved steel broadsword with leather-wrapped hilt.",
            category="Model",
            format="FBX",
            file_path=sample_file,
            file_size_bytes=1_992_294,
            vertices=18_450,
            triangles=36_120,
            dimensions="0.22 x 1.18 x 0.08 m",
            preview_preset="sword",
            is_favorite=False,
            created_at=now - timedelta(days=4),
            updated_at=now - timedelta(days=1),
            tags=[tags["Game-Ready"], tags["PBR"]],
            collections=[collections[0]],
        ),
        Asset(
            name="Wooden Crate",
            description="Reinforced timber cargo crate for warehouse and dock scenes.",
            category="Model",
            format="GLB",
            file_path=sample_file,
            file_size_bytes=634_880,
            vertices=4_210,
            triangles=8_120,
            dimensions="1.20 x 1.20 x 1.20 m",
            preview_preset="crate",
            is_favorite=False,
            created_at=now - timedelta(days=5),
            updated_at=now - timedelta(days=2),
            tags=[tags["Low-Poly"], tags["Game-Ready"]],
            collections=[collections[3]],
        ),
        Asset(
            name="Tech Crate",
            description="Armored sci-fi supply container with emissive status strips.",
            category="Model",
            format="GLTF",
            file_path=sample_file,
            file_size_bytes=1_153_433,
            vertices=14_800,
            triangles=28_640,
            dimensions="1.40 x 0.95 x 1.10 m",
            preview_preset="tech_crate",
            is_favorite=True,
            created_at=now - timedelta(days=6),
            updated_at=now - timedelta(days=2),
            tags=[tags["Sci-Fi"], tags["PBR"]],
            collections=[collections[1]],
        ),
        Asset(
            name="Ancient Ruins",
            description="Weathered stone archway from a forgotten temple complex.",
            category="Environment",
            format="FBX",
            file_path=sample_file,
            file_size_bytes=13_212_057,
            vertices=164_000,
            triangles=322_400,
            dimensions="6.40 x 5.20 x 2.10 m",
            preview_preset="arch",
            is_favorite=False,
            created_at=now - timedelta(days=7),
            updated_at=now - timedelta(days=3),
            tags=[tags["Architecture"], tags["PBR"]],
            collections=[collections[2]],
        ),
        Asset(
            name="Oak Tree",
            description="Detailed deciduous oak tree with layered leaf cards.",
            category="Nature",
            format="GLB",
            file_path=sample_file,
            file_size_bytes=7_654_604,
            vertices=84_300,
            triangles=158_900,
            dimensions="7.80 x 9.50 x 7.60 m",
            preview_preset="tree",
            is_favorite=False,
            created_at=now - timedelta(days=8),
            updated_at=now - timedelta(days=4),
            tags=[tags["Foliage"], tags["Game-Ready"]],
            collections=[collections[2]],
        ),
        Asset(
            name="Mountain Rock",
            description="Sculpted alpine cliff formation with procedural moss mask.",
            category="Environment",
            format="OBJ",
            file_path=sample_file,
            file_size_bytes=16_567_500,
            vertices=195_200,
            triangles=388_100,
            dimensions="12.00 x 8.40 x 10.50 m",
            preview_preset="rock",
            is_favorite=False,
            created_at=now - timedelta(days=9),
            updated_at=now - timedelta(days=5),
            tags=[tags["PBR"]],
            collections=[collections[2]],
        ),
        Asset(
            name="Indoor Plant",
            description="Potted tropical foliage prop for architectural visualization.",
            category="Prop",
            format="GLB",
            file_path=sample_file,
            file_size_bytes=870_400,
            vertices=9_640,
            triangles=18_200,
            dimensions="0.55 x 1.15 x 0.55 m",
            preview_preset="plant",
            is_favorite=False,
            created_at=now - timedelta(days=10),
            updated_at=now - timedelta(days=5),
            tags=[tags["Foliage"], tags["Low-Poly"]],
            collections=[collections[3]],
        ),
        Asset(
            name="Lantern",
            description="Wrought-iron vintage lantern with warm glass housing.",
            category="Prop",
            format="FBX",
            file_path=sample_file,
            file_size_bytes=430_080,
            vertices=6_120,
            triangles=11_940,
            dimensions="0.24 x 0.48 x 0.24 m",
            preview_preset="lantern",
            is_favorite=True,
            created_at=now - timedelta(days=11),
            updated_at=now - timedelta(days=6),
            tags=[tags["PBR"], tags["Game-Ready"]],
            collections=[collections[3]],
        ),
    ]
    db.add_all(demo_assets)

    materials = [
        Material(
            name="Brushed Titanium",
            shader_type="PBR Metallic",
            base_color="#94a3b8",
            roughness=0.28,
            metallic=0.92,
            description="Anisotropic brushed titanium alloy for sci-fi hulls.",
        ),
        Material(
            name="Tactical Ballistic Polymer",
            shader_type="PBR Standard",
            base_color="#3f473a",
            roughness=0.62,
            metallic=0.05,
            description="Matte olive drab composite shell material.",
        ),
        Material(
            name="Weathered Oak Bark",
            shader_type="PBR Organic",
            base_color="#5c4033",
            roughness=0.88,
            metallic=0.0,
            description="Deeply furrowed bark with subtle lichen variation.",
        ),
        Material(
            name="Ancient Limestone",
            shader_type="PBR Standard",
            base_color="#9ca3af",
            roughness=0.82,
            metallic=0.0,
            description="Eroded temple stone with micro-pitting.",
        ),
    ]
    db.add_all(materials)

    textures = [
        Texture(
            name="Titanium_Albedo_4K",
            map_type="Albedo",
            resolution="4096x4096",
            format="PNG",
            file_size_bytes=18_400_000,
            preview_color="#64748b",
        ),
        Texture(
            name="Helmet_Normal_2K",
            map_type="Normal",
            resolution="2048x2048",
            format="PNG",
            file_size_bytes=6_200_000,
            preview_color="#6366f1",
        ),
        Texture(
            name="Oak_Bark_Roughness",
            map_type="Roughness",
            resolution="2048x2048",
            format="TGA",
            file_size_bytes=4_800_000,
            preview_color="#475569",
        ),
        Texture(
            name="Ruins_AO_4K",
            map_type="Ambient Occlusion",
            resolution="4096x4096",
            format="PNG",
            file_size_bytes=11_100_000,
            preview_color="#334155",
        ),
    ]
    db.add_all(textures)
    db.commit()
