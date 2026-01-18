import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import json
import shutil
import subprocess

OUT_DIR = Path("docs/generated")

if OUT_DIR.exists():
    shutil.rmtree(OUT_DIR)

OUT_DIR.mkdir(parents=True)

subprocess.check_call([
    "python",
    "-m",
    "pdoc",
    "src",
    "-o",
    str(OUT_DIR / "pdoc")
])

from src.main import app

openapi_path = OUT_DIR / "openapi.json"
openapi_path.write_text(
    json.dumps(app.openapi(), indent=2)
)

print("Documentation generated successfully.")
print(f"- Python docs: {OUT_DIR / 'pdoc'}")
print(f"- OpenAPI spec: {openapi_path}")
