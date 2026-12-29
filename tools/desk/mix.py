"""Sound mix for desk videos: VO + barely-audible paper/pencil + one soft woosh per camera move
(peaking at the fastest moment) + music at one steady level (no ducking), except under archive-sound clips.
usage: python3 mix.py vo.wav events.json out.wav music1.mp3[,music2.mp3...]
optional: SYNC=intervals.json ([[t0, t1], ...] seconds): stretches of the "vo" track that are native archive
sound. They are levelled on their own (speech level, close to the narrator) and the music dips under them.
"""
import json
import os
import subprocess
import sys

import numpy as np

SR = 48000
SND = os.environ.get("SND", "/tmp/claude-0/-home-user-Bukky-1/b2163797-7b0f-5cb9-802d-21263e8476b5/scratchpad/ext/papercut/engine/sounds")


def load(p):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).copy()


def db(x):
    return 10 ** (x / 20)


SFX = {  # name: (files, gain dB, align: 'peak' puts the loudest sample on the event time)
    "woosh": (["es_whoosh_soft.wav", "es_whoosh_paper.wav"], -27, "peak"),
    "woosh_soft": (["es_whoosh_flick.wav"], -33, "peak"),
    "paper": (["k_card-place-1.wav", "k_card-place-2.wav", "k_card-place-3.wav", "k_card-place-4.wav"], -31, "start"),
    "pencil": (["k_scratch_002.wav"], -36, "start"),
    "marker": (["k_card-slide-1.wav", "k_card-slide-3.wav"], -37, "start"),
}


def main():
    vo_p, ev_p, out, music = sys.argv[1:5]
    vo = load(vo_p)
    n = len(vo)
    fx = np.zeros(n, np.float32)
    bank = {k: [load(os.path.join(SND, f)) for f in v[0]] for k, v in SFX.items()} if json.load(open(ev_p)) else {}
    rng = np.random.default_rng(3)
    last = {}
    for e in json.load(open(ev_p)):
        k = e["sfx"]
        if k not in bank:
            continue
        if e["t"] - last.get(k, -9) < 0.35:              # never stack the same sound
            continue
        last[k] = e["t"]
        s = bank[k][rng.integers(len(bank[k]))]
        g = db(SFX[k][1] + rng.uniform(-1.5, 1.5))
        if k in ("pencil", "marker"):                      # stretch-less: just fade to the stroke length
            L = int(min(len(s), max(0.25, e.get("dur", 0.6)) * SR))
            s = s[:L] * np.linspace(1, 0, L) ** 0.5
        off = int(e["t"] * SR) - (int(np.argmax(np.abs(s))) if SFX[k][2] == "peak" else 0)
        a, b = max(0, off), min(n, off + len(s))
        if b > a:
            fx[a:b] += s[a - off:b - off] * g
    # music: tracks back to back with 4 s crossfades, one steady level
    tracks = [load(p) for p in music.split(",")]
    mus = tracks[0]
    xf = 4 * SR
    for t in tracks[1:]:
        ramp = np.linspace(0, 1, xf, dtype=np.float32)
        mus = np.concatenate([mus[:-xf], mus[-xf:] * (1 - ramp) + t[:xf] * ramp, t[xf:]])
    while len(mus) < n:
        mus = np.concatenate([mus, mus])
    mus = mus[:n]
    rms = np.sqrt(np.mean(mus[: min(n, 120 * SR)] ** 2)) + 1e-9
    mus = mus / rms * db(-35)                              # steady bed, well under the voice
    fade = int(3 * SR)
    mus[:fade] *= np.linspace(0, 1, fade)
    mus[-fade:] *= np.linspace(1, 0, fade)
    sync = json.load(open(os.environ["SYNC"])) if os.environ.get("SYNC") else []
    is_sync = np.zeros(n, bool)
    for t0, t1 in sync:
        is_sync[int(t0 * SR):int(t1 * SR)] = True
    nar = vo[(vo != 0) & ~is_sync]
    vrms = np.sqrt(np.mean(nar ** 2)) + 1e-9
    out_vo = vo / vrms * db(-19)
    duck = np.ones(n, np.float32)
    for t0, t1 in sync:
        a, b = int(t0 * SR), min(n, int(t1 * SR))
        seg = vo[a:b]
        loud = seg[np.abs(seg) > 0.01]
        srms = np.sqrt(np.mean(loud ** 2)) + 1e-9 if len(loud) else 1.0
        out_vo[a:b] = seg / srms * db(-18)
        r = int(0.6 * SR)                                  # music dips 12 dB, 0.6 s ramps either side
        lo = db(-12)
        duck[a:b] = lo
        pa = max(0, a - r); duck[pa:a] = np.minimum(duck[pa:a], np.linspace(1, lo, a - pa))
        pb = min(n, b + r); duck[b:pb] = np.minimum(duck[b:pb], np.linspace(lo, 1, pb - b))
    vo = out_vo
    mus = mus * duck
    mix = vo + fx + mus
    pk = np.abs(mix).max()
    if pk > 0.97:
        mix *= 0.97 / pk
    st = np.repeat(mix[:, None], 2, 1).astype(np.float32)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_s16le", out], input=st.tobytes(), check=True)
    print("mix", out, f"{n / SR / 60:.2f} min")


if __name__ == "__main__":
    main()
