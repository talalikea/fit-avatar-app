from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from pathlib import Path
from io import BytesIO
from PIL import Image

# =========================
# إعداد المسارات
# =========================

BASE_DIR = Path(__file__).resolve().parent
STORAGE_ROOT = BASE_DIR / "storage" / "tryon"
AVATAR_DIR = STORAGE_ROOT / "avatar"
PANTS_DIR = STORAGE_ROOT / "pants"

app = FastAPI()

# =========================
# CORS – حتى Next.js يقدر يكلم الباكند
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # لو حابب تحددها لاحقاً لـ http://localhost:3000 مو مشكلة
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/ping")
async def ping():
    return {"status": "ok"}


# =========================================================
# 1) راوت قديم /try-on  (رفع صورتين من الفورم يدوي)
# =========================================================
@app.post("/try-on")
async def try_on(person: UploadFile = File(...), cloth: UploadFile = File(...)):
    """
    الدمج البسيط اليدوي (لو رفعت صورتين من Postman مثلاً)
    """
    person_bytes = await person.read()
    cloth_bytes = await cloth.read()

    person_img = Image.open(BytesIO(person_bytes)).convert("RGBA")
    cloth_img = Image.open(BytesIO(cloth_bytes)).convert("RGBA")

    # نغيّر حجم اللبس بالنسبة لجسم الشخص
    cloth_img = cloth_img.resize(
        (int(person_img.width * 0.45), int(person_img.height * 0.45))
    )
    x = int(person_img.width * 0.27)
    y = int(person_img.height * 0.45)

    canvas = person_img.copy()
    canvas.alpha_composite(cloth_img, (x, y))

    buf = BytesIO()
    canvas.save(buf, format="PNG")
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png")


# =========================================================
# 2) راوت /try-on/preset – اللي بتستخدمه صفحة ai-try-on
# =========================================================

class TryOnPresetRequest(BaseModel):
    avatarFile: str
    pantsFile: str | None = None  # حاليّاً نلبس بنطال واحد فقط


def load_image_or_400(path: Path, what: str) -> Image.Image:
    if not path.exists():
        raise HTTPException(
            status_code=400,
            detail=f"{what} image not found at {path}",
        )
    return Image.open(path).convert("RGBA")


@app.post("/try-on/preset")
async def try_on_preset(payload: TryOnPresetRequest):
    """
    هاد الراوت اللي يستقبِل أسماء الملفات من الفرونت:
    - avatarFile => موجود في storage/tryon/avatar
    - pantsFile  => موجود في storage/tryon/pants
    وبعدين يدمجهم ويرجع صورة وحدة.
    """

    # ===== 1) نحمّل الأفاتار =====
    avatar_path = AVATAR_DIR / payload.avatarFile
    avatar_img = load_image_or_400(avatar_path, "Avatar")

    # ===== 2) نحمّل البنطال (لو موجود) =====
    if not payload.pantsFile:
        raise HTTPException(status_code=400, detail="No pantsFile provided")

    pants_path = PANTS_DIR / payload.pantsFile
    pants_img = load_image_or_400(pants_path, "Pants")

    # ===== 3) ندمج البنطال على الأفاتار =====
    # تقدر تعدّل المقاسات والمكان لاحقاً
    pants_img = pants_img.resize(
        (int(avatar_img.width * 0.45), int(avatar_img.height * 0.45))
    )
    x = int(avatar_img.width * 0.27)
    y = int(avatar_img.height * 0.45)

    canvas = avatar_img.copy()
    canvas.alpha_composite(pants_img, (x, y))

    buf = BytesIO()
    canvas.save(buf, format="PNG")
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png")
