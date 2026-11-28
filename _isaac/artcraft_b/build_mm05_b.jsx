// MM-05 · Queda · versão B (EffectCraft). Composição determinística: sem IA generativa.
// Camadas: fundo + figuras recortadas (respiração, balanço) + pálpebras que piscam. Rodar:
//   effectcraft-cli script build_mm05_b.jsx
var ROOT = "C:/Users/Isaac/Desktop/Projs/GET/HERNES/Musical-Hesed-GET/_isaac/artcraft_b/";
var A = ROOT + "a/";
var p = app.project;
var FPS = 30, IW = 1670, IH = 942;
function imp(path) { return p.importFile(new ImportOptions(File(path))); }
function smooth(u) { u = Math.min(Math.max(u, 0), 1); return u * u * (3 - 2 * u); }
function lerp(a, b, u) { return a + (b - a) * u; }
function log(s) { writeLn(s); }

// ---------- figuras com movimento ----------
// pálpebras: [arquivo, w, h, cx, cy, rx, ry]
var EYES = {
  Q06_M: [["lid_M1", 95, 54, 500, 351, 34, 17], ["lid_M2", 44, 38, 571, 372, 16, 12]],
  Q06_F: [["lid_F1", 89, 51, 886, 474, 32, 16], ["lid_F2", 84, 48, 957, 471, 30, 15]],
  Q05_M: [["lid_Q5M", 61, 35, 627, 245, 22, 11]],
  Q05_F: [["lid_Q5F", 61, 35, 1027, 310, 22, 11]]
};
// instantes de piscada (s, tempo local do quadro); 2 olhos da mesma pessoa piscam juntos
var BLINKS = {
  Q06_M: [1.3, 4.9, 8.0, 12.4, 12.62, 16.1, 18.9],
  Q06_F: [2.4, 6.2, 10.1, 14.0, 17.3],
  Q05_M: [1.9, 4.4],
  Q05_F: [2.9, 5.1]
};
function addBlinks(comp, key) {
  var list = EYES[key]; if (!list) return;
  for (var i = 0; i < list.length; i++) {
    var e = list[i];
    var lid = comp.layers.add(imp(A + e[0] + ".png"));
    lid.anchorPoint.setValue([e[1] / 2, e[1] > 0 ? (e[2] / 2 - 1.2 * e[6]) : 0]);
    lid.position.setValue([e[3], e[4] - 1.2 * e[6]]);
    var t = BLINKS[key];
    for (var k = 0; k < t.length; k++) {
      lid.scale.setValueAtTime(Math.max(0, t[k] - 0.001), [100, 2]);
      lid.scale.setValueAtTime(t[k] + 0.07, [100, 100]);
      lid.scale.setValueAtTime(t[k] + 0.13, [100, 100]);
      lid.scale.setValueAtTime(t[k] + 0.24, [100, 2]);
    }
    lid.scale.setValueAtTime(0, [100, 2]);
  }
}

