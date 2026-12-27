"""Offline browser validation of the region links and playable WebGL branch."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
u=Path(__file__).resolve().parents[1]
root=u.parent
out=u/'Evidence/Worlds'
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader'])
    page=b.new_page(viewport={'width':1366,'height':820},offline=True)
    page.set_default_timeout(65000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
    try:
        page.goto((root/'index.html').as_uri()+'?car=8&map=3')
        page.click('#worlds')
        page.wait_for_url('**/Worlds.html?car=8&map=3')
        for i in [0,1,2,3]:
            page.locator('nav button').nth(i).click()
            page.wait_for_selector(f'#gl[data-map="{i}"]')
            page.click('#plus');page.click('#reset')
            assert page.evaluate("document.querySelector('canvas').getContext('webgl2').getError()")==0
            page.screenshot(path=str(out/f'Relief{i}.png'),full_page=True)
            assert ('map='+str(i)) in page.locator('#drive').get_attribute('href')
        page.click('#atlas')
        page.wait_for_url('**/Atlas.html?car=8&map=3')
        assert 'map=3' in page.locator('#drive').get_attribute('href')
        page.screenshot(path=str(out/'Delta.png'))
        print('Atlas OK',flush=True)
        for i in ([int(x) for x in sys.argv[1:]] or [7,5,6,8,3,0,1,2,4]):
            n=i%4
            page.goto((root/'Worlds.html').as_uri()+f'?car=8&map={n}')
            page.wait_for_selector(f'#gl[data-map="{n}"]')
            if i==4:page.uncheck('#hq')
            page.click('#explore' if i>=5 else '#drive')
            page.wait_for_url('**/Play/index.html*')
            page.wait_for_selector('#loading',state='hidden')
            page.wait_for_function("document.querySelector('#load').textContent==='0 KG'")
            assert page.locator('#view').get_attribute('data-terrain')==('4096' if i!=4 else '1024')
            if i>=5:
                assert page.locator('#view').get_attribute('data-mode')=='explore'
            else:
                page.keyboard.press('e')
                page.wait_for_function("document.querySelector('#load').textContent.includes('350')")
            page.keyboard.down('w')
            page.wait_for_function("Number(document.querySelector('#kph').textContent)>4")
            page.keyboard.up('w')
            assert page.evaluate("document.querySelector('#view').getContext('webgl2').getError()")==0
            page.screenshot(path=str(out/f'Trail{i}.png'))
            print('Drive OK',i,flush=True)
            assert not errors,errors
            page.evaluate('localStorage.clear()')
    except Exception:
        print(errors,page.url,page.locator('body').inner_text()[:340].encode('unicode_escape'))
        page.screenshot(path=str(u/'Intermediate/WorldError.png'))
        raise
    finally:b.close()
