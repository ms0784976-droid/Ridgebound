"""Validate rendered geometry counts, and write the offline sector comparison."""
from pathlib import Path
import csv,json,sys
d=Path(sys.argv[1])
with (d/'Patch.csv').open() as f:
    tiles=list(csv.DictReader(f))
assert len(tiles)==112
assert all(int(t[k])==0 for t in tiles for k in ['badEdges','outerOver3','bandOver3'])
rows=[]
for i,n in enumerate(['BDrive','WDrive']):
    r=json.loads((d/(n+'.json')).read_text())
    group=[t for t in tiles if t['map']==str(i)]
    assert len(group)==56
    for k,m in [('terrainTriangles','triangles'),('vertices','vertices')]:
        assert sum(int(t[m]) for t in group)==r[k]
    print(n,max(float(t[k]) for t in group for k in ['bandMaxCm','outerMaxCm']))
    with (d/(n+'Sectors.csv')).open() as f:
        rows.append(list(csv.DictReader(f)))
assert len(rows[0])==len(rows[1])==24
with (d/'Sectors.html').open('x',encoding='utf8') as f:
    f.write("""<!doctype html><html lang=ar dir=rtl><meta charset=utf-8>
<title>Ridgebound · G3.2</title>
<style>
body{font:16px/1.75 'Segoe UI',sans-serif;background:#0b191c;color:#e5efed;max-width:920px;margin:auto;padding:24px}
h1{font-size:26px}p{max-width:760px}table{width:100%;border-spacing:0 4px;text-align:center;font-variant-numeric:tabular-nums}
th{background:#183138;padding:8px;position:sticky;top:0}td{background:#12262c}td:first-child{width:18%}
td:nth-child(2){--color:#255641}td:nth-child(3){--color:#235475}
td[data-ms]{width:41%;background:linear-gradient(to right,var(--color) var(--bar),#11262a var(--bar))}
td[data-ms].over{color:#ffcf87}a{color:#acf3ce}tr:hover{outline:1px solid #f5cc82}
button{background:#d8ece5;color:#0b191c;border:0;font:inherit;border-radius:5px;padding:4px 12px;cursor:pointer}</style>
<h1>زمن الإطار على امتداد طريق التسليم</h1>
<p>كل صف يجمع مرور السيارة في مقطع طوله 50 متراً. الشريط الأقصر أسرع. اللون البرتقالي يشير إلى تجاوز الهدف في ذلك المقطع. يشمل القياس عودة السيارة لبداية الرحلة بعد التسليم.</p>
<p dir=ltr>1440p · RTX 3050 Ti Laptop · 621.47 · i7-11800H · 16 GiB</p>
<button id="toggle">عرض p99</button>
<table><thead><tr><th>الموقع بالمتر</th><th>Blackpine · HighFast</th><th>Whitefall · High</th></tr></thead><tbody>""")
    for a,b in zip(*rows):
        x=int(a['startX'])
        assert a['startX']==b['startX']
        f.write(f'<tr dir="rtl"><td dir="ltr">{x}–{x+50}</td>')
        for item in [a,b]:
            f.write(f'<td dir="ltr" data-ms="{item["p95"]}" data-tail="{item["p99"]}">{item["p95"]} ms</td>')
        f.write('</tr>\n')
    f.write("""</tbody></table><a href="BDriveSectors.csv">Blackpine CSV</a> · <a href="WDriveSectors.csv">Whitefall CSV</a>
<script>
const button=document.querySelector('#toggle');
let tail=false;
function redraw(){
  for(const cell of document.querySelectorAll('td[data-ms]')){
    const x=Number(tail?cell.dataset.tail:cell.dataset.ms);
    cell.textContent=(tail?'p99':'p95')+'  '+x.toFixed(2)+' ms';
    cell.classList.toggle('over',x>(tail?25:18));
    cell.style.setProperty('--bar',Math.min(100,x*100/30)+'%');
  }
  button.textContent=tail?'عرض p95':'عرض p99';
}
button.onclick=()=>{tail=!tail;redraw()};
redraw();
</script></html>""")
