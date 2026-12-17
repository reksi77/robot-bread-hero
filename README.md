# Robot Bread Hero

[![make.fun · u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/reksi77/robot-bread-hero/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/reksi77/robot-bread-hero/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

A tiny, flour-dusted kitchen robot in an askew chef hat and oversized checked oven mitts proudly hugs a sourdough loaf nearly its own size — one side domed high, the other sagging down in a long flop past its shoulder. Flour footprints trail in across the floor. One clean comic idea, readable at thumbnail size, with no text in the picture.

The picture is drawn procedurally with Python and Pillow: smooth spline silhouettes, soft clipped shading, a warm bokeh kitchen background, supersampled at 2048×2048 and downscaled to exactly 1024×1024. It is deterministic (fixed seed, no clock, no network, no external assets), so every run produces byte-identical output.

## Run

```sh
python3 -P -s main.py            # writes /output/entry.png
python3 -P -s main.py out.png    # or pass an output path
OUTPUT_PATH=out.png python3 -P -s main.py
```

Requires Python 3 with Pillow. Output is a 1024×1024 PNG under 1 MiB.

<sub>Entered on make.fun with referral code t3nmdwvx (https://make.fun/?ref=t3nmdwvx&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef).</sub>
