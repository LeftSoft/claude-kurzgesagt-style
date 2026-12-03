"""Minimal ElevenLabs client. The key comes only from the ELEVENLABS_API_KEY environment variable."""
import json, os, sys, urllib.request, urllib.error

def _key():
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k:
        sys.exit("Set ELEVENLABS_API_KEY first.")
    return k

def get(path):
    r = urllib.request.Request("https://api.elevenlabs.io" + path, headers={"xi-api-key": _key()})
    try:
        with urllib.request.urlopen(r, timeout=60) as f:
            return f.status, json.loads(f.read())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]

def post(path, body, raw=False):
    r = urllib.request.Request("https://api.elevenlabs.io" + path, data=json.dumps(body).encode("utf-8"),
                               headers={"xi-api-key": _key(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=300) as f:
            d = f.read()
            return f.status, (d if raw else json.loads(d))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:400]
