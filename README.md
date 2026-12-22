# AssetVault

**3D Asset Management & Library Platform — Organize. Manage. Explore.**

AssetVault is a 3D asset management platform designed to organize, catalog, preview, and manage digital 3D resources from a centralized workspace.

It provides an organized environment for managing 3D models, materials, textures, collections, and asset metadata, helping developers, designers, and 3D artists maintain structured digital libraries.

---

## Project Status

**Status:** MVP Complete  
**Version:** 1.0.0  
**Project Type:** Full Stack / 3D Asset Management  
**License:** MIT

---

## Overview

AssetVault aims to simplify the management of large 3D asset libraries through an intuitive interface, metadata indexing, advanced search, and asset organization tools.

The platform focuses on efficient asset discovery, structured storage, and compatibility with common 3D file formats.

## Key Features

- **Asset Library:** Centralized management of 3D resources.
- **3D Model Preview:** Preview supported 3D models directly within the application.
- **Collections:** Organize assets into custom collections.
- **Advanced Search:** Search assets by name, format, category, or metadata.
- **Tag Management:** Create and assign custom tags.
- **Material Management:** Organize materials and associated resources.
- **Texture Management:** Catalog and manage texture files.
- **Metadata Extraction:** Retrieve information such as file size, format, dimensions, and geometry statistics when supported.
- **Favorites:** Save frequently used assets.
- **Asset Import:** Import supported 3D formats into the library.
- **Asset Export:** Export or retrieve stored assets.
- **Storage Analytics:** Monitor library size and asset distribution.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | Angular, TypeScript |
| Database | PostgreSQL |
| 3D Rendering | Three.js |
| 3D Processing | trimesh |
| File Processing | Python |
| Storage | Local Filesystem |
| Infrastructure | Docker |
| Testing | Pytest, Angular Testing |

## Supported File Formats

Initial format targets:

| Format | Extension |
|---|---|
| Wavefront OBJ | `.obj` |
| Filmbox | `.fbx` |
| glTF | `.gltf` |
| GL Transmission Format Binary | `.glb` |
| Stereolithography | `.stl` |
| Polygon File Format | `.ply` |

Additional formats may be introduced through future integrations.

Actual preview and metadata capabilities depend on format support.

## Architecture

AssetVault follows a modular architecture:

- **Frontend:** Provides the asset library, dashboard, search, and management interface.
- **Backend:** Handles business logic, asset operations, metadata, and API requests.
- **Database:** Stores asset records, collections, tags, and metadata.
- **Storage Layer:** Manages original asset files and associated resources.
- **3D Processing Layer:** Extracts model information and prepares supported assets for preview.
- **Rendering Layer:** Displays 3D models through an interactive viewer.

## Project Structure

```text
AssetVault/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── storage/
│   │   ├── processing/
│   │   └── main.py
│   ├── tests/
│   ├── alembic/
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── core/
│   │   │   ├── shared/
│   │   │   ├── layout/
│   │   │   └── features/
│   │   │       ├── dashboard/
│   │   │       ├── assets/
│   │   │       ├── collections/
│   │   │       ├── favorites/
│   │   │       ├── search/
│   │   │       ├── materials/
│   │   │       ├── textures/
│   │   │       └── analytics/
│   │   └── assets/
│   ├── package.json
│   └── Dockerfile
│
├── storage/
│   ├── assets/
│   ├── thumbnails/
│   ├── materials/
│   └── textures/
│
├── infrastructure/
│   └── docker/
│
├── scripts/
│   ├── setup.ps1
│   └── setup.sh
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── SUPPORTED_FORMATS.md
│   └── CONTRIBUTING.md
│
├── .github/
│   └── workflows/
│
├── docker-compose.yml
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

## Getting Started

### Requirements

- Python 3.11+
- Node.js 20+
- Angular CLI
- PostgreSQL 16+
- Docker and Docker Compose

### Clone Repository

```bash
git clone https://github.com/Jocha007haker/AssetVault.git
cd AssetVault
```

### Environment Configuration

```bash
cp .env.example .env
```

Configure database credentials, storage paths, and application settings.

### Backend Setup

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment.

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the API:

```bash
uvicorn app.main:app --reload
```

API documentation:

```text
http://localhost:8000/docs
```

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

### Docker Deployment

From the project root:

```bash
docker compose up --build -d
```

## Testing

Backend:

```bash
cd backend
pytest -v
```

Frontend:

```bash
cd frontend
npm test
```

## Security & Storage

AssetVault is designed with the following principles:

- Validate uploaded files and supported extensions.
- Enforce configurable file size limits.
- Store uploaded files separately from application code.
- Validate file paths to prevent directory traversal.
- Restrict access to stored assets through application permissions.
- Keep credentials and environment-specific configuration outside source control.

## Roadmap

- [x] Core project architecture.
- [x] Database integration.
- [x] Asset registration system.
- [x] File upload and storage.
- [x] Metadata extraction.
- [x] Asset library dashboard.
- [x] Collections and favorites.
- [x] Advanced search and filtering.
- [x] 3D model viewer with Three.js.
- [x] OBJ, FBX, GLTF and GLB support.
- [x] Material and texture management.
- [x] Asset export functionality.
- [x] Storage analytics.
- [x] Automated testing.
- [x] Docker deployment.
- [x] Documentation and release preparation.

## Development Principles

- Modular and maintainable architecture.
- Efficient asset indexing.
- Separation of metadata and file storage.
- Extensible format support.
- Reusable frontend components.
- Secure file handling.
- Consistent API design.

## License

MIT License. See [LICENSE](LICENSE).

## Author

**Josué Ocañas Chávez**

Alias: **Jocha007haker**

Developer: **DevJosue**

GitHub: https://github.com/Jocha007haker

---

*AssetVault — Organize. Manage. Explore.*