// cfg: ax, ay (pé da figura), rot (graus), br (respiração %), ph (fase), trem (px), per (período s)
function figComp(q, who, dur) {
  var name = "F_" + q + "_" + who;
  var c = p.items.addComp(name, IW, IH, 1, dur, FPS);
  c.layers.add(imp(A + "fig_" + q + "_" + who + ".png"));
  addBlinks(c, q + "_" + who);
  return c;
}
var CFG = {
  Q01: { M: [450, 830, 0.35, 0.7, 0.0], F: [640, 830, 0.30, 0.6, 1.3] },
  Q02: { M: [420, 900, 0.35, 0.7, 0.4], F: [780, 900, 0.30, 0.6, 2.1] },
  Q03: { M: [410, 890, 0.40, 0.8, 0.2], F: [690, 890, 0.35, 0.7, 1.7] },
  Q04: { M: [400, 890, 0.50, 0.9, 0.6], F: [650, 890, 0.45, 0.8, 2.4] },
  Q05: { M: [430, 941, 0.70, 1.1, 0.3], F: [1080, 941, 0.60, 1.0, 2.0] },
  Q06: { M: [350, 942, 1.00, 1.5, 0.0], F: [1000, 942, 0.85, 1.4, 1.9] }
};
function quadro(q, dur) {
  var c = p.items.addComp("Q_" + q, IW, IH, 1, dur, FPS);
  c.layers.add(imp(A + "bg_" + q + ".png"));
  var who = ["M", "F"];
  for (var i = 0; i < 2; i++) {
    var g = CFG[q][who[i]];
    var L = c.layers.add(figComp(q, who[i], dur));
    L.anchorPoint.setValue([g[0], g[1]]);
    L.position.setValue([g[0], g[1]]);
    var per = (q == "Q06") ? 4 : 5, ph = g[4];
    L.scale.expression = "[100, 100 + " + g[3] + " * Math.sin(time*2*Math.PI/4 + " + ph + ")]";
    var tr = (q == "Q06") ? ("+ [1.4*Math.sin(time*2*Math.PI*2+" + ph + ") + 0.8*Math.sin(time*2*Math.PI*4), 0.9*Math.sin(time*2*Math.PI*2+" + (ph + 1) + ")]") : "";
    L.position.expression = "value " + tr;
    L.rotation.expression = "value + " + g[2] + " * Math.sin(time*2*Math.PI/5 + " + ph + ")";
    if (q == "Q03" && who[i] == "M") {   // mordida: o homem inclina a cabeça e dá um tranco
      var tb = 0.52 * 6.5;
      L.position.setValueAtTime(tb - 0.08, [g[0], g[1]]);
      L.position.setValueAtTime(tb, [g[0], g[1] + 9]);
      L.position.setValueAtTime(tb + 0.18, [g[0], g[1] + 2]);
      L.position.setValueAtTime(tb + 0.6, [g[0], g[1]]);
      L.rotation.setValueAtTime(tb - 0.2, 0);
      L.rotation.setValueAtTime(tb + 0.05, -2.2);
      L.rotation.setValueAtTime(tb + 0.8, 0);
    }
  }
  return c;
}

// ---------- câmera (deriva/zoom sobre o quadro de 1670×942) ----------
// S em %, F = ponto do quadro (px) que fica no centro da tela
function cam(L, t0, dur, S0, S1, F0, F1) {
  var n = Math.ceil(dur / 0.25);
  for (var i = 0; i <= n; i++) {
    var u = Math.min(1, i / n), e = smooth(u), t = t0 + u * dur;
    var S = lerp(S0, S1, e), fx = lerp(F0[0], F1[0], e), fy = lerp(F0[1], F1[1], e);
    L.scale.setValueAtTime(t, [S, S]);
    L.position.setValueAtTime(t, [960 - (fx - IW / 2) * S / 100, 540 - (fy - IH / 2) * S / 100]);
  }
}

var KITCHEN = imp(A + "kitchen.png");
var C = {};
C.Q01 = quadro("Q01", 8); C.Q02 = quadro("Q02", 8); C.Q03 = quadro("Q03", 8); C.Q04 = quadro("Q04", 8); C.Q05 = quadro("Q05", 8);
C.Q06 = quadro("Q06", 20);

