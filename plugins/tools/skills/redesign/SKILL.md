---
name: redesign
description: Redesign an existing app's UI and UX end to end. Critique the running app with demo data, settle how it should work before how it should look, show several visual directions on one fixed layout for the user to pick or mix (light and dark), build the choice on an isolated branch, have it independently reviewed, then hand over a PR with before/after screenshots and a written design system. Use when the user says a UI feels stuck, clunky or dated, or asks to redesign, restyle or rethink an app, layer or screen. Invoke with /redesign <app, layer or path> [what bothers you about it].
user-invocable: true
---

# redesign

Take one app (or one layer of a host) from "this feels clunky" to a reviewed pull request. The order matters: what is wrong, then how it should work, then how it should look, then the build. Styling a screen whose flow is wrong produces a prettier version of the same problem.

**The target** comes from the skill argument. With no argument, use the app discussed in the conversation; if that is unclear, ask which one.

This skill leans on the `impeccable` skill for the critique rubric, the detector, the comparison page and the review and documenter agents. Use them when it is installed. Each stage below says what to do without it.

**Finding the impeccable CLI.** It is not on PATH; it ships as `scripts/impeccable` inside the impeccable skill's folder, wherever that skill is installed (personal skills, the project's `.claude/skills`, or a plugin). `which impeccable` finding nothing does not mean it is missing. Run it by path, with cwd at the user's project:

```sh
IMPECCABLE=<impeccable skill folder>/scripts/impeccable
"$IMPECCABLE" engine-probe        # prints "impeccable-engine <version>" when it works
"$IMPECCABLE" detect --json <file-or-dir-or-url>
```

Treat impeccable as missing only when no impeccable skill folder exists or `engine-probe` fails, and say which.

`<skill-dir>` below is this skill's base directory; the example scripts it names are starting points to copy into the scratchpad and adapt.

Ask the user questions in plain text with lettered options and a recommendation, answerable as "1a 2b". Never use a question dialog.

## Stage 1: Critique the running app

The goal is a list of what is actually wrong, with causes, before anyone proposes a look.

1. **Get the app running with demo data.**
   - Start the dev server only if one is not already running, and stop it when the stage ends.
   - Use the project's seed script to create a separate demo user (for a nuxtinator host, look in `package.json` for a `seed:*` script). Never work in the user's own account or data.
   - Sign in as the demo user with the credentials the seed script defines. Read them from the seed file; do not write them into replies or scripts.
2. **Run two independent reviews**, as separate agents that never see each other's output:
   - **A, the design review:** walks the live app and reads the source. Weight it toward interaction and flow: steps to do the main task, steps to fix a mistake, what competes for attention, density, states, feedback, keyboard use, phone width. Ask for exact step counts and file and line for each cause.
   - **B, the evidence:** runs the detector (`"$IMPECCABLE" detect --json`, path above) over the source and the rendered pages, and collects measurements (smallest tap targets, text sizes, unlabeled buttons).
   - Tell both: read-only, own browser tab, no deletes, no native dialogs, and a cap on anything that calls a paid AI model.
   - Without `impeccable`: run review A alone with Nielsen's ten heuristics scored 0 to 4, and say the detector was not run.
3. **Check the main claims against the source yourself** before repeating them.
4. **Report** in chat: the score, what works, three to six priority issues (what, why it matters, cause with file and line, fix), then the questions in Stage 2. Say plainly what the review could not see (for example, no AI model enabled locally).
5. **Put the demo data back** (re-run the seed) and close the tabs you opened.

## Stage 2: Settle how it should work

Ask at most four questions, each tied to a finding, each with two or three options and your recommendation first:

- **Structure:** what the home or main screen leads with.
- **Editing model:** how a correction is made (in place with autosave and undo, or a form).
- **Scope:** which screens the first round covers.
- **Audience:** your one-paragraph read of who uses it and where, for the user to confirm or correct.

Also ask, if it is not already settled, whether the app may look different from the rest of its host. In a nuxtinator host, core's rule is that a layer never overrides theme tokens, so a look of its own needs the user's explicit yes.

Write the confirmed facts to `PRODUCT.md` at the app's root (for a local layer, `layers/<id>/PRODUCT.md`). Product facts only: users, purpose, constraints, principles. No colours, fonts or layouts.

## Stage 3: Compare directions on one fixed layout

The layout is fixed by Stage 2. The directions differ only in type, palette, density and one signature idea, so the user compares looks and nothing else.

