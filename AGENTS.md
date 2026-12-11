# TotK Recomp

Static recompilation of *Tears of the Kingdom* (Switch, ARM64) into a native Windows x86-64 exe with a Vulkan renderer. Design: [docs/architecture.md](docs/architecture.md). Toolchain, build commands and tests: [docs/building.md](docs/building.md).

## Game content boundary

This repository is public. Game data lives outside it and every derived file stays in ignored folders.

- The user's game and key paths are in `config.local.toml` (ignored). Pass the keys file path to tools; the tools read it themselves. Key values stay out of your output, logs, commands and files.
- Everything extracted or generated goes under `build/` or `generated/`.
- Every file the code generator emits carries the marker defined as `GENERATED_MARKER` in `tools/check_content.py`.
- Run `python tools/check_content.py --staged` before proposing a commit. It is the same check CI runs.

## Reusing code

`refs/` holds the upstream checkouts (`tools/fetch_refs.sh` recreates it). Read-only.

- Copy only MIT, BSD, ISC, zlib or Apache-2.0 code, keep its header, and add a row to `THIRD_PARTY_NOTICES.md`.
- yuzu, suyu, OpenSmash-Ultimate and other GPL code: read for behaviour, write our own.
- `tools/vendor/` stays byte-identical to upstream; Windows changes go in `tools/extract.py`.

## Code

- Build C with MSYS2 UCRT64 Clang (`C:\msys64\ucrt64\bin`). Generated C uses GNU extensions, so `cl.exe` is out. Call Ninja from that directory by full path or put it first on PATH.
- Two Python environments: `.venv` (3.12) for the lifter and the build, `.venv-py314` for the extraction and shader scripts, which need `compression.zstd`.
- Generated C is never edited by hand: change the generator (`recomp/`).
- Every lifter change passes the differential tests against Unicorn ([docs/building.md](docs/building.md), "Checks"). After changing `recomp/jumptables.py`, `tests\jumptables_check.py` reports 0 disagreements on 1.2.1 and 1.4.3.
- `recomp/layout.py` alone decides module bases.
- Graphics bugs: [docs/maxwell.md](docs/maxwell.md) lists the Maxwell behaviour the Vulkan path must match and the TotK bugs other ports fixed.
- Comments say what the code does and why, in words that stand on their own. Cite our code by file plus function (a line number may follow as a hint) and upstream code by project, file and function: `refs/` moves, so its line numbers rot. Commit hashes belong to the attribution of copied code.

## Running and debugging

- Running the game, screenshots, frame dumps, timings: [docs/agents/running.md](docs/agents/running.md).
- Investigating a bug, glitch or crash: search [docs/agents/symptoms.md](docs/agents/symptoms.md) by the player's words first, then follow [docs/agents/debugging.md](docs/agents/debugging.md). Read the code before running the game.

## Pull requests

Preparing a pull request: target `dev`; the checks by changed area, the proof and the performance runs it carries are in [CONTRIBUTING.md](CONTRIBUTING.md), "Pull requests". Reviewing one: [docs/pr-review-kit/](docs/pr-review-kit/).

## Writing

Code, comments, docs and commit messages are in English. Commit messages are plain sentences without type prefixes.

---

The following shared development guidelines apply where compatible with project-specific rules. Godot-specific steps do not apply to this project; use its existing native runtime and installer build procedures instead. Work in the cloud workspace when requested. Do not publish releases or submit upstream PRs without approval.

# Autonomous Development and CI Repair

## 1. Task Persistence

- Complete every development task end-to-end within the user's requested scope.
- Derive explicit acceptance criteria from the user's requirements and track them until verified.
- Do not end a task after partial implementation or merely identifying a failure.
- Treat compilation errors, failed tests, and recoverable environment issues as actionable feedback: diagnose, fix, and retest autonomously.
- Continue without routine user confirmation. Progress updates are not completion reports.
- Do not require repeated instructions to continue when actionable work remains.
- Follow the stopping conditions below rather than claiming premature success.

## 2. Scope and Safety

- Make minimal, targeted changes. Preserve unrelated gameplay, UI, visual assets, and functionality.
- Avoid speculative improvements, unnecessary refactoring, and unrelated modifications.
- Inspect the current branch and working tree before editing. Preserve existing user changes and commit only task-related files.
- Never overwrite or delete user saves, preferences, or unrelated files.
- Do not commit generated caches, temporary files, secrets, or unrelated build outputs.
- Do not merge, force-push, or publish releases without explicit approval.
- Respect explicit user instructions, permission boundaries, and sandbox restrictions.

## 3. Token and Usage Efficiency

- Optimize total usage across the entire task, not merely individual responses.
- Use targeted searches (`rg`, `git grep`, `git diff`) and read only relevant files and sections.
- Avoid repeatedly scanning the repository or reading unchanged files and documentation unless new evidence requires it.
- Exclude `.git/`, `.godot/`, dependency directories, generated assets, build outputs, and large binaries from broad searches; inspect them selectively when relevant.
- Batch related reads, edits, searches, and independent tool calls when practical.
- Reuse verified findings and test results unless subsequent changes invalidate them.
- Prefer concise diffs and summaries over printing complete source files.
- Keep progress updates concise; do not repeat plans or unchanged findings.
- Maintain a compact record of acceptance criteria, completed work, decisions, test evidence, and remaining issues. Reuse it after context compaction.
- Use deterministic scripts for repetitive build, test, log, and artifact checks.
- Never skip necessary work, tests, or verification merely to save tokens or usage.

## 4. Local Build and Test Workflow

