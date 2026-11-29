"""Minimal ai33.pro client. Auth is injected by the proxy; we send a dummy key."""
import json, sys, time, urllib.request, urllib.parse, uuid
BASE = "https://api.ai33.pro"
H = {"xi-api-key": "sk-dummy", "User-Agent": "curl/8.5.0"}

def _req(url, data=None, headers=None, method=None):
    r = urllib.request.Request(url, data=data, headers={**H, **(headers or {})}, method=method)
    with urllib.request.urlopen(r, timeout=120) as f:
        return f.read()

def get_task(tid):
    return json.loads(_req(f"{BASE}/v1/task/{tid}"))

def wait(tid, every=5, timeout=3600):
    t0 = time.time()
    while time.time() - t0 < timeout:
        t = get_task(tid)
        if t["status"] in ("done", "error"):
            return t
        time.sleep(every)
    raise TimeoutError(tid)

def tts(text, voice_id, file_name="out", speed=1.0):
    b = uuid.uuid4().hex
    parts = []
    for k, v in {"text": text, "voice_id": voice_id, "speed": str(speed),
                 "with_transcript": "true", "file_name": file_name}.items():
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n')
    body = ("".join(parts) + f"--{b}--\r\n").encode()
    d = json.loads(_req(f"{BASE}/v3/text-to-speech", body,
                        {"Content-Type": f"multipart/form-data; boundary={b}"}))
    if not d.get("success"):
        raise RuntimeError(d)
    return d["task_id"]

def download(url, path):
    r = urllib.request.Request(url, headers={"User-Agent": "curl/8.5.0"})
    with urllib.request.urlopen(r, timeout=300) as f, open(path, "wb") as o:
        o.write(f.read())

if __name__ == "__main__":
    # usage: ai33.py fetch <task_id> <out_prefix>
    if sys.argv[1] == "fetch":
        t = wait(sys.argv[2])
        if t["status"] != "done":
            sys.exit(f"error: {t}")
        m = t.get("metadata") or {}
        print(json.dumps({k: v for k, v in t.items() if k != "metadata"})[:300], list(m))
        for key, ext in (("audio_url", "mp3"), ("json_url", "json"), ("srt_url", "srt")):
            if m.get(key):
                download(m[key], f"{sys.argv[3]}.{ext}")
