import os
import json
import random
import requests
from datetime import datetime
from dotenv import load_dotenv

# =========================
# ENV SETUP
# =========================
load_dotenv()

KIE_API_KEY = os.getenv("KIE_AI_API")
if not KIE_API_KEY:
    raise RuntimeError("KIE_AI_API not set in environment")

TASK_FILE = "task_id.txt"


# =========================
# PROMPT GENERATOR
# =========================
def get_daily_prompt():
    day = datetime.now().strftime("%A")

    base_quality = """
4K ultra-high-definition ASMR video.
Macro close-ups, shallow depth of field, studio lighting, cinematic clarity.

ONLY THREE objects total in the entire video.
Each object is sliced ONE AT A TIME.

Ultra slow-motion slicing.
Long pauses before and after each cut.
Camera lingers on the exposed inner texture after slicing.

Perfectly clean cuts.
No cracking, no shattering, no fragments.
No blender, no crushing, no breaking.

Low-frequency smooth ASMR sound only.
Audible slicing friction sound is dominant.
No sharp transients.
Put text of "SilqonASMR" fixed on the top right corner with light font as watermark.
No fast cuts.
No rushing.
"""

    prompts = {
        "Monday": f"""
Exactly three artificial fruits made of soft synthetic glass-gel and silicone resin.
A heated razor-sharp knife slices extremely slowly.
Pause and reveal the inner texture after each cut.
Soft creamy slicing ASMR only.
{base_quality}
""",
        "Tuesday": f"""
Exactly three soft transparent silicone objects.
Hydraulic press applies pressure extremely slowly.
Deep smooth compression ASMR only.
{base_quality}
""",
        "Wednesday": f"""
Exactly three soap or wax blocks.
Ultra slow slicing.
Pause and reveal inner layers.
Soft chalky slicing ASMR.
{base_quality}
""",
        "Thursday": f"""
Exactly three kinetic sand shapes.
Slow straight cuts.
Reveal internal grain.
Soft granular ASMR.
{base_quality}
""",
        "Friday": f"""
Exactly three glass-gel cubes.
Heated knife glides slowly.
Reveal glossy interior.
Silky slicing ASMR.
{base_quality}
""",
        "Saturday": f"""
Exactly three thin metallic foil layers.
Slow polished blade slicing.
Smooth friction ASMR.
{base_quality}
""",
        "Sunday": f"""
Exactly three experimental soft synthetic objects.
Very slow motion.
Reveal internal structure.
Designed for viral retention.
{base_quality}
"""
    }

    return prompts.get(day, prompts["Monday"])


def add_variation(prompt: str):
    variations = [
        "Extreme macro lens.",
        "Top-down cinematic camera.",
        "Side-angle studio framing.",
        "Extended slow-motion.",
        "Warm professional lighting."
    ]
    return prompt + "\n\n" + random.choice(variations)


# =========================
# MAIN
# =========================
def main():
    prompt = add_variation(get_daily_prompt())

    url = "https://api.kie.ai/api/v1/jobs/createTask"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {KIE_API_KEY}"
    }

    payload = {
        "model": "sora-2-text-to-video",
        "callBackUrl": "https://your-domain.com/api/callback",
        "input": {
            "prompt": prompt,
            "n_frames": "15",
            "remove_watermark": True
        }
    }

    print("[INFO] Creating KIE task...")

    response = requests.post(url, headers=headers, json=payload)

    print("[DEBUG] HTTP Status:", response.status_code)
    print("[DEBUG] Raw Response:", response.text)

    response.raise_for_status()

    try:
        result = response.json()
    except Exception:
        raise RuntimeError("KIE API did not return valid JSON")

    if not isinstance(result, dict):
        raise RuntimeError(f"Unexpected response format: {result}")

    if "data" not in result or not result["data"]:
        raise RuntimeError(f"'data' missing in response: {result}")

    if "taskId" not in result["data"]:
        raise RuntimeError(f"'taskId' missing in response data: {result}")

    task_id = result["data"]["taskId"]

    with open(TASK_FILE, "w") as f:
        f.write(task_id)

    print("[OK] Task created successfully")
    print(f"[OK] taskId saved to {TASK_FILE}: {task_id}")


if __name__ == "__main__":
    main()
