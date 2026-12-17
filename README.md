# AI Playtest Demo — Harbor Courier

A small browser game used as a playtest target for AI agents running on Islo.

| Path | What it is |
|---|---|
| `game/index.html` | **Harbor Courier**: a small top-down game with title, settings (EN/DE/JA), one level (talk to the Harbor Master → take the key → open the door → deliver to the beacon), pause and win screens. Controls: WASD or arrow keys to move, E to interact, Esc to pause. |
| `package.json` | Pins Playwright for Node. `npm ci` installs it and its Chromium (postinstall). |
| `scripts/browser-smoke.mjs` | `npm test`: checks that Chromium starts, the game page loads and the QA debug shortcut works. |
| `.github/workflows/ci.yml` | CI: runs `npm ci` and `npm test` on every push to main. |

The game reports its build number in the bottom-right corner. Add `?fixed=1` to the URL to load the fixed build.

QA debug shortcut (for localization testing): `?lang=en|de|ja&screen=title|settings|hud|pause|win`; with `screen=hud`, `&at=npc|key|door|goal`, `&tile=c,r` (any floor tile) and `&items=parcel,key`.
