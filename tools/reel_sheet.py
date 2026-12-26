"""reel_sheet.py video step out.jpg : frames every <step> s, 8 per row, labelled with time"""
import sys, subprocess, numpy as np, cv2
src, step, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
d = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src]))
W, H = 240, 180
raw = subprocess.run(["ffmpeg","-v","error","-i",src,"-vf",f"fps=1/{step},scale={W}:{H}","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
fr = np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).copy()
for i,f in enumerate(fr): cv2.putText(f, f"{i*step+step/2:.0f}", (3,16), 0, 0.5, (0,0,255), 2)
n=len(fr); cols=10
pad=(-n)%cols; fr=np.concatenate([fr,np.zeros((pad,H,W,3),np.uint8)]) if pad else fr
cv2.imwrite(out, np.vstack([np.hstack(fr[i:i+cols]) for i in range(0,len(fr),cols)]), [cv2.IMWRITE_JPEG_QUALITY, 70])
print(out, n)
