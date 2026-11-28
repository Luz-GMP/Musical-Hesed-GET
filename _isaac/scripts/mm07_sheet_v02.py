"""folha de contato de PNGs de uma pasta (LOCAL). uso: python mm07_sheet_v02.py pasta saida.jpg [colunas] [largura]"""
import sys, glob, numpy as np
from PIL import Image, ImageDraw
fs = sorted(glob.glob(sys.argv[1] + "/*.png")); c = int(sys.argv[3]) if len(sys.argv) > 3 else 3; w = int(sys.argv[4]) if len(sys.argv) > 4 else 480
h = w * 9 // 16; t = []
for f in fs:
    im = Image.open(f).convert("RGB").resize((w, h)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 70, 12], fill=(0, 0, 0)); d.text((2, 1), f[-12:-4], fill=(255, 80, 80)); t.append(np.asarray(im))
while len(t) % c: t.append(np.zeros_like(t[0]))
Image.fromarray(np.vstack([np.hstack(t[i:i + c]) for i in range(0, len(t), c)])).save(sys.argv[2], quality=85)
