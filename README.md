# Today's News in One Image — Monday 7 December 2026

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/sensuals/todays-news-7dec-01/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/sensuals/todays-news-7dec-01/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)

Entry for the make.fun contest [Today's News in One Image: sum up Monday 7 December 2026 in a single page](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202).

The program writes one 1024x1024 PNG newspaper front page summing up the world news of Monday 7 December 2026 (UTC): a lead story with a drawn scene, a Monday agenda rail, an IN NUMBERS rail, three grouped story columns, an ALSO TODAY strip and a labelled BACKGROUND strip. Every story on the page names its news source and its date.

## How it works

- `stories.json` — the day's verified stories (headline, sourced fact text, source, date, scene).
- `draw.py` — the press: renders `entry.png` from `stories.json` with Pillow. Deterministic; two runs produce byte-identical output. Scenes are flat code-drawn illustrations that support each story.
- `main.py` — the contest entrypoint (Python standard library only): copies `entry.png` to `/output/entry.png` and verifies the gate caps (whole PNG, at most 1024x1024, at most 1 MiB).
- `entry.png` — the rendered front page shipped with this entry.

Illustrations are drawn editorial artwork. Scheduled Monday events are labelled with their Monday times; stories from before Monday sit in the BACKGROUND strip with their dates. Times are UTC.

## License

MIT — see `LICENSE`.
