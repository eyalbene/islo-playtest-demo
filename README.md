# AI Playtest Demo — Harbor Courier

A small browser game used as a playtest target for AI agents running on Islo.

| Path | What it is |
|---|---|
| `game/index.html` | **Harbor Courier**: a small top-down game with title, settings (EN/DE/JA), one level (talk to the Harbor Master → take the key → open the door → deliver to the beacon), pause and win screens. Controls: WASD or arrow keys to move, E to interact, Esc to pause. |
| `tools/verify_bugs.py` | A scripted regression bot (Playwright) used by the game's developer. |

The game reports its build number in the bottom-right corner. Add `?fixed=1` to the URL to load the fixed build.
