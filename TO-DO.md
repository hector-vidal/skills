# TO-DO

Single record of pending work. A finished task is deleted, not ticked.

## Branches and releases

- Create `qa` from `main` and publish it.
- Add a "Branches and releases" section to `WORKFLOW.md`, replacing "Branches": `dev` takes new work; `qa` takes `dev` only when a test cycle opens and, while it lasts, only `fix/<feature>` branches, which start from `qa`, are merged with `--no-ff` into both `qa` and `dev` as soon as the fix passes, and are deleted; the release is cut on `qa` with `pnpm run release`; `main` moves with `git merge --ff-only qa` after a pull request from `qa` to `main` with CI green, never through GitHub's merge button, and `main` is then merged into `dev`. A bug found on `main` takes the same path, with a patch release. Outside contributors keep opening pull requests against `dev`.
- Add the canonical release script as `scripts/release.sh` and `"release": "bash scripts/release.sh"` to the `package.json` scripts. It runs as `pnpm run release --patch|--minor|--major`, only on `qa` with a clean tree: it bumps `package.json`, closes `## [Unreleased]` in `CHANGELOG.md`, commits `chore(release): vX.Y.Z`, creates the annotated tag and never pushes.
- Trigger `static.yml` and `tests.yml` on push to `dev` and `qa`, and on pull requests to `main` and `dev`.
- Create or replace the `main` ruleset: `static` and `tests` required, no force push or deletion, and **no** required pull request, because `main` moves by a fast-forward push from `qa`. Create the `qa` one: no force push or deletion.
