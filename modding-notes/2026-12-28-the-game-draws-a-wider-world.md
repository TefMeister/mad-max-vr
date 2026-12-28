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
- **On foot the first try stayed at 80 degrees** (`shared_w=1.18090`) `[measured]`. That try had widened 18 cameras. Which
  camera sets the walking view was not found; b011 widens all 45 play cameras (menus, garage, cut-scenes, scopes left alone).
- **The controller hands showed without looking down** in the wide driving view `[verified-live 2026-12-28, n=1]`.

## The picture before, on foot, simulator, 80 degrees across (b009)

Head 45 right: the far ground is already gone. 90 right, 135 and 180: only a small patch of ground near Max is left, with
sky and cloud where the land should be, and a hard-edged box in the sky. His car beside him stays. So the loss starts well
inside a normal head turn, sooner than the 60 degrees noted on 2026-12-17.

## What was built

- `[xr] eye_vfov` (new) beside `eye_hfov`: the eye's own up-down angle inside the wider game view. It only ever narrows.
  Three new self-test checks; the whole self-test passes (289 checks) `[compile-verified]`.
- `proxy-dxgi/tools/wide_cameras.py`: makes the camera file from the player's OWN installed game (`--fov`, `--list`,
  `--remove`). Its output is byte for byte the file tested by hand. The camera file itself is never uploaded.
- Builds: b010 (file in the wrong folder), b011 (right folder).

## What a wider view cannot do

It stays under 180 degrees, so what is straight behind Max can never come back this way. Two routes for the rest, from the
reader's drop `engine-research/inbox/2026-12-28-mod-reader-culling-frustum.md`: turn the game's camera left-right with the
head as MM-004 does up-down (walking direction turned back on the left stick), or open the culling planes in the game's code.
