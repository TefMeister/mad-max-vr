# Max gets a body: what is there, and the plan (MM-015, 2026-12-28)

Asked for by Tefa: a body with proper hands, movements for walking, running and turning, and arms that follow the controllers. Named as possible
tools: Meshy, Forge2, presidentkoopa's Avatar for Doom.

## What was found

- **The game draws all of Max already, with every movement.** Our `hide 0.4` had switched him off because the eye sat inside his collar. With `hide 0`:
  jacket, straps, harness, arms, hands and legs, lit by the game; no head seen from inside. Pictures: `dev-archive/recon/2026-12-28-max-has-a-body/`
  (eye at 1.68 m, then 14 and 20 cm further forward) `[verified-live 2026-12-28, n=1, simulator, standing still beside the car]`.
- **His bones pass by as a plain table.** Every character vertex shader (`character*`: 2, 4 or 8 bones a point; also the depth and shadow one,
  `characterdepth*`) reads `cb4 = row_major float3x4 MatrixPalette[256]` at VS b4; the velocity one also `PrevMatrixPalette[256]` at b5. `cb3` holds the
  object's own matrices (rows 0 to 3 to the screen, 4 to 7 to the world), which the mod edits already `[measured, shader bundle]`.
- Tables seen bound: 480, 624, 912, 1392, 1536, 3792, 7632, 8064, 8112, 8208, 9024 and 12288 bytes = 10 to 256 bones of 48 bytes `[measured, logs]`. So
  each mesh part probably has its own short list of bones `[inferred]`.

## The choice

| Way | Good | Bad |
| --- | --- | --- |
| **Max's own body, our arms** (proposed) | all movements come with it (walk, run, turn, climb, fight, drive); the game's light and shadow; nothing of the game is shipped; no credits | we must learn which bone is which; the game sometimes wants the arms itself |
| A new body (Meshy or Forge2) drawn by us | looks however we like | every movement has to be made and matched to the game; drawn over the finished picture, so no game light, no shadow, never behind anything |
| presidentkoopa's Avatar as it is | proven in Doom | written in Doom's script language for models in stiff pieces: it cannot run here; its ideas can be rebuilt in our words |

The arm maths is ours already, in plain C++: `two_bone`, `limb_basis` in the Ashes body rig (`ashes-2063-weapons/engine/body_rig.h`, with its test).

**Tefa chose 2026-12-28:** Max's own body, only the arms ours ("only arms if that is possible"); the arms are always the player's at first ("at first only our own please").

## Steps, each one seen working before the next

1. ✅ **Done in the files 2026-12-28:** Max = `animations/skeletons/skel012_biped_reference.bsk`, 171 bones with plain names; 171 x 48 = 8208 bytes, one of the
   table sizes seen, so row number = bone number `[inferred-static, to be checked live in step 2]`. Numbers: `dev-archive/recon/2026-12-28-max-has-a-body/`;
   the mod's header is made from the installed game by `tools/max_bones.py`.
   As planned: **Which bone is which** (no game needed): Max's skeleton and his mesh parts from the game's own archives (`tools/wide_cameras.py` reads them): names or name
   hashes, parents, rest pose, and each part's list of bones. If the files do not give it up: wiggle one row of the table live and look.
2. ✅ **Done live 2026-12-28 (pretend headset):** row number = bone number: upper arm 0.269 / 0.270 m, forearm 0.255, shin 0.419, the lengths of the skeleton file, and a
   quarter turn put on one spine bone twisted Max and nothing else `[verified-live 2026-12-28, n=1]`. As planned: log the character draws near Max's root (shader name, table size, order), dump one set of tables, match with step 1.
3. 🟡 First version works on the pretend headset (his neck slid under the player's head, the head's bones folded into the neck, the shadow keeps its head).
   **The eye on his neck**, his head and the inside of the collar left out. The table gives his drawn place too, so this may replace the glide on foot.
