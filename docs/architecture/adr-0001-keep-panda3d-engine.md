# ADR-0001: Keep Panda3D, and configure the studio framework for an engine it does not know

## Status
Accepted

## Date
2026-12-23

## Last Verified
2026-12-23

## Decision Makers
The owner: "Keep Panda3D and this codebase" is a hard rule in `design/product/vision.md` and `CLAUDE_CODE_PROMPT.md` §8.
The framework settings below were worked out in the M0 session from §1 steps 5-6 of the same brief.

## Summary
IndieVerse is a working game of about 18,000 lines on Panda3D 1.10, an engine the studio framework has no support for. We keep
the engine and the code where they are, leave `engine.name` unset, and point the framework at the real code and test folder.

## Engine Compatibility

| Field | Value |
|-------|-------|
| **Engine** | Panda3D 1.10.16, Python 3.13, numpy 2.2.6, GLSL 150 |
| **Domain** | Core |
| **Layer** | Foundation |
| **Knowledge Risk** | NOT ASSESSED: `docs/engine-reference/` has no Panda3D folder |
| **References Consulted** | `.claude/docs/code-root-resolution.md`, `.claude/docs/effects-map.md` (engine.name, engine.code_root, engine.test_root), `game/cozy/` |
| **Post-Cutoff APIs Used** | None |
| **Verification Required** | The game boots and the scripted tour ends with no traceback (done in M0, see `production/qa/evidence/M0/`) |

## ADR Dependencies

| Field | Value |
|-------|-------|
| **Depends On** | None |
| **Enables** | Every later ADR (rendering, level of detail, asset pipeline) |
| **Blocks** | None |
| **Ordering Note** | None |

## Context

### Problem Statement
The framework routes work to engine specialists and picks code folders from `engine.name`. It accepts only `Godot`, `Unity`,
`Unreal` and `Web`. A false value would send work to the wrong specialist, or scaffold a new project.

### Constraints
- The owner forbids an engine change, a rewrite, or moving the code.
- Any new dependency needs an ADR and the owner's yes.

### Requirements
- Framework checks must read `game/cozy`, not an empty `src/`.
- Every existing feature keeps working.

## Decision
Keep Panda3D and `game/`. In `project.yaml`:

| Key | Value | Why |
|---|---|---|
| `engine.name` | unset | No accepted value is true. Unset means "no engine specialist", which the skills report openly |
| `engine.code_root` | `game/cozy` | Read before the engine table, so it works with no engine name |
| `engine.test_root` | `game/cozy` | The test suite is `game/cozy/autotest.py`, beside the code |
| `commands.run`, `commands.build` | the `py -3.13` commands | Plain `python` on this PC is 3.8 |

### Key Interfaces
- Test entry point: `py -3.13 main.py --autotest`, with the `COZY_*` switches listed in `autotest.py`.
- Performance entry point: `py -3.13 tools/perf_baseline.py <out.json> <part>`, run from `game/`.

### Implementation Guidelines
- Must never run `/setup-engine`, `/prototype`, `/test-setup` or any scaffold on this project: they write another engine's files.
- Must use `technical-artist`, `engine-programmer`, `gameplay-programmer` and `ui-programmer` for code. Must never use a
  `godot-*`, `unity-*`, `ue-*` or `unreal-*` agent.
- Must check an unfamiliar Panda3D call against the installed package or the official manual, because no pinned reference exists.
- Must point `USERPROFILE` at a temporary folder in every test run, so the owner's save is not touched.

## Alternatives Considered

### Alternative 1: Set `engine.name` to `Web`
- **Pros**: Fills the field; the Web row has no specialist agent of its own.
- **Cons**: Skills would look for `package.json`, npm and Playwright.
- **Rejection Reason**: False, and it invites scaffolding.

### Alternative 2: Move to a supported engine
- **Pros**: Specialist agents, an editor, better profiling tools.
- **Cons**: Throws away a working game.
- **Rejection Reason**: Forbidden by the owner.

## Consequences

### Positive
- No code moves, and the framework's code scans see the 34 real source files.

### Negative
- No engine specialist review: each ADR and code review must say "Engine validation: NOT ASSESSED".
- `/smoke-check` and `/test-setup` have no built-in command here; the autotest is run directly.

## Risks
- A future skill reads the unset engine as a new project (the session-start hook already prints "NEW PROJECT"). Mitigation: the
  first block of `CLAUDE.md` and this ADR.
- Panda3D knowledge gaps. Mitigation: the check rule above, and screenshots for every visual change.

## GDD Requirements Addressed

| GDD System | Requirement | How This ADR Addresses It |
|------------|-------------|--------------------------|
| None yet (`design/product/vision.md`, "Hard rules") | Keep Panda3D and this codebase | Adopted as written |

## Performance Implications
None: configuration only. Baseline numbers are in `production/qa/evidence/M0/baseline.md`.

## Migration Plan
None. No game code changes.

## Validation Criteria
`bash .claude/scripts/project-state.sh` reports `code_root game/cozy` and 34 source files (checked 2026-12-23).

## Related
- `docs/adoption-plan-2026-12-23.md`

## Review Notes
- Engine validation: NOT ASSESSED, no engine configured (`engine.name` unset in `project.yaml`).
- TD-ADR skipped: Lean mode.
- GDD sync: NOT ASSESSED, this ADR names no GDD because none exist yet.
