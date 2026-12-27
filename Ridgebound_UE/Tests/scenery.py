"""Capture deterministic in-game review cameras using only driving inputs."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
u=Path(__file__).resolve().parents[1]
out=u/'Evidence/Habitat';out.mkdir(exist_ok=True)
ultra='--uhd' in sys.argv
if ultra:
 sys.argv.remove('--uhd')
 out=out/'UHD';out.mkdir(exist_ok=True)
width,height=(3840,2160) if ultra else (1600,900)
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader'])
 for m in list(map(int,sys.argv[1:])) or [0,3,2,1]:
  page=b.new_page(viewport={'width':width,'height':height},offline=True)
  page.set_default_timeout(120000)
  page.add_init_script("""{
    const Native=WebAssembly.Instance;
    WebAssembly.Instance=new Proxy(Native,{construct(t,a){let inst=new t(...a);if(inst.exports.ground)window.engine=inst.exports;return inst}});
    const frames=requestAnimationFrame.bind(window);
    window.requestAnimationFrame=f=>{if(f.name==='frame'){window.advanceFrame=f;return 1};return frames(f)}
  }""")
  errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
  page.goto((u/'Play/index.html').as_uri()+f'?car=8&map={m}&quality=4k')
  page.wait_for_function('window.advanceFrame!==undefined || document.querySelector("#loading").textContent.includes("\\n")',polling=300)
  assert not errors,errors
  page.add_style_tag(content='main>:not(canvas),#pause,#loading {display:none!important}')
  for station in {0:[192,472,495],1:[230,458],2:[208,464],3:[134,472]}[m]:
   state=page.evaluate("""stop=>{
    const e=window.engine,v=new Float32Array(e.memory.buffer,e.status(),98);
    if(!v[12])e.act(1);
    let limit=18000;
    while(v[0]<stop&&--limit){
      let [x,y,z,yaw,,,speed]=v,look=Math.max(6,speed*.83+3);
      let angle=2.7*(Math.atan2(e.road(x+look,0)-y,look)-yaw);
      let pace=x>305?9:13;
      e.step(Math.min(1,Math.max(0,(pace-speed)*.55)),Math.max(-1,Math.min(1,angle)),speed>pace+1?1:0,0,6);
      e.status();
    }
    if(!limit)throw Error('Stopped at '+v[0]);
    window.advanceFrame(performance.now()+1000);
    const gl=document.querySelector('#view').getContext('webgl2');gl.finish();
    return [v[0],v[1],v[2],gl.getError()];
   }""",station)
   print(m,station,state,flush=True)
   assert state[-1]==0 and not errors,errors
   assert page.evaluate('document.querySelector("#view").width')==width
   assert page.evaluate('document.querySelector("#view").height')==height
   page.screenshot(path=str(out/f'M{m}-{station}.png'))
  page.close()
 b.close()
