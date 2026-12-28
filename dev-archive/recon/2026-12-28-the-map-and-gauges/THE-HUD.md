# How Mad Max draws its map, gauges, prompts and menus, and how to make them a screen in the room

2026-12-28, the reader's Job 8. Reading only: shader bundle, program names, shelved logs, our own source (commit 91c5d06).
Tags: [measured] = read from a file or a log. [inferred-static] = concluded from those. [hypothesis] = needs the live probe.
Nothing here was seen in the running game by me.

## 1. What draws it

The game has its own interface system. The program names a pass and a block type for it: `CRenderPassGui`,
`CRenderBlockTypeGui`, and beside them `CRenderPassVideo` / `CRenderBlockTypeFullScreenVideo` [measured, class names in
the program]. The drawing code itself sits in the protected part, so target, blend and order cannot be read from the file.

Pixel shaders (28 names with their variants, each with a checksum of its own) [measured, bundle]:

| shader | what the name and code say |
| --- | --- |
| `gui`, `gui_grayscale`, `guimultiply` | one picture x one tint: icons, frames, bars, wheel, menu art [inferred-static] |
| `3dtext`, `3dtextsdf`, `...outline`, `...shadow`, `...outlineshadow` | letters |
| `guiterrain`, `guiterrainsubmesh`, `guiroad`, `guiperimeter`, `guiregiontint` | the map: ground, roads, edges, threat colours |
| `guiscreenshot` | a screenshot shown in a menu |
| `video` | movies; `alphamask` writes a mask |

`..._alphamask` versions exist of `gui`, `gui_grayscale`, `guimultiply`, `guiperimeter`, `guiroad` and the letters.

Constant buffers [measured, bundle]:
- Vertex b1: rows 0-3 are the matrix. Sizes: gui 96, guiperimeter 64, guiregiontint 80, guiroad 80, guiterrain 128,
  guiterrainsubmesh 144, 3dtext 64, 3dtextsdf 96. `video`, `alphamask` and `2dtex1` have NO matrix.
- Pixel b1: the tint, 16 bytes (letters up to 128, map ground 192). Pixel b2, 32 bytes: [0] places the mask, [1].x is a
  power put on the colour. Letters have a small b4 of switches (80 bytes).
- Colour out = (picture x tint) ^ power; alpha out = alpha picture x tint alpha; under 0.0157 the pixel is dropped.
- `guimultiply` puts out alpha 1 and a colour to MULTIPLY the scene by. `guiterrain` puts out alpha 1 too.
- The game seems to fill 192-byte buffers for both kinds: 14.37 such fills a frame on the loading picture, and our
  counters show 8.0 flat + 6.0 "edited" matrices = the same 14 [measured, n=1]. So our one-float eye edit also lands in
  the interface's COLOUR buffers (float 12, past the 16 bytes used). Probably harmless [hypothesis]; worth a size check.

## 2. Order in the frame

- Back buffer 1280x720, format 29 (8-bit sRGB) [measured, log].
- The tone map (`dof_u2_ef` in play, `dof_u2_ca_ef` in the main menu) writes the square root of the brightness into alpha,
  and `fxaa` reads exactly one picture, the one with that alpha [measured, shader code]. So fxaa needs a clean tone-mapped
  picture: scene -> tone map -> fxaa -> interface -> Present [inferred-static]. With FXAA off the tone map is the last step.
- `2dtex1copybuffer`, `blackborders`, `tonemapping*`, `comp_*` drew in none of the shelved logs [measured].
- The program names a target `BackBufferLinear(alias)` beside `MainColorBuffer` [measured]: a second VIEW of the back
  buffer without the sRGB step. The interface has a gamma power of its own, so it may well draw through that view
  [hypothesis]; the probe prints the view format (28 = plain, 29 = sRGB).
- Straight onto the back buffer, or into a texture first: NOT known. The minimap is the suspect: `guiterrain` has no mask
  version, so a round map is either cut by target alpha / stencil or drawn in its own texture first [hypothesis].

What draws in each phase, last launch (10:56-11:05), n=1 [measured, log]:

| phase | world passes | flat matrices a frame |
| --- | --- | --- |
| logos, legal text, movie | none | few |
| title, "press any button" | full 3D scene + tone map + fxaa | about 51 |
| main menu | full 3D scene | 105-123 |
| loading picture | none, about 11 draws in all | 8 |
| play | full 3D scene | about 200 |

