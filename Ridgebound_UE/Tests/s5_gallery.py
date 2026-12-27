from pathlib import Path
from playwright.sync_api import sync_playwright
project=Path(__file__).resolve().parents[1]
vehicle=project.parent/'Vehicles'/'01_Asterion'
out=project/'Evidence'
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader'])
    page=browser.new_page(viewport={'width':1200,'height':800},offline=True)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.goto((vehicle/'VIEW.html').as_uri())
    for button in page.locator('#nav button').all():
        button.click()
        page.evaluate("Promise.all([...document.querySelectorAll('#frame img:not([hidden])')].map(im=>im.decode()))")
    page.goto((vehicle/'ORBIT.html').as_uri())
    page.wait_for_function("document.querySelector('#info').textContent.includes('287,152')")
    page.evaluate("""() => {
      [28,80,52,91,72,66].forEach((v,i)=>{let s=document.querySelectorAll('input')[i];s.value=v;s.dispatchEvent(new Event('input'))})
    }""")
    page.mouse.move(450,350);page.mouse.down();page.mouse.move(635,360,steps=4);page.mouse.up()
    page.screenshot(path=str(out/'Orbit.png'))
    assert not errors and page.evaluate("document.querySelector('canvas').getContext('webgl2').getError()")==0,errors
    page.click('#reset')
    assert page.evaluate("[...document.querySelectorAll('input')].every(i=>Number(i.value)===0)")
    page.goto((project/'Play/index.html').as_uri())
    page.locator('#loading').wait_for(state='hidden')
    page.mouse.move(760,360);page.mouse.down(button='right')
    page.mouse.move(414,360,steps=8);page.wait_for_timeout(1300)
    page.screenshot(path=str(out/'front.png'))
    page.mouse.up(button='right')
    assert not errors,errors
    browser.close()
print("PASS gallery frames, S5 inspection and road camera")

