# The game draws a wider world (MM-011, 2026-12-28)

**Why:** Tefa: "the world keeps dissapearing around max and we need to get it to stay together." The game hides everything
outside its own camera's view. That view was 80 degrees across on foot, so a head turn in the headset ran out of world.

## What was found

- **How wide each camera sees is one number in one data file** `[measured]`. `global_cameras.blo` (RTPC v1) holds 79
  `CCameraObject` nodes; each has a float `fov`, degrees up and down (key hash `e10bc769`, lookup3 of "fov"). On foot 51,
  driving 56, cockpit 70. The file sits in the game's own archives (`patch_win64/game0`), keyed by its bare name.
- **The game loads a changed copy from `dropzone/global/global_cameras.blo`** `[verified-live 2026-12-28, n=1]`: with
  driving at 100 up and down the log read `shared_w=0.47194` (predicted 0.472): about 130 degrees across, was 87.
- **Straight in `dropzone/` the same file is ignored** `[verified-live 2026-12-28, n=1]`: build b010 had it only there and
  the buggy still read `shared_w=1.05894`, the game's own value. No game file is changed; deleting ours puts it all back.
- **On foot the camera list does not decide: a "camera shake" clip does.** Three tries at the list changed driving and never
  walking (`shared_w=1.18090`): 18 cameras, all 45, then the stronghold camera's own `set_fov` script. The reader found the
  reason in the files `[inferred-static]`: 14 walking cameras end with a step that always plays a small clip
  (`sk999_cmbt_shake_idle.ban` when nothing shakes), and each of the six shake clips carries its own angle, 51, applied last.
  See `engine-research/inbox/2026-12-28-mod-reader-on-foot-fov-script.md`.
- **The controller hands showed without looking down** in the wide driving view `[verified-live 2026-12-28, n=1]`.

## The picture before, on foot, simulator, 80 degrees across (b009)

Head 45 right: the far ground is already gone. 90 right, 135 and 180: only a small patch of ground near Max is left, with
sky and cloud where the land should be, and a hard-edged box in the sky. His car beside him stays. So the loss starts well
inside a normal head turn, sooner than the 60 degrees noted on 2026-12-17.

## The world is whole all the way round on foot (b014)

**The game's camera now turns left and right with the head**, the way MM-004 made it tilt. Simulator, head at 0, 45, 90, -45,
-90 and 180: land, rocks, camp and car everywhere, also straight behind Max; objects stay where they were in the "before" pictures
`[verified-live 2026-12-28, n=1]`. The camera ends within 1 degree of the head.

**Walking did not change** `[verified-live 2026-12-28, n=1 per angle]`: left stick forward for 2 s with the head straight, 90 left,
90 right and turned right round: Max walked 9 m each time, within 0.5 degrees of the way his body faces.

How it works (`src/cbfp_fpyaw.c`): the mod keeps a body heading that only the player's right stick moves. The picture = body
heading + head turn; the game's own camera angle is read off the frame's matrix and taken out exactly, so a late camera cannot be
seen as wobble. The pad's right stick steers that camera to where the head looks; the left stick is turned back by the same angle.
If the game holds the camera for 1.5 s, the steer gives way and the old behaviour returns until the head is near straight again.
Switch: `yaw_steer 0|1` and `turn <degrees a second>` in `madmax_vr_fp.txt`.

- **b013 steered the wrong way:** the game's world is mirrored (its right is forward x up). My test had covered only the other
  kind. Left and right are now read off the matrix itself, and both kinds are tested.
- **An instant 90 degree snap still shows a gap for about 0.8 s** `[measured, n=1]`: the game's camera turns at a limited speed. The
  wide view should cover most of a real head turn; a faster camera is being looked at (numbers in the camera list).

## A mistake of ours, fixed

With `eye_hfov` on, the eye's place in the world was worked out with the eye's lens instead of the game's, which shrank the sideways
and upward steps to about a third. The sun shadow's origin and the shaders' camera position use it. The new self-test check fails on
the old code and passes on the fix `[verified-numerically]`.

## What was built

- `[xr] eye_vfov` (new) beside `eye_hfov`: the eye's own up-down angle inside the wider game view. It only ever narrows.
  Three new self-test checks; the whole self-test passes (289 checks) `[compile-verified]`.
- `proxy-dxgi/tools/wide_cameras.py`: makes the camera file from the player's OWN installed game (`--fov`, `--list`,
  `--remove`). Its output is byte for byte the file tested by hand. The camera file itself is never uploaded.
- `src/cbfp_fpyaw.c` with 12 new checks (self-test 297, pad test 32, all pass).
- Builds: b010 (file in the wrong folder), b011 (right folder), b012 (set_fov script too), b013 (steer, wrong way), b014 (steer
  right), b015 (shake clips too).

## What a wider view cannot do

It stays under 180 degrees, so what is straight behind Max never comes back this way. That is why the steer above was needed. The
other route, opening the culling planes in the game's code, was not needed: the code is scrambled in the exe
(`engine-research/inbox/2026-12-28-mod-reader-culling-frustum.md`).

## Seen on the way, still to do

- **In the buggy** the wide view holds to 45 degrees either way; from about 90 the ground is cut, and behind is empty. The steer is
  on foot only.
- **The sun and its flare stay at one spot of the picture** however the head turns (buggy, all six angles).
- Take-downs, parries, squeezing through gaps, eating and siphoning play clips with their own angle (32 to 51) `[measured, files]`:
  the view will still narrow there.
