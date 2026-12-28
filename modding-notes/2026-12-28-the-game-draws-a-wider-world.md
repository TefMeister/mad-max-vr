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
  See `dev-archive/recon/2026-12-28-the-world-stays-whole/reader/2026-12-28-mod-reader-on-foot-fov-script.md`.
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

## Walking is wide too (b015)

The six shake clips with 130 in them, put into `dropzone/animations/cameras/sk999/` before the start, are taken: walking reads
`shared_w=0.26192` `[verified-live 2026-12-28, n=1 run]`. Added 20 s after the start they were not, so the game reads them early.

- Whole at 0, 45, 90, -45, -90 and 180 with the steer, and the hands show with the head level.
- **Both halves are needed.** Same run, steer off: whole at 60 degrees one way, cut on the other, half empty at 90, nothing behind.
- **An instant 90 degree snap** now leaves a strip at the far edge for about half a second; at 80 degrees more than half the
  picture was empty for 0.8 s.
- Walking still follows the body's way (within 0.3 degrees, four head turns).
- **Cost** `[measured]`: the game holds its cap of 175 frames a second at every view width (log, 222 readings wide, 1,216 narrow);
  the card sits at about 30 % on foot, 90 a second delivered to the simulator, no hitches.

## In the car the steer rests, and the camera turns faster (b016)

- First person now sometimes finds Max in his seat, so the steer pushed the stick for 1.5 s in the car and turned the left stick,
  which is the steering wheel there. The walking cameras now get 129 degrees and the car's 130, and the mod tells them apart by the
  lens (`fp_foot_step`).
- The six cameras Max walks with: `max_top_speed` 3.3 to 6.6, `angular_damping` 6 to 0 (reader:
  `dev-archive/recon/2026-12-28-the-world-stays-whole/reader/2026-12-28-mod-reader-camera-turn-speed.md`).

Read live `[verified-live 2026-12-28, n=1 run]`: "resting" while Max is seated, awake the moment he stands (lens 0.26794); an instant
90 degree snap is whole on the ground again in 0.35 s, no swing past; turning smoothly 60 degrees each way (peak 63 degrees a second)
the game's camera trails 8 degrees at most, with 23 to spare; up, down, walking forward, backward and turning the body with the right
stick (a full circle in 3 s) all right. Max's own shadow lies at his feet.

## The sky (b017)

- **What is seen:** on foot the sky ahead is dark with a hard upright edge, looking up it is blue and whole, and with the steer off a pale
  box hangs behind. The sun, its glow and a red streak slide over it as the head turns.
- **The streak** is the pass `particleeffectflareskymask`, 27 sprites a frame `[verified-live, n=1]`: left out, the streak is gone,
  the sun's disc and star stay. A screen effect, so off in VR (`[xr] sun_flare = 1` brings it back).
- **The dark sky, the edge and the box were one fault of ours, fixed** `[verified-live 2026-12-28, n=1 run, switched off and on in the same
  minute]`: the sky is drawn round the game's own camera, and it took the eye's 3.3 m shift with everything else, so the eye stood partly
  outside it. Three matrices a frame have their origin exactly at that camera (64, 96 and 192 bytes); anything like that now takes the
  head's turn alone (`headk_for` in `cbfp_headk.c`; live switch `sky_turn 0|1` in `madmax_vr_fp.txt`). **Corrected the same afternoon (F-745): the 96 and
  192 byte ones are mostly the GROUND, which must shift with the eye; see the dossier, "the ground is drawn round the camera like the sky".** Whole and blue in all six
  directions on foot and in the buggy. It also explains `sky=0` in the log: the sky edit in `cbfp_scr.c` leaves camera matrices to the
  per-object edit, which had them all along.
- **The sun's disc is an ordinary particle, and no ordinary particle followed the eye. Fixed in b018** `[verified-live 2026-12-28, n=2 runs]`.
  Before: its place across the picture fitted the game's own lens and camera (26, 68, -20 and -63 degrees with the head at 0, 45 left,
  45 right and 90 right). Every dust, smoke and fire sprite reads its screen matrix from a 384-byte buffer (vertex slot b1, registers
  0 to 3) that our edit left out since 2026-10-11, because the fog's pixel buffer has the same width. The edit now takes such a buffer
  only when it holds this frame's camera with this frame's lens (`po384_is_camera`); the fog and the flare sprites are left alone. First
  proven without a build (the switch file `madmax_vr_384.txt`: the disc jumped to its place). In b018, seven views from the parked buggy
  (head 20 to 60 degrees right, 0 to 15 up) all fit ONE direction, 47.2 right and 38.7 up, to 0.1 degree (`sun_fit.py`).
