"""Offline acceptance run. Requires Python, Playwright and installed Chrome.

Run python tests/menu.py from the project root. A fresh temporary Chrome profile
is reused across two launches, then discarded. Never opens the default profile.
"""

from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright


ENTRY = (Path(__file__).resolve().parents[1] / "index.html").as_uri()
MENU = ["newGame", "load", "multiplayer", "garage", "settings", "credits", "exit"]
TRUCKS = ["summit", "boreal", "ember"]


@contextmanager
def session(browser, profile):
    """Collect page errors and failed local loads in an isolated browser."""
    context = browser.launch_persistent_context(
        profile, channel="chrome", headless=True, offline=True,
        viewport={"width": 1600, "height": 900}, reduced_motion="reduce",
    )
    page = context.pages[0]
    errors = []
    page.set_default_timeout(6000)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.on("requestfailed", lambda req: errors.append((req.url, req.failure))
            if req.failure != "net::ERR_ABORTED" else None)
    try:
        page.goto(ENTRY)
        screen(page, "splash")
        yield page
        assert not errors, errors
    finally:
        if errors:
            print("Browser errors", errors)
        context.close()


def screen(page, name):
    """Wait through asynchronous loading and assert the rendered route."""
    page.wait_for_function("name => document.documentElement.dataset.page === name", arg=name)
    assert page.locator("#screen section").count() > 0


def poke(page, cmd):
    """Dispatch a bubbling button click independently of transitions and layout."""
    page.locator(f'[data-cmd="{cmd}"]').first.dispatch_event("click")


def press(page, *keys):
    """Use browser keyboard events including keydown and keyup."""
    for key in keys:
        page.keyboard.press(key)


def startup(page):
    """Exercise a real keyboard activation and check the main navigation order."""
    press(page, "Enter")
    screen(page, "main")
    assert page.locator(".menuItem").evaluate_all("items => items.map(i => i.dataset.cmd)") == MENU


def media(page):
    """Decode every route and truck image, shared artwork, score and six effects."""
    page.wait_for_function("!document.querySelector('#music').paused && document.querySelector('#music').currentTime > 0")
    sizes = page.evaluate("""async () => {
      const images = [...fleet.map(vehicleArt), ...regions.map(regionArt),
        ...['mark','ridgebound','wear','contours'].map(name => 'assets/ui/' + name + '.svg')];
      const audio = [document.querySelector('#music').src,
        ...['step','back','confirm','vehicle','tab','ignite'].map(name => 'assets/audio/UI_' + name + '.wav')];
      return Promise.all([
        ...images.map(async src => { const img = new Image(); img.src = src; await img.decode();
          return img.naturalWidth * img.naturalHeight; }),
        ...audio.map(src => new Promise((resolve, reject) => {
          const a = new Audio();
          a.onloadeddata = () => resolve(a.duration);
          a.onerror = () => reject(new Error(src));
          a.preload = 'auto';
          a.src = src;
        }))
      ]);
    }""")
    assert len(sizes) >= 17 and all(n > 0 for n in sizes), sizes
    print("Decoded", len(sizes), "image and audio resources; music playback advanced")


