"""MM-07 · alinhamento forçado (CTC) das palavras dos REFRÕES. LOCAL (_isaac/), a letra nunca vai para o repo.

Modelo: wav2vec2 XLSR-53 português (jonatasgrosman), Viterbi CTC próprio em numpy (torchaudio não instala com o torch 2.15).
Áudio: canal central (L+R)/2 da faixa de vídeo (não é o master, P-02), 16 kHz.
Cada linha do refrão é alinhada numa janela em volta do seu NASCEU (ponto de partida medido na v01); a janela é medida, não copiada.
Saída: _isaac/edicao/MM07_letra_refroes_tempos.json
"""
import json, sys, unicodedata
from pathlib import Path
import numpy as np, librosa, torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

ROOT = Path(__file__).resolve().parents[2]
AUDIO = ROOT / "_isaac/audio/MM07_nasceu-em-belem_master.wav"
OUT = ROOT / "_isaac/edicao/MM07_letra_refroes_tempos.json"
MODEL = "jonatasgrosman/wav2vec2-large-xlsr-53-portuguese"

L1 = "nasceu ninguém pôde impedir o menino nasceu"
L2 = "nasceu nosso salvador nasceu em belém"
# (bloco, linha, NASCEU de partida da v01, texto, duração aproximada da janela)
LINES = [("R1B1", "a", 96.50, L1), ("R1B1", "b", 106.55, L2), ("R1B2", "a", 116.50, L1), ("R1B2", "b", 126.50, L2),
         ("R2B1", "a", 186.52, L1), ("R2B1", "b", 196.52, L2), ("R2B2", "a", 206.52, L1), ("R2B2", "b", 216.50, L2),
         ("RF1", "a", 269.05, L1), ("RF2", "a", 279.05, L1), ("RF3", "b", 289.00, L2), ("RF4", "a", 298.90, L1), ("RF5", "b", 309.00, L2)]

def norm(s, vocab):
    out = []
    for ch in s.lower():
        if ch == " ": out.append("|"); continue
        if ch in vocab: out.append(ch); continue
        b = unicodedata.normalize("NFD", ch)[0]
        out.append(b if b in vocab else None)
    return [c for c in out if c is not None]

def viterbi(lp, tok, blank):
    """lp: T×V log-probs; tok: ids. Devolve, para cada token, (frame_ini, frame_fim, prob média)."""
    T = lp.shape[0]; ext = [blank]
    for t in tok: ext += [t, blank]
    S = len(ext); NEG = -1e9
    dp = np.full((T, S), NEG); bp = np.zeros((T, S), np.int8)
    dp[0, 0] = lp[0, ext[0]]; dp[0, 1] = lp[0, ext[1]]
    for t in range(1, T):
        p0 = dp[t - 1]
        p1 = np.concatenate([[NEG], p0[:-1]])
        p2 = np.concatenate([[NEG, NEG], p0[:-2]])
        ok2 = np.array([s >= 2 and ext[s] != blank and ext[s] != ext[s - 2] for s in range(S)])
        p2 = np.where(ok2, p2, NEG)
        st = np.stack([p0, p1, p2]); k = st.argmax(0)
        dp[t] = st[k, np.arange(S)] + lp[t, ext]; bp[t] = k
    s = S - 1 if dp[-1, S - 1] > dp[-1, S - 2] else S - 2
    path = [0] * T
    for t in range(T - 1, -1, -1):
        path[t] = s; s -= bp[t, s]
    res = [[None, None, []] for _ in tok]
    for t, s in enumerate(path):
        if s % 2 == 1:
            i = s // 2; r = res[i]
            if r[0] is None: r[0] = t
            r[1] = t; r[2].append(float(np.exp(lp[t, ext[s]])))
    return [(a, b, float(np.mean(p)) if p else 0.0) for a, b, p in res]

def main():
    proc = Wav2Vec2Processor.from_pretrained(MODEL); model = Wav2Vec2ForCTC.from_pretrained(MODEL).eval()
    vocab = proc.tokenizer.get_vocab(); blank = proc.tokenizer.pad_token_id
    y, sr = librosa.load(str(AUDIO), sr=16000, mono=False); mid = y.mean(0)
    out = []
    for blk, ln, tN, txt in LINES:
        a0 = tN - 0.9; a1 = tN + (9.4 if ln == "a" else 9.6)
        seg = mid[int(a0 * sr):int(a1 * sr)]
        seg = seg / (np.abs(seg).max() + 1e-6)
        with torch.no_grad():
            lg = model(proc(seg, sampling_rate=sr, return_tensors="pt").input_values).logits[0].numpy()
        lp = lg - np.logaddexp.reduce(lg, axis=1, keepdims=True)
        fr = (a1 - a0) / lp.shape[0]
        chars = norm(txt, vocab); ids = [vocab[c] for c in chars]
        al = viterbi(lp, ids, blank)
        words = txt.split(); wi = 0; cur = []
        spans = []
        for c, r in zip(chars, al):
            if c == "|":
                spans.append(cur); cur = []; continue
            cur.append(r)
        spans.append(cur)
        for w, sp in zip(words, spans):
            t0 = a0 + sp[0][0] * fr; t1 = a0 + (sp[-1][1] + 1) * fr; conf = float(np.mean([s[2] for s in sp]))
            out.append(dict(bloco=blk, linha=ln, palavra=w.upper(), t_inicio=round(t0, 3), t_fim=round(t1, 3), conf_ctc=round(conf, 3)))
            print(f"{blk}{ln} {w:10s} {t0:8.2f} {t1:8.2f} conf={conf:.2f}", flush=True)
    json.dump(dict(fonte="CTC wav2vec2-xlsr-53-pt sobre canal central", palavras=out), open(ROOT / "_isaac/work/v02m/ctc_bruto.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