// ---------- corpo (24 s) ----------
var body = p.items.addComp("MM05_B_corpo", 1920, 1080, 1, 28, FPS);
var K = body.layers.add(KITCHEN);
K.scale.setValueAtTime(0, [100, 100]); K.scale.setValueAtTime(3.5, [104, 104]);
K.outPoint = 3.6;
var SEG = [["Q01", 1.5, 6], ["Q02", 5.5, 6], ["Q03", 9.5, 6.5], ["Q04", 14.0, 6], ["Q05", 18.0, 5.5], ["Q06", 21.5, 6]];
var CAMS = {
  Q01: [115, 124, [870, 480], [790, 470]],
  Q02: [122, 122, [880, 471], [790, 471]],
  Q03: [115, 140, [835, 471], [700, 395]],
  Q04: [138, 115, [700, 545], [835, 471]],
  Q05: [118, 128, [835, 471], [835, 460]],
  Q06: [115, 128, [835, 471], [835, 485]]
};
var LAY = {};
for (var i = 0; i < SEG.length; i++) {
  var q = SEG[i][0], t0 = SEG[i][1], d = SEG[i][2];
  var L = body.layers.add(C[q]);
  L.startTime = t0; L.inPoint = t0; L.outPoint = t0 + d + (i < SEG.length - 1 ? 2.0 : 0);
  L.outPoint = Math.min(L.outPoint, 28);
  var cm = CAMS[q];
  cam(L, t0, d, cm[0], cm[1], cm[2], cm[3]);
  if (i >= 1) { L.opacity.setValueAtTime(t0, 0); L.opacity.setValueAtTime(t0 + 2.0, 100); }
  LAY[q] = L;
}
// cozinha → gravura: página que vira da esquerda p/ direita (Linear Wipe) em 1,5–3,5 s
try {
  var fx = LAY.Q01.property("Effects").addProperty("ADBE Linear Wipe");
  fx.property("Wipe Angle").setValue(270);
  fx.property("Feather").setValue(80);
  fx.property("Transition Completion").setValueAtTime(1.5, 100);
  fx.property("Transition Completion").setValueAtTime(3.5, 0);
  log("wipe ok");
} catch (e) { log("wipe ERR " + e); }

// ---------- Principal: corpo + impacto + tremida + grão + selo ----------
function finishComp(name, dur, content, bite) {
  var m = p.items.addComp(name, 1920, 1080, 1, dur, FPS);
  var b = m.layers.add(content);
  if (bite) {
    b.position.expression = "d=Math.abs(time-" + bite + "); a=(d<0.4)?(1-d/0.4):0; value+[Math.sin(time*517)*7*a, Math.sin(time*389+1)*5*a]";
    var inv = m.layers.addSolid([1, 1, 1], "IMPACTO", 1920, 1080, 1);
    inv.adjustmentLayer = true;
    inv.property("Effects").addProperty("ADBE Invert");
    inv.inPoint = bite; inv.outPoint = bite + 2 / FPS;
  }
  var g = m.layers.addSolid([0.5, 0.5, 0.5], "GRAO", 1920, 1080, 1);
  var fn = g.property("Effects").addProperty("ADBE Fractal Noise");
  try {
    for (var i = 1; i <= fn.numProperties; i++) {
      var pr = fn.property(i), nm = pr.name;
      if (nm == "Evolution") pr.expression = "time*600";
      if (nm == "Scale") pr.setValue(40);
      if (nm == "Contrast") pr.setValue(120);
    }
  } catch (e) { log("fractal ERR " + e); }
  g.blendingMode = BlendingMode.OVERLAY; g.opacity.setValue(16);
  try {
    var tx = m.layers.addText("ENSAIO");
    tx.position.setValue([1640, 1045]);
    tx.opacity.setValue(55);
  } catch (e) { log("text ERR " + e); }
  return m;
}
var BITE = 9.5 + 0.52 * 6.5;
finishComp("MM05_B_principal", 28, body, BITE);

// ---------- Loop de 20 s (Q06, todos os ciclos dividem 20 s) ----------
var loopC = p.items.addComp("MM05_B_loop_corpo", 1920, 1080, 1, 20, FPS);
var LL = loopC.layers.add(C.Q06);
LL.scale.expression = "s=122+3*(1-Math.cos(time*2*Math.PI/20))/2; [s,s]";
LL.position.expression = "[960 + 7*Math.sin(time*2*Math.PI/20) - 0.2*(122-100)*0, 540 + 4*Math.sin(time*2*Math.PI*2/20)]";
finishComp("MM05_B_loop", 20, loopC, 0);

p.save(File(ROOT + "MM05_B_6q.ecproj"));
log("saved");
