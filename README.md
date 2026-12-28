# Same Jet, Six Prompts

**▶ Playable demo (live): https://abel30567.github.io/same-jet-six-prompts/** — steer with WASD/arrows, toggle graphics stages with keys 0–6.


**"Make it look better" gives an AI coding assistant nothing to work
with. Naming the technique does.**

This repo highlights a 33-second reel by Hamza
([@itsflxkzy](https://www.instagram.com/itsflxkzy/)): a Claude-coded flying
game that starts as blocky cones over a flat blue floor and ends as jets
over a reflective sea at sunset — same game underneath the whole time,
transformed by six prompts, each naming one graphics technique.

Watch the original:
<https://www.instagram.com/reel/DhbkxNLgEUj/>

<p align="center">
  <img src="screenshots/reel-cover.jpg" width="340" alt="Cover frame from the reel: three jets over a sea at sunset, GRAPHICS meter full, 436 KTS, 46 FT">
</p>

*Cover frame from [@itsflxkzy's reel](https://www.instagram.com/reel/DhbkxNLgEUj/),
shown for identification and commentary. All other screenshots in this
repo are renders of our own demo scene, not frames from his video.*

## The argument

Vague prompts produce vague upgrades. "Make it look better" doesn't tell
the model *what* better means, so it guesses — a bit more saturation, a
nicer colour. Each of the six prompts in the reel instead names a
specific, well-known technique from graphics programming. The model
knows exactly what erosion noise, PBR materials or atmospheric scattering
are, so one sentence buys a whole subsystem.

## The six steps

| Step | Technique | What changes | Screenshot |
| --- | --- | --- | --- |
| 0 | Baseline | Green cone mountains, flat blue sea, flat-shaded jet | [step-0](screenshots/step-0-baseline.jpg) |
| 1 | Erosion noise | Cones become ridged, eroded mountain ranges | [step-1](screenshots/step-1-erosion-noise.jpg) |
| 2 | PBR materials | Bare rock on cliffs, snow up high, worn metal on the jets | [step-2](screenshots/step-2-pbr-materials.jpg) |
| 3 | Wave shader | The flat blue floor becomes a moving, glinting sea | [step-3](screenshots/step-3-wave-shader.jpg) |
| 4 | Atmospheric scattering | Sun drops, sky turns to sunset, valley fills with haze | [step-4](screenshots/step-4-atmospheric-scattering.jpg) |
| 5 | Volumetric clouds | Soft warm-lit puffs to fly through | [step-5](screenshots/step-5-volumetric-clouds.jpg) |
| 6 | Motion blur + color grading | Feedback blur and a warm film grade — the movie look | [step-6](screenshots/step-6-motion-blur-color-grading.jpg) |

### Step 0 — Baseline

![Baseline: cone mountains and flat sea](screenshots/step-0-baseline.jpg)

### Step 1 — Erosion noise

![Erosion noise mountains](screenshots/step-1-erosion-noise.jpg)

### Step 2 — PBR materials

![PBR materials: rock, snow, worn metal](screenshots/step-2-pbr-materials.jpg)

### Step 3 — Wave shader

![Wave shader sea](screenshots/step-3-wave-shader.jpg)

### Step 4 — Atmospheric scattering

![Atmospheric scattering at sunset](screenshots/step-4-atmospheric-scattering.jpg)

### Step 5 — Volumetric clouds

![Volumetric clouds](screenshots/step-5-volumetric-clouds.jpg)

### Step 6 — Motion blur + color grading

![Motion blur and color grading](screenshots/step-6-motion-blur-color-grading.jpg)

## Playable demo

[`index.html`](index.html) is a single-file recreation of the idea: a
primitive-built jet (plus two wingmen) flying over terrain and sea, with
the same six stages as cumulative toggles.

- Open `index.html` in a browser, or serve the folder:
  `python3 -m http.server` then visit <http://localhost:8000>
- Needs internet for the Three.js CDN and a WebGL-capable browser.
- **Keys 0–6** (or the buttons) switch stages; **arrow keys / WASD** steer.
- The HUD mirrors the reel's final frame: a GRAPHICS meter that fills one
  orange bar per technique, plus speed and altitude readouts.

Our demo uses Three.js; what stack the original game used isn't stated
in the reel, so we don't claim it.

## The prompts

His exact six prompts are gated behind commenting "JET" on the reel, so
[`prompts.md`](prompts.md) contains our own reconstructions — one
copy-pasteable prompt per technique, written to the same principle:
name the technique, describe the effect, keep the game untouched.

## Screenshots

Regenerate the seven step screenshots with:

```bash
python3 tools/make_screenshots.py   # Pillow + NumPy, deterministic
```

They are stylised renders of this repo's demo composition (same jets,
mountains, sea and HUD at every step), produced so the progression can be
seen at a glance in the README. Only `screenshots/reel-cover.jpg` is a
frame from the original reel, credited above.

## Honest notes

- The six prompts in `prompts.md` are reconstructions, not his text.
- The engine/stack behind his game and whether the final footage is
  real-time gameplay or a render are not verified — see
  [`research.md`](research.md).
- Step screenshots are our renders, not his frames.

## Credit

Concept, game and reel: Hamza, [@itsflxkzy](https://www.instagram.com/itsflxkzy/)
— "AI & Marketing explainers". Go watch the original and comment "JET"
for his prompts:
<https://www.instagram.com/reel/DhbkxNLgEUj/>

This highlight repo (demo, screenshots, write-up) is MIT licensed; see
[`LICENSE`](LICENSE).
