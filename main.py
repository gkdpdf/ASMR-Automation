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
# =========================
# PROMPT GENERATOR
# =========================
def get_daily_prompt():
    day = datetime.now().strftime("%A")

    base_quality = """
Ultra-realistic street-food reel.
Handheld mobile camera style.
Bright natural daylight.
Heavy crowd movement, constant foot traffic.

Adult Indian woman only (25+).
Wearing stylish swimsuit or beachwear — tasteful, non-explicit.
Confident, cheerful, influencer-style energy.

Primary focus on food textures, steam, spices, garnishing.
Real Indian street sounds: traffic, vendors, crowd chatter.
Designed for viral food reels.
No cinematic filters.
"""

    prompts = {
        "Monday": f"""
Location: Mumbai street, extremely crowded.
Dish: Butter-loaded Vada Pav.
Adult Indian woman in swimsuit runs the stall.
Close-up of vada frying, butter melting on pav.
Crowd waiting impatiently.
She looks at camera and says:
"Isse achha kahin nahi milega."
{base_quality}
""",

        "Tuesday": f"""
Location: Delhi roadside market, packed crowd.
Dish: Stuffed Aloo Paratha with white butter.
Adult Indian woman in stylish swimsuit flipping parathas.
Steam rising, butter melting.
People watching closely.
She says:
"Delhi ka asli swaad."
{base_quality}
""",

        "Wednesday": f"""
Location: Lucknow chowk area, very crowded.
Dish: Galouti Kebab with roomali roti.
Adult Indian woman in tasteful beachwear grilling kebabs.
Close-up of soft texture breaking.
Crowd reacting.
She smiles and says:
"Itna soft, bhool nahi paoge."
{base_quality}
""",

        "Thursday": f"""
Location: Kolkata street food lane, packed evening crowd.
Dish: Egg Roll.
Adult Indian woman in swimsuit-style top rolling egg paratha.
Egg sizzling, sauces dripping.
People waiting.
She says:
"Kolkatta ka favorite roll."
{base_quality}
""",

        "Friday": f"""
Location: Hyderabad night street market, heavy rush.
Dish: Chicken Biryani.
Adult Indian woman in modern beachwear serving biryani.
Steam burst when lid opens.
Crowd excitement.
She says:
"Hyderabad ki jaan."
{base_quality}
""",

        "Saturday": f"""
Location: Amritsar food street, extremely crowded.
Dish: Amritsari Kulcha with chole.
Adult Indian woman in swimsuit brushing butter.
Crunchy kulcha break.
Crowd reactions.
She says:
"Butter kam ho hi nahi sakta."
{base_quality}
""",

        "Sunday": f"""
Location: Chennai busy street, full crowd.
Dish: Crispy Masala Dosa.
Adult Indian woman in swimsuit-style outfit spreading batter.
Golden dosa folding.
Crowd watching.
She says:
"South ka king."
{base_quality}
"""
    }

    return prompts.get(day, prompts["Monday"])


def add_variation(prompt: str):
    variations = [
        "Extreme close-up food shots.",
        "Fast viral reel pacing.",
        "Crowd reaction focus.",
        "Street chaos realism.",
        "Influencer-style direct camera talk."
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
