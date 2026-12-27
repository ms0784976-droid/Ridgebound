"""Check that Edge can decode moving images from our silent raw canvas recording."""
from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parents[1]/'Saved/Checks'
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True)
    page=browser.new_page(offline=True)
    page.goto((out/'Blackpine.webm').as_uri())
    video=page.locator('video')
    page.evaluate("""()=>{const v=document.querySelector('video');v.muted=true;v.playbackRate=3;return v.play()}""")
    page.wait_for_function("document.querySelector('video').currentTime > 1")
    page.wait_for_function("document.querySelector('video').currentTime > 8")
    page.wait_for_function("document.querySelector('video').ended")
    played=video.evaluate("v=>[v.currentTime,v.videoWidth,v.videoHeight,v.getVideoPlaybackQuality().totalVideoFrames]")
    assert played[0]>11 and played[1:3]==[960,540] and played[3]>40,played
    print('PASS recording',played)
    browser.close()
