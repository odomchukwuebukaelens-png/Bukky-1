"""Generate per-beat voiceover via ai33.pro (Pavlo, ElevenLabs) and record durations."""
import json, os, sys, subprocess, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(__file__))
import ai33

VOICE = "elevenlabs_5nGIpKQWEmhylnRK4h9b"  # Pavlo - Warm Ukrainian Baritone
SPEED = 1.1

def one(beat, outdir):
    path = f"{outdir}/beat_{beat['id']:03d}.mp3"
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return beat["id"], path
    for attempt in range(12):
        try:
            tid = ai33.tts(beat["text"], VOICE, f"vo_{beat['id']:03d}", SPEED)
            t = ai33.wait(tid, every=4)
            if t["status"] == "done":
                ai33.download(t["metadata"]["audio_url"], path)
                if t["metadata"].get("json_url"):
                    try: ai33.download(t["metadata"]["json_url"], path[:-4] + ".json")
                    except Exception as e: print("json fail", beat["id"], e, flush=True)
                return beat["id"], path
            print("error", beat["id"], t.get("error_message"), flush=True)
        except Exception as e:
            print("retry", beat["id"], e, flush=True)
            import time; time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"beat {beat['id']} failed")

if __name__ == "__main__":
    beats_path, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    beats = json.load(open(beats_path, encoding="utf-8"))
    with cf.ThreadPoolExecutor(3) as ex:
        for i, p in ex.map(lambda b: one(b, outdir), beats):
            print("ok", i, flush=True)
