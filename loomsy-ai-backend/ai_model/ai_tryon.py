import os
from replicate import Client
from io import BytesIO
from PIL import Image
from dotenv import load_dotenv

load_dotenv()
client = Client(api_token=os.getenv("REPLICATE_API_TOKEN"))

def run_ai_tryon(person_path: str, cloth_path: str, output_path: str):
    output = client.run(
        "lucataco/fashion-tryon:latest",
        input={
            "person_image": open(person_path, "rb"),
            "clothing_image": open(cloth_path, "rb")
        }
    )

    result_url = output
    # download result
    import requests
    img_data = requests.get(result_url).content
    with open(output_path, "wb") as f:
        f.write(img_data)
    return output_path
