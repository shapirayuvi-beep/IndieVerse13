# ADR-0005: How a grown city is laid out, filled and kept fast

- Status: accepted (stage C2 approved 2026-12-28; extended in C3)

## Context
Kettleton grows from 6x6 to 10x10 blocks with twelve places to enter and some three hundred people out of doors. Five more cities follow. The old centre must stay exactly where it was, on a laptop with built-in graphics.

## Decision
- **Contents are data.** `kettleton.py` (districts, streets, houses, places, landmarks) and `kettlefolk.py` (people, lines, stories, walks, events) hold no code. `bigtown.Big` lays any such plan out round the old blocks.
- **Places** are `townrooms.Place`, a `cityrooms.Room` with its own plan and ways out (`WAYS`), built while you walk up to the door.
- **People** are run by `townsfolk.Streets`. Far people take a step every third or twelfth frame. Nobody says a line again while new ones are left (`next_line`).
- **What houses hide is not drawn** (`hidden.py`): a skyline is taken from where you stand, squares and people behind it are switched off.
- **Copies of a mesh are joined together** (`melt._copies`), which makes building a town several times quicker.

## Consequences
- A new grown city needs two data files, its models and its rooms; the machinery is shared.
- Each grown city adds images, models and sounds to the download, which is close to its limit of 300 MB.

## Added in stage C3
- `grown.py` lays out any city after Kettleton from a plan with land at several heights, water, bridges, flights of stairs, groves and ropes. Hollow Town and Prism City are such plans (`hollowtown.py`, `prismtown.py`) with their people (`hollowfolk.py`, `prismfolk.py`) and rooms (`hollowrooms.py`, `prismrooms.py`).
- Small lights and shadows have a distance beyond which they are not drawn (`hidden.FAR_OFF`); very far houses are one mesh for each 144 m (`cities_art._houses`).
- Images of rooms and wares ship at 1024 (`build_art.PLAIN`): with three grown cities the ZIP is at 296.9 of 300 MB, so C4 needs room first.
