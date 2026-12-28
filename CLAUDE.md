# IndieVerse (formerly CozyRings)

Existing 3D Panda3D game in `game/`. Adopted into Claude Code Game Studios on
Dec 21, 2026. Never replace it with a prototype or move it to another engine.
Art direction: `design/art/art-bible.md` (warm, handcrafted, original; no
assets, names or designs taken from any other game). Visual test runs:
`cd game && COZY_QUICK=1 COZY_SKIP_TITLE=1 COZY_SHOTS=<dir> py -3.13 main.py --autotest`.

## Project rules (these win over the framework text below)

- **Brief**: `CLAUDE_CODE_PROMPT.md` is the owner's mission brief: milestones M0-M10, quality bar, rules.
- **Owner**: the project's owner. Reports, questions and summaries to the owner are in **Hebrew**, short and plain. Code and docs are in English.
- **Standing approval**: files inside this folder may be created and edited for the brief's milestones without
  asking "May I write?" each time. Still stop and wait for the owner's yes at every milestone gate, and before
  anything destructive, any new dependency, any download and any spend.
- **Git**: since Dec 28, 2026 the work goes through git, in this folder (remote `origin`, branch `main`; the repository is public).
  Commit after each finished and tested step, and push the finished stages. Never commit the songs, private notes or logs (`.gitignore`);
  never rewrite pushed history. A big risky change gets a branch of its own.
- **Python on this PC**: plain `python` is 3.8. Use `py -3.13` (e.g. `py -3.13 main.py --autotest`).
- Judge visual changes only from screenshots, never from code.

# Claude Code Game Studios -- Game Studio Agent Architecture

Indie game development managed through 49 coordinated Claude Code subagents.
Each agent owns a specific domain, enforcing separation of concerns and quality.

## Technology Stack

- **Engine**: Panda3D 1.10 (not in the framework's engine table: engine-specialist routing is not available)
- **Language**: Python 3.13, GLSL 150 shaders
- **Version Control**: git, see the project rules above
- **Build System**: `cd game && py -3.13 setup.py build_apps` (Panda3D deploy, Windows x64)
- **Asset Pipeline**: procedural meshes in `game/cozy/*.py`, generated images from `game/tools/*.py`

> **Note**: Engine-specialist agents exist for Godot, Unity, and Unreal with
> dedicated sub-specialists. Use the set matching your engine.

## Project Structure

@.claude/docs/directory-structure.md

## Engine Version Reference

<!-- ENGINE-REFERENCE-IMPORT: the line under this comment is engine-specific,
     and there is none until an engine is set. /setup-engine, the grow's record
     step and /project-settings (engine.name) write
     @docs/engine-reference/<engine>/VERSION.md here for the chosen engine. Skills
     that need the pinned version read that file on demand either way. -->


## Technical Preferences

`project.yaml` at the repo root is the primary config store — engine, specialists,
naming, platform, performance, modes. Skills resolve it via `resolve_config`
(see `.claude/docs/config-resolution.md`).

`.claude/docs/technical-preferences.md` is the **legacy fallback**, read on demand
when a key is absent from `project.yaml`. It is not imported here: before
`/setup-engine` runs it is almost entirely `[TO BE CONFIGURED]` placeholders, and
after it runs `project.yaml` holds the real values.

## Coordination Rules

@.claude/docs/coordination-rules.md

## Collaboration Protocol

**User-driven collaboration, not autonomous execution.**
Every task follows: **Question -> Options -> Decision -> Draft -> Approval**

- Agents MUST ask "May I write this to [filepath]?" before using Write/Edit tools
  (exempt: `active.md` appends, agent memory, a subagent's new file at the path
  its orchestrating skill named; see `.claude/rules/agent-memory.md`)
- Agents MUST show drafts or summaries before requesting approval
- Multi-file changes require explicit approval for the full changeset
- No commits without user instruction
- A skipped or dismissed question is not an answer: act on nothing, re-ask in
  plain text and wait
- Started outside this file's folder? Warn first: hooks, deny rules and the
  ask-first mode load only when Claude Code starts here

See `docs/COLLABORATIVE-DESIGN-PRINCIPLE.md` for full protocol and examples.

> **First session?** Say "make me a game" (`/prototype`), or run `/start` to begin
> the guided onboarding flow.

## Coding Standards

@.claude/docs/coding-standards.md

## Context Management

Read `.claude/docs/context-management.md` on demand — it is a reference, not
session context. Two of its conventions are load-bearing and cited by name
elsewhere in the repo, so they are restated here rather than lost:

- **`production/session-state/active.md` is the session checkpoint.** The file is
  the memory, not the conversation. Read it first after any compaction, crash, or
  `/clear`.
- **Helpers in `.claude/scripts/` emit observations, never verdicts.** A script
  that scores or judges will eventually contradict a mode or override it cannot
  see. (Cited by `artifact-check.sh` and `adr-dep-graph.sh`.)
