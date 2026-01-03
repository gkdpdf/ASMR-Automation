from openai import OpenAI
import json

client = OpenAI()

with open("scenes.json") as f:
    scenes = json.load(f)

for scene in scenes:
    response = client.responses.create(
        model="gpt-4.1-mini",
        input=f"""
        Write short emotional dialogue for this scene:
        {scene['prompt']}
        Keep it poetic and simple.
        """
    )

    text = response.output_text
    print(f"\nScene {scene['id']} Dialogue:\n{text}\n")
