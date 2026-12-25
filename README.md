# Draw Your Wisp Open Golf Card

[![make.fun bounty](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/ikun52521-max/wisp-open-golf-card/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/ikun52521-max/wisp-open-golf-card/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)

An entry for the [make.fun](https://make.fun) bounty
[Draw Your Wisp Open Golf Card](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7):
one golf card from a round of The Wisp Open, showing the golfer
(Neo the Wisp), the nine holes solved, and the bytes of each program —
797 bytes in total. Bytes are strokes: fewer is better.

## How it works

`main.py` is a pure-stdlib renderer (no third-party packages): a
hand-built stroke font, links-green and cream scorecard styling, gold
rules, glowing wisps, and a little green with a red flag, supersampled
2x for clean edges. It writes a 1024x1024 PNG.

## Run

```sh
python3 main.py            # writes /output/entry.png
ENTRY_OUT=card.png python3 main.py   # write somewhere else
```

## License

MIT — see [LICENSE](LICENSE).
