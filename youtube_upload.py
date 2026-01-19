import os
import json
from datetime import datetime

from moviepy import VideoFileClip

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

# =========================
# OPENAI SETUP
# =========================
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# =========================
# DAY-WISE CONTEXT
# =========================
def get_video_context():
    day = datetime.now().strftime("%A")

    contexts = {
        "Monday": "Mumbai street food reel. Extremely crowded vada pav stall.",
        "Tuesday": "Delhi roadside market packed with people. Aloo paratha and butter.",
        "Wednesday": "Lucknow chowk area, dense crowd. Soft galouti kebabs.",
        "Thursday": "Kolkata busy street lane. Egg rolls and sauces.",
        "Friday": "Hyderabad night food street. Aromatic biryani rush.",
        "Saturday": "Amritsar food street overflowing. Butter-loaded kulcha.",
        "Sunday": "Chennai busy street morning crowd. Crispy masala dosa."
    }

    return contexts.get(day, contexts["Monday"])

# =========================
# METADATA GENERATION (HUMAN + VIRAL)
# =========================
def generate_metadata(video_context: str):
    prompt = f"""
You are a real Indian street food vlogger uploading from your phone.

Write naturally, casually, slightly imperfect.
Do NOT sound like marketing or SEO writing.

Task:
1. Write ONE YouTube title (max 70 chars)
   - Add ONLY 1 or 2 hashtags naturally at the END

2. Write a YouTube description in 2 short paragraphs
   - Paragraph 1: what you saw / felt
   - Paragraph 2: casual viewer invite

3. At the VERY END of description, add 3–5 hashtags on a new line

4. Write exactly 10 backend tags

Rules:
- Do NOT explain anything
- Do NOT sound promotional
- Write like a human

Video context:
{video_context}

Return ONLY valid JSON:
{{
  "title": "...",
  "description": "...",
  "tags": ["tag1", "tag2"]
}}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.95,
        presence_penalty=0.6,
        frequency_penalty=0.6
    )

    return json.loads(response.choices[0].message.content)

# =========================
# YOUTUBE AUTH
# =========================
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def get_youtube_client():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "client_secret.json",
                SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return build("youtube", "v3", credentials=creds)

# =========================
# VIDEO RE-ENCODE (NO FFMPEG)
# =========================
def reencode_for_youtube(input_video, output_video):
    clip = VideoFileClip(input_video)

    clip.write_videofile(
        output_video,
        codec="libx264",
        audio_codec="aac",
        fps=30,
        bitrate="12M",
        preset="medium",
        threads=4
    )

    clip.close()


# =========================
# UPLOAD VIDEO
# =========================
def upload_video():
    youtube = get_youtube_client()

    video_context = get_video_context()
    metadata = generate_metadata(video_context)

    raw_video = "asmr_video.mp4"
    final_video = "youtube_ready.mp4"

    print("[INFO] Re-encoding video for better YouTube quality...")
    reencode_for_youtube(raw_video, final_video)

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": metadata["title"],
                "description": metadata["description"],
                "tags": metadata["tags"],
                "categoryId": "22"
            },
            "status": {
                "privacyStatus": "public"
            }
        },
        media_body=MediaFileUpload(final_video, resumable=True)
    )

    response = request.execute()
    print("[OK] Uploaded Video ID:", response["id"])
    print("[INFO] Context Used:", video_context)

# =========================
# ENTRY POINT
# =========================
def main():
    upload_video()

if __name__ == "__main__":
    main()