1. **Draw the agreed layout once** as static HTML (1440x900, real content from the demo data, inline CSS, no JavaScript), then render it in each direction from one generator: shared markup and base CSS, plus a small block of CSS per direction. `<skill-dir>/examples/sketch-generator.py` is a working one to adapt.
   - Draw the parts the app cannot restyle (a host's top bar, an app rail) in neutral grey, and label them, so the sketch does not promise what the build cannot deliver.
   - Show one element mid-interaction (an editor open, a menu open) so the look of the working state is part of the choice.
2. **Offer four or five directions** and always include a plain "category standard" one. With `impeccable`, take the directions and the comparison page from its new-work flow (`concept-seed`, `serve-question`). Without it, write the directions yourself and open the HTML files for the user.
3. **Look at every sketch at full size** before showing it. Fix overlaps and clipped text first.
4. **Tell the user how to answer.** Cards are named; ask them to answer by name. If they answer by number, repeat the names back before building anything. A tweak to one card ("try this with #013333") is asked in chat, not through the page's steer box, which only deals a new set.
5. **Iterate by adding cards, not replacing them.** A mix of two cards, a new colour, or a variant sits beside the card it came from, so the user can compare. Keep any card the user said they like.
6. **Render every direction in dark mode too**, from the start and for every card added later. Each direction carries a light and a dark token set in the generator, and each gets a light and a dark sketch. `<skill-dir>/examples/sketch-light-dark.py` is a generator built that way, and `<skill-dir>/examples/gallery.mjs` screenshots both modes and writes the gallery page below.
   - A brand colour dark enough to be a rail is usually too dark to be a button on a dark page; give dark mode a lighter tint of it for actions.
   - Default to a neutral dark page with the brand colour kept to the rail and the actions. A fully tinted dark page reads as one colour everywhere.
   - Screenshot both at 1440x900 with the headless browser and look at the dark ones at full size too, as in step 3.
   - The comparison page shows one sketch per card, so also put the light and dark images side by side on a static gallery page (one row per direction, named as on the cards) and open it for the user with the comparison page. Give the user the image paths.

Stop the comparison page's server once the user has chosen.

## Stage 4: Build on an isolated branch

Use the `worktree-pr` skill (in this plugin) for the mechanics: worktree off the base branch, commit, push, PR, cleanup. Within it:

1. **Tokens first.** Put the direction in one stylesheet as CSS variables, light and dark, scoped to the app. In a Nuxt UI app, scope it with a wrapper class on the app's shell plus a body class for the overlays Nuxt UI teleports out of the page, and override the `--ui-*` variables inside that scope. Leave everything outside the app untouched.
2. **Then the structure**, in this order: shell and navigation, the main screen, the repeated row or card, the detail or edit surface. Check each in the browser before starting the next.
3. **Build the editing model the user chose all the way through.** If changes save on their own, every such change needs visible feedback and an undo, and closing a panel must save rather than discard.
4. **Keep the main task safe.** If a new path depends on something optional (an AI model, a network service), the old way of saving must still work when it is absent.
5. **Fix the critique's issues as you pass them**, and keep a list of the ones you leave for the PR text.
6. **Verify by using it** as the demo user: do the main task, make a correction and undo it, at desktop and phone width, in light and dark. Lint and type-check. Errors that exist on the base branch are not yours; name them as pre-existing.

For a nuxtinator host worktree: symlink `node_modules`, `_layers`, `.env` and `.data` from the main checkout, give Vite its own cache directory, and run the dev server on a port the user is not using.

## Stage 5: Independent finish review

1. **Capture screenshots headlessly** with Playwright installed in the scratchpad: desktop 1440x900 and phone 390x844, light and dark, the main screens plus the interaction states (an editor open, a confirmation toast). `<skill-dir>/examples/shots.mjs` is a working script to adapt.
   - Sign in once and reuse the session for every viewport; login endpoints rate-limit.
   - The Chrome extension cannot change the viewport size, so phone width needs the headless browser.
   - Take the "before" set from the base branch on another port with the same data.
2. **Send a fresh agent** the request, the user's answers, the chosen sketch, the source paths and the screenshots, and nothing from the build conversation. With `impeccable`, this is the `impeccable-finish-reviewer` agent. Ask for a disposition (ship, fix, rebuild) and an ordered list of fixes with file and change.
3. **Apply the fixes in one batch**, re-capture the same screenshots, and send them back to the same reviewer to score each fix resolved, partial or unresolved. Two rounds is the limit; after that, put what is left in front of the user.
4. **Test with a real click** anything the screenshot script could not press. A control that works from a script can still be unreachable for a person, and the reverse.

## Stage 6: Document and hand over

1. **Write the design system** to `DESIGN.md` beside `PRODUCT.md`: every token with its light and dark value, the type ramp, the component rules and the interaction rules, derived from the built code. With `impeccable`, use the `impeccable-documenter` agent. This is what lets another client (a mobile app) carry the same look.
2. **Update the project's own notes** where the change made them wrong.
3. **Open the PR** through the `worktree-pr` skill. The text opens with what a non-coder can now do, then what it does not do, then what changed and how it was checked, then before/after screenshots.
   - Before the PR step, confirm the GitHub CLI can see the repository (`gh api repos/<owner>/<repo>`). If it cannot, push the branch, host the screenshots on the `pr-assets` branch under a folder named after the branch, write the PR text to a file, and give the user the compare link and the file path. Do not sign in or switch accounts for them.
4. **Clean up:** stop every server you started, re-seed the demo data, close your browser tabs, remove the worktree.

## What to report at the end

- Where the PR is, or exactly what the user must do to open it.
- What was built, in a few lines, and what was left out and why.
- How it was checked, including the reviewer's verdict and its scope.
- Anything the local setup could not show (a feature that needs a service that was off).
- What remains on the user's machine (the demo user, any files outside the repo).
