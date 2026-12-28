# Why the on-foot view stays at 51 degrees: a camera-shake animation writes it last (2026-12-28, background reader)

Static reading of the game's files only. Nothing in the game folder was changed and the running game was not touched.
Supersedes: the assumption (today's session note, and the question put to this reader) that a script aims for 51.

## The answer

**No script holds the 51. It is stored inside the camera-shake animation clips.** `[inferred-static]`

Every normal walking camera carries a last step called "7 - AnimatedCameraShakes" (`CCameraAnimationModifier`). It plays
a small clip all the time, "idle" when nothing is shaking. Each clip has a track named `float_fov`, and in all six shake
clips that track is a constant 51 degrees. The step runs after everything else, so it wins over the camera's own `fov`.
Driving cameras have no such step, which is why they obey `global_cameras.blo`.

## What was seen

1. **The walking script does not hold a 51** `[measured]`. `exploration.xvmc`, function Update, near its end:
   - `target = camera.FOV + (hitCounter - 1) * 1.5` (the hit counter is held between 1 and 15)
   - `SmoothFOV = SmoothFOV * 0.9 + target * 0.1`, then `camera.FOV = SmoothFOV` (SmoothFOV starts at 50)

   So it follows the camera's own number. With the edited list it should have settled at 130.
2. **The edited list in the dropzone is right** `[measured]`: 46 values changed, all to 130, `CameraOnGroundExploration`
   included, and no 51 left in it.
3. **Order of the steps on `CameraOnGroundExploration`** (number key `162301aa`) `[measured]`: 1 attach to player,
   2 smoothing, 3 parent rotation, 4 `exploration` script and corner step, 5 collision, **6 the shake animation**.
   That this number is the running order is `[inferred-static]`: the names in the file count the same way.
4. **The clips** `[measured]`: `camera_shakes.asb` lists six. Their skeleton `skel999_dual_cam_floater` has the number slots
   `float_fov, float_gamespeed, float_generic_0, float_generic_1`. The clip's own slot list holds the low halves of the
   hashes of those four names, in that order, so the first track is `float_fov` without guessing. It is a constant, bytes
   `FF FF 4B 42` = 50.999996. The exe also contains the text `float_fov`, once.
5. **Who has the shake step** `[measured]`: 14 cameras, all on foot (Exploration, OverShoulder, Combat, NarrowSpace, Zipline,
   CampVista, LandmarkVista, WaterSource, both ExitVehicle, three Brutality, CallSignatureVehicle). No driving camera has it.
6. **The odd one out fits** `[measured]`: `CameraOnGroundStronghold` has no shake step, and it is the only camera with a
   `set_fov` script, set to 51 and named "script fov overwrite". That is why widening it changed nothing: it is a
   different camera from the one in use.

## The edit (first choice): six small clip files

Copies go in the dropzone under the same path the package uses:
`dropzone/animations/cameras/sk999/<file>`. Old bytes `FF FF 4B 42` (51), new bytes `00 00 02 43` (130) at:

| file | size | offset in the file | offset inside the unpacked `global_cameras.bl` |
| --- | --- | --- | --- |
| `sk999_cmbt_shake_idle.ban` | 1328 | 0x3D0 | 0x78BA0 |
| `sk999_cmbt_shake_light.ban` | 1456 | 0x448 | 0x76138 |
| `sk999_cmbt_shake_medium.ban` | 1520 | 0x484 | 0x74FE4 |
| `sk999_cmbt_shake_heavy.ban` | 1664 | 0x51C | 0x7374C |
| `sk999_cmbt_shake_critical.ban` | 1616 | 0x4C4 and 0x4F0 | 0x73D74 and 0x73DA0 |
| `sk999_cmbt_shake_hit_on_max.ban` | 1488 | 0x468 | 0x75B88 |

- The idle clip alone should be enough for plain walking; the other five stop the view snapping to 51 on a hit.
- The clips exist only inside the package `global_cameras.bl` (hash `ef3d7e9b`, `archives_win64/game1`) `[measured]`.
- **Will the game take loose clips?** Likely `[inferred-static]`: its own patch replaces packaged `.ban` files with loose
  ones (39 cases found in one archive), the same way it replaces the camera list. No camera clip is among them, and a
  `.ban` in the dropzone has not been tried.

## If the loose clips are ignored

- **A.** The same 28 bytes changed inside a copy of the whole package, at the offsets in the last column. Where the
  dropzone would want that file is not known.
- **B.** Only `global_cameras.blo`, the file already proven to load: turn the shake step of those 14 cameras into the game's own
  `set_fov` script step at 130, each keeping its own object id. It also removes the hit shakes, which may suit VR. A
  copy was made and reads back cleanly `[measured]`; that the game accepts it is `[hypothesis]`.

## Live checks

1. **Before adding any file, with the current list:** on foot, aim the shotgun. `CameraOnGroundShotgunAim` has no shake
   step, so it should read **0.26192** (130). If it does, the cause above is right.
2. **With the clips in place:** walking should read `shared_w` **0.26192**. Still 1.18090 means the clips were not taken: go to B.
3. An on-foot fight in the untouched game should read 51 (1.18090), although the combat camera's own number is 56.

## Worth knowing

- Take-downs, parries and squeezing through gaps use other clips with their own stored angle (mostly 51; eating,
  siphoning and the like 32 to 50), so the view will still narrow there `[measured]`.
- The combat auto-aim part of `exploration.xvmc` tilts the camera down by an amount that includes the camera's `fov`, held to a
  limit. For the 14 shake cameras the list's `fov` no longer reaches the picture, so it can stay at the game's own
  value once the clips carry the wide angle `[inferred-static]`.

## How the scripts were read (reusable)

`FragmentBundle_F.dll` holds the script machine in plain code; its main loop is at +91360 `[measured]`. Each instruction is
16 bits: low 5 = operation, high 11 = operand. In order from 0: assert, and, or, add, divide, modulo or power (not
settled), multiply, subtract, make list, call, equal, greater-or-equal, greater, not-equal, jump, jump-if-false, two
unused, load attribute, load constant, load true/false, load global, load local, load element, drop, print, return,
store attribute, store local, store element, not, negate. Constants are 16 bytes: a tag (kind in bits 16 to 19: 1 =
true/false, 3 = number, 4 = text), then the value. Names sit in the file's `debug_strings` block. Read this way, all 15
scripts tried came out as sensible code.

## Not determined

- The code of the shake step itself: the exe's code is scrambled on disk. That it replaces the angle outright, not by a
  share, is inferred from the live reading being exactly 51 with 130 in the list.
- Whether the dropzone accepts `.ban` files (check 2 settles it).
- Whether the shake step has a switch for its angle. None of its settings could be named as one.
