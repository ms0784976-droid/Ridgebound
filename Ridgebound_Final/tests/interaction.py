"""Pointer and layout regressions, running offline in a disposable Edge context."""
from pathlib import Path
from playwright.sync_api import sync_playwright


def click(page, cmd):
    """Use a real mouse, including hover, focus and pointer-down."""
    page.locator('[data-cmd="' + cmd + '"]:visible').first.click()


def visible(page, selector):
    """Detect content obscured by the footer or a scrolling parent."""
    assert page.locator(selector).first.evaluate("""el => {
      const r = el.getBoundingClientRect();
      const f = document.querySelector('footer').getBoundingClientRect();
      const hit = document.elementFromPoint(r.x+r.width/2, r.y+r.height/2);
      return r.bottom < f.y && r.y>=0 && r.x>=0 && r.right<=innerWidth &&
        !!hit && el.contains(hit);
    }"""), selector


def run(page):
    """Check the complete Arabic pointer path and menu stability under larger catalogs."""
    page.set_default_timeout(8000)
    page.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    page.mouse.click(100, 100)
    click(page, 'settings')
    click(page, 'tab:3')
    click(page, 'change:language:1')
    click(page, 'change:units:1')
    click(page, 'back')
    click(page, 'newGame')
    for slot in (1, 2):
        click(page, 'editSlot:' + str(slot))
        click(page, 'assign:' + str(slot))
    click(page, 'toMaps')
    click(page, 'openMap:1')
    click(page, 'toMissions')
    assert page.locator('.missionRow').count() == 7
    page.locator('[data-cmd="brief:2"]').first.hover()
    assert page.locator('#contract').get_attribute('data-mission') == 'ice-cargo'
    visible(page, '.openBrief')
    click(page, 'brief:2')
    visible(page, '[data-cmd="depart"]')
    click(page, 'depart')
    page.wait_for_selector('.soloPreview')
    assert page.evaluate('saves.read(0).mapId') == 'whitefall'
    click(page, 'hud')
    assert page.evaluate('ui.hidden')
    page.mouse.click(390, 255)
    assert not page.evaluate('ui.hidden')
    click(page, 'returnHome')
    click(page, 'load')
    click(page, 'file:0')
    page.locator('[data-cmd="file:2"]').hover()
    assert page.evaluate('trip.selectedSlot') == 0
    click(page, 'rename')
    page.locator('#nameField').fill('طريق الثلج <K4>')
    click(page, 'accept')
    click(page, 'file:0')
    click(page, 'delete')
    click(page, 'cancel')
    assert page.evaluate('saves.read(0).name') == 'طريق الثلج <K4>'
    click(page, 'resume')
    page.wait_for_selector('.soloPreview')
    page.keyboard.press('Home')
    assert page.evaluate('ui.page') == 'main'
    print('PASS Arabic pointer flow, imperial units, two HUD states, pinned save, rename, cancel, resume and Home')
    # Added rows live only in this temporary test page. No extra assets or save files.
    page.evaluate("""() => {
      for (let i=0;i<40;i++) fleet.push({...fleet[0],id:'fixture'+i,name:'K4 '+i});
      for (let i=0;i<5;i++) regions.push({...regions[0]});
    }""")
    for size in [(1280,720), (1920,1080), (2560,1080), (1280,960)]:
        page.set_viewport_size(dict(zip(['width','height'],size)))
        page.evaluate("command('newGame');command('editSlot:0');highlight(fleet.length-1)")
        visible(page, '.pick.focused')
        page.evaluate("command('back');command('toMaps');highlight(regions.length-1)")
        visible(page, '.mapCard.focused')
        page.evaluate("home('garage');command('garage');command('prevCar')")
        visible(page, '.thumb.current')
        page.evaluate("command('back')")
    print('PASS scaled layout with 43 roster entries, 8 map cards and 4 viewport sizes')
    page.reload()
    page.keyboard.press('Enter')
    page.evaluate("""Object.defineProperty(window,'localStorage',{get(){throw new DOMException('unavailable')}})""")
    page.evaluate("""['newGame','toMaps','openMap:2','toMissions','brief:1','depart'].forEach(command)""")
    page.wait_for_selector('.soloPreview')
    assert page.evaluate('trip.error && !saves.available()')
    page.keyboard.press('Home')
    assert page.evaluate("ui.page==='main'")
    print('PASS blocked storage warns and keeps the menu usable')


if __name__ == '__main__':
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel="msedge", headless=True)
        tab = browser.new_page(offline=True, viewport={'width':1366,'height':768})
        failures = []
        tab.on('pageerror',lambda error: failures.append(str(error)))
        tab.on('console',lambda msg: failures.append(msg.text) if msg.type == 'error' else None)
        run(tab)
        browser.close()
        assert not failures, failures
        print('PASS no runtime errors')
