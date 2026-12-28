# The car's camera: what pulls it back, how fast it turns, and where the car points (2026-12-28, background reader)

Read from the game's camera scripts and `global_cameras.blo`, plus our own logs and the main session's test pictures. The running game
was not touched and nothing in the game folder was changed. Offsets are places in the 347,792-byte `global_cameras.blo`.

Sun note, one line: route A in `2026-12-28-mod-reader-the-sun-and-flares.md` is no longer a guess; the main session confirmed it live
(with the 384 file the disc moved from ndc x 0.107 to 0.31, and back without it).

## 1. What pulls the camera back behind the car

One script does it, `scripts/camera/vehicle_driving`, function Update, for the normal and the combat camera alike. `[measured, bytecode]`

The pull starts only when all of these hold:
- the look stick rests, and has rested longer than `auto_align_timer` (0.5 s) and longer than a fixed 1 s;
- the car goes forward faster than a fixed 7 m/s (about 25 km/h);
- the camera has blended in more than half, or its base turns faster than 45 degrees a second.

It then turns towards the list's own start angle (behind the car), bent a little by the steering and the direction of travel, and back to
the start height. Strength: 8.8 a second at 22 m/s and above, 4.0 at 7 m/s, a tenth of that with half the wheels or fewer on the ground;
it builds up by 4 a second. **These are fixed in the script.** `auto_align_blend_speed` (110) does nothing for these cameras
(it is used only by the harpoon and ramming kinds). Below 7 m/s, in reverse or parked there is no pull.
Seen: the angle left at the end of `drive1.jpg` is still there about 20 s later in the first picture of `park1.jpg`. `[measured, n=1]`

**Switch it off: `auto_align_timer` to a huge number.** The whole block is then never entered; the stick is all that turns the camera.
`[inferred-static]`, not run yet. New bytes `28 6B 6E 4E` (1,000,000,000).

| camera | `auto_align_timer` at | bytes now |
| --- | --- | --- |
| CameraInVehicleExploration | 0x4223F | `00 00 00 3F` |
| CameraInVehicleCombat | 0x1EE0F | `00 00 00 3F` |
| FP_CamDriving (the cockpit view) | 0x30CE7 | `6F 12 83 3A` |
| optional: TakeDownAction / BoarderAction / ExplorationCUTVERSION | 0x19D03 / 0xB56B / 0x3BB5F | `00 00 00 3F` |

- Second way: `auto_align_input_threshold_time` 0 -> 0.01 (0x422B4, combat 0x1EE84, cockpit 0x30D5C). The pull then dies once the stick
  has been used for that long, and comes back at every change of camera. The timer is the cleaner one.
