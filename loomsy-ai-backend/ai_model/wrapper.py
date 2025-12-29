from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent / "storage" / "tryon"
AVATAR_PATH = BASE_DIR / "avatar" / "avatar_2d.png"


def _load(path: Path):
    if not path.exists():
        print("MISSING:", path)
        return None
    return Image.open(path).convert("RGBA")


def _paste_centered(base, overlay, y_ratio, scale):
    w, h = base.size
    tw = int(w * scale)
    aspect = overlay.width / overlay.height
    th = int(tw / aspect)
    ov = overlay.resize((tw, th), Image.LANCZOS)

    x = (w - tw) // 2
    y = int(h * y_ratio) - th // 2
    base.alpha_composite(ov, (x, y))


def generate_outfit(style_id: str, pants_id: str, jacket_id: str | None = None):
    avatar = _load(AVATAR_PATH)
    if avatar is None:
        raise RuntimeError("Avatar missing")

    canvas = avatar.copy()

    # pants
    pants_path = BASE_DIR / "pants" / f"{pants_id}.png"
    pants = _load(pants_path)
    if pants:
        _paste_centered(canvas, pants, y_ratio=0.64, scale=0.46)

    # jacket
    if jacket_id:
        jacket_path = BASE_DIR / "jackets" / f"{jacket_id}.png"
        jacket = _load(jacket_path)
        if jacket:
            _paste_centered(canvas, jacket, y_ratio=0.42, scale=0.48)

    return canvas
