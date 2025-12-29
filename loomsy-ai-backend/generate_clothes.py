import os
import replicate

# 🔥 ضع توكنك هنا مباشرة
os.environ["REPLICATE_API_TOKEN"] = "r8_csgMaDkAq30tBas0qNtsiLkKJLP32Mc08Qib1"

# المجلد الذي ستُنقذ فيه الصور
OUTPUT_DIR = "assets/clothes"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# قائمة الأشياء المطلوب توليدها
CATEGORIES = {
    "tshirt": 5,
    "pants": 5,
    "jacket": 5
}

# نموذج Replicate المناسب للتوليد الشفاف
MODEL = "black-forest-labs/flux-schnell"

def generate_image(prompt, filename):
    print(f"Generating: {filename} ...")
    client = replicate.Client(api_token=os.environ["REPLICATE_API_TOKEN"])
    result = client.run(MODEL, input={
        "prompt": prompt,
        "output_format": "png",
        "num_outputs": 1
    })
    url = result[0]
    os.system(f"curl -o {filename} {url}")
    print(f"✔ Saved → {filename}\n")

def main():
    for category, count in CATEGORIES.items():
        for i in range(count):
            prompt = f"realistic clothing isolated on transparent background, high-quality {category}"
            filename = os.path.join(OUTPUT_DIR, f"{category}_{i+1}.png")
            generate_image(prompt, filename)

    print("🎉 Finished — All clothes generated!")

if __name__ == "__main__":
    main()
