from pathlib import Path
from typing import Optional
from PIL import Image

import torch
from diffusers import StableDiffusionImg2ImgPipeline

# نموذج جاهز ومجاني نسبيًا
MODEL_NAME = "runwayml/stable-diffusion-v1-5"

_pipe: Optional[StableDiffusionImg2ImgPipeline] = None


def _get_pipe() -> StableDiffusionImg2ImgPipeline:
    """
    تحميل الـ Stable Diffusion مرة واحدة (lazy load) واستعماله لكل الطلبات.
    """
    global _pipe
    if _pipe is None:
        pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
            MODEL_NAME,
            torch_dtype=torch.float16,
            safety_checker=None,  # ممكن ترجع تشغّله لو حابب
        )
        pipe = pipe.to("cuda")
        _pipe = pipe
    return _pipe


def generate_outfit_from_avatar(
    avatar_path: Path,
    prompt_text: str,
    strength: float = 0.6,
    guidance_scale: float = 7.5,
):
    """
    يأخذ صورة الأفاتار الأصلية + وصف اللبس (prompt)
    ويرجع صورة جديدة مع اللبس المولّد بالـ AI.
    """
    if not avatar_path.exists():
        raise FileNotFoundError(f"Avatar image not found: {avatar_path}")

    init_image = Image.open(avatar_path).convert("RGB")

    # نضبط الحجم لحجم مناسب لـ SD (مضاعفات 64)
    init_image = init_image.resize((512, 768))

    base_prompt = "full body realistic photo of a man, standing, studio lighting, high quality, 4k"
    full_prompt = f"{base_prompt}, wearing: {prompt_text}"

    negative_prompt = (
        "blurry, low quality, deformed, extra limbs, cropped, bad anatomy, lowres, artifacts"
    )

    pipe = _get_pipe()

    with torch.autocast("cuda"):
        result = pipe(
            prompt=full_prompt,
            image=init_image,
            strength=strength,
            guidance_scale=guidance_scale,
            negative_prompt=negative_prompt,
            num_inference_steps=28,
        )

    out_image = result.images[0]
    return out_image
