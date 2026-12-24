"""Sound mix for desk videos: VO + barely-audible paper/pencil + one soft woosh per camera move
(peaking at the fastest moment) + music at one steady level (no ducking).
usage: python3 mix.py vo.wav events.json out.wav music1.mp3[,music2.mp3...]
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
    bank = {k: [load(os.path.join(SND, f)) for f in v[0]] for k, v in SFX.items()}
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
    vrms = np.sqrt(np.mean(vo[vo != 0] ** 2)) + 1e-9
    vo = vo / vrms * db(-19)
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
