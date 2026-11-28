"""Parallax 2.5D: desloca cada pixel conforme a profundidade (perto anda mais).
cam = (dx, dy, dz): dx/dy em fração da largura (movimento lateral/vertical da câmera),
dz = push-in (zoom em torno do foco, perto cresce mais que longe). Bordas por espelhamento."""
import numpy as np, cv2

def prep(img_path, depth_path, W=1920, H=1080):
    im = cv2.cvtColor(cv2.imread(img_path), cv2.COLOR_BGR2RGB)
    d = cv2.imread(depth_path, 0).astype(np.float32) / 255
    s = max(W / im.shape[1], H / im.shape[0]) * 1.12            # margem p/ o movimento
    nw, nh = int(im.shape[1] * s), int(im.shape[0] * s)
    im = cv2.resize(im, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
    d = cv2.resize(d, (nw, nh), interpolation=cv2.INTER_CUBIC)
    d = cv2.GaussianBlur(d, (0, 0), 3)                          # suaviza p/ não rasgar bordas
    return np.clip(im, 0, 255), np.clip(d, 0, 1)

def render(im, d, cam, W=1920, H=1080, focus=0.55, zoom=1.0, off=(0.0, 0.0)):
    nh, nw = d.shape
    dx, dy, dz = cam
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    cx, cy = nw / 2 + off[0] * nw, nh / 2 + off[1] * nh
    # coordenada no quadro de origem (centrado), com zoom base
    sx = (gx - W / 2) / zoom + cx
    sy = (gy - H / 2) / zoom + cy
    dd = cv2.remap(d, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    rel = dd - focus                                            # >0 perto, <0 longe
    sx = sx - dx * nw * rel * 0.12 * 8
    sy = sy - dy * nw * rel * 0.12 * 8
    k = 1 - dz * (0.4 + rel)                                    # push-in com paralaxe de escala
    sx = cx + (sx - cx) * k
    sy = cy + (sy - cy) * k
    return cv2.remap(im, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
