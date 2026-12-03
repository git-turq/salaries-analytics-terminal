# Phase E: verify against the mockup, fix, hand off (2 testers in parallel, then fixes)

**Needs:** Gate D passed.
**Produces:** a checked app, an updated README, a final BUILD_LOG section, and **the one report to the Chief**.

## Senior: before the testers
Start the app (`uv run app.py`) and keep it running. Make sure both testers can open http://127.0.0.1:8050 **and** the mockup `docs/design/mockups_R3/index.html` in a browser, or in whatever browser tool Kilo provides. If no tester can drive a browser, do E1 yourself by hand.

## Tester E1: look and behavior (browser, side by side with the mockup)
> **Tester brief E1**
> Don't edit any file. Open the app and the mockup side by side, at a desktop width of about 1440 px. For each line, write ✅ or ❌ plus a one-line note (what you saw):
>
> **Look**
> 1. Top bar is one row: "Salaries Analytics Terminal" in regular case with no colored square; Team (with logo), Seasons, Outflow, Separate FA (a switch), Names, then Guide and the under-panel icon on the right.
> 2. Controls look like the mockup: segmented buttons with the selected one filled in the team color, and a round switch. They must **not** look like default radio buttons or checkboxes.
> 3. Title "production flow": lowercase, plain sans-serif, top-left. No subtitle and no data notes anywhere on the map.
> 4. Hub: team logo, BOSTON over CELTICS in team green, **24,340** production pts, soft green fill.
> 5. Groups are pastel boxes with UPPERCASE names and "pts" + "%" side by side. "Else" reads OTHER.
> 6. Bands are thick, with no arrowheads; each number sits flat inside its band near the hub ("10,419 →").
> 7. Tiles are tinted with **their own** team colors and show logos; the % is in that team's color.
> 8. Fonts: IBM Plex Sans for text, DM Mono for numbers. Check one element of each in dev tools.
>
> **Behavior**
> 9. Nodes float gently; bands stay attached.
> 10. Moving the cursor near a group makes it visibly grow, with a ring.
> 11. Clicking Draft opens college conferences with **conference logos** (ACC, Big Ten, Big East, SEC…).
> 12. Clicking "+4 MORE" (left NBA) shows Bulls, 76ers, Magic and Jazz, plus "Show fewer"; clicking "Show fewer" folds them back.
> 13. The magnifier zooms in on the hub + that one group + **all** its tiles; the "went to" side disappears; "Back to full map" sits under the title and doesn't overlap anything. Back restores the full map.
> 14. Names → Nickname: tiles and hub show only nicknames, and nothing else changes (the open groups stay open).
> 15. Team → Los Angeles Lakers: everything switches to purple and gold, including the selected segment and switch colors, and the groups reset.
> 16. Outflow → For next team: right side shows FREE AGENCY 1,653 · NBA 1,960 · OTHER —.
> 17. Separate FA off: the Free Agency groups disappear on both sides.
> 18. Season start after season end: the season boxes get a red outline and the map keeps the last good view.
> 19. Guide opens as an overlay from the right and the map doesn't move. It contains the Tatum example (20.93 × 74 = 1,548.8) and a live "% of team" example. The under panel slides up from the bottom without breaking the page.
> 20. Browser console: no red errors after doing all of the above.
>
> Also list **every visible difference from the mockup**, even small ones (spacing, sizes, colors).

## Tester E2: numbers and commands
> **Tester brief E2**
> Don't edit any file. Run, and paste the last lines of each:
> 1. `uv run pytest -q`
> 2. `uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py check-app app.py`
> 3. `uv run node --check assets/flowmap.js`
> 4. `uv run npm run build:css`, then confirm that the file size of `assets/tailwind.css` is greater than 10 KB.
> 5. Probe the view callback with the dashkit `probe-callback` command for the default inputs and for `season-start="2025-26", season-end="2023-24"`. Expect the second to return no update for `flow-view` and the `season-error` class on both season dropdowns. Use `--payload` if needed for multiple outputs (see the skill's recipes).
> 6. Compare the on-screen numbers table in SPEC_v0.0.3 §10 with `cached_flow_view("BOS","2023-24","2025-26",True,"For team")`, rounded the same way the screen rounds. Report any mismatch.

## Senior: fixes and hand-off
1. Fix every ❌ that is a bug, meaning it differs from the SPEC or the mockup. Allow two attempts each, then re-check those lines only.
   - Anything that's a **taste** question rather than a bug goes in the report as a design question. **Don't** change the design on your own.
2. **README.md:** rewrite the top half for v0.0.3.
   - **What you're looking at:** describe the new screen in plain words, using the Chief's vocabulary: hub, groups, tiles, bands, "+k more", magnifier, Guide.
   - **How to run:**
     ```
     uv sync
     uv run npm run build:css
     uv run app.py
     ```
     Add one line explaining that `build:css` must be re-run after changing any class name.
   - **The project map table:** add `cache.py`, `branding.py`, `guide.py`, `assets/flowmap.js`, `src/input.css` and `assets/tailwind.css`; remove `elements.py`, `styles.py`, `float.js` and `hover.js`.
   - Delete "Per $1M mode" and every other v0.0.1-only control.
3. **BUILD_LOG:** close the `## v0.0.3` section with the gate results for A–E.
4. **Send the final report**, using the template in `00_START_HERE_v0.0.3.md`. Include E1's list of differences from the mockup.

## Gate E
- [ ] E1: no ❌ left that's a bug (taste items are listed as design questions instead).
- [ ] E2: items 1–6 pass.
- [ ] README and BUILD_LOG updated.
- [ ] Final report sent.
