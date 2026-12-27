"""Record only the game's own WebGL canvas while exercising its actual keys.
The HUD and sound are separate layers. No desktop or microphone access."""
import base64,json
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
out=root/'Saved'/'Checks'
out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader'])
    page=browser.new_page(viewport={'width':960,'height':540},offline=True)
    page.goto((root/'Play/index.html').as_uri())
    page.locator('#loading').wait_for(state='hidden')
    page.evaluate("""()=>{
      const canvas=document.getElementById('view'), stream=canvas.captureStream(24);
      window.tape=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8',videoBitsPerSecond:4600000});
      const data=[];
      window.clip=new Promise(resolve=>{
        tape.ondataavailable=e=>data.push(e.data);
        tape.onstop=()=>{let f=new FileReader();f.onload=()=>resolve(f.result);f.readAsDataURL(new Blob(data))};
      });
      window.framesShown=0;window.first=performance.now();
      requestAnimationFrame(function count(){++framesShown;requestAnimationFrame(count)});
      tape.start();
    }""")
    page.wait_for_timeout(950)
    page.keyboard.press('KeyE')
    page.wait_for_timeout(1150)
    page.keyboard.down('KeyW')
    page.wait_for_timeout(3150)
    page.keyboard.up('KeyW')
    page.keyboard.down('Space')
    page.wait_for_timeout(1000)
    page.keyboard.up('Space')
    page.keyboard.press('F8')
    page.wait_for_timeout(700)
    page.keyboard.press('KeyF')
    page.wait_for_timeout(550)
    page.keyboard.down('KeyQ')
    page.mouse.move(550,296);page.mouse.down(button='right')
    page.mouse.move(432,296,steps=9)
    page.wait_for_timeout(3400)
    page.mouse.up(button='right')
    page.wait_for_timeout(1350)
    page.keyboard.up('KeyQ')
    page.keyboard.press('KeyF')
    page.wait_for_timeout(650)
    stats=page.evaluate("""()=>{tape.stop();return {framesShown,seconds:(performance.now()-first)/1000,
        renderer:'Edge headless WebGL2, no hardware performance inference',resolution:'960x540'}}""")
    data=page.evaluate('()=>window.clip')
    blob=base64.b64decode(data.split(',')[1])
    assert blob.startswith(b'\x1aE\xdf\xa3') and len(blob)>5000
    (out/'Blackpine.webm').write_bytes(blob)
    (out/'capture.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
    print(stats,len(blob))
    browser.close()