- Leave the ramming, harpoon and vista cameras alone: they aim at a target on purpose.
- Up and down no longer returns by itself either. The list change also counts for flat play.
- **The held angle belongs to the car, not to the world:** the camera's base takes the car's turning (the walking cameras carry the
  "neglect parent rotation" switch as 1, the car's as 0, `45b93a23`), smoothed. So with the pull off the camera should swing round with the car
  and keep its side of it. `[inferred-static]` Check: turn it 90 degrees, let go, drive a circle.

## 2. How fast the stick turns it `[measured, bytecode]`

```
runup = clamp(runup + dt * 1.7, 0, stick length)     0 again whenever the stick rests
yaw   = -look.x * sens.x * 5.0 * runup * dt           no limit, all the way round
pitch = -look.y * sens.y * 5.0 * runup * dt           height kept between min_elevation 0 and max_elevation 30
then the glide: slowing down fades by 15 a second (fixed in the script)
```

With sens 0.9: full stick 258 degrees a second after 0.59 s; 90 degrees at 0.65 s, 180 at 1.0 s, 360 at 1.7 s from rest. `[verified-numerically]`

- The stick counts **twice** (look times run-up, and the run-up is capped by the stick): 0.2 gives 10 a second, 0.4 gives 41, 0.6 gives 93.
  A steer that wants a rate r should give `sqrt(r / 258)`.
- The glide after letting go is about rate / 15: 17 degrees from full speed. There is no `angular_damping` number in this script.

| number | normal | combat | cockpit |
| --- | --- | --- | --- |
| `max_top_speed` 5.0 | 0x42236 | 0x1EE06 | 0x30CDE |
| `acceleration_speed` 1.7 | 0x4227E | 0x1EE4E | 0x30D26 |
| `min_elevation` 0 / 0 / -25 | 0x422A2 | 0x1EE72 | 0x30D4A |
| `max_elevation` 30 / 30 / 20 | 0x42212 | 0x1EDE2 | 0x30CBA |

For a head-driven steer the number to change first is `acceleration_speed` 1.7 -> 100 (`00 00 C8 42`): no run-up, same top speed.
`[inferred-static]` Looking up needs `min_elevation` below 0; a camera that low may be pushed about by the ground check. `[hypothesis]`

## 3. The dead stick in the parked car after loading: not explained

- **Not speed.** `park1.jpg` (10:44): the car stands still, the throttle-only picture is the same as the one before it, and the stick turned the
  camera within 0.6 s. That was after getting in with Y and driving. `[measured, n=1]`
- **Not the camera script.** It has no condition on speed, engine, button or state before it uses the stick. `[measured, bytecode]`
- **Not our pad code, from its source.** With Max in the car the steer rests and a real pad's right stick is passed on; the log shows the game
  reading the pretend pad all through that test (10:27:56 to 10:28:05). `[inferred-static]`
- So either the game's own look input gave zero, or the camera was not being updated, in the state the load leaves Max in. Both sit in the
  protected part of the exe, which I did not open. `[hypothesis]`
- To tell, straight after a load: stick; a short blip of throttle, stick again; out and in with Y, stick again. The first one that wakes it is the answer.

## 4. Reading where the car points

**The layout.** The scripts take the car's place from `game.GetTransform(car).r3` and its turning from `r0..r2`: a 4x4 with the position in the last
row and the rotation in the first three. `[measured, bytecode]` In memory: 16 floats, position at +0x30. **The nose points along minus row 2**: the
scripts call the car "going forward" when its own-axes speed has a negative z. `[measured, bytecode]`

**Max's chains do not follow the car.** `[measured, n=1 run]` At 10:44:19 the chain still read -2868.54 343.92 6525.55, to the centimetre where he stood
before getting in, while the camera had moved off with the car. In the run that started in the car it was 4.7 km away.
- **A fault that follows from it:** when the car comes back within 12 m of that spot, first person switches itself on at the old spot. It did, 10:44:19 to 10:44:21
  (8.48, 6.19 and 7.89 m). In the car the provider's point should be refused whatever its distance.
- On foot, the 48 bytes before each chain's position are worth a look for Max's own facing: all twelve starts (0x1E0, 0x20, 0x120, 0x520, 0x780, 0x660) fall on
  a 16-byte line, as a 4x4 would. `[hypothesis]`

**From what the proxy already sees, no memory needed.** A per-object matrix M (slots 0..3) is the object's own 4x4 times the shared V*P, so

```
R (3x3) = M[rows 0..2][columns 0,1,3] * inverse( VP[rows 0..2][columns 0,1,3] )      both unedited, same frame
```

Rotation error 1e-7 in 4,000 made-up cases, both handednesses. `[verified-numerically]` Column 2 (depth) is not needed.
Which draw is the hull is still open: log once the object whose R and place equal the car's matrix found in memory.

**The angle for `fp_yaw_turn`**, safe in the game's mirrored world, from `n = -row2` and the unedited shared VP:

```
right = n.x*vp[0] + n.z*vp[8],  divided by hypot(vp[0], vp[8])
ahead = n.x*vp[3] + n.z*vp[11], divided by hypot(vp[3], vp[11])
a_deg = atan2(right, ahead)          the car's nose, degrees to the right of the camera
```

It agrees with `fp_yaw_heading` (car minus camera) to 0.000004 degrees in the same 4,000 cases. `[verified-numerically]`

**The seat.** The cockpit camera (V, or D-pad down twice within 0.4 s) has next to no offset (1 cm) and no smoothing on its attachment. `[measured]` So its own place, slot 9,
should be the driver's eye. `[inferred-static]` With the car's matrix known, note it once in the car's own axes, then use that fixed offset in the normal view.

## Answer to section 3 (added the same day by the live session)

The dead stick is explained: the game takes the pad only while its window is the active one, and another window was in front during
that test. With the window active the stick turns the camera all the way round, parked and driving. `[verified-live 2026-12-28, n=3]`
