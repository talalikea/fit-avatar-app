from PIL import Image
from io import BytesIO
from pathlib import Path


# ============= دالة التجارب القديمة (رفع شخص + بنطال يدويًا) =============
async def apply_overlay(person_file, cloth_file):
    person = Image.open(BytesIO(await person_file.read())).convert("RGBA")
    cloth = Image.open(BytesIO(await cloth_file.read())).convert("RGBA")

    # تقريب بسيط – كان للتجارب الأولى
    cloth = cloth.resize((int(person.width * 0.45), int(person.height * 0.45)))
    x = int(person.width * 0.27)
    y = int(person.height * 0.45)

    canvas = person.copy()
    canvas.alpha_composite(cloth, (x, y))
    return canvas


# ============= الدالة الجديدة للملابس الجاهزة من الـ storage =============

def _overlay_garment(base: Image.Image, garment: Image.Image, kind: str) -> Image.Image:
    """
    يحط قطعة لبس واحدة على الأفاتار بحسب النوع (بنطال / تيشيرت / جاكيت)
    الأبعاد تقريبية كنسبة من حجم الأفاتار 2D الحالي.
    """
    avatar = base.copy().convert("RGBA")
    g = garment.convert("RGBA")

    w, h = avatar.size

    if kind == "pants":
        # البنطال: في أسفل الجذع
        target_w = int(w * 0.32)
        target_h = int(h * 0.38)
        g = g.resize((target_w, target_h), Image.LANCZOS)
        x = (w - target_w) // 2
        y = int(h * 0.52)

    elif kind == "tshirt":
        # تيشيرت: فوق البنطال
        target_w = int(w * 0.34)
        target_h = int(h * 0.32)
        g = g.resize((target_w, target_h), Image.LANCZOS)
        x = (w - target_w) // 2
        y = int(h * 0.33)

    elif kind == "jacket":
        # جاكيت: يغطي منطقة الصدر والجزء العلوي
        target_w = int(w * 0.36)
        target_h = int(h * 0.40)
        g = g.resize((target_w, target_h), Image.LANCZOS)
        x = (w - target_w) // 2
        y = int(h * 0.30)

    else:
        return avatar

    avatar.alpha_composite(g, (x, y))
    return avatar


def compose_outfit_from_files(
    avatar_path: Path,
    pants_path: Path | None = None,
    tshirt_path: Path | None = None,
    jacket_path: Path | None = None,
) -> Image.Image:
    """
    يفتح الأفاتار من مسار + (0–3) قطع ملابس، ويركبهم فوق بعض.
    ترتيب التركيب: بنطال -> تيشيرت -> جاكيت (حتى الجاكيت يكون فوق الكل).
    """
    avatar = Image.open(avatar_path).convert("RGBA")

    if pants_path is not None:
        pants_img = Image.open(pants_path)
        avatar = _overlay_garment(avatar, pants_img, "pants")

    if tshirt_path is not None:
        tshirt_img = Image.open(tshirt_path)
        avatar = _overlay_garment(avatar, tshirt_img, "tshirt")

    if jacket_path is not None:
        jacket_img = Image.open(jacket_path)
        avatar = _overlay_garment(avatar, jacket_img, "jacket")

    return avatar
