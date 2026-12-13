"""Scripted-bot check that each planted bug reproduces in the playtest build and is gone in ?fixed=1.
Usage: python3 verify_bugs.py <path-or-url-to-index.html>"""
import sys, time, json, pathlib
from playwright.sync_api import sync_playwright

TARGET = sys.argv[1]
BASE = TARGET if TARGET.startswith("http") else pathlib.Path(TARGET).resolve().as_uri()
T = 48


def go_to(page, c, r, tol=6, timeout=8):
    """Steer the character to the centre of tile (c, r) with keyboard input only."""
    tx, ty = c * T + T / 2, r * T + T / 2
    end = time.time() + timeout
    while time.time() < end:
        p = page.evaluate("__game.player")
        dx, dy = tx - p["x"], ty - p["y"]
        if abs(dx) <= tol and abs(dy) <= tol:
            return True
        keys = []
        if dx > tol: keys.append("ArrowRight")
        if dx < -tol: keys.append("ArrowLeft")
        if dy > tol: keys.append("ArrowDown")
        if dy < -tol: keys.append("ArrowUp")
        for k in keys: page.keyboard.down(k)
        page.wait_for_timeout(40)
        for k in keys: page.keyboard.up(k)
    return False


def route(page, pts):
    return all(go_to(page, c, r) for c, r in pts)


TO_NPC = [(2, 3), (3, 3)]
NPC_TO_KEY = [(6, 3), (8, 3), (11, 4), (11, 5)]
KEY_TO_DOOR = [(12, 4), (13, 3)]
DOOR_TO_GOAL = [(15, 3), (17, 3)]


def new_game(page, url):
    page.goto(url); page.wait_for_timeout(300)
    page.click("#btn-start"); page.wait_for_timeout(200)


def run(fixed):
    url = BASE + ("?fixed=1" if fixed else "")
    res = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch(); page = b.new_page(viewport={"width": 1000, "height": 660})

        # 1. Localization: German Start button clipped
        page.goto(url); page.wait_for_timeout(200)
        page.click("#btn-settings"); page.select_option("#lang", "de"); page.click("#btn-back")
        res["bug1_de_button_clipped"] = page.evaluate("(()=>{const b=document.getElementById('btn-start');return b.scrollWidth>b.clientWidth})()")
        page.screenshot(path=f"shot_title_de{'_fixed' if fixed else ''}.png")

        # 5. Happy path A->B
        new_game(page, url)
        ok = route(page, TO_NPC); page.keyboard.press("e")
        ok &= route(page, NPC_TO_KEY + KEY_TO_DOOR); page.keyboard.press("e")
        ok &= route(page, DOOR_TO_GOAL); page.wait_for_timeout(200)
        res["happy_path_win"] = page.evaluate("__game.state") == "win"

        # 3. Soft-lock: key first, then NPC
        new_game(page, url)
        route(page, [(6, 3), (8, 3), (11, 4), (11, 5)])
        route(page, [(8, 3), (6, 3), (3, 3)]); page.keyboard.press("e"); page.wait_for_timeout(100)
        route(page, NPC_TO_KEY[:3] + KEY_TO_DOOR); page.keyboard.press("e"); page.wait_for_timeout(100)
        res["bug3_softlock_key_lost"] = not page.evaluate("__game.flags.doorOpen")

        # 2. Out of bounds through the gap in the bottom wall
        new_game(page, url)
        route(page, [(6, 3), (8, 3), (10, 6), (10, 9)])
        page.keyboard.down("ArrowDown"); page.wait_for_timeout(1200); page.keyboard.up("ArrowDown")
        res["bug2_out_of_bounds"] = any(e["type"] == "out_of_bounds" for e in page.evaluate("__game.events"))
        page.screenshot(path=f"shot_oob{'_fixed' if fixed else ''}.png")

        # 4. Speed after pause/resume
        def speed():
            route(page, [(2, 5)]); a = page.evaluate("__game.player")
            page.keyboard.down("ArrowDown"); page.wait_for_timeout(500); page.keyboard.up("ArrowDown")
            b2 = page.evaluate("__game.player"); return b2["y"] - a["y"]
        new_game(page, url)
        s1 = speed()
        for _ in range(2):
            page.keyboard.press("Escape"); page.wait_for_timeout(150); page.click("#btn-resume"); page.wait_for_timeout(150)
        s2 = speed()
        res["speed_before_after"] = [round(s1), round(s2)]
        res["bug4_speedup_after_resume"] = s2 > s1 * 1.5
        b.close()
    return res


if __name__ == "__main__":
    print(json.dumps({"playtest_build": run(False), "fixed_build": run(True)}, indent=2))
