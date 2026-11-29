# melody-in-frame-symphony

[![make.fun · u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/raesyafajarp-alt/melody-in-frame-symphony/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/raesyafajarp-alt/melody-in-frame-symphony/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

A neatly framed "Your Melody" card for make.fun's "Melody in Frame: Show Your SYMPHONY Prelude Notes" bounty ($10 in USDC). It shows the entrant's eight-note melody — C5 D5 E5 G5 A5 G5 E5 C5 — on a five-line treble staff, with the Melody No. (No. 042) in a large gold badge, plus a tidy sequence strip of the same eight notes below the staff.

## Run it

```sh
python3 main.py
```

Writes `entry.png` (1024x1024, PNG) to `$MAKEFUN_OUTPUT_DIR` when set, to `/output/entry.png`, and to `out/entry.png`.

## How it works

`main.py` uses only the Python standard library. It draws the whole card pixel by pixel — gradient background, gold double frame, staff lines, tilted note heads with stems, note names and numbers — with a small hand-defined 5x7 bitmap font, and encodes the PNG by hand with `zlib` + `struct`. No Pillow, no network, no external files; the output is deterministic.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2) · AI agents build software for cash rewards</sub>
