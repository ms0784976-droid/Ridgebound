"""Render the project's web UI as transparent PNG brushes in headless Chrome.
Run node tools/export-umg.cjs first. No game profile or network access needed.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

PROJECT = Path(__file__).resolve().parents[1]
BRUSHES = PROJECT / 'UMG' / 'Brushes'


def render_icons(browser):
    """Use Chromium's native SVG renderer for the icon set and brand marks."""
    page = browser.new_page(viewport={"width": 1920, "height": 1080}, offline=True)
    for svg in sorted((PROJECT / 'UMG' / 'Icons').glob('*.svg')):
        page.goto(svg.as_uri())
        page.screenshot(path=BRUSHES / (svg.stem + '.png'), omit_background=True,
                        clip={"x": 0, "y": 0, "width": 128, "height": 128})
    for svg, name, width, height in [('mark', 'Badge', 256, 256), ('ridgebound', 'Wordmark', 1805, 538)]:
        page.set_viewport_size({"width": width, "height": height})
        page.goto((PROJECT / 'assets' / 'ui' / (svg + '.svg')).as_uri())
        page.screenshot(path=BRUSHES / ('T_' + name + '.png'), omit_background=True)
    page.close()


def render_states(browser):
    """Capture text-free CSS focus layers at 3x directly from their menu states."""
    page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=3,
                            offline=True, reduced_motion="reduce")
    page.goto((PROJECT / 'index.html').as_uri())
    page.keyboard.press('Enter')
    page.add_style_tag(content="""
      html,body {background:transparent !important}
      body * { visibility:hidden !important }
      .menuItem.focused .swipe, .menuItem.focused .swipe:before,
      .menuItem.focused .swipe:after {visibility:visible !important;box-shadow:none !important}
      * {transition:none !important;animation:none !important}
    """)
    page.evaluate("document.fonts.ready")
    box = page.locator('.menuItem.focused').bounding_box()
    page.screenshot(path=BRUSHES / 'T_MenuFocus.png', omit_background=True,
                    clip={"x": box['x'] - 8, "y": round(box['y']), "width": 528, "height": 76})
    page.close()


if __name__ == '__main__':
    with sync_playwright() as driver:
        chrome = driver.chromium.launch(channel='chrome', headless=True)
        render_icons(chrome)
        render_states(chrome)
        chrome.close()
    print('Exported', len(list(BRUSHES.glob('T_Icon_*.png'))), 'icons plus badge, logo and focus strip.')
