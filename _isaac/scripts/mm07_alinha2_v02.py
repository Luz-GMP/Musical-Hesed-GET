"""2ª passada do alinhamento CTC: janelas divididas (NASCEU sozinho / resto da linha) nos blocos de baixa confiança. LOCAL."""
import sys, numpy as np, librosa, torch
sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
import mm07_alinha_v02 as A
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
proc = Wav2Vec2Processor.from_pretrained(A.MODEL); model = Wav2Vec2ForCTC.from_pretrained(A.MODEL).eval()
vocab = proc.tokenizer.get_vocab(); blank = proc.tokenizer.pad_token_id
y, sr = librosa.load(str(A.AUDIO), sr=16000, mono=False); mid = y.mean(0)
def run(tag, a0, a1, txt):
    seg = mid[int(a0 * sr):int(a1 * sr)]; seg = seg / (np.abs(seg).max() + 1e-6)
    with torch.no_grad(): lg = model(proc(seg, sampling_rate=sr, return_tensors="pt").input_values).logits[0].numpy()
    lp = lg - np.logaddexp.reduce(lg, axis=1, keepdims=True); fr = (a1 - a0) / lp.shape[0]
    chars = A.norm(txt, vocab); al = A.viterbi(lp, [vocab[c] for c in chars], blank)
    spans, cur = [], []
    for c, r in zip(chars, al):
        if c == "|": spans.append(cur); cur = []
        else: cur.append(r)
    spans.append(cur)
    print(tag, " ".join(f"{w}={a0 + s[0][0] * fr:.2f}({np.mean([x[2] for x in s]):.2f})" for w, s in zip(txt.split(), spans)), flush=True)
RA = "ninguém pôde impedir o menino nasceu"; RB = "nosso salvador nasceu em belém"
for tag, tN, rest in [("R2B2a", 206.52, RA), ("RF2a", 279.05, RA), ("RF3b", 289.0, RB), ("RF4a", 299.07, RA), ("RF5b", 309.07, RB), ("RF1a", 269.05, RA)]:
    run(tag + "-N", tN - 1.2, tN + 1.6, "nasceu")
    run(tag + "-r", tN + 3.0, tN + 9.6, rest)
    run(tag + "-r2", tN + 3.4, tN + 9.2, rest)
