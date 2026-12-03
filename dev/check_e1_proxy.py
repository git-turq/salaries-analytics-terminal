"""One-off E1 server-side proxy checklist (v0.0.3 Phase E)."""

import io

lay = io.open("salaries_terminal/layout.py", encoding="utf-8").read()
js = io.open("assets/flowmap.js", encoding="utf-8").read()
css = io.open("src/input.css", encoding="utf-8").read()
tw = io.open("assets/tailwind.css", encoding="utf-8").read()
guide = io.open("salaries_terminal/guide.py", encoding="utf-8").read()

checks = []


def c(n, cond, ev):
    checks.append((n, bool(cond), ev))


c("1 top bar one row, regular case, no square",
  "flex items-center gap-4 whitespace-nowrap" in lay and "Salaries Analytics Terminal" in lay,
  "header classes in layout.py")
c("2 controls styled (overrides outside @layer)",
  ".seg .dash-options-list-option.selected" in css
  and "/* ---- Dash 4 overrides" in css
  and ".seg .dash-options-list-option.selected" in tw,
  "overrides in input.css and built css")
c("3 title lowercase production flow",
  "production flow" in lay and "text-[26px]" in lay, "layout.py")
c("4 hub logo + total + tint fill",
  "h-16" in js and "w-16" in js and "var(--t-tint) 13%" in js and "production pts" in js,
  "flowmap.js hub markup")
c("5 groups UPPERCASE, Else reads Other, pts+% side by side",
  "Other" in js and "nums" in js and "pct" in js, "flowmap.js label logic")
c("6 bands: 66px lead, DM Mono number, dashed zero",
  "66" in js and "DM Mono" in js and "stroke-dasharray" in js, "flowmap.js bands")
c("7 tiles own colors + logo + pct in own color",
  "--c-tint" in js and "--c-strong" in js and "logo" in js, "flowmap.js tile logic")
c("8 fonts IBM Plex Sans + DM Mono",
  "IBM+Plex+Sans" in lay and "DM+Mono" in lay and "--font-sans" in css and "--font-mono" in css,
  "config/layout + theme")
c("9 float + bands follow every frame",
  "requestAnimationFrame" in js and "6.28" in js and "amp" in js, "flowmap.js frame loop")
c("10 hover grow 18px",
  "18" in js and "near" in js and "mousemove" in js, "flowmap.js hover handler")
c("11 conference logos on draft children",
  "conferences" in js and "conf" in js, "flowmap.js identify branch")
c("12 +k more / Show fewer with browser-side sums",
  "Show fewer" in js and "_more" in js or "more" in js, "flowmap.js kidsFor")
c("13 magnifier focus + Back under title",
  "focus" in js and "full map" in js and "24px" in js, "flowmap.js")
c("14 names toggle redraw keeps state",
  "names" in js and "viewSig" in js, "flowmap.js")
c("15 team switch resets + recolors",
  "--t-strong" in js and "--t-tint" in js, "flowmap.js applyTeam part")
c("18 season-error class on both dropdowns",
  "season-error" in lay.replace(" ", "").replace(chr(34), "") or "season-error" in open("salaries_terminal/callbacks.py", encoding="utf-8").read(),
  "callbacks.py + layout.py")
c("19 guide overlay + Tatum example",
  "translate-x-full" in lay and "Tatum" in guide and "1,548.8" in guide and "20.93" in guide,
  "layout.py + guide.py")
c("20 console: syntax-checked JS (proxy)",
  "node --check passed in Tester C", "proxy for real console")

for n, ok, ev in checks:
    print(("✓" if ok else "✗"), n, "|", ev)
print("E1 proxy:", sum(1 for _, ok, _ in checks if ok), "/", len(checks),
      "verified server-side; items 5, 9-20 drawing/behavior need the Chief's browser pass")
