# AssetVault Architecture

AssetVault follows a modular full-stack architecture separating presentation, API orchestration, persistence, 3D geometry processing, and file storage.

## Layers

1. **Frontend (`frontend/`)**
   - Built with Angular 19+ (standalone components) and TypeScript.
   - Interactive 3D viewport powered by Three.js (`GLTFLoader`, `OBJLoader`, `STLLoader`, `PLYLoader`, `FBXLoader`, `OrbitControls`) with procedural fallback preview when a seeded asset has no binary file attached yet.
   - Features: Dashboard, Asset Library, Collections, Favorites, Advanced Search, Tags, Materials, Textures, Models, Analytics, and Settings.

2. **Backend (`backend/app/`)**
   - Built with FastAPI and SQLAlchemy 2.0.
   - `api/`: Versioned REST endpoints (`/api/v1/...`).
   - `core/`: Configuration (`pydantic-settings`), security & path traversal validation.
   - `db/`: Database engine, session management, and automatic demo seeding.
   - `models/`: Relational SQLAlchemy models (`Asset`, `Collection`, `Tag`, `Material`, `Texture`).
   - `schemas/`: Pydantic request/response schemas.
   - `services/`: Business logic for asset CRUD, analytics, collections, and search.
   - `processing/`: 3D metadata extraction using `trimesh` (vertices, faces/triangles, bounding box dimensions) with graceful fallback.
   - `storage/`: Local filesystem storage manager with extension validation, size limits, and path-traversal protection.

3. **Database**
   - PostgreSQL 16+ in Docker/production (`psycopg`), with SQLite support for zero-config local development.
   - Alembic migrations configured under `backend/alembic/`.
