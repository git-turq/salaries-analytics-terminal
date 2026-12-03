# Design Direction, Round 2

Salaries Analytics Terminal. Written 26 Nov 2026 from the Round 1 questionnaire answers. This page is the rulebook for the look; the build instructions will follow it once a mockup is approved.

## The one-sentence target
A light, dense, serious relationship map, in the spirit of Bloomberg's RMAP, that a career Excel salary analyst opens and thinks "this is modern and it has what I need". Not a startup landing page, not Minecraft blocks, not sports-y.

## Rules

| Area | Rule |
|---|---|
| **Page** | Layout A: one top control bar, map fills nearly the whole screen below it. The side and under panels are overlays that slide in on request and never push or break the page. No headline number cards for now. |
| **Background** | Plain white. No grid, no texture, no gradients, no glow. |
| **Color base** | White canvas, `#FAFAFF` bar, cool grey hairlines (`#E4E6EB`), near-black text `#1C1C1C`. Copper is dropped. |
| **Team color** | The selected team's colors (sampled from `logoimages/`) are the one accent: selected toggles, the hub, hover, headings' accent, the % numbers. Switching teams re-colors the app. Colors live in `mockups_R2/team_colors.json` (`strong` = text-safe on white, `tint` = hue for soft fills). |
| **Group tints** | Each source group gets a faint basketball pastel: Draft soft blue, NBA soft orange, Free Agency soft red, Other cool grey. Children inherit a lighter version. Never saturated. |
| **Negative numbers** | A soft red that sits with the pastels (`#C0504A` text, `#F0CFCB` band). |
| **Lines** | Thick bands, no arrowheads. Thickness = production. The number sits inside the band, along it. Minimum band width so a number always fits; bands with no value become a dashed hairline with "—". Bands attach to their own slot on a box edge (stacked, Sankey-style) so they never pile on one point. |
| **Boxes** | Name, production points, % of team. Per $1M is off the map for now (side panel later). Team names read `MILWAUKEE` (small) over `BUCKS` (bold); a Names toggle switches to nickname only. NBA team boxes carry their logo. The hub is bigger and carries the logo. Radius 6px, hairline borders, no side stripes, no shadows, no cards inside cards. |
| **Labels** | "Else" becomes **Other**. The merged children box becomes **+4 more** (so there are not two "Other"s). It opens on click like a group. |
| **Type** | Data, names and numbers: IBM Plex Mono. Titles ("Production Flow"): Source Serif 4, upright, never italic. No Inter. Uppercase only on control labels and team names; sentence case elsewhere. Numbers pop by weight and team color, not by size. |
| **Motion** | Keep the gentle float. Hover grow must be clearly visible (today it does nothing: bug). No bounce, no pulsing, no sparkle. Clicks behave as today. |
| **Hard no** | The "AI product" look: purple gradients, glass, glow, pill badges over headlines, sparkle icons, gradient text (see impeccable.style/slop). |

## Round 3 update (26 Nov 2026, replaces the rules above where they differ)

Chosen direction: **C's layout with B's color**, built in Tailwind. Mockup: `mockups_R3/index.html`.

| Area | Rule |
|---|---|
| **Map** | Groups are compact pastel boxes. The open group's teams sit in one column of tiles beside it, joined by thin spokes that fan out from a dot on the group's outer edge. Hub-to-group bands stay thick and carry their number. |
| **Tiles** | Each tile is lightly tinted with **its own** team's colors (or its conference's colors), with its logo. The % is in that team's color. Plain sources (Retired, No US college) are neutral grey; "+k more" has a dashed outline. Conference logos come from `logoimages/conferencelogos.jpeg` (`mockups_R3/logos/conf/`, colors in `conference_colors.json`). |
| **"+k more"** | Clickable. It expands the group to every source, with a "Show fewer" tile at the end. Past 8 tiles they go into two columns, largest sources in the inner column. |
| **Focus (magnifier)** | Zooms to just the hub plus that one group and all its sources. The other side and the other groups disappear, and the zoomed view fills the screen. A "Back to full map" button sits under the title, never on the map. |
| **Type** | UI and labels: IBM Plex Sans. Numbers only: DM Mono (keeps the "terminal" feel without making the whole app look like code). Title: lowercase "production flow" in IBM Plex Sans semibold (plain on purpose). Box and tile names stay UPPERCASE, with points and % side by side. |
| **Top bar** | "Salaries Analytics Terminal" in regular case, no colored square. Control labels in small sentence case. Separate FA is a switch. Guide and Under panel are on the right. |
| **No data notes on the map** | No subtitle, no "players / rows left out" line. Every explanation lives in the **Guide** (side panel, opened by the Guide button). It covers how to read the map, how production points are calculated (with a worked Jayson Tatum 2023-24 example: 20.93 Game Score × 74 games = 1,548.8), % of team with a live example, the two outflow modes, Separate FA, "+ more", and what's left out. |
| **Anti-slop checks** | From impeccable.style/slop and scanaislop.com. No gradients, glass, glow or sparkle. No side-stripe borders, and no hairline border paired with a big shadow. No extreme radius. Every control works or is visibly disabled. No gray text on colored tiles (tile secondary text is a darker shade of the tile's own color). Only the hub is prominent; everything else stays quiet. |

## Known bugs to fix in the next build
1. Hover grow (v0.0.2 Tweak C) has no visible effect.
2. The under panel breaks the page layout.
3. Computing one view takes ~1.5 s per control change (measured while making the mockup data). Worth caching in the build.

## Mockups
`mockups_R2/index.html`: double-click it to open in your browser. It's one page with real data for all 30 teams (window 2023-24 to 2025-26). The Team, Outflow, Separate FA and Names controls work. You can click groups, use the magnifier and open both panels. The seasons are fixed, and "+k more" doesn't open in the mockup. The small arrow after each band number comes from your sketch; it's easy to drop. Use the switcher in the bottom-left corner to compare the three map treatments:
- **A Ledger:** white boxes, hairline borders, grey bands. Quietest.
- **B Tinted:** pastel-filled boxes, bands carry their group's tint. Most color.
- **C Relationship map:** compact group labels with team tiles clustered around them, closest to the Bloomberg screen. Densest.

Pick one, or mix ("C's tiles with A's bands").
