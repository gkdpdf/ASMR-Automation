import json
import os
import base64
from openai import OpenAI

client = OpenAI()
os.makedirs("output/images", exist_ok=True)

with open("scenes.json") as f:
    scenes = json.load(f)

for scene in scenes:
    prompt = f"""
    Pixar-quality 3D animation frame.
    {scene['visual_description']}
    Cinematic lighting, emotional expression, shallow depth of field.
    """

    result = client.images.generate(
        model="gpt-image-1",
        prompt=prompt,
        size="1280x720"
    )

    img_data = base64.b64decode(result.data[0].b64_json)
    path = f"output/images/scene_{scene['scene_number']}.png"

    with open(path, "wb") as f:
        f.write(img_data)

    print(f"Generated {path}")
