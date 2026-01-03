import requests
import os
import json
from dotenv import load_dotenv

load_dotenv()
TASK_FILE = "task_id.txt"


if not os.path.exists(TASK_FILE):
    raise RuntimeError("task_id.txt not found")

with open(TASK_FILE, "r") as f:
    task_id = f.read().strip()



url = "https://api.kie.ai/api/v1/jobs/recordInfo"
params = {"taskId": task_id}
headers = {"Authorization": f"Bearer {os.getenv('KIE_AI_API')}"}
\
response = requests.get(url, headers=headers, params=params)
response.raise_for_status()

response_json = response.json()

# -----------------------------
# EXTRACT VIDEO URL
# -----------------------------
result_json = json.loads(response_json["data"]["resultJson"])
video_url = result_json["resultUrls"][0]

print("Video URL:", video_url)

# -----------------------------
# DOWNLOAD & SAVE VIDEO
# -----------------------------
output_file = "asmr_video.mp4"

with requests.get(video_url, stream=True) as r:
    r.raise_for_status()
    with open(output_file, "wb") as f:
        for chunk in r.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

print(f"Video saved successfully as {output_file}")