- **The "dark dust puff" that stood still in the picture was smoke far behind the buggy**: the same fault, the same fix.
- **Fog behind the game's camera** (also b018) `[verified-numerically]`: past 90 degrees the fog took the opposite direction for the sky.
  Not seen as a fault since b017, so no before and after picture.
- Reader's note: `dev-archive/recon/2026-12-28-the-world-stays-whole/reader/2026-12-28-mod-reader-the-sun-and-flares.md` (also why the old pass table missed 16 names).
- **Corrected the same day:** the line here said the right stick does not turn the camera in the parked buggy. It does, all the way
  round, parked and driving (about 258 deg/s at full stick). `[verified-live 2026-12-28, n=3]` That test ran with another window in
  front, and the game takes the pad only while its own window is the active one.
- **b019, the game plays on behind other windows** (`src/xr/mxr_focus.c`, VR only, `[input] keep_active`): the game is never told it
  lost the front, so the pad and our camera steer keep working; the desktop's mouse and keyboard count only when it really is in
  front. With the terminal in front all the time: pad A through the menus, throttle, camera all the way round, hold Y out of the car.
  `[verified-live 2026-12-28, n=1]` Never post WM_ACTIVATE to the window: Windows' own handler answers with SetFocus and really
  takes the front (found by the self-test). The 3D is on from the start (`[xr] stereo_at_start`).
- **Tefa's observation:** while the game is the active window the mouse turns its camera even with the pointer outside the window;
  while typing in another window it does not.
- **Where the car is in memory:** a 4x4 (rows, then position; heading = minus row 2), reached by two-step chains `[[exe+s]+a]+b`.
  2,371 chains found, **216 still lead to the same car after a restart, a drive and getting out**. They end at 9 places in memory, and only
  ONE of those moves with the drawn picture: `0x19323b0, 0, 0x160` (also `0x19323b8, 0, 0x160` and `0x19323b8, 0x18, 0x160`), 174 new
  places a second in 2.8 cm steps at 5 m/s. All the others, `0x17f54a8, 0xe0, 0x90` among them, are the game's bookkeeping: 30 a second
  or fewer, 16 cm steps; an eye tied to those shakes. b020 used a slow one, b021 the smooth one.
  `[verified-live 2026-12-28, n=1 restart, n=1 drive]`
- **b020, the car's camera turns with the head** (`src/cbfp_fpcar.c`, `src/mm_car_provider.c`): picture = the car's nose + the player's
  own turn + the head; the game's camera is steered there with the right stick; the left stick is not touched. The ground behind the car
  is there now: whole at 0, 45, 90, 135, 180 to both sides parked, and at 0, 90, 180, -90 while driving at about 45 km/h. The player's own
  stick turns the view 90 deg while parked and it swings back above 25 km/h. `[verified-live 2026-12-28, n=1, simulator]`
- **How steady the eye is, recorded picture by picture** (`car_trace 1` in `madmax_vr_fp.txt`; `ctread.py`, `smoothlab.py` in the recon
  folder; shake = how far a place is from where its last two would have carried it). `[verified-live 2026-12-28, simulator]`
  - *The game writes its camera twice in most pictures.* The mod read Max's and the car's place at each write, so parts of one picture
    were drawn from two places, up to 10 cm apart while driving. b023: one eye per picture (1,200 of 1,200). A newer head pose came in
    between the two writes in 39 of 1,680 pictures with a moving head; b023 holds the first one.
  - *Driving, head at 90:* the car's place is a picture early or late now and then; the eye shook 6.15 cm, with the arm to the car
    smoothed (`car_smooth`) 0.43, the game's own camera 0.40.
  - *Walking:* **Max's place moves only 30 times a second**, 15 cm at a time while running; the eye shook 8.7 cm a picture against 0.3 for
    the game's camera. On foot that has been so since first person began, and it may be part of the "glitches everywhere" of 2026-12-05
    `[hypothesis]`. Cure in `src/cbfp_glide.c`: the last four places are kept and the eye goes over evenly, one tick and one picture behind
    him, on an averaged picture clock. b025, running: 0.37 cm against the game's own camera 0.48; standing and nodding: the eye stays
    within 0.8 cm `[verified-live 2026-12-28, n=1, simulator]`. b024 smoothed the way from the game's camera to him instead: as steady at
    a run (0.39), but standing still the eye was dragged up to 15.6 cm along with that camera `[disproved]` as a cure.
  - *What is left on foot (0.38 cm, also standing still with the glide off)* is rounding in the game's own camera numbers 6.5 km from the
    map's zero point `[inferred-static]`; not chased.
