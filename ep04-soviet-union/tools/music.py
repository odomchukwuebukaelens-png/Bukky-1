"""Build the music bed: chapter cues with crossfades, then duck under the narration.
usage: python3 -I tools/music.py   -> build/music_ducked.wav"""
import json, subprocess
T = json.load(open("timeline.json")); DUR = T["duration"]
CUES = [  # (start_sec, end_sec, file)
    (0, 78, "mcl__Teller_of_the_Tales.mp3"),        # intro: 1985 peak -> 1991
    (78, 200, "mcl__Five_Armies.mp3"),              # 1917 revolution
    (200, 305, "mcl__Clash_Defiant.mp3"),           # civil war, Warsaw 1920
    (305, 459, "mcl__Dark_Times.mp3"),              # Stalin, famine, terror
    (459, 647, "mcl__Unholy_Knight.mp3"),           # pact, Barbarossa, Stalingrad
    (647, 741, "mcl__Heroic_Age.mp3"),              # Kursk to Berlin, Yalta
    (741, 866, "mcl__Echoes_of_Time_v2.mp3"),       # Cold War begins, Korea, Sputnik
    (866, 935, "mcl__Volatile_Reaction.mp3"),       # Cuban missile crisis
    (935, 1071, "mcl__Lord_of_the_Land.mp3"),       # Brezhnev, oil money, Afghanistan
    (1071, 1207, "mcl__Intrepid.mp3"),              # Gorbachev, Chernobyl, nationalities
    (1207, 1307, "mcl__Achilles.mp3"),              # 1989-1991 collapse
    (1307, DUR, "mcl__Teller_of_the_Tales.mp3"),    # why it fell
]
XF = 3.0
inputs, filt, labels = [], [], []
for i, (a, b, f) in enumerate(CUES):
    inputs += ["-stream_loop", "-1", "-i", f"music/{f}"]
    d = b - a + (XF if i < len(CUES) - 1 else 0)
    filt.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{d:.3f},asetpts=PTS-STARTPTS,"
                f"afade=t=in:d={XF if i else 0.5},afade=t=out:st={d - XF:.3f}:d={XF},adelay={int(a*1000)}|{int(a*1000)}[m{i}]")
    labels.append(f"[m{i}]")
n = len(CUES)
filt.append("".join(labels) + f"amix=inputs={n}:normalize=0,loudnorm=I=-24:TP=-3:LRA=12,apad=whole_dur={DUR}[music]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[music]", "-t", str(DUR), "-ar", "44100", "-ac", "2", "build/music.wav"], check=True)
# duck under narration (sidechain): music drops ~8 dB while the narrator speaks
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "build/music.wav", "-i", "narration.wav", "-filter_complex",
                "[1:a]aformat=channel_layouts=stereo,volume=1.0[sc];[0:a][sc]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=600:makeup=1[d]",
                "-map", "[d]", "-t", str(DUR), "build/music_ducked.wav"], check=True)
print("music ok", DUR)
