# Handwritten notes: typed transcription and how to read them

**Source:** `docs/reference/handwritten_ui_and_metrics_2026-11-21.pdf` (5 pages, by the Chief of Design, 2026-11-21).
**Also here:** `docs/reference/io_sketch_2026-09-29.png` (the first input/output sketch from 2026-09-29).

Pages 1–3 are drawn sideways (rotate them 90° clockwise to read). Pages 4–5 are upright.
**Where the notes and `instructions/SPEC_v0.0.1.md` differ, the SPEC wins.** The SPEC records the Chief's later answers. Those differences are marked **[SPEC]** below.

---

## Page 1: the whole screen ("MAIN ANALYTICS PANEL")

```
+--------------------------------------------------------------+------------------+
| MAIN ANALYTICS PANEL                                         |   SIDE PANEL     |
|                                                              |                  |
| Team: [Team A]  Metric: [Game Score per $1M v]  Season start:[  ] |  empty for now |
|                 Mode:   [points / per]          Season end:  [  ] |  clickable     |
|                 [ ] : separate free agency                    |                  |
|                                                              |                  |
|   NODE TYPE IN                                NODE TYPE OUT  |                  |
|  [ DRAFT ] \                                 / [FREE AGENCY] |                  |
|  [  NBA  ] -- METRIC IN -->  [ Team A ] -- METRIC OUT --> [ NBA ] |             |
|  [FREE AGENCY]/          (node type team)    \ [  ELSE  ]    |                  |
|  [ ELSE  ] /                                                 |                  |
+--------------------------------------------------------------+                  |
| UNDER PANEL                                                  |                  |
|   clickable, empty for now                                   |                  |
+--------------------------------------------------------------+------------------+
```

- Inflow ("node type in") column on the left, top to bottom: **Draft, NBA, Free Agency, Else**.
- Center: **Team A** ("node type team").
- Outflow ("node type out") column on the right, top to bottom: **Free Agency, NBA, Else**.
- Edges are labelled "METRIC IN" (left side, pointing into the team) and "METRIC OUT" (right side, pointing away from the team).
- **[SPEC]** Both panels are **truly empty** in v0.0.1: just the empty boxes, no text, no click behavior.
- **[SPEC]** Mode is **"Per $1M" vs "% of team"**, not raw points. There is no raw Game Score anywhere in v0.0.1.
- **[SPEC]** One extra control was added after the sketch: **Outflow: For team / For next team**.

## Page 2: what nodes show, and expanding a node

- **"NODE TYPE TEAM": `Team A  XXX`.** XXX = the total of the metric (here Game Score production per $1M). **NEVER in percentage**, because it would always be 100%.
- **"NODE TYPE IN": `NBA  XXX`.** XXX = per $1M or percentage, depending on Mode.
- **When clicked, it expands** into child nodes, each with its own XXX. The drawing shows NBA → `Golden State XXX`, `LA Lakers XXX`, `Timberwolves XXX`. **[SPEC]** Inflow children appear further **left**; outflow children mirror to the **right**.
- **"If for example it's a draft node"**, the children are **college conferences**: `SEC →`, `ACC →`, `Big 12 →`, "other leagues, etc." (written beside the team children as an example).
- **Magnifying glass**, with the note "Zooms in on this part of node". **[SPEC]** When a group is expanded, a small magnifier node appears next to it. Clicking it enters **focus mode**:
  - only that group and its children stay visible;
  - every other node is hidden;
  - a short stub line on the side facing the team shows the connection still exists;
  - a Back button (or clicking the stub) returns to the full map.

## Page 3: "What happens when separate free agency is toggled"

- **Toggled (checked):** `FREE AGENCY XXX` is its own node. Clicking it expands into `Team XXX`, `Team XXX`, `Team XXX`: the teams those free agents came from (inflow) or went to (outflow).
- **Not toggled (unchecked):** there is no Free Agency node. Free agents fold into `NBA XXX`. Each NBA child team shows a split:
  ```
  Team A
  Direct: XXX
  Agents: XXX
  ```
  **Direct** = trades and waiver moves. **Agents** = free agency.
- **[SPEC]** The checkbox applies to **both sides** (in and out), and it is **checked by default**.

## Page 4: tech stack and the flagship metric

**Packages:** Plotly Dash, Dash Cytoscape, Dash Mantine Components.

**Tech stack:**

| Layer | Tool |
|---|---|
| Prep | Pandas |
| Storage | DuckDB |
| Application | Dash |
| Network map | Cytoscape |
| Interface | Mantine Components |
| Deployment | "likely Plotly Cloud" (**[SPEC]** not in v0.0.1: localhost only) |

**Production metrics.** Flagship: **production points**.

```
Production per $1M (production points) =   AVG GAME SCORE
                                         ----------------------
                                         Cash Salary / 1,000,000
```

**Average game score** (the database holds season averages). This is Hollinger's Game Score, using the database's column names:

```
game_score = avg_pts
           + 0.4 * field_goals
           - 0.7 * fg_att
           - 0.4 * (fre_att - free_thr)
           + 0.7 * off_rb
           + 0.3 * def_rb
           + stls
           + 0.7 * asts
           + 0.7 * blks
           - 0.4 * fouls
           - tnvs
```

"Variables are straight from the database, the DuckDB."
**[SPEC]** Page 5's *season production* version is the one used everywhere (see below).

## Page 5: generalizing, and adding players together

- Production metrics can be generalized to each variable: "Prod per $1M = per-game stat / (season cash salary / 1,000,000)". Naming scheme: e.g. "Field goals in production points".
  - There are **no** production metrics for games, games started, minutes played, or any percentage stat (FG%, etc.).
  - **[SPEC]** v0.0.1 uses **Game Score only**. No other stat appears in the Metric dropdown.
- **"Source Season Production"** = Σ over the players from that source of (avg game score × games for that team). The note says "or any stat" in place of game score.
- **Worked example:**

  | Player | Season production (Game Score) | Salary | Prod per $1M |
  |---|---|---|---|
  | A | 100 | $1M | 100 |
  | B | 200 | $10M | 20 |
  | **Together** | **300** | **$11M** | **27.3** |

  "So Arrow's [a source's] prod per $1M = total season production of its players ÷ total salary of its players in millions."
  Note that it is **not** the average of 100 and 20 (that would be 60). The totals are divided, like a weighted average.

## 2026-09-29 I/O sketch (context only)

The earliest version of the same idea, drawn on 9/29:
- **Suppliers on the left**, each grouped by a sub-attribute: colleges/draft → conference, other teams → conference, international → players from.
- An arrow "INTO" the **Team** in the middle. The asset is players, priced by salary.
- **"Players out" "INTO" on the right**: other teams, foreign teams.
- Date range written as 2015–2020.

v0.0.1 is the first working version of this picture.
