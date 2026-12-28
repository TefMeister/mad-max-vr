# The sun disc, the flares, the dust puff and the fog edge: what places them, and the patch

From: the /lm session's background reader, 2026-12-28 (static work; nothing of the game was started or changed).
For: the modding lane. Board: MM-004, MM-011.
Tags: [measured] = read from the shader bundle, our logs or our pictures; [inferred-static] = follows from those;
[hypothesis] = not proven.

## In short

- **Every ordinary particle in the game (dust, smoke, fire) is drawn without our eye matrix K.** It reads its screen
  matrix from a 384-byte buffer that our edit leaves out unless a switch file exists. That is the dark dust puff.
- **The sun disc and its star are one of two things**, and one test with no build tells which: ordinary particles too
  (then the same fix cures them), or a sprite the processor places on the screen itself (then no buffer carries the
  place, and the picture area has to be moved for that one draw).
- The red streak and the ghosts are `particleeffectflareskymask`; already off in VR.

## 1. The dust puff, and every other ordinary particle

- [measured] 112 vertex programs, all the ordinary `particleeffect*` ones among them, take a full camera matrix from
  **vertex slot b1, registers 0 to 3**. The declared size is 368 bytes; the game allocates **384**.
- [measured] Our per-object edit has 384 in its list, but it counts only while `madmax_vr_384.txt` lies beside the game's
  exe. The file is not there, and every log says `width 384 edited=0`.
- [measured] In today's runs the 384-byte buffer is filled about 80 times a frame. Take away the flare sprites (28) and
  the fog (2) and about 50 fills a frame are left (n = 1 run; the earlier builds did not count the flares).
- [inferred-static] Those are the ordinary particles, all drawn with the game's own lens and camera. In the parked car
  the game's camera does not turn with the head, so such a puff stands at one spot of the picture at every head angle:
  what was seen, at about (-0.05, -0.17). Which of the particle programs draws it was not determined, and need not be:
  they all read the same buffer the same way.
- [inferred-static] Why 384 was banned on 2026-10-11 ("the lighting changed broadly"): the only PIXEL programs with a
  buffer of that width are the 12 `fogvolumeapply*` ones, so the old edit also hit the fog.

**Fix (in the patch):** 384 is always on, but only for a buffer whose first four rows are this frame's camera matrix
with this frame's lens. The fog, a flare sprite and a camera with another lens are left alone (self-tested).

## 2. The sun disc and its star

Measured live by the modding session: the disc stands where the game's own, unedited lens and camera put it (26, 68,
-20 and -63 degrees for a head at 0, 45 left, 45 right and 90 right). Two routes give exactly that:

**Route A, an ordinary particle [hypothesis, the more likely one].** The streak and ghosts turned out to be particle
sprites, so the sun is a particle effect, and the disc and star may be ordinary sprites of the same effect. They would
then sit in the 384-byte buffer of section 1 and miss K for the same reason. No effect file with a sun name was found;
the search covered only part of the game's archives.

**Route B, a sprite placed by the processor [hypothesis].** The programs `lensflare` and `halomask`:

- [measured] Their vertex programs read no constant buffer at all. The corners come ready-made from the **vertex
  buffer**, as 0..1 screen positions (clip = xy * (2, -2) + (-1, 1)).
- [measured] Pixel side: `$Globals` at b1, 752 bytes (768 allocated), register 0 = colour. "Is the sun covered" is a
  mask texture, not a depth test. The exe names a sun-halo mask and a temporary texture, and `lensflare_dif`.
- [measured] Our pass census could not see them before: its table missed their pixel programs (section 4).

Ruled out or unlikely:

- `lightglow` [measured]: centre in vertex b1 registers 0 to 4, already projected; pixel b1 48 bytes, five depth taps.
  The exe's readable text never names it, so probably unused [inferred-static].
- `sunbeam` [measured]: an ordinary world matrix; gets K already.
- `skybox*`, `skygradientshader`, `starsshader` [measured]: camera matrices, and pixel programs that only mix textures.
  No sun is computed in them.
- `particleeffectflare*` [measured live]: leaving them out does not remove the disc.

**The test that decides it, no build needed:** on foot with the sun in view, put an empty `madmax_vr_384.txt` beside the
exe while the game runs (it is looked at all the time), look, take it away again.

- The disc jumps to its right place: route A, and the patch is the whole cure.
- The disc stays: route B. With the new table, put `lensflare`, then `halomask`, in `madmax_vr_skip.txt` and see which
  one removes the disc.

**The edit for route B (not written as code, waiting for that answer).** For that draw only, move and scale the viewport,
then put it back:

- c = the sun in the game's picture (-1..1); c' = (cx, cy, 0, 1) * Krot divided by its w. If w <= 0, skip the draw.
- For a size factor sx, sy: width' = sx * W, left' = X0 + W/2 * (1 + c'x - sx * cx - sx); height' = sy * H,
  top' = Y0 + H/2 * (1 - c'y + sy * cy - sy).
- The sun's direction in the world is very probably minus register 8 of the shared vertex `GlobalConstants`
  [inferred-static: a unit direction, 35.2 degrees up; the pictures say 36.6 up, and sideways it agrees within about 3
  degrees].
- The size factor is unknown; make it an ini number.

## 3. The fog behind the game's camera (optional)

- [measured] In four pictures from before b017 a hard upright edge stood exactly 90 degrees from the GAME camera's
  heading (89.9, 90.0, -90.1, -90.0).
- [inferred-static, and checked with numbers in the self-test] `fogvolumeapply*` rebuilds each pixel's place in the world
  from its depth. A sky pixel has depth 0, the game's far plane. Past 90 degrees that point lies behind the eye, and the
  fog gets the opposite direction (agreement -1.0000; with the fix 1.000000 at 0, 60, 120 and 180 degrees).
- The modding session reports the sky whole all round since b017, so this may not be visible any more. The fix is in the
  patch; its price is a fog distance about 2% off at 1 km sideways, and nothing with no turn.
- The sky dome part of this question is closed: solved live in b017. The earlier 3.3 m shift was confirmed from the
  pictures (a cube of half-side 1 m seen from 3.33 m ahead gives the measured corners).

## 4. Shader names: the corrected pass table

- [measured, all 1363 programs] After its header the bundle holds three lists (335 vertex, 1005 pixel, 23 compute). Each
  40-byte entry has a hash of the name, a pointer to the name and a pointer to the program. A name shared by a vertex and
  a pixel program is stored once, in front of the vertex one: that is why the old tool missed the pixel ones.
- The new `pass_table.py` reads the lists: 143 passes. All 127 old ones are kept, 16 are new (`lensflare`, `halomask`,
  `lightglow`, `sunbeam`, `skybox`, `skygradientshader`, `starsshader`, `particleeffectflare` and others).
- Two flare names share one program, so their label is now joined with a `|`. The "flares off in VR" check compared
  whole labels and would have missed it; the patch uses the name matcher.

## 5. State of the patch

`sun_patch/sun.patch` in the reader's work folder, against staging commit ce6fbb9. Self-test: 309 checks, 0 failures (8 of
them new, in `test/fp_selftest_particles.c`). [compile-verified] only: never run in the game.

Not determined: whether route A or B is the disc; how a particle sprite faces the eye when the head is turned far from
the game's camera in the car (it may look thin).