def home_and_settings(page):
    """Test the original profile, scenes, read-only gallery, tabs, remapping and locale."""
    assert page.evaluate("saves.list()") == [None] * 5
    # Actual pointer interaction on the main menu.
    page.locator('.menuItem[data-cmd="load"]').hover()
    page.locator('.menuItem[data-cmd="load"]').click()
    screen(page, "load")
    assert page.locator(".fileRow").count() == 5
    press(page, "Escape")
    poke(page, "profile")
    page.locator("#nameField").fill("Ridge <07>")
    press(page, "Enter")
    assert page.locator(".driver-copy strong").text_content() == "Ridge <07>"
    press(page, "e")
    assert page.evaluate("prefs.scene") == 1
    press(page, "q")
    assert page.evaluate("prefs.scene") == 0
    before = page.evaluate("[prefs.vehicle,prefs.scene,trip.convoy]")
    poke(page, "garage")
    screen(page, "garage")
    assert page.locator(".garageView .primary, [data-cmd=equip]").count() == 0
    for index in [1, 2, 0]:
        press(page, "ArrowRight")
        assert page.locator(".vehicleHead h2").text_content() == page.evaluate(f"fleet[{index}].name")
        assert page.locator(".stat").count() == 6
    poke(page, "vehicle:2")
    press(page, "Escape")
    assert page.evaluate("[prefs.vehicle,prefs.scene,trip.convoy]") == before
    poke(page, "settings")
    screen(page, "settings")
    press(page, "ArrowLeft")
    assert page.evaluate("prefs.resolution") == 0
    poke(page, "reset")
    poke(page, "cancel")
    assert page.evaluate("prefs.resolution") == 0
    poke(page, "reset")
    poke(page, "accept")
    assert page.evaluate("prefs.resolution === defaults.resolution")
    press(page, "e", "ArrowLeft", "ArrowDown", "ArrowRight", "ArrowDown", "ArrowLeft")
    assert page.evaluate("[prefs.master,prefs.music,prefs.effects]") == [67, 53, 59]
    poke(page, "mute")
    assert page.evaluate("prefs.muted && document.querySelector('#music').volume === 0")
    poke(page, "tab:2")
    poke(page, "bindings")
    poke(page, "bind:up")
    press(page, "k")
    assert page.evaluate("prefs.bindings.up === 'KeyK'")
    press(page, "ArrowDown", "k")
    assert page.locator(".focused").get_attribute("data-cmd") == "bind:up"
    poke(page, "bind:up")
    press(page, "ArrowDown")
    assert page.evaluate("prefs.bindings.down === 'KeyK'")
    poke(page, "resetKeys")
    press(page, "Escape")
    poke(page, "tab:3")
    poke(page, "change:language:1")
    assert page.locator("#screen").get_attribute("dir") == "rtl"
    poke(page, "change:units:1")
    press(page, "Escape")
    poke(page, "garage")
    assert "lb-ft" in page.locator(".stats").text_content()
    press(page, "Escape")
    poke(page, "settings")
    poke(page, "tab:3")
    poke(page, "reset")
    poke(page, "accept")
    assert page.evaluate("prefs.language === 'en' && prefs.units === 'metric'")
    page.reload()
    startup(page)
    assert page.evaluate("[prefs.master,prefs.music,prefs.effects,prefs.muted,prefs.name]") == [
        67, 53, 59, True, "Ridge <07>"
    ]
    poke(page, "mute")
    assert abs(page.evaluate("document.querySelector('#music').volume") - .67 * .53) < .00001
    poke(page, "credits")
    screen(page, "credits")
    assert "Barlow" in page.locator(".creditsView").text_content()
    press(page, "Enter")
    screen(page, "main")
    print("Profile, empty slots, mouse, scene, gallery, settings, remapping, locale, reload and credits passed")


def multiplayer(page):
    """Check the local join, hosting, invite and cancellation paths."""
    poke(page, "multiplayer")
    poke(page, "quick")
    press(page, "Escape")
    screen(page, "multiplayer")
    poke(page, "quick")
    screen(page, "lobby")
    poke(page, "ready")
    poke(page, "preview")
    screen(page, "preview")
    assert page.locator('[data-cmd="saveNow"]').count() == 0
    press(page, "Enter", "Enter", "Escape", "Escape")
    screen(page, "multiplayer")
    poke(page, "find")
    poke(page, "refresh")
    poke(page, "join:SNOW82")
    assert page.evaluate("ui.room.loc") == 1
    press(page, "Escape")
    poke(page, "create")
    for field in ["region", "access", "capacity"]:
        poke(page, f"change:{field}:1")
    poke(page, "host")
    assert page.evaluate("ui.room.private && ui.room.loc === 1 && ui.room.max === 2")
    code = page.evaluate("ui.room.code")
    press(page, "Escape")
    poke(page, "find")
    assert page.locator(f'[data-cmd="join:{code}"]').count() == 0
    press(page, "Escape")
    poke(page, "code")
    page.locator("#roomCode").fill("123")
    press(page, "Enter")
    assert page.locator("#validation").text_content()
    poke(page, "example")
    press(page, "Enter")
    screen(page, "lobby")
    assert page.evaluate("ui.room.code") == code
    press(page, "Escape", "Escape")
    screen(page, "main")
    assert page.evaluate("saves.list().every(s => s === null)")
    print("Local matchmaking, cancellation, roster, lobby preview, server list and private codes passed")


