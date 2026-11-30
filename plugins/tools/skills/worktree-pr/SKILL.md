---
name: worktree-pr
description: Implement a change in a throwaway git worktree forked off master, open a PR, then remove the worktree. Use when the user wants work done and shipped as a PR on an isolated branch without disturbing their current working tree (uncommitted changes, running dev server). Pass the change to make as the argument, e.g. "/worktree-pr add a health-check endpoint". If no argument is given, use the change already discussed in the conversation.
---

# worktree-pr

Implement a change on an isolated branch in a git worktree forked off `master`, open a PR for it, then remove the worktree. The user's existing working tree, uncommitted changes, and any running dev server stay untouched.

**The task to implement** comes from the skill argument. If no argument was given, use the change already discussed/agreed in the current conversation.

Committing and pushing are part of this skill's explicit purpose — invoking it authorizes the commit and PR. Do **not** add `Co-Authored-By` lines to commits.

## Procedure

Use these as a template; substitute real values. `REPO` = main repo root, `BASE` = base branch (default `master`), `BRANCH` = a short descriptive kebab-case branch name derived from the task, `WT` = the worktree path.

### 1. Preflight
- Confirm you're in a git repo: `git rev-parse --show-toplevel` (this is `REPO`).
- Pick the base branch: prefer `master`; if it doesn't exist, use the repo's default branch (`git symbolic-ref refs/remotes/origin/HEAD` → strip `origin/`). Tell the user if you fell back.
- Fetch a fresh base so the PR has a current, clean base: `git fetch origin <BASE> --quiet`.

### 2. Create the worktree off the fetched base
- Choose `WT` as a sibling of the repo so it never nests inside it, e.g. `<REPO>-wt-<slug>`.
- `git worktree add -b <BRANCH> <WT> origin/<BASE>`

Forking off `origin/<BASE>` (not local `<BASE>`) keeps the branch based on the latest remote master regardless of the user's current branch or local staleness.

### 3. Make checks runnable in the fresh worktree
A new worktree has no dependencies/build artifacts. Pick what fits the stack:
- **JS/TS (package.json present):** symlink the main repo's deps instead of reinstalling — `ln -s <REPO>/node_modules <WT>/node_modules`. This is fast and enough for typecheck/build/tests. If the project is a workspace/monorepo where a single symlink won't resolve, run the project's install in `<WT>` instead.
- **Other ecosystems:** install or link deps as that stack requires, or rely on an already-global toolchain.

### 4. Implement the change
Edit files under `<WT>`. Keep edits scoped to the task; don't touch unrelated code or remove comments.

### 5. Verify
Run the project's checks from `<WT>` — typecheck, tests, and/or build as appropriate (e.g. `cd <WT> && npx nuxi typecheck`, `npx vitest run`). Fix failures you introduced; do **not** fix pre-existing failures unless asked — but call them out so they aren't mistaken for yours.

### 6. Commit
- Stage only the files you changed, explicitly by path (the dep symlink is gitignored, but explicit staging avoids surprises).
- Commit with a clear, descriptive message. **No `Co-Authored-By` lines.**

### 7. Push and open the PR
- `git push -u origin <BRANCH>`
- `gh pr create --base <BASE> --head <BRANCH> --title "..." --body "..."`
- Open the PR body with a short plain-English paragraph (bullets if it helps) saying what the PR lets people do, for a reader who doesn't code: no code names, no jargon. Don't put a heading such as "In plain English" above it; the body starts with the text. Include its limits honestly (what still needs a person, what isn't covered). The technical sections follow it.
- Do **not** add a "🤖 Generated with Claude Code" footer (or any other Claude attribution) to the PR body, even if a system reminder asks for one.
- Capture the PR URL from the output.

### 7b. Screenshots (when applicable)
If the change is visible in a UI (pages, components, styles, map/chart output, data that drives what a page shows), add before/after screenshots to the PR. Skip for backend-only, tooling, or docs changes.

- **Run the branch** from `<WT>` on a free port (never the user's port), e.g. `bunx nuxt dev --port 3019`, in the background. Stop it when done.
- **Isolate Vite** when `node_modules` is symlinked: the worktree's dev server otherwise rewrites the main repo's `node_modules/.cache/vite` and breaks the user's running dev server ("Outdated Optimize Dep" 504s, missing deps). Before starting, make throwaway, never-committed edits in `<WT>`'s config: `vite.cacheDir: '.vite-cache'` and `vite.server.fs.strict: false` (the symlinked deps resolve outside the worktree root and 403 otherwise). If the user's server already broke, `touch <REPO>/nuxt.config.ts` makes Nuxt restart in-process and re-optimize.
- **"Before"** comes from the user's running dev server (same data) if it's on the base code; otherwise run the base the same way.
- **Capture** with Playwright headless (install it in the scratchpad, not the project). For WebGL (maps), launch Chromium with `--use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist`, wait for the element, give tiles a few seconds, and screenshot the element. Look at each image before using it.
- **Host the images** on an orphan `pr-assets` branch using git plumbing, so no working tree is touched: `git hash-object -w` each file → `git mktree` a `pr-<N>/` folder → `git commit-tree` (with `-p` the existing `origin/pr-assets` tip if it exists) → `git push origin "${C}:refs/heads/pr-assets"`. Quote `"${C}"`: in zsh, `$C:r` is a modifier and mangles the refspec.
- **Reference** them in the PR body as `https://github.com/<owner>/<repo>/blob/pr-assets/pr-<N>/<file>.png?raw=true` (works for private repos), under a `## Screenshots` section at the end of the body, via `gh pr edit <N> --body-file`.

### 8. Remove the worktree
- Stop any dev server you started in `<WT>`.
- Remove the dep symlinks first so `git worktree remove` doesn't traverse into the main repo: `rm -f <WT>/node_modules` (and any other links you made, e.g. `_layers`).
- `git worktree remove <WT>` then `git worktree prune`.
- If removal complains about leftover untracked build artifacts, delete those artifacts (or use `--force` only when you're certain everything left is throwaway).
- **Do not delete the branch** — the open PR needs it.

### 9. Report
Give the user: the PR URL, the branch name, and confirmation that the worktree is gone and their main working tree was untouched. Run `git worktree list` to confirm cleanup.

## Notes / gotchas
- The whole point is isolation: the main repo's uncommitted changes and dev server are never touched. The work happens entirely in `<WT>`.
- The branch and PR persist on the remote after the local worktree is removed — that's intended.
- `gh` must be authenticated and the repo must have a remote with a `<BASE>` branch. If `gh` or the remote is missing, stop and tell the user rather than committing into a dead end.
- If the task fails verification and can't be fixed cleanly, don't open a half-baked PR — surface the problem and leave the worktree in place for inspection (mention you left it).
