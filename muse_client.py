"""Small client for the muse.ai video API (https://muse.ai/api).

Setup:
    pip install requests
    export MUSE_KEY="your_key"      # Windows: set MUSE_KEY=your_key
Get the key in the muse.ai app (Settings) or with login() below.

Usage:
    python muse_client.py list
    python muse_client.py upload video.mp4 [private|hidden|unlisted|public]
    python muse_client.py get SVID
    python muse_client.py delete FID
    python muse_client.py collections
    python muse_client.py transcribe audio.wav
"""
import os
import sys
import time
import requests

BASE = "https://muse.ai/api"       # videos + collections
AI = "https://api.muse.ai"         # speech and other AI endpoints
HEADERS = {"Key": os.environ.get("MUSE_KEY", "")}


def _out(r):
    r.raise_for_status()
    try:
        return r.json()
    except ValueError:
        return {"status": r.status_code}


def login(email, password):
    """Get an API key with your muse.ai email and password."""
    r = requests.post(f"{BASE}/auth/login", json={"email": email, "passwd": password})
    return _out(r)["key"]


def upload(path, visibility="private", collection=None):
    params = {"visibility": visibility}
    if collection:
        params["collection"] = collection
    with open(path, "rb") as f:
        r = requests.post(f"{BASE}/files/upload", headers=HEADERS,
                          params=params, files={"file": f})
    return _out(r)


def list_videos():
    return _out(requests.get(f"{BASE}/files/videos", headers=HEADERS))


def get_video(svid):
    return _out(requests.get(f"{BASE}/files/videos/{svid}", headers=HEADERS))


def update_video(fid, **fields):  # title=, description=, visibility=
    return _out(requests.post(f"{BASE}/files/set/{fid}", headers=HEADERS, json=fields))


def delete_video(fid):
    return _out(requests.delete(f"{BASE}/files/delete/{fid}", headers=HEADERS))


def list_collections():
    return _out(requests.get(f"{BASE}/files/collections", headers=HEADERS))


def create_collection(name, visibility="private"):
    return _out(requests.post(f"{BASE}/files/collections", headers=HEADERS,
                              json={"name": name, "visibility": visibility}))


def add_to_collection(scid, svid):
    return _out(requests.post(f"{BASE}/files/collections/{scid}/add",
                              headers=HEADERS, json={"svid": svid}))


def transcribe(path, wait=5):
    """Speech to text. Starts a job, then polls until done."""
    with open(path, "rb") as f:
        job = _out(requests.post(f"{AI}/speech", headers=HEADERS, files={"file": f}))
    while True:
        res = _out(requests.get(f"{AI}/speech/{job['id']}", headers=HEADERS))
        if res.get("status") != "pending":
            return res
        time.sleep(wait)


if __name__ == "__main__":
    if not HEADERS["Key"]:
        sys.exit("Set MUSE_KEY first.")
    cmd, *args = sys.argv[1:] or ["list"]
    actions = {
        "list": lambda: list_videos(),
        "upload": lambda: upload(args[0], *(args[1:2])),
        "get": lambda: get_video(args[0]),
        "delete": lambda: delete_video(args[0]),
        "collections": lambda: list_collections(),
        "transcribe": lambda: transcribe(args[0]),
    }
    print(actions[cmd]())
