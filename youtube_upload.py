import os
import json
from datetime import datetime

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
        "Monday": (
            "Ultra slow ASMR fruit cutting. "
            "Three artificial fruits sliced one by one. "
            "Heated knife, smooth inner texture reveal, no talking."
        ),
        "Tuesday": (
            "ASMR hydraulic press video. "
            "Three soft silicone objects compressed slowly. "
            "Smooth deformation sounds only."
        ),
        "Wednesday": (
            "ASMR soap and wax slicing. "
            "Three pastel blocks sliced slowly. "
            "Chalky soft slicing sounds."
        ),
        "Thursday": (
            "ASMR kinetic sand cutting. "
            "Three geometric sand shapes sliced precisely. "
            "Soft granular ASMR."
        ),
        "Friday": (
            "ASMR glass-gel cube slicing. "
            "Three transparent cubes cut with heated knife. "
            "Silky slicing sounds."
        ),
        "Saturday": (
            "ASMR metallic foil slicing. "
            "Three thin soft metal sheets cut slowly. "
            "Smooth friction ASMR."
        ),
        "Sunday": (
            "Experimental viral ASMR. "
            "Three unusual soft synthetic objects. "
            "Slow motion slicing or deformation."
        )
    }

    return contexts.get(day, contexts["Monday"])


# =========================
# METADATA GENERATION
# =========================
def generate_metadata(video_context: str):
    prompt = f"""
You are a YouTube SEO expert specializing in ASMR content.

Generate:
1. A catchy YouTube title (max 70 characters)
2. A YouTube description (2 short paragraphs, calming tone)
3. Exactly 10 high-quality SEO tags

Video context:
{video_context}

Return ONLY valid JSON in this format:
{{
  "title": "...",
  "description": "...",
  "tags": ["tag1", "tag2"]
}}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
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
# UPLOAD VIDEO
# =========================
def upload_video():
    youtube = get_youtube_client()

    video_context = get_video_context()
    metadata = generate_metadata(video_context)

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
        media_body=MediaFileUpload(
            "asmr_video.mp4",  # replace dynamically if needed
            resumable=True
        )
    )

    response = request.execute()
    print("Uploaded Video ID:", response["id"])
    print("Context Used:", video_context)


# =========================
# ENTRY POINT
# =========================
def main():
    upload_video()


if __name__ == "__main__":
    main()
