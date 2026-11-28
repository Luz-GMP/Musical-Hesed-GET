var p = app.project;
var comp = p.items.addComp("T", 1920, 1080, 1, 6, 30);
var f = p.importFile(new ImportOptions(File("C:/Users/Isaac/Desktop/Projs/GET/HERNES/Musical-Hesed-GET/_isaac/bases/MM05_Q06_gravura.png")));
var L = comp.layers.add(f);
writeLn("layers=" + comp.numLayers + " size=" + L.width + "x" + L.height);
var props = [];
for (var i=1;i<=L.transform.numProperties;i++) props.push(L.transform.property(i).name);
writeLn(props.join(","));
p.save(File("C:/Users/Isaac/Desktop/Projs/GET/HERNES/Musical-Hesed-GET/_isaac/artcraft_b/t1.ecproj"));