4. 🟡 First version works on the pretend headset: his own arms, sleeves and wristband at the controllers, legs running underneath, the chest turns after the head.
   Not worn by Tefa yet. **Arms**: shoulder from his bones, wrist at the controller, elbow by our solver; both tables (now and previous), all shaders alike.
5. 🟡 Open hand and closed fist seen on the pretend headset. **Fingers**: open, closed, pointing, by grip and trigger. The floating hands go.
6. **The arms stay the player's**, also in punches, climbing and at the wheel: no hand-over to the game for now. Write down where that looks wrong.
   Later, its own idea (MM-016): the player's punch starts it, and close to an enemy the game's fight animation takes over.
7. Only what is then still missing gets a model of our own (Meshy or Forge2), for example a cover for the neck.

## What the first live runs showed (2026-12-28, pretend headset, nothing worn yet)

- **Draws of his table in one picture:** 22 shadow, 6 depth, 16 main = 44; one new table per picture (about 176 a second) `[verified-live 2026-12-28, n=2]`.
- **A one-picture flash, found and fixed:** 48 in 159 s of recording before, after the fix none that shows a piece of Max in the wrong place (16 hits left in 173 s, looked
  at one by one: dust, steps, my own changes of the test hands) `[verified-live 2026-12-28, n=1]`. Cause: our detours sit inside d3d11 itself, so they also hear the
  drawing of the headset software on its own thread (31,457 calls in 90 s), and that overwrote our note of the game's bound shader. Now only the game's own context
  counts (`foreign_ctx` in `cbfp_hooks.c`). Builds up to and including b030 have the same race in the older pixel-shader note (lens effects, skip switch).
- **Things that hang on him are objects of their own**, each with its own matrix, sitting on the bone the game gave it: binoculars (`sm_BinocularsAttach`, 7 mm), canteen
  (`sm_CanteenAttach01`, 3 mm), knife, a piece at the right shoulder; plain shaders, 192-byte object at VS slot 1 (screen matrix, then world matrix). The leg holster
  and the pliers pouch: character shaders, 128 bytes at slot 3. They stay with the game's Max unless moved: `src/body/max_gear.c` gives each the move of its bone.
  All seven follow now `[verified-live 2026-12-28, n=2]`. Two traps on the way: the plain ones store packed points, so their SCREEN matrix carries the
  unpacking scale (0.10 binoculars, 0.34 knife) while their WORLD matrix has size 1 (each matrix is moved at its own size); and "the nearest bone" is
  wrong when a hand swings past (the gun jumped across his belly for one picture), so each thing goes with the exact point it hangs on
  (`k_points[]` in `max_gear.c`, 2.5 cm reach). The material values behind the two matrices are left alone.
- **The chest always faces the player's way**, whatever the game's animation does: Spine, Spine1 and Spine2 share up to 50 degrees and the rest turns the
  whole body; the waist's part fades from 80 degrees to nothing at 180, so it never flips. Sleeves stay even in a punch, in the fighting stance and running sideways.
- **The shotgun** (LB on foot) lies gripped in the player's own right hand. It lies crosswise for a moment while it is being drawn (the game's own movement).
- **Raising the gun narrows the game's view** to 80.6 degrees sideways (about 51 up and down) for 0.48 to 0.50 s; the picture used to shrink for that long. The eye
  now keeps its own lens for up to 5000 ms (`lens_hold` in `madmax_vr_fp.txt`; 2500 at first) `[verified-live 2026-12-28, n=2]`: 16 pictures over 2 s, no
  change of size. Getting out of the car narrows it too (79.3 degrees for 3.2 s), hence the 5000. Anything tighter than 40 degrees sideways is a zoom on
  purpose (binoculars 17.5) and is let through at once; those two are proven by the self-test only `[verified-numerically 2026-12-28]`.
  What asks for the narrow view was not found; the resting angle of the camera's own skeleton is a `[hypothesis]`.
