# Browser checks with the Playwright MCP

## Session hygiene

- One isolated context per ticket (`browser_tabs` new, `isolatedContext`). A fresh context also has
  empty local storage, handy for "nothing stored" cases.
- At most two page loads per scripted call; 5 s click timeouts. Navigating by clicking in-app links
  is cheaper than `goto`.
- Other sessions can open tabs in the same browser, and the "current" tab may move to theirs. Select
  your own tab before each call and check `page.url()` at the start of the code.
- `page.screenshot({ path })` may only write inside the MCP server's workspace. Prefer
  `browser_take_screenshot` without a filename, then move the file to the artifacts folder.
- Downloads land in the MCP server's workspace (`.playwright-mcp/`), which may be another repo. Move
  them to the artifacts folder straight away.
- The MCP browser is usually Chromium only. Safari, real screen readers and real OS settings are
  device checks: record them as blocked with what you did see.

## Recipes

**Sideways scroll.** Apps often scroll inside their own container, so `document.scrollingElement`
reads 0 even when the page scrolls. Check every scroll container:
`[...document.querySelectorAll('body *')].filter(e => ['auto','scroll'].includes(getComputedStyle(e).overflowX) && e.clientWidth > 300).map(e => e.scrollWidth - e.clientWidth)`.
Measure at the widths the brief names (for example 1280 x 800 and 1440 x 900), and once after a
fresh reload ("did it happen on first load?" is a common question).

**Focus ring.** Focus a known element and press Shift+Tab / Tab; tabbing from the body may never
reach the area under test. Read `:focus-visible`, `outline` and `box-shadow` of
`document.activeElement` (rings are often an inset box-shadow, not an outline), then screenshot.

**Tooltips.** Use a real `page.mouse.move` hover. Many tooltip libraries render outside the trigger,
as `[role=presentation]` rather than `[role=tooltip]`.

**Reduced motion.** `page.emulateMedia({ reducedMotion: 'reduce' })` switches it live without a
reload; reset with `'no-preference'`. Sample the element's size every animation frame for about
350 ms after the trigger to see whether it animates. Record it as emulated in `run-results.json`.

**No flash on reload.** Inject a per-frame recorder before load (`addInitScript`) and record long
enough for an uncached load (dev builds can take several seconds).

**Local storage.** To test "storage unavailable" without breaking sign-in, make getItem / setItem
throw only for the key under test via `addInitScript`, then remove it.

**Accessibility.** Read roles and names from the DOM or `browser_snapshot`: `role`, `aria-label`,
`aria-current`, `aria-expanded`, `tabindex`. That shows what a screen reader would get, but screen
reader cases stay blocked until someone listens.

**Analytics.** If the case checks an event, query the analytics tool for the event name and the
test user; allow a minute or two for ingestion before concluding an event is missing.

**Seeding data with one account.** Create the data through the UI once to capture the request
shapes, then reuse them with `fetch` from the page. Give created data unique names.
