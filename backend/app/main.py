import sys
from pathlib import Path

# Ensure backend root is on sys.path even when executed from inside app/
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import uvicorn
from app.api import app

if __name__ == "__main__":
    print("=" * 60)
    print("  ProRAG Backend starting at http://127.0.0.1:8000")
    print("  Interactive Swagger Docs: http://127.0.0.1:8000/docs")
    print("=" * 60)
    uvicorn.run("app.api:app", host="127.0.0.1", port=8000, reload=True)
