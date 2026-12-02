# Screen checks: react health and generated-looking UI

Two source scans. No install, no network, no outside tool. Run both when the repo has a screen.

```
python3 $S/ui.py react ROOT   # prints react problems: N and react score: N/100
python3 $S/ui.py slop ROOT    # prints ui problems: N and ui score: N/100
```

The bar is `react score: 100/100` and `ui score: 100/100`. A score is 100 only when the problem count is 0. Each one exits 1 until then. `react` scores only when a `package.json` names react, preact or next. No screen files: it prints `nothing to score here` and passes.

## What react finds

| Group | Finds |
|---|---|
| `state` | an effect that starts a listener, timer, observer or frame loop and never stops it, an async effect callback, a list key from the position or from a random value, a start value computed on every render |
| `render` | a count that renders as the text 0 |
| `a11y` | an image with no alt text, a frame with no title, a click on a plain box with no role or key handling, a link with no href, a positive tab index, zoom switched off, a page with no language |
| `safety` | raw HTML, a login secret in browser storage, a new tab with no `rel` |
| `size`, `speed` | a whole library imported for one function, a copy through text, a blocking write |
| `legacy` | removed lifecycle methods and root calls |

## What slop finds

| Group | Finds |
|---|---|
| `look` | gradient text, the default purple gradient, a bar down one side of a rounded box, blur on many surfaces, an emoji as an icon, a huge z-index, an endless bounce or ping |
| `type` | text under 12px, justified text |
| `motion` | every property animated, a layout property animated, motion with no reduced-motion rule |
| `theme` | a colour outside the design tokens |
| `a11y` | a focus outline removed with nothing in its place |
| `fit` | a fixed width wider than a phone or tablet |
| `words` | placeholder text and stand-in names, claims that fit any product, stock lines |

## Work each finding

1. Highest cost first: high costs 10 points, medium 4, low 1.
2. Open the line. Decide in one sentence: real, or false positive, and why.
3. Real: fix the cause. A react `state` or `safety` finding gets a red test first where a test can show it.
4. A false positive only: put `ubench-ignore: REASON` on the line or on the line above it. No reason, no ignore. The output counts every ignore, and the report names each one.
5. Run again until both read 100. Never delete a screen, a state or a check to reach the number.

## What the score does not cover

The scan reads source text. It cannot see the rendered page. These stay in the real-browser finish gate, as a `MANUAL:` gate or a scripted browser test:

- Contrast: 4.5:1 for body text, 3:1 for large text and for the edges of controls.
- Each width: 390, 768, 1024 and 1440. No sideways scroll, no clipped text, no overlap.
- Touch targets of at least 44px, with space between them.
- Keyboard only: every control is reachable, the focus is visible, the order follows the page.
- Every state drawn with real data: empty, loading, error, one item, many items, a very long name.
- Reduced motion on: the page still works and nothing essential is lost.

A source score of 100 with a failed browser gate is a failed screen.

## What a reviewer still judges

No scan sees these. Check them by eye in the review phase:

- One primary action per view. The eye lands on it first.
- Cards differ because their content differs. Three same-size cards with an icon, a heading and two lines is a template, not a design.
- A big number with a small label is used only where the number is the point.
- No small label above every heading, no numbered section tags, no caption that repeats the picture.
- One type scale, one spacing scale, one radius scale, one shadow style. Body lines stay near 65 to 75 characters.
- Depth has one source: a border, or a shadow, or a tint. Not all three.
- Words say what this product does, in the user's terms. A line that could sit on any site goes.
- Every picture draws at every width. Nothing is a grey box in the final screen.