def convoy_and_routes(page):
    """Drive the real selection handlers, including every briefing and back path."""
    poke(page, "newGame")
    screen(page, "convoy")
    assert page.evaluate("trip.convoy") == ["summit", None, None]
    press(page, "ArrowDown", "Enter")
    screen(page, "picker")
    assert page.locator('[data-cmd="assign:0"]').get_attribute("aria-disabled") == "true"
    poke(page, "assign:0")
    assert page.evaluate("trip.convoy") == ["summit", None, None]
    poke(page, "assign:1")
    poke(page, "editSlot:2")
    poke(page, "assign:2")
    assert page.evaluate("trip.convoy") == TRUCKS
    for index in [1, 0]:
        poke(page, "editSlot:0")
        poke(page, "assign:" + str(index))
        assert sorted(page.evaluate("trip.convoy")) == sorted(TRUCKS)
    poke(page, "editSlot:2")
    poke(page, "removeCar")
    assert page.evaluate("trip.convoy") == ["summit", "boreal", None]
    poke(page, "editSlot:2")
    press(page, "Enter")
    assert page.evaluate("trip.convoy") == TRUCKS
    poke(page, "toMaps")
    screen(page, "maps")
    assert page.locator(".mapCard").count() == 3
    count = 0
    for i, region in enumerate(["blackpine", "whitefall", "redmesa"]):
        poke(page, f"openMap:{i}")
        screen(page, "regionDetails")
        assert page.evaluate("trip.mapId") == region
        assert page.locator(".facts .stat").count() == 4
        press(page, "Enter")
        screen(page, "missions")
        routes = page.evaluate("missions.filter(m => m.mapId === trip.mapId)")
        assert page.locator(".missionRow").count() == len(routes) >= 7
        for j, route in enumerate(routes):
            if j:
                press(page, "ArrowDown")
            assert route["title"][0] in page.locator("#contract h2").text_content()
            assert route["description"][0] in page.locator("#contract p").text_content()
            assert page.locator(".suggest bdi").text_content().strip()
            press(page, "Enter")
            screen(page, "briefing")
            assert page.evaluate("[trip.mapId,trip.missionId]") == [region, route["id"]]
            assert page.locator(".member img").count() == 3
            assert route["title"][0] in page.locator(".briefingHero").text_content()
            count += 1
            press(page, "Escape")
            screen(page, "missions")
        press(page, "Escape", "Escape")
        screen(page, "maps")
    assert page.evaluate("saves.list().every(s => s === null)")
    poke(page, "openMap:0")
    poke(page, "toMissions")
    poke(page, "brief:0")
    # Cancel before the asynchronous decode resolves.
    page.locator('[data-cmd="depart"]').evaluate("""button => {
      button.click();
      document.querySelector('footer [data-cmd="back"]').click();
    }""")
    screen(page, "briefing")
    assert page.evaluate("saves.list().every(s => s === null)")
    print("Convoy swaps, duplicate blocking, all", count, "briefings and loading cancellation passed")


def start_and_save(page):
    """Observe actual periodic and manual saves, then leave the browser in preview."""
    press(page, "Enter")
    screen(page, "preview")
    first = page.evaluate("saves.read(0)")
    assert first["convoy"] == TRUCKS and first["missionId"] == "pine-supply"
    assert first["progress"] == 0 and first["unlocked"] == TRUCKS
    press(page, "Space")
    assert page.evaluate("ui.hidden")
    press(page, "Enter")
    poke(page, "saveNow")
    revision = page.evaluate("saves.read(0).revision")
    assert revision != first["revision"]
    page.wait_for_function("rev => saves.read(0).revision !== rev", arg=revision, polling=100, timeout=20000)
    assert page.evaluate("saves.read(0).playSeconds > 0")
    page.reload()
    startup(page)
    poke(page, "load")
    poke(page, "file:0")
    assert page.locator("#saveDetails .stat").count() == 6
    poke(page, "rename")
    page.locator("#nameField").fill("Valley run 01")
    press(page, "Enter")
    assert page.evaluate("saves.read(0).name") == "Valley run 01"
    print("Preview, HUD, zero progress, manual save, periodic autosave, reload and rename passed")


