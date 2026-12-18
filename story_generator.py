import json
import os
import re
import urllib.error
import urllib.request

FALLBACK_STORIES = [
    {
        "title": "He Stole His Best Friend's Crown",
        "description": "A ridiculous animated betrayal story with a twist. #shorts #animation #brainrot",
        "characters": [
            {"name": "Bongo", "kind": "purple round creature", "color": "#8B5CF6"},
            {"name": "Zuzu", "kind": "orange round creature", "color": "#F97316"}
        ],
        "scenes": [
            {"visual": "Bongo proudly shows Zuzu a shiny golden crown", "caption": "Bongo trusted Zuzu with his biggest secret."},
            {"visual": "Zuzu secretly reaches for the crown while Bongo looks away", "caption": "But Zuzu had a different plan."},
            {"visual": "Zuzu runs away wearing the crown as Bongo looks shocked", "caption": "He stole the crown and claimed the throne!"},
            {"visual": "A tiny mirror reveals a hidden message on the crown", "caption": "Then Bongo noticed something strange..."},
            {"visual": "The crown opens and reveals a tiny toy crown inside", "caption": "The crown was fake. Bongo had switched it!"},
            {"visual": "Bongo and Zuzu stare at each other as a giant cardboard crown falls", "caption": "And the real king was watching all along."}
        ],
        "narration": "Bongo trusted Zuzu with his biggest secret. He showed him the golden crown. But Zuzu had a different plan. He grabbed the crown and ran, declaring himself king. Bongo looked completely shocked. Then he noticed something strange. The crown had a hidden message. It was fake! Bongo had switched it before Zuzu arrived. But wait. The real king had been watching the whole time."
    }
]

def _clean_story(data):
    if isinstance(data, list):
        data = data[0]
    title = str(data.get("title", "The Biggest Betrayal")).strip()[:90]
    narration = re.sub(r"\s+", " ", str(data.get("narration", ""))).strip()
    scenes = data.get("scenes", [])
    characters = data.get("characters", [])
    if len(scenes) < 4 or not narration:
        raise ValueError("AI response did not contain enough scenes or narration.")
    scenes = scenes[:7]
    normalized_scenes = []
    for s in scenes:
        normalized_scenes.append({
            "visual": str(s.get("visual", "A dramatic cartoon scene"))[:180],
            "caption": str(s.get("caption", ""))[:100]
        })
    normalized_chars = []
    palette = ["#8B5CF6", "#F97316", "#06B6D4"]
    for i, c in enumerate(characters[:3]):
        normalized_chars.append({
            "name": str(c.get("name", f"Character {i+1}"))[:24],
            "kind": str(c.get("kind", "round whimsical creature"))[:50],
            "color": str(c.get("color", palette[i % len(palette)]))
        })
    if not normalized_chars:
        normalized_chars = FALLBACK_STORIES[0]["characters"]
    description = str(data.get("description", "An original animated story. #shorts #animation"))[:400]
    return {"title": title, "description": description, "characters": normalized_chars,
            "scenes": normalized_scenes, "narration": narration}

def generate_story(seed):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY missing; using built-in original fallback story.")
        return _clean_story(FALLBACK_STORIES[seed % len(FALLBACK_STORIES)])

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    prompt = f"""
Create ONE original, family-friendly, absurd 3D-cartoon brainrot short story.
Theme: a shocking friendship betrayal followed by a clever plot twist.
Seed: {seed}. Do not use existing copyrighted characters, brands, memes, or catchphrases.
Make a clear beginning, escalation, betrayal, and surprising but understandable ending.
Narration should be 75 to 105 words, suitable for about 30-40 seconds.
Return ONLY valid JSON, no markdown, with this exact structure:
{{
 "title":"short catchy title",
 "description":"one-sentence description and relevant hashtags",
 "characters":[{{"name":"original name","kind":"visual creature description","color":"#RRGGBB"}}],
 "scenes":[{{"visual":"one concise visual action","caption":"short on-screen caption"}}],
 "narration":"complete narration"
}}
Use 5 or 6 scenes. Use 2 or 3 original characters. Keep all content non-violent and suitable for a general audience.
"""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {"contents": [{"parts": [{"text": prompt}]}],
               "generationConfig": {"temperature": 0.95, "responseMimeType": "application/json"}}
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode())
        text = result["candidates"][0]["content"]["parts"][0]["text"]
        return _clean_story(json.loads(text))
    except Exception as exc:
        print(f"Gemini generation failed ({exc}); using built-in fallback story.")
        return _clean_story(FALLBACK_STORIES[seed % len(FALLBACK_STORIES)])
