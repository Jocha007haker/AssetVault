# Supported 3D File Formats

AssetVault validates uploaded files by extension and extracts geometry metadata when supported by `trimesh`.

| Format | Extension | 3D Preview | Metadata Extraction |
|---|---|---|---|
| GL Transmission Format Binary | `.glb` | Three.js `GLTFLoader` | Vertices, Triangles, Bounding Box |
| glTF | `.gltf` | Three.js `GLTFLoader` | Vertices, Triangles, Bounding Box |
| Wavefront OBJ | `.obj` | Three.js `OBJLoader` | Vertices, Triangles, Bounding Box |
| Filmbox | `.fbx` | Three.js `FBXLoader` | File Size & Format Metadata |
| Stereolithography | `.stl` | Three.js `STLLoader` | Vertices, Triangles, Bounding Box |
| Polygon File Format | `.ply` | Three.js `PLYLoader` | Vertices, Triangles, Bounding Box |

## Security Constraints

- Maximum upload size is configurable via `MAX_UPLOAD_SIZE_MB` (default: 100 MB).
- Filenames are sanitized and stored using UUID-prefixed safe paths to prevent directory traversal.
