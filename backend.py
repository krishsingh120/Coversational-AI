"""Root entry point for the FastAPI backend.
Delegates to Backend.backend.
"""
from Backend.backend import REPO_ROOT, app

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("Backend.backend:app", host="127.0.0.1", port=4444, reload=True, app_dir=str(REPO_ROOT))
