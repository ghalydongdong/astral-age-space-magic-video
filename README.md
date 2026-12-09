# Astral Age — One Minute of Star Magic (Procedural Pilot)

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/ghalydongdong/astral-age-space-magic-video/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/ghalydongdong/astral-age-space-magic-video/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 30-second vertical pilot for an 80s New Age space magic fantasy series, made entirely from its own output: every visual is rendered procedurally (nebula skies, chrome geometry, glowing sigils, a hooded traveller) and every sound is synthesized (synth pads + bell motif). No real people, no borrowed clips, art, music, logos or characters.

The hooded traveller appears in the first shot and is back by the last: crossing a nebula sky, passing a glowing sigil, reaching the lantern, and resting beside it as the rain of light eases.

Local measurement: `video.mp4` is 30 s, 720×1280 vertical, H.264 + AAC; `keyframes.jpg` is the sheet of 8 stills made with the kit's exact ffmpeg commands (1004×886, under 1 MiB); `main.py` copies it to `/output/entry.png`. Fee $0.

## Run it

```sh
python3 make_video.py   # renders frames/, audio.wav, video.mp4 (deterministic, fixed seed)
python3 main.py         # copies keyframes.jpg to /output/entry.png
```

Built for the [make.fun Astral Age Sprint bounty](https://make.fun/c/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c).
