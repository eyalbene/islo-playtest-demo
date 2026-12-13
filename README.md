# AI Playtest Demo — Islo Line "ai-playtest"

**The pitch:** AAA studios still rely on human playtesters for the things scripted bots can't handle: "does this feel right",
sequence-breaking, clipped UI in some language, a soft-lock that only happens if you do things in the wrong order.
This demo shows an Islo Line running a **squad of AI playtesters**. They play from screenshots and the keyboard like people do.
A QA-lead agent triages their findings, and the confirmed bugs land in Linear. Running the Line again on the fixed build shows a clean pass.

## What's in the folder
| Path | What it is |
|---|---|
| `game/index.html` | **Harbor Courier**, a small top-down game: title, settings (EN/DE/JA), a level that goes from spawn A to beacon B (NPC → key → door → goal), pause and win screens. Add `?fixed=1` for the fixed build. |
| `agents/_shared-rules.md` | Rules that go in every playtester prompt: play visually, the dev-console rule, the findings JSON format |
| `agents/personas.md` | The four tester personas: first-time player, world breaker, UI & localization, menu masher |
| `agents/triage-and-filing.md` | Prompts for the QA lead (dedupe, severity, re-verify) and the bug filer (Linear vNext) |
| `islo-line-builder-prompt.md` | Paste-ready description for Islo's "New line" agent |
| `tools/verify_bugs.py` | A scripted bot (Playwright) that proves the planted bugs exist. It's the "old way" to compare against. |

## Planted bugs (your answer key, don't show it to the agents)
| # | Bug | Severity | Expected to be caught by |
|---|---|---|---|
| 1 | German "Abenteuer beginnen" is clipped on the Start button | S3 | ux-loc |
| 2 | Invisible gap in the bottom wall of the fountain room. The player walks out of the world and disappears under the HUD. | S2 | explorer |
| 3 | Taking the key **before** talking to the Harbor Master: the NPC's line wipes your inventory, the key is gone, and the door can never open (soft-lock) | S1 | explorer, sometimes first-time |
| 4 | Each pause → resume starts an extra game loop, so the player and timer speed up (about 2× after 2 resumes) | S2 | stress |

All four were verified with the scripted bot: they reproduce in the playtest build and are gone with `?fixed=1`, and the happy path finishes in both.

## Setup (about 30 minutes)
1. Push this folder to a GitHub repo the Islo GitHub integration can see.
2. Make sure the Linear integration is connected in Islo and team vNext is reachable.
3. In Factory **EyalB**, create Agents: four playtesters (persona + shared rules), `triage-lead`, and `bug-filer`.
4. Lines → New line → paste `islo-line-builder-prompt.md` (fill in the repo URL) → review the plan → deploy.

## Demo script (about 8 minutes)
1. **Set the scene (1 min):** "Battlefield V alone was estimated at ~0.5M hours of manual testing. Scripted bots break every time the game changes. What if the playtest team was agents?"
2. **Show the game (1 min):** play it for 20 seconds yourself. It looks fine.
3. **Run the Line** with `build_url=http://localhost:8080/`. Open **Runs** and watch the four testers work in parallel, then triage.
4. **Show the results:** the Linear vNext issues with repro steps and screenshots, and the run report verdict **FAIL**.
5. **Run it again on the fixed build** (`?fixed=1`) → verdict **PASS**. "That's your nightly regression playtest."
6. **Close:** the same Line can trigger from CI on every build. For a real studio, swap the HTML game for an Unreal/Unity build on a GPU machine. The faster that build is produced (hello, Incredibuild), the more playtest runs per day.

## Notes
- Agents can run non-deterministically, so do a rehearsal run. If a persona misses its bug, tighten that persona's prompt instead of telling it where the bug is.
- If your Islo Line can't fan out in parallel yet, sequential stages still work. The demo just takes longer, so start the run before the meeting.
