# Adoption Plan

> **Generated**: 2026-12-23
> **Project phase**: stage not set. By file count the audit says Production (34 source files); by documents it says Concept.
> The stage is the owner's to choose.
> **Engine**: Panda3D 1.10.16, not supported by the framework, `engine.name` left unset on purpose (ADR-0001)
> **Template version**: 1.3.0
> **Tier**: rigor `standard`

The game is far ahead of its paperwork. There are no design documents in the framework's format, so nothing is malformed; things
are missing.

## Audit summary

| Artifact | Found | Finding |
|---|---|---|
| GDDs, systems index, game concept | 0 | Missing. `design/product/vision.md` and `ROADMAP.md` hold the facts |
| ADRs | 1 | ADR-0001, written in this session |
| Stories, epics, sprint status | 0 | Missing |
| TR registry | present, empty | Fills when the first requirements are registered |
| Control manifest, traceability matrix | absent | Comes after more ADRs |
| Engine reference | absent for Panda3D | API checks report NOT ASSESSED |
| Art bible | present | Draft; M1 locks it |

BLOCKING: 0. HIGH: 3. MEDIUM: 3. LOW: 1.

## High
- [ ] **No GDDs.** Stories need acceptance criteria from somewhere. Do not document all existing systems: write one for each system a
  milestone changes, from the code, with `/reverse-document design game/cozy/<file>.py`. First: landmarks and doors (before M3),
  then Game Match (before M4).
- [ ] **No Panda3D reference.** Write a short `docs/engine-reference/panda3d/` page for the calls M2 relies on (vertex formats,
  smooth normals, flattening, LOD nodes, instancing), taken from the official manual and the installed package.
- [ ] **No control manifest.** Run `/create-control-manifest` once the M2 rendering ADRs are accepted.

## Medium
- [ ] **No game concept in the framework's format.** Turn `design/product/vision.md` into `design/gdd/game-concept.md` in M1.
- [ ] **No stories or sprint status.** `/create-epics` and `/create-stories` for M2, after the direction is approved in M1.
- [ ] **Naming rules and performance budgets are unset in `project.yaml`.** Set the budgets from the M0 baseline.

## Low
- [ ] **ADR-0001 is not in `docs/registry/architecture.yaml`.** That file changes only with the owner's explicit yes.

## Not needed
- `/setup-engine`, `/test-setup`, `/prototype`: they would scaffold another engine (ADR-0001).
- `migrate-v1-config.sh`: `project.yaml` exists, so this is not a v1.0 project.

Re-run `/adopt` after M1.
