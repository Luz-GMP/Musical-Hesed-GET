"""Profundidade (Depth Anything V2 small) das placas novas P09–P26 da MM-07. LOCAL."""
import numpy as np
from pathlib import Path
from PIL import Image
from transformers import pipeline
R = Path(__file__).resolve().parents[2]
pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=-1)
for n in range(9, 27):
    out = R / f"_isaac/out/depth/MM07-P{n:02d}_depth_raw.png"
    if out.exists(): continue
    im = Image.open(R / f"storyboards/MM-07/camadas-gravura-v01/cenas/MM07-P{n:02d}.png").convert("RGB")
    im = im.resize((1920, 1080), Image.LANCZOS)
    d = np.asarray(pipe(im)["depth"].resize(im.size, Image.BICUBIC), np.float32)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    Image.fromarray((d * 255).astype(np.uint8)).save(out); print("ok", n, flush=True)
