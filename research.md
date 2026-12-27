# Research notes

Evidence and open items for this highlight repo. Summarised in our own
words; short attributed quotes only.

## The reel

- Creator: Hamza, [@itsflxkzy](https://www.instagram.com/itsflxkzy/)
  ("AI & Marketing explainers").
- URL: <https://www.instagram.com/reel/DhbkxNLgEUj/>
- Posted 2026-12-26, about 33 seconds, screen-recorded jet game demo
  with synthetic narration.
- Hook: comment "JET" to receive six prompts. Framing, paraphrased:
  the same game and the same jet, six prompts apart — and asking an AI
  to "make it look better" gives it nothing to work with, while naming
  six specific techniques does.

## What the video shows

1. Opens on the finished look: cinematic jets low over water at sunset
   near a bridge, labelled as a Claude-coded flying game.
2. Cuts back to the original: blocky low-poly scene, flat blue water,
   green cone mountains.
3. Applies six named techniques in order, same game underneath:
   1. **Erosion noise** — cones become realistic ridged mountains.
   2. **PBR materials** — bare rock on cliffs, worn metal on the jets
      (caption also mentions snow).
   3. **Wave shader** — the flat blue floor becomes a real sea.
   4. **Atmospheric scattering** — sun drops, valley fills with haze
      (caption: sunset and haze).
   5. **Volumetric clouds** — something to fly through.
   6. **Motion blur + color grading** — stops looking like a game
      (caption: the movie look).
4. Ends with the comment-"JET" call to action.

## Final-frame HUD (from the reel cover)

- "GRAPHICS" with 6 orange bars lit (one per technique).
- "436 KTS" and "46 FT" readouts.
- Three twin-afterburner jets over a reflective sea at sunset,
  snow-streaked mountains, village lights along the shore.

Our demo and screenshots mirror that HUD (GRAPHICS meter, 436 KTS,
46 FT) so the progression reads the same way.

## Screenshot provenance

- `screenshots/reel-cover.jpg` — the reel's cover frame, downloaded
  from Instagram, included with attribution in the README for
  identification and commentary. This is the only image from the
  original video.
- `screenshots/step-0-*.jpg` … `step-6-*.jpg` — our own renders,
  generated deterministically by `tools/make_screenshots.py`
  (Pillow + NumPy, seeded, 1280×720 JPEG). Same composition at every
  step; one technique switched on per step. They are stylised
  illustrations of the progression, not frames from his video and not
  captures of the playable demo.

## Verification checklist

Verified locally:

- [x] Reel identity, creator, date, duration, caption hook and the six
      technique names/order (from the reel and its caption).
- [x] Cover-frame HUD details (GRAPHICS bars, 436 KTS, 46 FT).
- [x] Screenshot tool regenerates all seven step images
      deterministically; tests check existence, JPEG format, 1280×720,
      pairwise distinctness, README embeds, prompts sections and demo
      contents.
- [x] Demo is a single self-contained `index.html` (Three.js from CDN,
      no build step) implementing all six stages as cumulative toggles.

Not verified / not claimed:

- [ ] His exact six prompts — gated behind commenting "JET".
      `prompts.md` is our reconstruction, labelled as such.
- [ ] The engine/stack his game was built with. Our demo uses
      Three.js; we do not assert his does.
- [ ] Whether the final footage is real-time gameplay or a render.
- [ ] Performance of the demo on low-end GPUs (feedback-frame blur and
      150 cloud sprites are the main costs at steps 5–6).

## Open items

- If he publishes the prompts openly, link them and retire the
  reconstruction framing.
- A real capture of the playable demo at step 6 could sit alongside
  the rendered step screenshots.
