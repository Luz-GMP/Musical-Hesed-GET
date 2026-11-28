import sys, numpy as np, subprocess, math
sys.path.insert(0, __file__.rsplit("scripts", 1)[0] + "scripts")
from parallax import prep, render
q, out = sys.argv[1], sys.argv[2]
im, d = prep(f"bases/MM05_Q{q}_crop.png", f"out/depth/MM05_Q{q}_depth.png")
W, H, FPS, T = 960, 540, 30, 4.0                               # baixa resolução, só validar
p = subprocess.Popen(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-",
                      "-c:v","libx264","-crf","22","-pix_fmt","yuv420p",out], stdin=subprocess.PIPE)
for f in range(int(T * FPS)):
    u = f / (T * FPS); e = u * u * (3 - 2 * u)
    fr = render(im, d, (-0.012 + 0.024 * e, 0.0, 0.0), W, H, zoom=0.5)   # travelling lateral
    p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print("ok", out)