def restore_and_delete(page):
    """Reopen the real browser profile, restore a journey, then fill and free slots."""
    startup(page)
    assert page.evaluate("[prefs.master,prefs.music,prefs.effects,prefs.muted]") == [67, 53, 59, False]
    press(page, "ArrowDown", "Enter")
    screen(page, "load")
    assert "Valley run 01" in page.locator("#saveDetails").text_content()
    saved = page.evaluate("saves.read(0)")
    press(page, "Enter", "Enter")
    screen(page, "preview")
    assert page.evaluate("[trip.convoy,trip.mapId,trip.missionId]") == [TRUCKS, "blackpine", "pine-supply"]
    press(page, "F5")
    screen(page, "preview")
    assert page.evaluate("saves.read(0).revision") != saved["revision"]
    press(page, "Escape")
    screen(page, "load")
    assert page.evaluate("saves.read(0).playSeconds") > saved["playSeconds"]
    for index in range(1, 5):
        poke(page, f"file:{index}")
        poke(page, "createSave")
        if index == 1:
            poke(page, "editSlot:1")
            poke(page, "assign:2")
        poke(page, "toMaps")
        poke(page, "openMap:" + str(index % 3))
        poke(page, "toMissions")
        poke(page, f"brief:{index}")
        poke(page, "depart")
        screen(page, "preview")
        record = page.evaluate(f"saves.read({index})")
        assert record["mapId"] == ["blackpine", "whitefall", "redmesa"][index % 3]
        assert sum(bool(x) for x in record["convoy"]) == (2 if index == 1 else 1)
        press(page, *["Escape"] * 6)
        screen(page, "load")
    records = page.evaluate("saves.list()")
    assert all(records)
    press(page, "Escape")
    for button in ["newGame", "toMaps", "openMap:2", "toMissions", "brief:0", "depart"]:
        poke(page, button)
    screen(page, "preview")
    poke(page, "saveNow")
    assert page.evaluate("saves.list()") == records
    page.reload()
    startup(page)
    poke(page, "load")
    poke(page, "file:1")
    poke(page, "delete")
    assert page.evaluate("ui.modal") == "delete"
    press(page, "Escape")
    assert page.evaluate("saves.list()") == records
    poke(page, "delete")
    press(page, "ArrowRight", "Enter")
    records[1] = None
    assert page.evaluate("saves.list()") == records
    page.reload()
    assert page.evaluate("saves.list()") == records
    print("Browser restart, restore, F5, five slots, full storage and confirmed deletion passed")


def gamepad_and_exit(page):
    """Simulate a standard gamepad through the browser input API, including release."""
    page.evaluate("""() => {
      window.mockPad = {connected:true,axes:[0,0],buttons:Array.from({length:17},()=>({pressed:false}))};
      window.reads = 0;
      Object.defineProperty(navigator, 'getGamepads', {value() { reads++; return [mockPad]; }});
    }""")

    def tap(index):
        """Hold each state until the game's own polling loop reads it."""
        for on in [True, False]:
            page.evaluate("([i,on]) => { reads = 0; mockPad.buttons[i].pressed = on; }", [index, on])
            page.wait_for_function("window.reads > 0")

    tap(0)
    screen(page, "main")
    tap(3)
    assert page.evaluate("ui.modal") == "profile"
    tap(15)
    tap(12)
    assert page.locator("#nameField").input_value() == "B"
    tap(1)
    assert page.evaluate("prefs.name") == "Ridge <07>"
    tap(5)
    assert page.evaluate("prefs.scene") == 1
    tap(4)
    tap(13)
    tap(0)
    screen(page, "load")
    tap(0)
    tap(0)
    screen(page, "preview")
    revision = page.evaluate("saves.read(0).revision")
    tap(2)
    assert page.evaluate("saves.read(0).revision") != revision
    tap(1)
    tap(1)
    screen(page, "main")
    tap(12)
    tap(0)
    screen(page, "convoy")
    tap(1)
    tap(12)
    tap(0)
    assert page.evaluate("ui.modal === 'exit' && ui.source === 'pad'")
    tap(1)
    assert page.evaluate("!ui.modal")
    poke(page, "exit")
    poke(page, "accept")
    screen(page, "ended")
    assert page.evaluate("document.querySelector('#music').paused")
    press(page, "Enter")
    screen(page, "splash")
    print("Simulated gamepad A/B/X/Y, profile entry, bumpers, D-pad, exit cancellation and return to title passed")


if __name__ == "__main__":
    with TemporaryDirectory(prefix="ridgebound-menu-") as directory, sync_playwright() as driver:
        with session(driver.chromium, directory) as tab:
            startup(tab)
            media(tab)
            home_and_settings(tab)
            multiplayer(tab)
            convoy_and_routes(tab)
            start_and_save(tab)
        with session(driver.chromium, directory) as tab:
            restore_and_delete(tab)
            gamepad_and_exit(tab)
    print("PASS. No page exceptions, console errors or missing resources.")
