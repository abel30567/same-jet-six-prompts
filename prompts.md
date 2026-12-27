# Six prompts that name the technique

> **These are reconstructions, not the originals.** Hamza
> ([@itsflxkzy](https://www.instagram.com/itsflxkzy/)) gates his exact six
> prompts behind commenting "JET" on
> [the reel](https://www.instagram.com/reel/DhbkxNLgEUj/) — go get them
> from him. The prompts below are our own wording, written to the same
> principle the reel demonstrates, for use with Claude (or any coding
> assistant) on your own game.

The lesson: **don't say "make it look better." Name the technique.**
"Better" gives the model nothing to work with. "Erosion noise" or
"atmospheric scattering" names a whole subsystem it already knows how to
build. Apply them one at a time, in order, and keep the gameplay
untouched — same game underneath, better pixels on top.

Each prompt assumes you already have a simple 3D flying game (a jet,
terrain, water) and asks for one visual upgrade only.

## 1. Erosion noise

**What it changes:** cone/blob mountains become ridged ranges with
crests, gullies and valleys.

```text
Replace the cone mountains with terrain generated from erosion noise:
a ridged fractal Brownian motion heightmap (1 - |noise|, several
octaves) so the range has sharp crests and carved valleys instead of
smooth bumps. Keep a flat valley floor along the flight path, keep the
same world scale and gameplay, and don't change anything else yet.
```

*Tip:* "ridged" is the magic word — plain Perlin noise gives rolling
hills; ridged noise gives alpine crests.

## 2. PBR materials

**What it changes:** flat colours become materials that react to light —
bare rock, snow, worn metal.

```text
Switch the scene to PBR materials. Terrain: vertex colours or a splat
map driven by height and slope — green lowlands, bare rock on steep
cliffs, snow above a height line. Jet: a metallic PBR material
(metalness ~0.85, roughness ~0.35) with a procedurally generated
worn-panel texture. Add a directional sun light plus hemisphere fill so
the materials have something to react to.
```

*Tip:* slope-based rock is what sells it — cliffs read as rock precisely
because they're steep.

## 3. Wave shader

**What it changes:** the flat blue floor becomes a moving sea.

```text
Replace the flat water plane with a custom wave shader: sum a few
directional sine/Gerstner waves in the vertex shader, recompute
normals, and shade with fresnel reflection plus a specular sun glint
in the fragment shader. Animate it with a time uniform. The sea should
sparkle where it catches the sun and darken where it doesn't.
```

*Tip:* fresnel is the difference between "blue plane" and "water" —
grazing angles reflect the sky, steep angles show the deep.

## 4. Atmospheric scattering

**What it changes:** midday becomes sunset; the valley fills with haze.

```text
Add atmospheric scattering: a gradient sky dome (deep blue zenith,
warm orange horizon), a low warm sun, and exponential fog in a warm
haze colour so distant mountains fade into the sunset. Tint the sun
light orange and lower its angle so ridges rim-light. This is the step
where it should start looking like a film still.
```

*Tip:* fog colour must match the horizon colour or the mountains will
look pasted on. Match them and depth appears for free.

## 5. Volumetric clouds

**What it changes:** empty sky becomes something to fly through.

```text
Add volumetric clouds: hundreds of soft billboard sprites with a
radial-gradient puff texture, warm-lit on top and shaded underneath,
scattered at flying altitude so the jet passes through them. Keep them
cheap — alpha-blended sprites, no raymarching — but layer enough of
them that banks of cloud feel like a volume, not stickers.
```

*Tip:* real raymarched volumetrics are overkill here; many soft sprites
at varied scale and opacity read as volume at speed.

## 6. Motion blur + color grading

**What it changes:** it stops looking like a game and starts looking
like a movie.

```text
Finish with post-processing: motion blur via feedback-frame blending
(mix each frame with the previous one so fast-moving edges streak),
then a colour grade — warm lift in the shadows, a saturation boost,
and a subtle vignette. Keep the HUD out of the grade so it stays crisp.
```

*Tip:* grade last, always. Every earlier step changes what the grade
has to work with.

---

Same game, same jet, six prompts apart — but only because each prompt
named the technique. That's the whole trick.
