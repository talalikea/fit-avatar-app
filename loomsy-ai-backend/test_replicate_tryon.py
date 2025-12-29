import os
import replicate
import requests
from dotenv import load_dotenv

# تحميل .env مشان ياخد REPLICATE_API_TOKEN
load_dotenv()

API_TOKEN = os.getenv("REPLICATE_API_TOKEN")

if not API_TOKEN:
    raise RuntimeError("REPLICATE_API_TOKEN مو موجود بالـ .env")

# هون مو ضروري نعمل Client يدوي، المكتبة بتقرأ التوكن من متغير البيئة
# بس لو بدك تصرّ، فيك تحط:
# client = replicate.Client(api_token=API_TOKEN)

MODEL_VERSION = "cedoysch/flux-fill-redux-try-on:cf5cb07a25e726fe2fac166a8c5ab52ddccd48657741670fb09d9954d4d8446f"

def main():
    print("🚀 Testing Replicate try-on model with sample online images...")

    # صور جاهزة من الإنترنت بس مشان نختبر الـ API
    person_image = "https://replicate.delivery/pbxt/MjVIo8ENgFG5SBbMep5WKSJFakH3AxBX9YDzROldiNVK53VK/model%201.jpg"
    cloth_image = "https://replicate.delivery/pbxt/MjVInxdHWaHcHcbQcmiEyf7vm9gMwo59uItGH3vYAaK1G1ir/example_jacket.png"

    output = replicate.run(
        MODEL_VERSION,
        input={
            "cloth_type": "upper",  # ممكن تبدّلها "lower" أو "dress" حسب الموديل
            "cloth_image": cloth_image,
            "person_image": person_image,
            "output_format": "png",
            "output_quality": 100,
        },
    )

    print("🔍 Raw output from Replicate:")
    print(output)

    # أحياناً الـ output بيكون list URLs
    image_url = None

    if isinstance(output, list) and len(output) > 0:
        first = output[0]
        if isinstance(first, str):
            image_url = first
        elif hasattr(first, "url"):
            image_url = first.url

    if not image_url:
        print("⚠ ما قدرت أستخرج رابط صورة من الـ output.")
        return

    print(f"🌐 Image URL: {image_url}")

    # تحميل الصورة وحفظها على جهازك
    resp = requests.get(image_url)
    resp.raise_for_status()

    out_path = "replicate_tryon_result.png"
    with open(out_path, "wb") as f:
        f.write(resp.content)

    print(f"✅ Saved result to {out_path}")

if __name__ == "__main__":
    main()
