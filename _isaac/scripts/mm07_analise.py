import json, sys, numpy as np, librosa
y, sr = librosa.load("_isaac/audio/MM07_nasceu-em-belem_master.wav", sr=22050, mono=True)
dur = len(y)/sr
tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time", tightness=100)
tempo = float(np.atleast_1d(tempo)[0])
oenv = librosa.onset.onset_strength(y=y, sr=sr)
on = librosa.onset.onset_detect(onset_envelope=oenv, sr=sr, units="time", backtrack=False)
rms = librosa.feature.rms(y=y, hop_length=512)[0]
t = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=512)
# energia por janela de 4 s
W = 4.0
rows = []
for s in np.arange(0, dur, W):
    m = (t >= s) & (t < s+W)
    rows.append((round(float(s),1), round(float(rms[m].mean()),4)))
json.dump({"duracao": dur, "tempo_bpm": tempo, "beats": [round(float(b),3) for b in beats],
           "onsets": [round(float(o),3) for o in on], "energia_4s": rows,
           "nota": "DETECCAO AUTOMATICA, provisoria; secoes ainda nao conferidas a ouvido"},
          open("_isaac/edicao/MM07_analise-bruta.json","w"), indent=1)
print("dur", round(dur,1), "bpm", round(tempo,1), "beats", len(beats), "onsets", len(on))
mx = max(r[1] for r in rows)
for s, e in rows: print(f"{int(s)//60}:{int(s)%60:02d} {'#'*int(40*e/mx)}")
