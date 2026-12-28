# ADR-0004: Doors on genre planets open straight into the city

- Status: accepted (Yuval, 2026-12-27, `LIVING_CITIES_PROMPT.md`, stage C1)

## Context
Six planets had a room (a "hall") between the door and the city. Yuval wants to see the city at once. The rooms hold the six mini-games and the list of all games.

## Decision
- A genre `Hall` (`game/cozy/halls.py`) is now the city itself: `build()` builds only the city, `arrive()` puts the player inside its gate, the city gate leads to the planet.
- The gate to the city inside the room, the way back into the room and their code are gone. `Hall.GATE_Y` keeps every city at the coordinates it had.
- The rooms live on as optional houses: `cityrooms.Room`, a `Hall` of its own with an `outer` city, built in slices while the player is within `NEAR` metres of its `cityrooms.Door`. Mini-game rules, points and best scores are untouched.
- The whole city is finished before the veil lifts. Before, the room opened first and the city followed. Building starts during the flight and on foot, as before.

## Consequences
- Entering in a hurry (teleport, then E at once) means waiting for the rest of the city behind the veil.
- More enterable houses (stages C2 to C5) can use the same `Room` and `Door`.
- No new files in the download.
