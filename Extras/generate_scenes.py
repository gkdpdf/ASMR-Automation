import json
from openai import OpenAI

client = OpenAI()

PROMPT = """
Create a 12-scene cinematic storyboard for a Pixar-style animated short film.

Rules:
- Each scene must include:
  - scene_number
  - camera_shot (Medium Shot or Close-up ONLY)
  - visual_description (for image generation)
  - dialogue (boy + fuzzy)
- Story tone: spiritual, emotional, hopeful
- Setting: desert journey
- Keep characters consistent
- Avoid wide shots

Output valid JSON only.
"""

response = client.responses.create(
    model="gpt-4.1",
    input=PROMPT
)

scenes = response.output_parsed

with open("scenes.json", "w") as f:
    json.dump(scenes, f, indent=2)

print("✅ Scenes generated dynamically.")