- **Hands high over the head:** the shoulder joint alone bent 115 degrees and tore the sleeve into a spike. The collar bone takes a share now (35 % of what
  is past 30 degrees, 32 at most): 85 degrees left, hands at head height are clean, **right over the head a thin strip of sleeve still shows** at the armpit.
- Tools: `tools/gear_list.py` (what hangs on him, from a dump), `tools/flash_find.py` (one-picture flashes in a recording; the game's window shows the two eyes in
  turn, so a picture must differ from all three before and after it).
- **The dark smudge on the ground ahead of him: cured** `[verified-live 2026-12-28, n=3 angles, on against off]`. It was one of the game's ambient-occlusion
  boxes, the soft shade it paints under people and cars, worked out for the game's camera instead of the eye. `cbfp_aodraw.c` puts both halves right at the
  draw with buffers of our own (dossier, 2026-12-28); 243,713 of 243,714 draws followed. Switch `ao_follow 0|1`.
- **At the wheel** the mod leaves him alone (no draw bent), the chase view and driving are as before. **Binoculars** (D-pad down) come up in his own hand,
  **sprint** and **the kick** (RB) look right `[verified-live 2026-12-28, n=1 each]`. The game seems to have no crouch button. Nothing to climb and nobody to
  fight near the save spot, so those two are still unseen.
- **The sand went dark when the head looked down: cured (F-745)** `[verified-live 2026-12-28, n=6 angles, simulator]`. Our own doing: the sky rule of the same
  morning took the ground for sky, so it was drawn from the game's camera, not from his eyes. Builds b017 to b030 have it; do not wear those.
- **He dissolved, arms and all, when the game's camera was squeezed close to him: cured (F-747)** `[verified-live 2026-12-28, n=1 run of 334 pictures,
  simulator]`. A switch in the game's camera file, now 0 for the walking cameras (`tools/wide_cameras.py`). Details of both: dossier, 2026-12-28.
- **A real grip on whatever the game puts in his hand** `[verified-live 2026-12-28, n=8 draws of the gun, 8 times binoculars, simulator]`: while a thing hangs on
  a palm, that hand's fingers and the point the thing hangs on are the game's own, moved as one piece to the controller (`hand_as_held` in `max_arms.c`,
  `MaxAim.hold`). Finger along the trigger guard, the binoculars held at the side. From the very draw it is taken on, so no picture with a flat hand.
- The gun crosswise while it is drawn: not seen again in 28 draws; it lands in the hand within about 0.06 s.
- **Still open:** his gear's shadows stay at the game's place; climbing and fighting not seen yet; getting out of the car the game narrows its view to 50
  degrees for 3 s and a white hole shows at the right edge for 0.7 s (board, MM-011).

## Where the edit goes (chosen 2026-12-28)

At the DRAW, not where the game fills its buffer: when a character vertex shader is bound and the table at VS b4 has 8208 bytes, our own copy with the bent
arms is bound over b4 (and last picture's over b5 for the velocity shader) just before the draw, and the game's buffer goes back right after. The game's
buffers are never written and nothing runs after us. Code: `proxy-dxgi/src/cbfp_body.c` (hooks, settings `madmax_vr_body.txt`), `src/body/max_pose.c` (pure
numbers, with its own test).

Traps known from other work: change the table where it is written last (nothing after us may write it again); a row is "rest pose undone, then the bone now", so
a new place for the bone needs the rest pose of step 1; `row_major`, points as columns.

**Two loose ends explained (2026-12-28, afternoon).** The jitter recorder says "66 to 74% of pose reads returned the same pose": my test script sends about 71
head positions a second while about 172 pictures were drawn, so more than half of the reads must repeat `[inferred-static]`; it is not a fault of the mod. The saw-teeth in the car's
shadow edges came from the ground being drawn from the wrong spot (F-745) and are gone with it `[verified-live, simulator, n=1]`.
