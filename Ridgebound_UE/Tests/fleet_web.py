"""Temporary offline profile, Edge/WebGL. No interaction with player saves."""
from playwright.sync_api import sync_playwright
import json,sys
from pathlib import Path
u=Path(__file__).resolve().parents[1]
root=u.parent
fleet=json.loads((root/'Vehicles/profiles.json').read_text('utf8'))
out=u/'Evidence/Fleet'
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader'])
    page=b.new_page(viewport={'width':1280,'height':840},offline=True)
    page.set_default_timeout(45000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
    for n in ([int(x) for x in sys.argv[1:]] or range(len(fleet))):
        a=fleet[n]
        print('Checking',a['name'],flush=True)
        page.goto((root/'index.html').as_uri())
        page.locator('#rail button').nth(n).click()
        for i in [1,2,0]:
            page.locator('nav button').nth(i).click()
            page.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
        if n==8:page.screenshot(path=str(out/'Garage.png'),full_page=True)
        assert page.evaluate("fleet[active].name")==a['name']
        assert not errors,errors
        if n==8:
            page.click('#atlas')
            page.wait_for_url('**/Atlas.html?car=8&map=0')
            for mid in [1,2,0]:
                page.locator('nav button').nth(mid).click()
                page.mouse.move(340,350)
                page.screenshot(path=str(out/('Atlas'+str(mid)+'.png')))
                assert ('map='+str(mid)) in page.locator('#drive').get_attribute('href')
            page.click('#back')
            page.wait_for_url('**/index.html?car=8&map=0')
        page.click('#orbit')
        page.wait_for_function("document.querySelector('#info').textContent.includes('"+format(a['tri'],',')+"')")
        page.evaluate("""[28,80,52,91,72,66].forEach((v,i)=>{let s=document.querySelectorAll('input')[i];s.value=v;s.dispatchEvent(new Event('input'))})""")
        page.wait_for_timeout(320)
        assert page.evaluate("document.querySelector('canvas').getContext('webgl2').getError()")==0
        page.click('#reset')
        page.go_back()
        page.locator('#rail button').nth(n).click()
        reg=n%3
        page.locator('.maps button').nth(reg).click()
        page.click('#drive')
        page.wait_for_url('**/Play/index.html?car='+str(n)+'&map='+str(reg))
        page.wait_for_function("document.getElementById('vehicleName')?.textContent.length>0")
        print(page.url,page.locator('#vehicleName').text_content(),flush=True)
        try:
            page.locator('#loading').wait_for(state='hidden')
            assert page.locator('#vehicleName').text_content()==a['name'].upper()
            page.wait_for_function("document.querySelector('#load').textContent==='0 KG'")
            page.keyboard.press('e')
            page.wait_for_function("document.querySelector('#load').textContent.includes('350')")
            page.keyboard.down('w')
            if n>=11:page.keyboard.down('a')
            page.wait_for_function("Number(document.querySelector('#kph').textContent)>3")
            if n>=11:
                page.wait_for_function("Number(document.querySelector('#kph').textContent)>8")
                page.keyboard.up('a')
            page.keyboard.up('w')
            page.keyboard.press('F5')
            page.wait_for_timeout(300)
            page.screenshot(path=str(out/(a['model']+'.png')))
            page.reload()
            page.locator('#loading').wait_for(state='hidden')
            page.wait_for_function("document.querySelector('#load').textContent.includes('350')")
            assert not errors,errors
            print('PASS',a['model'],flush=True)
        finally:
            if errors:print(errors)
            if page.locator('#loading').count() and page.locator('#loading').is_visible():print(page.locator('#loading').inner_text())
    b.close()
