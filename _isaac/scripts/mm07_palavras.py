"""Transcreve o áudio só para achar o TEMPO das palavras-chave (não grava a letra)."""
import json, re, unicodedata
from faster_whisper import WhisperModel
def norm(s): return unicodedata.normalize("NFD", s.lower()).encode("ascii","ignore").decode()
m = WhisperModel("small", device="cpu", compute_type="int8")
import librosa
y,_ = librosa.load("_isaac/audio/MM07_nasceu-em-belem_master.wav", sr=16000, mono=True)
segs, info = m.transcribe(y, language="pt", word_timestamps=True, vad_filter=False)
KEY = {"nasceu":"NASCEU","belem":"BELÉM","maravilhoso":"MARAVILHOSO","conselheiro":"CONSELHEIRO","principe":"PRÍNCIPE","paz":"PAZ","emanuel":"EMANUEL","natal":"NATAL","feliz":"FELIZ","jesus":"JESUS"}
out, spans = [], []
for s in segs:
    spans.append([round(s.start,2), round(s.end,2)])
    for w in s.words or []:
        k = re.sub(r"[^a-z]", "", norm(w.word))
        if k in KEY: out.append({"t": round(w.start,2), "fim": round(w.end,2), "palavra": KEY[k]})
json.dump({"chaves": out, "trechos_cantados": spans, "nota": "automático; conferir a ouvido"}, open("_isaac/edicao/MM07_palavras-tempo.json","w"), ensure_ascii=False, indent=1)
print(len(out), "palavras-chave;", len(spans), "trechos")
