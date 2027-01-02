# N2, first half: shops one walks into, and six new people

Decided with Yuval on 2027-01-02: this comes before the growing of the house. Rule of the whole plan: no tasks, no prices, no points, nothing locked (NEON_PLAN.md).

## What is built
1. **Three open shops** in the street. They have no door: one walks in from the pavement, without a dark screen. The eye then looks in from the street; `NeonMap.SHOPS` holds their ground.
   - **Arcade** (left, near the start): six machines. Each shows one game of the catalogue, other ones every day; E opens its card. One more machine can really be played (`HopPage`). A claw machine gives a thing one can find in the city, as often as one likes, free. A floor of light that answers steps.
   - **Potions**: a bar, a table for two and a kettle that surprises. Five drinks that change the one who drinks for two minutes: small, tall, light as a feather, glowing, a trail of petals. Never harmful, a second one takes the place of the first.
   - **Robot care**: a stand with a mirror where name and look can be changed at any time; Bolt, a small lamp robot, comes along or stays.
2. **Six people**, each one file (`data/neon/neighbours`) and one game:

| Who | Made of | Game | Where |
|---|---|---|---|
| Bix | rubber | Hop Hop Comet | keeps the arcade |
| Juniper | wool | Teacup Harbor | keeps the potions |
| Tock | brass | Clockwork Garden | keeps the robots |
| Clover | fur, goggles, carrots of light | Rooftop Rabbit | street, arcade |
| Crease | folded paper | Fold the Lighthouse | square, potions |
| Crumb | a bear in a baker's space suit | Little Bakery on Ring 9 | noodles, arcade, quay |

## Checks
Everybody reaches every place, dry and wet; nobody stands in anybody; every machine has a game, and a scary one only after a yes to scary; every drink ends; the eye stands in no wall; a day played by keys with all three shops; pictures by day and night; speed with ten neighbours on the low level.

## Built on 2027-01-02
All of the above. Checks: 2747 for the city, 656 and 2321 for the older parts, 0 wrong; every shop, a first evening, a day and two days in a row played with the keys; all pages by day and night. Speed, plugged in, with ten neighbours: low level 6 to 13 ms in the middle, 95 of 100 pictures under 19 ms; high level 7 to 14 ms, under 18 ms. Not measured on battery.

Good to know: in a shop the eye stands in the street and what is nearer than 3.5 m is cut away; a key that is held keeps its direction when the eye changes place (`NeonEye.on_map`). The machines show covers of the sample games until real ones are sent in.

## Not in this half
More rooms and the roof of the house, workbench, building in the street, Astra's stall.
