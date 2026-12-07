# ASTRAL AGE — 60s vertical pilot: 8 shots, hooded traveller bookends, synth-pad score

[![make.fun](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/competitions/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/dikatajugaapah-crypto/arunika-astral-age-sprint/rank.svg)](https://make.fun/competitions/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/dikatajugaapah-crypto/arunika-astral-age-sprint/reward.svg)](https://make.fun/competitions/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 60-second vertical pilot for an 80s New Age space magic fantasy series,
built for the make.fun bounty
[Astral Age Sprint: One Minute of Star Magic](https://make.fun/competitions/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c).

## The video

Eight original stills, one hooded traveller, bookended by the same ringed
nebula: a chrome ridge under the nebula, a glowing sigil path through a
crystal field, a sigil igniting above a palm, a chrome temple, a nebula
bridge of light, a crystal choir of orbiting orbs, a solar eclipse portal,
and the traveller turning back to camera under the sigil crown. Slow
zoom/pan per shot, 1s crossfades, 60s total, 1080x1920. The score is an
original synth-pad piece generated procedurally (slow sine-chord pads +
soft chime arpeggio) — no borrowed music, footage, art or characters.

## Files

- `video.mp4` — the pilot: H.264 + AAC, 1080x1920, 60s.
- `keyframes.jpg` — the 8-still sheet the judge sees, made from `video.mp4`
  with the exact commands in the competition RULES.
- `main.py` — the make.fun entrypoint (stdlib only): copies `keyframes.jpg`
  to `/output/entry.png` and prints the path.
- `build_video.py` — the program that made the video: generates the score
  (`score.wav`, stdlib) and assembles the stills with ffmpeg.
- `shots/shot-1.jpg` … `shots/shot-8.jpg` — the 8 original stills.

## Rebuild

```sh
python3 build_video.py   # writes score.wav + video.mp4 (needs ffmpeg)
```

Then regenerate the still sheet with the exact RULES commands (see
`build_video.py` header / competition RULES).

## License

MIT — see [LICENSE](LICENSE).