- Prefer local compilation, incremental builds, and runtime verification when the required tools are available.
- Reuse valid build caches, imported assets, dependencies, and export templates.
- Avoid clean builds unless needed to resolve a confirmed issue or required for reliable verification.
- Run targeted tests during development and the complete relevant test suite before pushing.
- Isolate automated tests from user save data, preferences, and local configuration.
- Update obsolete test expectations only when the requested behavior explicitly changes; retain meaningful coverage and add regression tests where appropriate.
- Never weaken, remove, or disable valid tests to obtain a passing result.
- Group related changes into a single verification cycle where practical; avoid remote CI for every minor intermediate edit.

## 5. Game Runtime and Visual Verification

- For gameplay, UI, animation, texture, rendering, or zoom changes, run the game and verify affected behavior when the environment supports it.
- Use screenshots, runtime logs, and reproducible test scenarios to inspect missing assets, black screens, clipping, incorrect animations, and rendering defects.
- Verify affected resolutions, zoom levels, and gameplay states as required by the task.
- Do not assume a successful build or headless test proves visual correctness.
- For game changes, export a Windows EXE using the existing project configuration and verify that the artifact exists and is nonempty.
- Run available startup and smoke tests against the relevant build. Do not claim native Windows or visual verification if it could not actually be performed.
- Reuse existing valid assets and artifacts when their provenance matches the required source revision.

## 6. Autonomous CI Repair

- After relevant local verification passes, commit and push task-related changes to the current development branch when repository changes are requested and write access is available. Respect any explicit local-only or no-push instruction.
- Identify required CI workflows using the exact pushed commit SHA; wait for the matching runs to appear.
- Monitor required workflows until completion. Prefer blocking commands such as `gh run watch <run-id> --interval 10 --exit-status` over repeated manual polling when supported.
- If CI fails:
  1. Retrieve the failed job logs and inspect actionable errors first.
  2. Identify the root cause rather than applying speculative fixes.
  3. Apply a minimal, targeted repair.
  4. Run relevant local tests again.
  5. Commit and push the repair.
  6. Identify and monitor CI runs for the new commit SHA.
- Repeat until all required checks pass or a stopping condition applies.
- Retry transient infrastructure failures when appropriate without changing unrelated code.
- Filter verbose logs for actionable errors, warnings, and test summaries; retain full diagnostic logs when needed.
- Do not repeatedly analyze unchanged failures or rerun identical unsuccessful fixes without new evidence.
- Never bypass required checks, disable tests, or conceal errors to obtain a passing CI result.
- Verify required CI artifacts against the final successful run and commit. Avoid redundant downloads when an equivalent verified artifact is already available.

## 7. Stopping Conditions

- A task is complete only when all requested changes are implemented, applicable acceptance criteria are verified, required tests and CI checks pass, and required artifacts are generated and verified.
- Requirements that do not apply to the task need not be executed; do not invent unnecessary work.
- Stop with an explicit incomplete or blocked status only when:
  - A genuine blocker requires user input or authorization.
  - Usage limits, time limits, permissions, or environment restrictions prevent further execution.
  - Five consecutive evidence-based repair attempts for the same unresolved failure have been unsuccessful.
  - Further attempts would be unsafe or risk damaging unrelated functionality.
- Ordinary compilation failures, outdated tests, missing verification, and recoverable configuration problems are not blockers by themselves.
- If blocked, report the exact blocker, attempted solutions, remaining work, and any required user action. Never present unverified or incomplete work as successful.

## 8. Final Completion Report

Provide a concise report containing the applicable items:

- Implemented changes and acceptance criteria results.
- Local test results.
- Runtime and visual verification results.
- Final commit SHA and branch.
- Required CI results and run links.
- Windows EXE or other build artifact location.
- Remaining limitations or unverified behavior.

Never report success before verification. Correctness, stability, security, and complete delivery take priority over token efficiency.

## 9. Autonomous Batch Feature Development

- Treat the entire requested feature list as one task; implement every requested feature.
- Read all requirements first, derive acceptance criteria, identify dependencies, and group related changes. Implement foundations before dependent features.
- Reuse existing systems and context; modify shared files together where practical.
- Continue between groups without routine confirmation. If one feature is blocked, record it and continue independent work.
- Run targeted local tests after each group and full relevant integration/regression tests before pushing. Avoid CI per individual feature.
- Maintain concise IMPLEMENTATION_STATUS.md for multi-feature work: completed, remaining, blocked, test evidence, and validated commit SHA. Resume from the last verified checkpoint.
- Use PROJECT_MAP.md, GAME_DESIGN.md and FEATURE_BACKLOG.md when available; verify against actual code, update only affected information, and avoid duplicating source code.
- Preserve save compatibility, controls, audio, animations and existing UI. Do not generate new artwork, sprites, textures, animations or audio unless explicitly requested. Reuse existing assets or clearly identified temporary placeholders for new content; never replace working assets with placeholders.
- Prefer event-driven updates, cached references and appropriate update intervals; avoid unnecessary per-frame processing, resource loading and scene-tree searches. Verify supported game speeds.
- Prefer data-only changes for supported gameplay mechanics. Reuse existing configuration formats and shared definitions/effects; validate data before use. Avoid speculative abstractions and unnecessary migrations.
- Use the smallest relevant test first; retain complete final verification. Retrieve failed CI steps before full logs, group independent confirmed fixes, and avoid redundant artifact downloads or dependency builds.
- Do not create unnecessary branches, delete branches/tags, or modify repository secrets or permissions without explicit authorization.
- Keep routine reports brief; report blockers and distinguish automated checks from manual gameplay verification.
- For documentation-only changes, do not require unrelated game builds or exports.
