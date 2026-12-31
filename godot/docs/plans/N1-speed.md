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
