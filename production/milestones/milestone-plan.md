# Milestone Plan: IndieVerse transformation

> **Status**: Approved by the owner on 2026-12-23 (M0 gate). Defaults accepted: no scene slower than the M0 baseline; sign text in M2, hall freeze in M7
> **Source**: `CLAUDE_CODE_PROMPT.md` §5. Order and scope are the owner's; this file adds dependencies, risks and exit checks.
> **Rule**: every milestone ends with evidence and stops until the owner says yes in chat.

| # | Milestone | Size | Needs | Main risk | Exit check |
|---|---|---|---|---|---|
| M0 | Adopt and baseline | S | none | none | `production/qa/evidence/M0/baseline.md` |
| M1 | Art direction v2 locked | M | M0 | Building before the look is agreed | Owner approves the art bible and nine planet sheets |
| M2 | Rendering foundation | L | M1 | New detail costs frame rate | Before and after on nine planets; no scene slower than the baseline |
| M3 | Landmarks as doors: skull, sword, lotus | L | M2 | A door stops working; a landmark hides the village | Each door entered and left in the autotest; readable from orbit |
| M4 | Lumen: Game Match arena, catalog monolith | L | M2 | Game Match rules change by accident | A full round captured step by step |
| M5 | Bazaar: shop town | L | M2 | Prices or purchases change | Every item can still be bought at today's price |
| M6 | Galaxy hub and space | M | M3, M4, M5 | Space is already heavy | Each planet named from its silhouette with the HUD cropped |
| M7 | Hearth, Kettle, Tessera, Skyhop; halls and cities | XL | M2 | The largest amount of content | Before and after for each |
| M8 | UI, HUD and title | L | M1 | Text too small on small windows | Every screen before and after |
| M9 | Animation and polish | M | M3 to M8 | Flashing or motion discomfort | Short descriptions and shots |
| M10 | Performance, Windows build, release check | M | all | Problems found late | The built exe launches and plays |

Sizes are relative to each other, not days.

## Scope limits
- M3 covers three landmarks. Tessera, Skyhop, Kettle and Hearth landmarks belong to M7.
- Feature parity with the other apps starts only after M10, and only if the owner asks.
- Epics and stories are written for one milestone at a time, after the milestone before it is approved.

## Checks at every gate
1. Autotest ends with no traceback, in the normal look and with `COZY_SIMPLE=1`.
2. `tools/perf_baseline.py` compared with M0 on the same PC, plugged in, with nothing else running.
3. Screenshots opened and compared with the M0 set and the concept.
4. Dated tar of `game/` in `backups/` before the next milestone starts.
