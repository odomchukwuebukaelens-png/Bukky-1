"""Prepare the named sound palette in build/sfx/ from the CC0 BigSoundBank library (../sfx_lib).
Each entry: name -> (id, start, length, ffmpeg filter). Composite sounds are mixed from several."""
import subprocess, os
L = "../sfx_lib"
os.makedirs("build/sfx", exist_ok=True)
ONE = {  # name: (id, ss, dur, extra filter)
    "march": ("3023", 0.5, 6, "volume=1.4"), "gallop": ("0611", 1, 6, "volume=1.2"), "fire": ("0987", 2, 10, "volume=1.3"),
    "crowd": ("0108", 0, 8, "volume=1.2"), "riot": ("3391", 5, 10, "volume=1.1"), "murmur": ("3515", 5, 10, "volume=0.9"),
    "wind": ("0146", 3, 10, "volume=1.2"), "waves": ("1448", 5, 10, "volume=1.0"), "creak": ("3417", 0, 2, "volume=1.0"),
    "paper": ("2796", 0, 2.5, "volume=1.4"), "page": ("0164", 0, 1.6, "volume=1.4"), "coins": ("0193", 0.3, 2.2, "volume=1.2"),
    "drum": ("2402", 0, 4, "volume=1.0"), "bugle": ("3263", 0, 1.6, "volume=0.8"), "heart": ("0218", 0, 4, "volume=1.6"),
    "thunder": ("3113", 0, 5, "volume=1.0"), "sword": ("0129", 0.2, 1.6, "volume=1.3"), "gong": ("1484", 0, 6, "volume=0.9"),
    "bell": ("0135", 0, 6, "volume=1.0"), "toll": ("3446", 0, 3, "volume=1.0"), "train": ("3009", 10, 8, "volume=1.2"),
    "whistle": ("3316", 0, 3.5, "volume=0.8"), "morse": ("1918", 0, 3, "volume=0.7"), "typing": ("2839", 0, 3, "volume=0.9"),
    "chains": ("0359", 0, 2, "volume=1.3"), "gunshot": ("2853", 0, 1.6, "volume=1.0"), "steps_snow": ("3363", 2, 6, "volume=1.2"),
    "rowing": ("1513", 3, 6, "volume=1.0"), "trucks": ("2849", 3, 8, "volume=1.0"), "explosion": ("1807", 0, 1.2, "volume=1.0"),
    "plane": ("3006", 0, 8, "volume=1.2"), "heli": ("0264", 0, 5, "volume=1.1"), "siren": ("3259", 0, 9, "volume=0.9"),
    "radio": ("0313", 0, 3.8, "volume=0.9"), "beep": ("2632", 0, 0.34, "volume=1.0"), "countdown": ("1144", 0, 12, "volume=0.9"),
    "tank": ("2848", 3, 8, "bass=g=8,lowpass=f=1500,volume=1.5"),
    "cannon": ("1023", 0, 4, "bass=g=10,lowpass=f=1800,volume=1.6"), "applause": ("0019", 0, 5, "volume=0.9"), "punch": ("2460", 0, 1, "volume=1.2"),
}
def render(name, iid, ss, dur, flt):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ss), "-t", str(dur), "-i", f"{L}/{iid}.mp3", "-af",
                    f"aresample=44100,pan=mono|c0=0.5*c0+0.5*c1,loudnorm=I=-20:TP=-2,{flt},afade=t=out:st={max(0, dur - 0.4)}:d=0.4",
                    "-ar", "44100", "-ac", "1", f"build/sfx/{name}.wav"], check=True)
for n, a in ONE.items(): render(n, *a)
# composites: battle bed (crowd shouts + musket shots + sword + distant blasts), volley, mourning
subprocess.run(["ffmpeg", "-y", "-loglevel", "error",
    "-i", "build/sfx/riot.wav", "-i", "build/sfx/gunshot.wav", "-i", "build/sfx/gunshot.wav", "-i", "build/sfx/sword.wav", "-i", "build/sfx/cannon.wav", "-i", "build/sfx/march.wav",
    "-filter_complex", "[0]lowpass=f=2500,volume=0.7[a];[1]adelay=700,lowpass=f=3000,volume=0.6[b];[2]adelay=2300,lowpass=f=3000,volume=0.5[c];[3]adelay=1500,volume=0.8[d];"
    "[4]adelay=3600,volume=0.6[e];[5]volume=0.6[f];[a][b][c][d][e][f]amix=inputs=6:normalize=0:duration=longest,atrim=0:8,afade=t=out:st=7.4:d=0.6",
    "build/sfx/battle.wav"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *sum([["-i", "build/sfx/gunshot.wav"] for _ in range(5)], []),
    "-filter_complex", "".join(f"[{i}]adelay={i * 90 + (i % 2) * 40},volume=0.5[g{i}];" for i in range(5)) + "".join(f"[g{i}]" for i in range(5)) + "amix=inputs=5:normalize=0,lowpass=f=2600,aecho=0.8:0.6:120:0.3",
    "build/sfx/volley.wav"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "build/sfx/toll.wav", "-i", "build/sfx/murmur.wav", "-i", "build/sfx/gong.wav",
    "-filter_complex", "[0]volume=1.0[a];[1]lowpass=f=1200,volume=0.45[b];[2]volume=0.5[c];[a][b][c]amix=inputs=3:normalize=0:duration=longest,atrim=0:6,afade=t=out:st=5:d=1",
    "build/sfx/mourn.wav"], check=True)
# machine-gun burst: 8 quick shots
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *sum([["-i", "build/sfx/gunshot.wav"] for _ in range(8)], []),
    "-filter_complex", "".join(f"[{i}]atrim=0:0.4,adelay={i * 110},volume=0.45[g{i}];" for i in range(8)) + "".join(f"[g{i}]" for i in range(8)) + "amix=inputs=8:normalize=0,lowpass=f=3200",
    "build/sfx/mg.wav"], check=True)
print("sfx palette:", sorted(os.listdir("build/sfx")))
