#!/usr/bin/env python3
"""Build the background-music bed for one episode from the rotating library.

usage: python3 tools/make_music.py videos/<ep> <duration_s> [Track_A Track_B ...]

Without track names, picks 3 tracks from media/music_lib that the most recent
episodes did not use (read from videos/*/music.json), so every video gets a
different mix. Each track is levelled to the same loudness, the playlist is
chained with 4 s crossfades and repeated until it covers the episode, and the
result goes to engine/public/audio/music.mp3. The chosen tracks are saved to
videos/<ep>/music.json for the credits.
"""
import json, os, subprocess, sys, glob, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = f"{ROOT}/media/music_lib"
TARGET_MEAN = -35.0   # dB, the level the mix already used under the voice
XF = 4                # crossfade seconds

TITLES = {  # file stem -> credit title (all Kevin MacLeod, incompetech.com, CC BY 4.0)
    "Dark_Times": "Dark Times", "Despair_and_Triumph": "Despair and Triumph",
    "Echoes_of_Time_v2": "Echoes of Time v2", "Lightless_Dawn": "Lightless Dawn",
    "Long_Note_Two": "Long Note Two", "Long_Note_Three": "Long Note Three",
    "Long_Note_Four": "Long Note Four", "Ossuary_5_-_Rest": "Ossuary 5 - Rest",
    "Ossuary_6_-_Air": "Ossuary 6 - Air",
}

def probe(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))

def mean_db(f):
    out = subprocess.run(["ffmpeg", "-i", f, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.search(r"mean_volume: (-?[\d.]+)", out).group(1))

def recent_use():
    used = []
    for m in sorted(glob.glob(f"{ROOT}/videos/*/music.json"), key=os.path.getmtime, reverse=True):
        used.append(json.load(open(m))["tracks"])
    return used

BANNED = {"Long_Note_Four"}  # user asked never to use this track again

def main():
    ep, dur = sys.argv[1].rstrip("/"), float(sys.argv[2])
    stems = sorted(s for s in (os.path.splitext(os.path.basename(f))[0] for f in glob.glob(f"{LIB}/*.mp3")) if s not in BANNED)
    if len(sys.argv) > 3:
        pick = [p for p in sys.argv[3:] if p not in BANNED]
    else:
        recent = recent_use()
        # least recently used first; a track never used counts as oldest
        def age(s):
            for i, tr in enumerate(recent):
                if s in tr: return i
            return 999
        pick = sorted(stems, key=lambda s: (-age(s), stems.index(s)))[:3]
    files = [f"{LIB}/{s}.mp3" for s in pick]
    # repeat the playlist until it covers the episode
    seq, total = [], 0.0
    while total < dur + 5:
        for f in files:
            seq.append(f); total += probe(f) - XF
            if total >= dur + 5: break
    inputs, chains = [], []
    for i, f in enumerate(seq):
        inputs += ["-i", f]
        gain = TARGET_MEAN - mean_db(f)
        chains.append(f"[{i}]volume={gain:.1f}dB,aresample=48000,aformat=channel_layouts=stereo[s{i}]")
    cur = "s0"
    for i in range(1, len(seq)):
        chains.append(f"[{cur}][s{i}]acrossfade=d={XF}:c1=tri:c2=tri[x{i}]"); cur = f"x{i}"
    chains.append(f"[{cur}]atrim=0:{dur + 2}[out]")
    out = f"{ROOT}/engine/public/audio/music.mp3"
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chains), "-map", "[out]", "-b:a", "192k", out])
    json.dump({"tracks": pick, "credit": [TITLES.get(s, s.replace("_", " ")) for s in pick]},
              open(f"{ep}/music.json", "w"), ensure_ascii=False, indent=1)
    print("music:", ", ".join(pick), f"-> {out} ({probe(out):.0f} s, {len(seq)} segments)")

if __name__ == "__main__":
    main()
