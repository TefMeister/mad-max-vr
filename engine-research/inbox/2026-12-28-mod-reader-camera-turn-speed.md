# Making the walking camera turn faster (2026-12-28, background reader)

Static reading of the game's files and our own log, plus a small model of the turn. The running game was not touched and nothing
in the game folder was changed. Asked for as polish: the smallest, safest numbers come first, the fastest second.

## The answer

**In `global_cameras.blo`, for the six cameras Max walks with: `max_top_speed` 3.3 -> 6.6 and `angular_damping` 6 -> 0.** Twelve
numbers, in a file already proven to load, with today's steer unchanged. In the model the edge strip after an instant 90 degree snap
lasts about 0.42 s instead of 0.65, and the swing past the target goes away.

Why it is slow, biggest first:

1. **A run-up of 0.64 s written into the script.** Every time the stick has rested, the camera starts at a fifth of its speed
   and needs 0.64 s to reach the full one. It is not in the camera list.
2. **The top speed**, `max_top_speed`.
3. **A slow stop**, `angular_damping`: it does not delay the turn, it makes the camera glide on after the stick lets go.

`min_top_speed`, `max_direct_speed` and `min_direct_speed` do nothing: the script reads them and never uses them `[measured]`.

## The formula (`exploration.xvmc`, function Update, gamepad branch) `[measured]`

```
runup  = clamp(runup + dt * 1.25, 0.2, 1)      while the stick gives anything; 0 when both axes rest
yaw    = -look.x * sens.x * max_top_speed       * runup * dt        (radians this frame)
pitch  = -look.y * sens.y * max_top_speed * 0.8 * runup * dt
if angular_damping is not 0:
    old = old * (1 - min(angular_damping * dt, 1))
    if yaw is larger than old, or points the other way and is over 0.001: old = yaw      (at once)
    yaw = old                                                                          (else: glide)
```

- `dt` is real time, slow motion taken out. The result goes to the camera's orbit with no other smoothing in the script.
- Speeding up is never damped, only slowing down. The glide is about speed / 6: some 28 degrees from full speed. A small opposite
  stick (under 0.001 radian in a frame, easy at 300 frames a second) does not stop it. **So a higher top speed with the damping
  left at 6 swings further past; the two numbers belong together.**
- The mouse branch has its own `max_top_speed_mouse`, with no run-up and no damping. These edits do not change it.

**Fit to the live run** `[measured, n=1]`: at 10:01:27 the stick was full and the camera had not yet moved; 1.001 s later it had turned
122.5 degrees. The formula gives 0.976 s with sens.x = 0.9, which is `SensitivityYaw=45` in `settings.ini` divided by 50 (1.0 would
give 0.904 s). Full speed today is then about 170 degrees a second. The division by 50 is `[hypothesis]`.

## The edit

Top speed `33 33 53 40` (3.3) -> `33 33 D3 40` (6.6). Damping `00 00 C0 40` (6) -> `00 00 00 00` (the script then skips the damping).
Offsets in the 347,792-byte `global_cameras.blo`:

| camera | `max_top_speed` at | `angular_damping` at |
| --- | --- | --- |
| CameraOnGroundExploration | 0x4C40 | 0x4C01 |
| CameraOnGroundCombat | 0x4ADA4 | 0x4AD65 |
| CameraOnGroundOverShoulder | 0x1737C | 0x1733D |
| CameraOnGroundStronghold | 0x24844 | 0x24805 |
| OnGroundExplorationNarrowSpace | 0x3973C | 0x396FD |
| OnGroundExplorationNarrowSpaceSqueeze | 0x2D960 | 0x2D921 |

Ten more cameras carry the same two numbers and can stay as they are (offsets speed / damping): ExitVehicle 0x6DCC / 0x6D8D and
0x1C878 / 0x1C839, Brutality Light 0x8ECC / 0x8E8D, Medium 0x1226C / 0x1222D, Heavy 0x4857C / 0x4853D, WaterSource 0xE1CC / 0xE18D,
LandmarkVista 0x2874C / 0x2870D, CampVista 0x5263C / 0x525FD, Ledge 0x33EB4 / 0x33E75, Zipline 0x507EC / 0x507AD.

**The stick:** keep today's rule. The picture takes the camera's angle out exactly and the wide view has about 23 degrees to spare
on each side (75 against the eye's 52), so a small swing past would not be seen.

## Choices, from the model `[verified-numerically]`

Instant 90 degree snap, today's steer. Times: 120 frames a second, answer seen 2 frames late. Swing: 48 runs each, 72 to 330 frames a
second, 1 to 3 frames late, two kinds of dead zone, speed 15 % off either way. Last column: a smooth 90 degree head turn in 0.6 s.

| top speed / damping | strip gone after | swing past, typical / worst | furthest behind a real turn |
| --- | --- | --- | --- |
| 3.3 / 6 (today) | 0.65 s | 6.1 / 8.8 | 61 |
| 3.3 / 0 | 0.65 s | 0.0 / 2.4 | 61 |
| **6.6 / 0 (advised)** | **0.42 s** | **0.0 / 7.4** | **40** |
| 6.6 / 6 | 0.42 s | 6.6 / 13.5 | 40 |
| 10 / 0 (about three times) | 0.33 s | 0.0 / 10.9 | 24 |

None with damping 0 kept swaying. It is a model, not the game. Going past 10 gains little: the run-up is what is left.

## Only if that is not enough: the run-up

In `exploration.xvmc` (the patch's copy, 31,851 bytes) the 1.25 is a constant used in that one place, at **0x30C8**: `00 00 A0 3F` ->
`00 00 7A 44` (1000), in `dropzone/scripts/camera/exploration.xvmc`. With top speed 10 the model gives 0.12 s. Reasons to wait:

- A script in the dropzone has not been tried, and its header holds a number I could not reproduce, so the game may refuse a
  changed file `[hypothesis]`. If it does, the walking camera may not work until the file is taken out.
- Today's stick rule can then sway for good at low frame rates. It would need: full at 30 degrees off, rest inside 5,
  `stick = 0.25 + 0.75 * min(1, off / 30)`; and for up and down `servo_full` 30 with a rest zone of about 3.

`SensitivityYaw` is not advised: it should speed up every camera, the car included.

## Live check

1. With the edited list there **from the game's start**: head snap of 90. The strip should go after about 0.4 s, with no swing past.
   Then the four still angles and the walking check again.
2. Look up and down once: that axis doubles in speed too (it shares the number). If it nods, raise `servo_full` from 20 to 30.
3. Worth one short run some day: hold the right stick at 0.25, 0.32, 0.5, 0.75 and 1.0 for a second each and log the degrees a second.
   That gives the real stick curve and dead zone, the largest unknown here.

## Worth knowing

- **The combat camera turns by itself.** It is the only one with `auto_align_attackers` on, and its `ogc_modifier` step also swings toward
  the man being fought after 3 s without stick input `[measured]`. Our steer resting lets both start; any stick input stops them.
- **Aiming on foot is another script** (`weapon_aiming.xvmc`) with its own speed, run-up and damping inside the script. These edits do not
  touch it, so the camera still follows slowly while aiming.
- Pad play without our steer would turn about twice as fast with this list.

## Not determined

- What the engine does to the stick before the script sees it (dead zone, curve): that code is scrambled in the exe.
- How many frames pass between our stick and the turned camera.