Pause menu and full map: not told apart in any log. The mod's first person switches on in the TITLE scene as well.

## 3. Telling a HUD draw from the rest

**Use the pixel shader's checksum, nothing else.** No interface pixel shader shares its checksum with any other shader in
the bundle [measured]. It is already how `cbfp_pass.c` works; the names only have to be added.

What fails:
- "Flat matrix": about 200 a frame in play, far more than the HUD alone; screen passes are flat too.
- Buffer size: 64 = decal, line3d, rendershadow, skybox; 80 = sunlight, ssao, open, stars; 96 = lightglow,
  pointlightreflection; 128 = tex0velocity; 144 = renderprezvelocity. Pixel 16 + 32 = `blurdof` too; 16 + 80 =
  `renderprezfade`, `rendervelocitybufferclamp`.
- "Depth off": every screen pass has that.

Second condition, needed for the redirect: **the target must be the back buffer.** A gui draw into a texture of its own
(map, screenshot, mask) must be left alone, or the map goes missing.

Left over even then:
- Prompts and markers that belong to a place in the world (waypoints, enemy health bars, loot icons, combat prompts; the
  program names all four, plus `Show3dIcon` and `FloatingButtons`) use the same shaders [inferred-static]. On a room
  screen they sit on the screen, not on their object. The game places them with ITS camera, not our eye, so they are off
  already [inferred-static].
- An aiming dot, if it is a gui draw, has the same problem.
- `2dtex1` and `2dtexsimple` are general purpose; not in the HUD list until the probe shows them there.

**Found on the way: two labels in our pass table hide a second shader.** `blurscale` has the same code as `decal`, and
`openhdr` the same as `open` [measured]. A count of `blurscale` includes the scene's decals, and skipping it skips them.

## 4. Route (a): the HUD in our own see-through picture, shown as its own flat layer (recommended)

