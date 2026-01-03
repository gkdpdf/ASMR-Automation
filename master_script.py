import subprocess
import time
import sys


def run_script(script_name):
    print(f"\n[INFO] Running {script_name} ...")

    result = subprocess.run(
        [sys.executable, script_name],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print(f"[ERROR] Script failed: {script_name}")
        print("[STDERR]")
        print(result.stderr)
        sys.exit(1)

    if result.stdout:
        print("[STDOUT]")
        print(result.stdout)

    print(f"[OK] Finished {script_name}")


def main():
    print("[PIPELINE] STARTED")

    # 1) Create task
    run_script("main.py")

    # 2) Wait 2 minutes
    wait_seconds = 600
    print(f"[INFO] Waiting {wait_seconds} seconds for video generation...")
    time.sleep(wait_seconds)

    # 3) Fetch video URL
    run_script("get_video.py")

    # 4) Upload to YouTube
    run_script("youtube_upload.py")

    print("[PIPELINE] COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
