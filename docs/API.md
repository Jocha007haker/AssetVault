# AssetVault REST API

Base URL: `http://localhost:8000/api/v1`

Interactive Swagger UI is available at `http://localhost:8000/docs`.

## Endpoints

### Health
- `GET /health` — Service health check.

### Assets
- `GET /api/v1/assets` — List assets with pagination, search (`q`), `category`, `format`, `tag`, `collection_id`, `is_favorite`, and `sort` (`newest`, `oldest`, `name`, `size_desc`).
- `POST /api/v1/assets/upload` — Upload a 3D model file (`multipart/form-data`) with metadata; extracts geometry stats when supported.
- `POST /api/v1/assets` — Register a new asset record.
- `GET /api/v1/assets/{id}` — Retrieve full asset details.
- `PATCH /api/v1/assets/{id}` — Update asset metadata, tags, or favorite status.
- `DELETE /api/v1/assets/{id}` — Delete an asset and its stored file.
- `GET /api/v1/assets/{id}/download` — Download or stream the stored 3D asset file.
- `POST /api/v1/assets/{id}/favorite` — Toggle favorite state.

### Collections
- `GET /api/v1/collections` — List all collections with asset counts.
- `POST /api/v1/collections` — Create a collection.
- `DELETE /api/v1/collections/{id}` — Delete a collection.
- `POST /api/v1/collections/{id}/assets/{asset_id}` — Add an asset to a collection.
- `DELETE /api/v1/collections/{id}/assets/{asset_id}` — Remove an asset from a collection.

### Tags, Materials & Textures
- `GET /api/v1/tags` / `POST /api/v1/tags` / `DELETE /api/v1/tags/{id}`
- `GET /api/v1/materials` / `POST /api/v1/materials` / `DELETE /api/v1/materials/{id}`
- `GET /api/v1/textures` / `POST /api/v1/textures` / `DELETE /api/v1/textures/{id}`

### Analytics
- `GET /api/v1/analytics/summary` — Total assets, collections, storage size, format breakdown, category distribution, and growth trends.
