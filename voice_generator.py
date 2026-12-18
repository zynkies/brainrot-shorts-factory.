import os
import subprocess
import urllib.request
from pathlib import Path

VOICE_DIR = Path("models")
MODEL = VOICE_DIR / "en_US-lessac-medium.onnx"
CONFIG = VOICE_DIR / "en_US-lessac-medium.onnx.json"
BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium"

def ensure_voice():
    VOICE_DIR.mkdir(exist_ok=True)
    for path, name in [(MODEL, "en_US-lessac-medium.onnx"),
                       (CONFIG, "en_US-lessac-medium.onnx.json")]:
        if not path.exists():
            url = f"{BASE}/{name}"
            print(f"Downloading free Piper voice model: {name}")
            urllib.request.urlretrieve(url, path)
    return MODEL

def make_voice(text, output_path):
    model = ensure_voice()
    command = ["piper", "--model", str(model), "--output_file", str(output_path)]
    subprocess.run(command, input=text, text=True, check=True)
