"""Narration of the film: one request to the Gemini API, one take. narrate.py <output.wav> [narration.json]
The key comes from GEMINI_API_KEY or from the env file named in KEYFILE. It is never printed or stored."""
import base64, io, json, os, sys, wave
from urllib.error import HTTPError
from urllib.request import Request, urlopen
N = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "narration.json"))); key = os.environ.get("GEMINI_API_KEY", "").strip()
if not key: key = next(l.partition("=")[2].strip().strip("\"'") for l in open(os.environ["KEYFILE"], encoding="utf-8-sig") if l.startswith("GEMINI_API_KEY="))
text = "\n\n".join(s[1] for s in N["scenes"])
body = json.dumps({"model": N["model"], "input": [{"type": "user_input", "content": [{"type": "text", "text": text, "annotations": [{"type": "speech_metadata", "style": N["style"]}]}]}],
    "response_format": {"type": "audio", "mime_type": "audio/wav", "sample_rate": 24000}, "generation_config": {"speech_config": [{"voice": N["voice"]}]}, "stream": False}).encode()
try: r = json.load(urlopen(Request("https://generativelanguage.googleapis.com/v1beta/interactions", data=body, headers={"x-goog-api-key": key, "Content-Type": "application/json"}), timeout=110))
except HTTPError as e: sys.exit(f"HTTP {e.code}: " + e.read().decode()[:400].replace(key, "[hidden]"))
d = r.get("output_audio", {}).get("data") or next(i["data"] for s in r.get("steps", []) if s.get("type") == "model_output" for i in s.get("content", []) if i.get("type") == "audio")
b = base64.b64decode(d); w = wave.open(io.BytesIO(b)); open(sys.argv[1], "wb").write(b); print(sys.argv[1], "%.2f s" % (w.getnframes() / w.getframerate()))