- **Where the DRAWN car is (b027).** The first long drive (26 s, bends, up to 83 km/h) kept the world whole, but after 14 s the
  smooth copy of the car's place was gone and the eye shook up to 16 cm on flat ground. That copy was the harpoon's rope (`CRopeObject`
  + 0x3d8), reached through the first link of a list the game recycles: luck, not an owner `[measured]`. The lasting way:
  - `[exe+0x17ff3b0]` is Max's `CCar` (also at 0x1947b58, b78, b98, bb8, bd8) `[verified-live 2026-12-28, n=3 starts]`;
  - `CCar+0x208` = its 4x4, 30 new places a second; `[CCar+0x770]+0x30` (= `[CCar+0x760]+0x330`) = three copies of the drawn 4x4 in a
    row, 0x40 apart: the game writes ONE of them with every picture, going round (344 of 344 writes one at a time, 343 of 343 in turn,
    172 a second). Each part of the car has such a row too, e.g. `[[CCar+0x640]+0x1b8]+0x20` `[measured, n=1 start]`;
  - `CCar+0x4620`, used by b026, was that row only as the neighbour in memory of one run `[disproved]`;
  - the mod takes them in turn, one a picture, because the game's write comes now before, now after the reading (`mm_car_ring`).
  - Max himself probably has the same three behind his character object; his eye glides behind him until those are found `[hypothesis]`.
  - Scripts: `owner*.py`, `carcopies.py`, `lerp.py`, `carroots.py`, `rough.py`, `longdrive.py` in the recon folder.
  - ⚠️ 280 m north-east of the title's save the ground ends in a cliff with gas below: the second half of that drive was a fall.
- **Two faults the background reader found, both fixed in b020:**
  - *The walking steer took the steering wheel while driving.* The car's lens narrows with speed (`extended_fov` 80) and passes the
    walking 129 on the way, so the mod thought Max was on foot for a moment. `[measured in the live log 10:43:47 to 10:43:49, n=1]`
    The camera tool now keeps the car's wide angle at speed, and the walking lens must stand still for 10 frames.
  - *The guarded memory reads did not guard.* This compiler only catches a fault inside a function CALLED from `__try`; a plain load in
    the block still ends the game. `[measured offline]` Both providers now use `src/mm_safe_read.h`. The scan in `src/proxy.c` (near
    line 193) has the same shape and is still open. `[inferred-static]`
- **Fault: first person stays behind when the car drives off.** The mod still reads the spot where Max got in; the eye stays there
  while the car is within 12 m, then drops to the chase view. The on-foot point must be refused in the car.
- **Speed and smoothness (simulator):** b017 90 fps, no hitches, 50 of 720 frames over budget; one missing picture in 52,201. The
  jitter recorder flags every turning second, because the game draws about 163 pictures a second and the head pose comes 90 times;
  by its own words that is not a headset result.

## A mistake of ours, fixed

With `eye_hfov` on, the eye's place in the world was worked out with the eye's lens instead of the game's, which shrank the sideways
and upward steps to about a third. The sun shadow's origin and the shaders' camera position use it. The new self-test check fails on
the old code and passes on the fix `[verified-numerically]`.

## What was built

- `[xr] eye_vfov` (new) beside `eye_hfov`: the eye's own up-down angle inside the wider game view. It only ever narrows.
  Three new self-test checks; the whole self-test passes (289 checks) `[compile-verified]`.
- `proxy-dxgi/tools/wide_cameras.py`: makes the camera file from the player's OWN installed game (`--fov`, `--list`,
  `--remove`). Its output is byte for byte the file tested by hand. The camera file itself is never uploaded.
- `src/cbfp_fpyaw.c` with 12 new checks (self-test 309, pad test 32, all pass).
- Builds (saved, feature MM-011): b010 (file in the wrong folder), b011 (right folder), b012 (set_fov script too), b013 (steer, wrong way), b014 (steer
  right), b015 (shake clips too), b016 (steer rests in the car, faster camera), b017 (sky, streak off), b018 (sun, dust, smoke).

## What a wider view cannot do

It stays under 180 degrees, so what is straight behind Max never comes back this way. That is why the steer above was needed. The
other route, opening the culling planes in the game's code, was not needed: the code is scrambled in the exe
(`dev-archive/recon/2026-12-28-the-world-stays-whole/reader/2026-12-28-mod-reader-culling-frustum.md`).

## Seen on the way, still to do

- **In the buggy** the wide view holds to 45 degrees either way; from about 90 the ground is cut, and behind is empty. The steer is
  on foot only.
- **The sun's disc is drawn where the game's own camera would put them**, so they slide over the sky as the head turns
  (car and on foot). Not the `lensflare` pass's fault as far as known: our pass table never held that shader's pixel half.
- Take-downs, parries, squeezing through gaps, eating and siphoning play clips with their own angle (32 to 51) `[measured, files]`:
  the view will still narrow there.
