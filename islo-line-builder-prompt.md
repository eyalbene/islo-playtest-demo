# Paste this into Islo → Factory "EyalB" → Lines → New line → "describe the work"

Build a Line called **ai-playtest** that runs a human-style playtest of a game build with AI agents and files the bugs in Linear.

**Machine: `playtest-rig`**
- Repo: <YOUR_GITHUB_REPO_URL> (contains `game/index.html`)
- Capability: **browser-use**
- Setup: serve the `game/` folder on port 8080 (for example `python3 -m http.server 8080 --directory game`) so the build is available at `http://localhost:8080/`
- Gateway: allow Linear access (team vNext)

**Line input:** `build_url`, default `http://localhost:8080/`. For the "fixed build" regression run, pass `http://localhost:8080/?fixed=1`.

**Trigger:** manual. Later this can be a webhook from CI that fires on every new build.

**Stages:**
1. `playtest`: run four prompt Agents on `playtest-rig`: `playtester-first-time`, `playtester-explorer`, `playtester-ux-loc`, `playtester-stress`.
   Run them in parallel if the Line supports fan-out. If it doesn't, run them one after another and pass each one's JSON result forward.
   Every Agent receives `build_url` and returns the findings JSON.
2. `triage`: the `triage-lead` Agent receives all four results, deduplicates them, assigns severity, re-checks S1/S2 bugs in the browser, and returns the verdict JSON.
3. Transition: if the verdict is FAIL or any bugs exist → `file`. If the verdict is PASS with no bugs → `done`.
4. `file`: the `bug-filer` Agent creates or updates Linear issues in team vNext and returns the markdown run report.
5. `done`.

Use the Agent prompts I'll provide (persona prompts plus the shared rules, triage-lead, bug-filer).
Use Claude Code as the harness for every Agent. Validate the manifest and show me the deployment plan before you deploy.
