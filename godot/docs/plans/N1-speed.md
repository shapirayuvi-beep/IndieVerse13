# Speed of the neon street

Laptop on battery, Intel graphics, 1600 x 900, milliseconds a frame: middle / 95 of 100 stay under.

| | street | noodles | square | looking back |
|---|---|---|---|---|
| Sample (20 real lamps) | 18.8 / 20.4 | 15.9 / 17.3 | 15.8 / 17.8 | 19.0 / 21.2 |
| Low | 12.8 / 15.2 | 12.0 / 14.3 | 11.8 / 13.8 | 12.6 / 14.2 |
| High | 15.1 / 17.4 | 14.1 / 16.4 | 13.5 / 15.0 | 14.3 / 15.4 |

What single things cost in the street before: all lamps 6.1, mirror 2.4, smooth edges (4x) 2.2, far city 0.5; glow and rain too little to measure.

**Lamps that never move are now worked out once** (`tools/make_neon.py light`, from `neon/lamps.json`) into pictures in space that every material reads (`neon/shaders/city.gdshaderinc`). More lamps cost nothing more.
Low: mirror a third of the size and drawn every second frame, edges 2x, fewer drops. High: as the sample.

## At the end of N1 (2026-12-31)

Four neighbours, sounds and all finds in the street. **Laptop plugged in**, so these numbers may not be compared with the table above. Middle of three runs.

| | street | noodles | square | looking back |
|---|---|---|---|---|
| Low, noon | 12.6 / 16.8 | 11.5 / 15.5 | 10.9 / 15.0 | 10.8 / 14.6 |
| Low, night | 13.5 / 19.1 | 12.0 / 15.4 | 11.5 / 16.3 | 11.8 / 16.0 |
| Low, night, heavy rain | 15.2 / 19.8 | 11.4 / 15.6 | 11.3 / 16.5 | 11.2 / 15.3 |
| High, noon | 15.5 / 19.5 | 14.3 / 18.8 | 13.1 / 16.4 | 13.2 / 17.1 |
| High, night | 14.5 / 19.1 | 12.9 / 16.9 | 12.6 / 15.9 | 12.2 / 14.7 |
| High, night, heavy rain | 14.6 / 18.9 | 13.0 / 16.2 | 13.3 / 19.0 | 12.9 / 18.0 |

The same runs on battery are still owed.
