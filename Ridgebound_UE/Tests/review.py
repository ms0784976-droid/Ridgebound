from pathlib import Path
from playwright.sync_api import sync_playwright
u=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(channel='msedge',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':960},offline=True)
    issues=[]
    page.on('pageerror',lambda err:issues.append(str(err)))
    page.on('console',lambda m:issues.append(m.text) if m.type=='error' else None)
    page.goto((u.parent/'Worlds.html').as_uri()+'?map=0&car=8')
    page.click('#review')
    page.wait_for_url('**/Habitat.html?car=8&map=0')
    for i in range(4):
        page.locator('nav button').nth(i).click()
        for k in range(3 if i==0 else 2):
            page.locator('.switch button').nth(k).click()
            page.evaluate('Promise.all([...document.images].map(im=>im.decode()))')
            assert page.evaluate('document.images[1].naturalWidth===1600&&document.images[2].naturalWidth===1600')
            assert 'map='+str(i) in page.locator('#drive').get_attribute('href')
            assert page.evaluate("""async()=>{const a=document.querySelector('#download'),im=new Image();im.src=a.href;await im.decode();return a.href.includes('UHD/') && im.naturalWidth===3840 && im.naturalHeight===2160 && a.href.endsWith('/'+document.querySelector('#updated').src.split('/').pop())}""")
            page.locator('#compare').press('ArrowRight')
            if i==0 and k==1:page.screenshot(path=str(u/'Evidence/Habitat/Compare.png'),full_page=True)
    assert not issues,issues
    print('9 comparisons and play links OK')
    browser.close()
