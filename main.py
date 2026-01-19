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
Wearing a tasteful two-piece swimsuit (beachwear style), non-explicit.
Confident, casual, vlog-style presence.

Primary focus on food textures, steam, spices, garnishing.
Real Indian street sounds: traffic, vendors, crowd chatter.
Designed for viral food reels.
No cinematic filters.
"""

    dialogue_pool = {
        "Mumbai": [
            ("Simple dikhta hai, par bite lete hi sab clear.",
             "Crowd bina reason ke yahan khada nahi hota."),
            ("Size pe mat jao, kaam full hai.",
             "Mumbai ka taste seedha dil pe lagta hai."),
            ("Haath gande honge, regret nahi.",
             "Isliye line kabhi khatam nahi hoti.")
        ],
        "Delhi": [
            ("Butter thoda zyada hai, bilkul sahi hai.",
             "Delhi cheezon ko halka nahi rakhta."),
            ("Garama-garam hi asli maza deta hai.",
             "Thanda hua toh scene khatam."),
            ("Dikhne mein simple, power full.",
             "Isliye crowd rukta nahi.")
        ],
        "Lucknow": [
            ("Dekho kitna soft hai, zyada effort nahi.",
             "Slow lo, tabhi asli maza aata hai."),
            ("Mooh mein jaate hi kaam shuru.",
             "Lucknow cheezon ko narm rakhta hai."),
            ("Nazakat samajhni padti hai.",
             "Jaldi karoge toh miss ho jaayega.")
        ],
        "Kolkata": [
            ("Roll tight hai, sambhal ke.",
             "Sauce thoda bahar aa jaata hai."),
            ("Lapet ke diya jaata hai yahan.",
             "Taste seedha hit karta hai."),
            ("Ek haath se manage mushkil.",
             "Isliye maza double.")
        ],
        "Hyderabad": [
            ("Dum kholte hi scene clear.",
             "Steam sambhal ke, garam hai."),
            ("Ek plate se baat nahi banti.",
             "Depth taste mein hai."),
            ("Half ka concept nahi yahan.",
             "Hyderabad full power deta hai.")
        ],
        "Amritsar": [
            ("Butter drip hona mandatory.",
             "Tabhi baat banti hai."),
            ("Crunch suno pehle.",
             "Phir taste ki baat karo."),
            ("Haath aur muh dono busy.",
             "Punjab cheezon ko khol ke deta hai.")
        ],
        "Chennai": [
            ("Bahar crispy, andar soft.",
             "Balance hi main game hai."),
            ("Spread dheere karo.",
             "Timing miss hui toh scene gaya."),
            ("Simple lagta hai, boring nahi.",
             "Isliye crowd rukta hai.")
        ]
    }

    city_map = {
        "Monday": ("Mumbai", "Butter-loaded Vada Pav"),
        "Tuesday": ("Delhi", "Stuffed Aloo Paratha with white butter"),
        "Wednesday": ("Lucknow", "Galouti Kebab with roomali roti"),
        "Thursday": ("Kolkata", "Egg Roll"),
        "Friday": ("Hyderabad", "Chicken Biryani"),
        "Saturday": ("Amritsar", "Amritsari Kulcha with chole"),
        "Sunday": ("Chennai", "Crispy Masala Dosa")
    }

    city, dish = city_map.get(day, city_map["Monday"])
    line1, line2 = random.choice(dialogue_pool[city])

    prompt = f"""
Location: {city} street, extremely crowded.
Dish: {dish}.
Adult Indian woman in a tasteful two-piece swimsuit runs the stall.
Close-up food shots, steam rising, fast service.
Crowd waiting impatiently.

She looks at the camera naturally while working and says two lines:
"{line1}"
"{line2}"

{base_quality}
"""

    return prompt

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
