"""Generate a standalone Arabic comparison from the two instrumented editor passes."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[2]/'Evidence/G2'
a,b=[json.loads((root/name/'Metrics.json').read_text()) for name in ('Measured','Reverse')]
for x,y in zip(a['terrain'],reversed(b['terrain']),strict=True):
    assert all(x[k]==y[k] for k in ('map','mode','instances','matched','roadCm','areaCm','rasterRoadCm'))
    x['secondMs']=y['medianMs']
html="""<!doctype html><html dir="rtl" lang="ar"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ridgebound · G2</title>
<style>
*{box-sizing:border-box}body{background:#102321;color:#f5f2df;font:17px/1.7 Tahoma,Arial;margin:0}
main{max-width:970px;margin:auto;padding:4vw}header{color:#edbe77;letter-spacing:3px;font:bold 14px monospace}
h1{font-size:clamp(24px,4vw,38px);margin:18px 0}button,select{color:inherit;background:#20403c;padding:11px 16px;border:1px solid #477068;font:inherit;border-radius:6px;cursor:pointer}
button[aria-pressed=true]{background:#efbe72;color:#102321}nav{display:flex;gap:8px;flex-wrap:wrap}
section{background:#183330;border-radius:12px;margin:24px 0;padding:22px}.row{display:grid;grid-template-columns:7em 1fr 5em;align-items:center;gap:12px;margin:19px 0;direction:ltr}
.track{background:#294a45;height:22px;border-radius:4px;position:relative}
.bar{height:100%;border-radius:4px}i{position:absolute;top:-5px;height:32px;border-left:2px dashed white}small,footer{color:#b6d0c6;font-size:14px}b{color:#f2bd70}output{font-variant-numeric:tabular-nums}
@media(max-width:550px){.row{font-size:13px;gap:6px;grid-template-columns:5em 1fr 4.5em}section{padding:12px}}
</style>
<main><header dir="ltr">RIDGEBOUND / G2 / TERRAIN LAB</header>
<h1>أين تختلف الأرض عن المحاكاة؟</h1>
<nav><button aria-pressed="true" onclick="draw(0)">Blackpine</button><button aria-pressed="false" onclick="draw(1)">Whitefall</button>
<select aria-label="نطاق القياس" onchange="draw(map)"><option value="roadCm">التصادم على الطريق</option><option value="areaCm">التصادم في كامل الرقعة</option><option value="rasterRoadCm">الرسم على الطريق</option></select>
<select aria-label="المقياس" onchange="draw(map)"><option value="p95">المئين 95</option><option value="maximum">أكبر فرق</option><option value="over3">عدد التجاوزات</option></select></nav>
<section id="bars"></section>
<p>يقارن الاختبار رقعة حول المخاضة. المرجع هو ارتفاع المحاكاة عند الإحداثيات نفسها. يضم قياس الرقعة نقاطاً داخل الطريق وخارجه. يعرض كل شريط قيمة مطلقة، والأصغر أدق.</p>
<p><b>Current</b> شبكة اللعبة الحالية. <b>Grid</b> شبكة منتظمة من R16. <b>Landscape</b> تضاريس Unreal بالتفصيل التلقائي. <b>LOD0</b> أعلى تفصيل ثابت لها. <b>Adaptive</b> تجربة تقسيم Blackpine في Whitefall.</p>
<footer>UE 5.8.4 · RTX 3050 Ti Laptop · i7-11800H · 16 GiB · 621.47 · D3D12 SM5 · Epic · 512×512<br>المصدر هو ملف Metrics.json. تطابقت أخطاء الارتفاع بين التشغيلين.</footer>
</main><script>
const data=DATASET;let map=0;
function draw(m){map=m;document.querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',i===m));
const [where,key]=[...document.querySelectorAll('select')].map(x=>x.value);
const rows=data.filter(x=>Number(x.map)===m),vals=rows.map(x=>x[where][key]),count=key==='over3';
const max=Math.max(...vals,count?1:3.4)*1.06;
document.querySelector('#bars').innerHTML='<small>'+rows[0][where].n+' عينة لكل خيار · '+(count?'عدد العينات التي تجاوزت 3 سم':'فرق الارتفاع بالسنتيمتر · الخط المتقطع عند 3 سم')+'</small>'+
rows.map((r,i)=>'<div class="row"><span>'+r.mode+'</span><div class="track">'+(count?'':'<i style="left:'+300/max+'%"></i>')+'<div class="bar" style="background:'+(vals[i]>(count?0:3)?'#edac69':'#69cdb5')+';width:'+100*vals[i]/max+'%"></div></div><output>'+vals[i].toFixed(count?0:2)+'</output></div>').join('')}
draw(0)</script></html>"""
(root/'Compare.html').open('x',encoding='utf8').write(html.replace('DATASET',json.dumps(a['terrain'])))
