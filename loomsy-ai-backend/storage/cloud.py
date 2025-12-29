from pathlib import Path
from typing import Union

import cloudinary
import cloudinary.uploader

# Cloudinary رح ياخد الإعدادات من متغير CLOUDINARY_URL اللي عندك في .env
cloudinary.config(secure=True)


def upload_local_image(path: Union[str, Path]) -> str:
    """
    يرفع صورة من الهارد ديسك إلى Cloudinary ويرجع رابط HTTPS.
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Local image not found: {p}")

    result = cloudinary.uploader.upload(
        str(p),
        resource_type="image",
        folder="loomsy/tryon",
    )
    return result["secure_url"]
