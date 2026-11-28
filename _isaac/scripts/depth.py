"""Mapa de profundidade (Depth Anything V2 small) para parallax 2.5D.
Uso: python depth.py <imagem.png> <saida_depth.png>   (branco = perto)"""
import sys, numpy as np
from PIL import Image
from transformers import pipeline

def depth_map(path):
    pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=-1)
    im = Image.open(path).convert("RGB")
    d = np.asarray(pipe(im)["depth"].resize(im.size, Image.BICUBIC), np.float32)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    return d

if __name__ == "__main__":
    d = depth_map(sys.argv[1])
    Image.fromarray((d * 255).astype(np.uint8)).save(sys.argv[2])
    print("ok", d.shape)