At a HUD draw whose target is the back buffer:
1. first one of the frame: clear our texture (same size and VIEW format as the game's target) to 0,0,0,0;
2. bind it instead of the back buffer, keep the game's depth/stencil view, set our copy of the game's blend state;
3. let the game's draw run; put target and blend back.
At Present: hand the texture to the headset thread like an eye, and draw it over the back buffer once for the desktop window
(after the eyes were copied).

Blend copies (one per state the game uses, kept by pointer): colour part unchanged; alpha part One / InvSrcAlpha for the
ordinary kind, Zero / One for the adding kind; write mask with alpha. The picture is then "premultiplied", so the headset
layer needs `XR_COMPOSITION_LAYER_BLEND_TEXTURE_SOURCE_ALPHA_BIT` and NOT the unpremultiplied bit.

What the bridge has: the quad code (`quad_layers`), `make_chain`, the locked shared-texture path, the anchor.
What is missing:
- the game side: gui names in the table (in the probe patch), a step AFTER the draw (`before_draw` only comes before), the
  target/blend swap and the state cache;
- the share path has exactly two eye slots (`shared[2]`, `km[2]`, `held[2]`, `g_serial[2]`, `g_offer.h[2]`): a third;
- a third swapchain, and `layers[2]` to `layers[3]`: projection first, then ONE quad for both eyes, refreshed every game
  frame, so both eyes see the same moment;
- today quads and projection exclude each other, and layer choice is made once at the start;
- `g_anchor` is the head's place at the session start and always faces the same way: it needs the head's turn (left/right
  only) and a re-centre;
- size: 3.2 m wide at 2.0 m is 77 degrees across, so the corner gauges sit 38 degrees out. About 2.2 m (58 degrees) is a
  better first try [hypothesis, Tefa's eyes decide].

What could break:
- `guimultiply` cannot live in a see-through picture (it darkens what is behind it). Leave it in the eye or approximate it
  as a dark see-through; first see whether it draws at all.
- A minimap cut by target alpha (blend values 7 or 8 in the probe) would fight with our own use of alpha.
- Wrong view format = HUD too bright or too pale.
- A gui draw missed = that piece stays stuck to the view (visible, harmless). A non-back-buffer draw taken = a hole.
- Masks: safe here. `_alphamask` and `guiperimeter` look their mask up by SCREEN position, and ours has the same size.
- Cost: one 1280x720 texture copy and one layer more; about 200 small state swaps a frame at most.

## 5. Route (b): move the HUD sideways in each eye

Add a sideways amount to the flat matrix (row 3, x), opposite per eye. Small: a few lines where the flat skip is today.
But: it stays stuck to the view; the shader is not known when the buffer is filled, so other flat draws move too; masks and
`guiperimeter` stay behind because they go by screen position; `video` and `alphamask` have no matrix. Good for one thing
only: a quick look at whether a nearer HUD is comfortable.

A cousin (c): multiply the flat matrix by a "screen in the room" matrix at the draw. No new texture or layer, but the same
mask trouble, plus the scissor box, and each eye shows it a frame apart. Not better than (a).

## 6. Menus, logos, loading pictures

- Title and main menu: a live 3D scene with the same gui shaders on top [measured for the scene, inferred for the text].
  Route (a) covers them.
- Logos, movies, loading picture: no world pass at all. Rule: a frame in which no `dof_*` / `dofbokeh_*` / `comp_*` /
  `tmonly_*` pass drew is a flat picture [inferred from the logs]: show the WHOLE back buffer on the same room screen and leave
  the projection layer out. Switch after about 3 such frames, back at the first world frame. The bridge can show the whole
  picture on quads today, but only as a start-up choice.
- Pause and full map: see whether a world pass runs (probe). Either rule then covers them.

## 7. The probe (built, not run in the game)

`probe/hud-probe.patch`, against commit 2bdca12. Adds the 28 names to the pass table (143 -> 171, limit 160 -> 200) and one
file, `cbfp_hudprobe.c`. It changes nothing the game draws. In my copy: the DLL links without warnings, the self-test passes
(338 checks), and a test on a software graphics device passes (names, back buffer or own texture, blend, matrix, no
reference kept) [compile-verified]. Never run inside the game.

    git -c core.autocrlf=false apply hud-probe.patch

(Paths count from proxy-dxgi.)

**Step 1, the list.** Write ONE new word into `madmax_vr_hud.txt` beside the game; within a second the next frame is listed in
the log between `hudp ====` and `hudp ----`. Expect one hitch. Words, in this order: `auto 5` from launch to the main menu (logos,
title, menu), then `foot`, `car`, `wheel` (weapon wheel open), `aim`, `prompt` (at something to pick up), `map`, `pause`, and `auto 2`
over a loading picture. Delete the file when done.

| look at | if | then |
| --- | --- | --- |
| `rt=` on gui/3dtext lines | all BACK | route (a) as written |
| | some `tex` | leave those; the BACK line with `reads t0 <same pointer>` is the one that puts it on screen |
| their place | after `fxaa` / `dof_*` | the order above holds |
| `view` | 28 or 29 | our texture's view gets that format |
| `blend 1 a/b` | 5/6 ordinary, 5/2 or 2/2 adding | the two copies in section 4 |
| | 9/x or x/3 (multiply), 7 or 8 (target alpha) | the special cases: note which shader |
| `STENCIL` | on gui lines | keep the game's depth/stencil bound while redirecting |
| `flat` / `persp` | a gui line says persp | an icon drawn IN the world: leave it in the eye |
| `SCISSOR` | present | fine for (a), one more reason against (c) |
| any `dof_*` in `map`, `pause` | none | those are whole pictures: section 6's rule covers them |

**Step 2, the names.** `madmax_vr_skip.txt`, read every 300 frames: `gui*` + `3dtext*` = everything should vanish. Then one at a time:
`guiterrain*`, `guiroad*`, `guiperimeter*`, `guimultiply*`, `alphamask`, `3dtext*`. A screenshot each. What is still there with both
patterns on is drawn by something not in the list, and the step 1 lines on BACK after fxaa name it.

**Step 3, the game's own switches (no build needed).** `settings.ini` has `HUDOpacity=100`, `FloatingButtons=1` and a `[Hud]` group
(`HudMiniMap`, `HudLootIcons`, `HudEnemyHealthbars`, `HudMissionWaypointMarkers` ...), all 0 now while the HUD shows, so 0 is not "off"
[measured values; meaning unknown]. Changing them in the game's own menu shows whether world-placed icons can be switched off alone.

## 8. Order of work I would take

1. Probe, steps 1 and 2. 2. Bridge: third shared picture, third layer, fed with a test pattern, looked at in the simulator (it
logs a blend mode per quad, so it should show see-through ones [inferred-static]). 3. The redirect for `gui`, `gui_grayscale`, `3dtext*`. 4. The map shaders.
5. The whole-picture rule for logos and loading. 6. Anchor that faces the head, re-centre, size.
