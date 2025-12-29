import subprocess
from pathlib import Path
import uuid

BASE_DIR = Path(__file__).resolve().parents[1]
ENGINE_DIR = BASE_DIR.parent / "loomsy-ai-engine"
SCRIPT_PATH = ENGINE_DIR / "scripts" / "tryon_idm_vton.py"
INPUT_DIR = ENGINE_DIR / "input"
OUTPUT_DIR = ENGINE_DIR / "output"

def run_tryon(avatar: str, pants: str = None, tshirt: str = None, jacket: str = None):
    output_name = f"{uuid.uuid4().hex}.png"
    output_path = OUTPUT_DIR / output_name

    cmd = [
        "python",
        str(SCRIPT_PATH),
        "--avatar", avatar,
        "--output", output_name
    ]

    if pants:   cmd += ["--pants", pants]
    if tshirt:  cmd += ["--tshirt", tshirt]
    if jacket:  cmd += ["--jacket", jacket]

    print("⚙️ Running engine:", " ".join(cmd))
    subprocess.run(cmd, cwd=str(SCRIPT_PATH.parent))

    return str(output_path)
