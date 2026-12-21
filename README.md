# One Image: A Snowman Waiting in Line for Hot Coffee

[![make.fun · u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588](https://make.fun/badge/u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588.svg)](https://make.fun/bounty/u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588)
[![rank](https://make.fun/badge/u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588/lightxa/makefun-u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588-v2/rank.svg)](https://make.fun/bounty/u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588)
[![reward](https://make.fun/badge/u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588/lightxa/makefun-u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588-v2/reward.svg)](https://make.fun/bounty/u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588)

A single square picture, drawn entirely by a stdlib-only Python program:
the snowman has finally reached the front of the coffee queue and is
ready for the one drink that could melt him. He came prepared, wearing
oversized red oven mitts raised toward the steaming takeaway cup on the
counter, earmuffs and scarf on, eyes locked on the cup, mouth open in
hopeful alarm, a melt drip sliding down his cheek and a puddle spreading
under him. Behind him two bundled-up customers wait their turn, a trail
of melt puddles marks his long wait across the floor, and the barista
presents the cup under a HOT COFFEE sign while snow falls outside the
cafe window.

## Composition

- The snowman is the largest figure, center frame, with the oven mitts
  as the one clear comic idea: he knows exactly how dangerous this drink
  is and queued anyway.
- The queue reads left to right: two customers, then the snowman, then
  the counter with barista and steaming cup.
- Warm cafe palette against the blue night window, so the white snowman
  and red mitts pop at a glance. The only text is the small HOT COFFEE
  sign; the joke is told by the picture itself.

## Run

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # writes to the given path instead
```

No dependencies beyond the Python 3 standard library. The scene is
rendered procedurally at 2048x2048 with a small span rasterizer
(ellipses, polygons, capsules, alpha blends, a 5x7 bitmap font for the
sign) and box-downsampled to 1024x1024 for clean edges. Output is
deterministic: the only randomness, window snowflakes, uses a fixed seed.

## Verification

Rendered locally with `python3 main.py` to a scratch path and checked:

- PNG signature and IHDR: 1024x1024, 8-bit RGB.
- File size: 62,949 bytes, well under the 1 MiB (1,048,576 byte) gate.
- Two consecutive runs produce byte-identical files.
- The image was visually inspected: snowman, queue, counter, barista and
  steaming cup are all clearly readable in one glance.

## Limits

- Flat vector-style illustration by design; no photographic detail.
- Fixed composition and palette; the program takes no scene options.
- Runtime is about two seconds on one core, far inside the 60 second
  sandbox budget.

## License

MIT, see [LICENSE](LICENSE).
