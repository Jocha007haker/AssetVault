# Contributing to AssetVault

Contributions are welcome!

## Development Workflow

1. Fork the repository and create a feature branch (`git checkout -b feat/my-feature`).
2. Follow the existing modular structure in `backend/` and `frontend/`.
3. Run backend tests:
   ```bash
   cd backend
   pytest -v
   ```
4. Build and verify the frontend:
   ```bash
   cd frontend
   npm run build
   ```
5. Open a Pull Request describing your changes.
