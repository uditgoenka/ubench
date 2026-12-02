# Screens

## Before any code

1. **Read what exists.** Find the design system: tokens, components, spacing scale, type scale, motion values. Use them. Add no colour, font or radius the system does not define. If the repo has a design document, it wins.
2. **Say the job of the screen** in one line: who is here, what they came to do, the one primary action.
3. **Pick a direction and commit** when nothing exists yet: one type family (two at most), one accent colour, one radius scale, one shadow style. A clear choice beats a safe average.
4. **Keep the chosen stack.** The plan names it in `01-brief.md`. Do not swap or add a UI framework in the build. On a new project, read the current docs of each package before the first component: do not write older-version code from memory.

## Layout and hierarchy

- One primary action per view. Everything else is quieter.
- Size, weight and space carry hierarchy before colour does.
- Use a spacing scale and stay on it. Group related things with space, not boxes. Do not put cards inside cards.
- Align to a grid. Equal edges. Text lines of roughly 45 to 75 characters.
- Design the densest and the emptiest version of the screen, not only the neat middle.

## Type and colour

- Two or three sizes do most of the work. Body text at a readable size with generous line height. Numbers in tables use tabular figures.
- Neutrals carry the interface. The accent marks the one thing that matters.
- Check contrast for text and for controls. Never signal with colour alone.
- Dark mode is a second palette, not inverted colours.

## States: every screen has all of them

Empty, loading and error come first, then partial, success, disabled, offline and no permission.

- **Empty**: say what belongs here and offer the next action.
- **Loading**: a skeleton in the shape of the content. No layout jump when data lands.
- **Error**: what went wrong in plain words, what the user can do, and a way to retry. Keep what they typed.
- Long text, a missing image, zero and ten thousand items: all must hold.

## Interaction

- Every control has hover, focus, active and disabled looks. Focus is always visible.
- Everything works by keyboard, in a sensible order. Inputs have real labels. Targets are large enough for a thumb.
- Respond to every action within a moment: a pressed look, a spinner in the button, an optimistic update that rolls back on failure.
- Motion is short and has a reason: it shows where something came from or went. Animate transform and opacity. Honour the reduced-motion setting.
- Destructive actions ask once, or offer undo.
- A page load never saves. Only a user edit marks the screen as changed.
- A URL sync keeps the keys it does not own.
- Content that mounts after the page entrance runs its own entrance, or it stays hidden.

## Words

Plain verbs on buttons ("Save changes", not "Submit"). Errors say what to do next. No filler text, no invented numbers, no invented praise. Real content shapes the layout, so use real or realistic data.

## Signs of generated-looking work: remove them

Purple-to-blue gradients by default. Every section centred. Three equal cards with an icon on top. Emoji as icons. Pills, glows and glass on everything. Giant headline over vague subtext. Uniform rounded boxes with identical shadows. Decorative animation on scroll for its own sake. Stock phrases in headings. If a choice was made by nobody, make it on purpose or remove it.

## Finish gate: a real browser

Tests passing is not proof for a screen. Open the running app in a real browser and check:

1. Each user story, start to end, by mouse and by keyboard.
2. Three widths: phone, tablet, desktop. No sideways scroll, no clipped text.
3. Each state above, forced on purpose (empty account, slow network, failed request).
4. The console and the network panel: no errors, no failed calls, no call fired twice.
5. A screenshot of each state, looked at for alignment and spacing, compared with the design when there is one.

Each real issue gets a regression check before the fix. Record what was checked and what was seen in the gate ledger as a `MANUAL:` gate, or as a scripted browser test.
