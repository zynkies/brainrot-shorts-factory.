import json
import os
import random
import re
import subprocess
import sys
from pathlib import Path

from story_generator import generate_story
from voice_generator import make_voice
from video_renderer import render_video
from youtube_upload import upload_video

OUT = Path("output")
OUT.mkdir(exist_ok=True)

def run():
    seed = random.randint(1000, 999999)
    print(f"Starting Shorts Factory; seed={seed}")
    story = generate_story(seed)
    (OUT / "story.json").write_text(json.dumps(story, indent=2), encoding="utf-8")
    print("Story:", story["title"])

    audio_path = OUT / "narration.wav"
    make_voice(story["narration"], audio_path)

    video_path = OUT / "short.mp4"
    render_video(story, audio_path, video_path)
    print(f"Rendered: {video_path}")

    if os.getenv("YOUTUBE_CLIENT_ID") and os.getenv("YOUTUBE_CLIENT_SECRET") and os.getenv("YOUTUBE_REFRESH_TOKEN"):
        upload_video(video_path, story)
    else:
        print("YouTube OAuth secrets are not configured; video will be saved as a workflow artifact.")

if __name__ == "__main__":
    run()
