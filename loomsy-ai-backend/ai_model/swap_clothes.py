from PIL import Image

def try_on_avatar(avatar_path: str, pants_path: str, output_path: str):
    avatar = Image.open(avatar_path).convert("RGBA")
    pants = Image.open(pants_path).convert("RGBA")

    # scale pants width to avatar width * نسبة تقريبية
    target_width = int(avatar.width * 0.32)
    aspect_ratio = pants.height / pants.width
    target_height = int(target_width * aspect_ratio)

    pants = pants.resize((target_width, target_height), Image.LANCZOS)

    # 🥇 نقطة وضع البنطلون (اختيارية — الآن ثابتة افتراضياً)
    x = int((avatar.width - target_width) / 2)
    y = int(avatar.height * 0.40)

    avatar.paste(pants, (x, y), pants)
    avatar.save(output_path)
    return output_path
