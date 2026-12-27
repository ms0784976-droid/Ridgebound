"""Offline field trial using a temporary profile. Run with Python + Playwright + Edge."""
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
import sys

root=Path(__file__).resolve().parents[1]
evidence=root/'Saved'/'Checks'
evidence.mkdir(parents=True,exist_ok=True)
url=(root/'Play/index.html').as_uri()
with TemporaryDirectory() as tmp, sync_playwright() as p:
    errors=[]
    def new_page():
        context=p.chromium.launch_persistent_context(tmp,channel='msedge',headless=True,offline=True,
              viewport={'width':1440,'height':810},args=['--enable-unsafe-swiftshader'])
        page=context.pages[0]
        page.on('pageerror',lambda err: errors.append(str(err)))
        page.on('console',lambda m: errors.append(m.text) if m.type=='error' else None)
        page.on('requestfailed',lambda r: errors.append(r.url) if r.failure!='net::ERR_ABORTED' else None)
        page.set_default_timeout(20000)
        page.goto(url)
        page.locator('#loading').wait_for(state='hidden')
        return context,page
    try:
        ctx,page=new_page()
        def wait(selector,text):
            page.wait_for_function('([q,t])=>document.querySelector(q).textContent.includes(t)',arg=[selector,text])
        def photo(name):
            page.screenshot(path=str(evidence/(name+'.png')))
        wait('#load','0 KG');photo('01-Sawmill')
        page.keyboard.press('KeyE');wait('#load','350 KG');photo('02-Loaded')
        page.keyboard.down('KeyW')
        page.wait_for_function("Number(document.querySelector('#kph').textContent)>5")
        photo('05-Driving')
        page.keyboard.up('KeyW')
        page.keyboard.down('Space')
        wait('#kph','00');page.keyboard.up('Space')
        page.keyboard.press('F5')
        page.keyboard.press('F8');page.keyboard.press('KeyF')
        wait('#cable','kN');photo('03-Mud')
        page.mouse.move(776,346);page.mouse.down(button='right')
        page.mouse.move(656,346,steps=3);page.wait_for_timeout(350)
        photo('06-Rut');page.mouse.up(button='right')
        before=page.locator('#left').inner_text()
        page.keyboard.down('KeyQ')
        page.wait_for_function("t=>document.querySelector('#left').textContent!==t",arg=before)
        page.keyboard.up('KeyQ')
        page.keyboard.press('F8');wait('#load','350 KG')
        page.keyboard.press('Escape');photo('04-Pause')
        page.locator('#buttons button').nth(7).click()
        page.keyboard.press('Escape');wait('#profile','Slot 1')
        page.keyboard.press('F6');wait('#profile','Slot 2');wait('#load','0 KG')
        page.keyboard.press('F5');ctx.close()
        ctx,page=new_page();wait('#profile','Slot 2')
        for i in (3,4,5,1):
            page.keyboard.press('F6');wait('#profile','Slot '+str(i))
        wait('#load','350 KG')
        page.keyboard.press('F9');wait('#load','350 KG')
        page.keyboard.press('F8');wait('#profile','Unsaved drill');ctx.close()
        ctx,page=new_page();wait('#profile','Slot 1');wait('#load','350 KG')
        assert page.evaluate("document.querySelector('#view').getContext('webgl2').getError()")==0
        page.goto((root/'Play/menu.html').as_uri())
        page.wait_for_function("typeof ui==='object' && ui.page==='splash'")
        page.keyboard.press('Enter')
        for name in ['newGame','toMaps','openMap:0','toMissions','brief:0','depart']:
            page.locator('[data-cmd="'+name+'"]').first.dispatch_event('click')
        page.wait_for_function("ui.page==='preview'")
        page.keyboard.press('KeyJ')
        page.wait_for_url('**/Play/index.html?lang=*')
        page.locator('#loading').wait_for(state='hidden')
        wait('#load','350 KG')
        # The simulated pad covers the browser adapter, not physical hardware.
        page.evaluate("""()=>{
          window.pad={axes:[0,0,0,0],buttons:Array.from({length:17},()=>({value:0,pressed:false}))};
          Object.defineProperty(navigator,'getGamepads',{value:()=>[window.pad]});
        }""")
        def pad(index,down):
            page.evaluate('([i,down])=>window.pad.buttons[i]={value:Number(down),pressed:down}',[index,down])
            page.wait_for_timeout(140)
        pad(3,True);pad(3,False);wait('#gear','4L')
        pad(7,True)
        page.wait_for_function("Number(document.querySelector('#kph').textContent)>2")
        pad(7,False);pad(1,True);wait('#kph','00');pad(1,False)
        pad(9,True);pad(9,False)
        page.locator('#pause').wait_for(state='visible')
        pad(0,True);pad(0,False)
        page.locator('#pause').wait_for(state='hidden')
        ctx.close()
        assert not errors,errors
        print('PASS Edge offline: WebGL2, load, throttle, braking, rescue, pause, language, 5 slots, restart, drill isolation, menu handoff and simulated controller.')
    finally:
        if errors: print('Console errors:',errors)
