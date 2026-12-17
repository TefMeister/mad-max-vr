# 2026-12-17 (/fullauto, Build PC, driven by Claude): on foot, the game's camera now looks where the head looks (MM-004)

*Tefa, 2026-12-17: "for now Mad max is just completely broken on foot everythiing just keeps dissapearing and
reappearing around me". Headset work waits a few days, so everything here is the OpenXR Simulator plus VR Bench's
pretend controllers. Build `MM-004/v0.1.0-b009 - Pitch steer` (`dxgi.dll` `932d0f62f763`), staging `b404348`.*

## The cause, measured

- The game hides everything outside its own camera's view (culling). On foot that camera is the chase camera behind
  Max, and it **looks down at him**: the mod's log measured -38 to -68 deg (the player's mouse or right stick sets
  it). The first-person eye looks level at the horizon (`level 1`), so the far ground, the hills and the buildings
  sat above the game's view and were never drawn; as the chase camera bobbed with walking and turning, they came and
  went `[verified-live 2026-12-17, n=1]`.
- Picture proof, simulator left eye, head straight: before, the ground ends in a hump a few metres out with sky
  behind it (`dev-archive/recon/2026-12-17-the-camera-looks-where-the-head-looks/before-eye-level-game-camera-55-down.jpg`);
  after, the whole valley, the far hills and the camp (`after-game-camera-level.jpg`).

## The fix: the pad's right stick steers the game's camera pitch

The mod already answers the game's Xbox pad from the motion controllers (MM-003). Now, while first person runs, the
right stick's Y is not the player's: it is set every time the game asks the pad, from (head pitch - game camera
pitch), so the game's camera tilts to wherever the head looks. Tefa's decoupled-pitch rule says only the head tilts
up and down anyway. Full stick at 20 deg off, at rest within 1.5 deg, never below 0.32 (past the game's own dead
zone); the head pitch is clamped to -65..+40 (the game's camera goes from about -68 to at least +40 on foot).
Files: `src/xr/fp_servo.h` (the maths), `src/xr/mxr_pad.c`, `src/cbfp_fp.c` (numbers and `madmax_vr_fp.txt` keys
`servo`, `servo_full`, `servo_sign`, `servo_lo`, `servo_hi`), `src/cbfp_headk.c` (`headk_pitch_deg`).

Seen in the simulator `[verified-live 2026-12-17, n=1]`: head level -> game camera -0.1 deg; head -30 -> -30.1;
head +25 -> 25.1; head +50 -> 40.0 (the limit then); walking 25 m forward and turning right: stays at -0.1, no
wobble. Pad test 24/24; a planted wrong sign fails 4 checks (`-DPLANT_SERVO_SIGN`).
In the buggy the same steer ran once (a point 6.2 m away was accepted as Max that time) and levelled the car camera.

## What it does not fix (still open)

- **Turning the head far to the side.** At 60 deg left everything was there (the buggy, the crate wall, the hills);
  at 100 deg right the ground stops at a straight cut and nothing is beyond (`after-head-100-right-still-cut.jpg`).
  The game's camera faces where Max faces, not where the head turns, and sees about 40 deg each side. Two answers:
  the board's "draw wider" row (the game's field of view), or the same steer on the left-right axis (the game's
  camera turns with the head; then Max walks where you look). The second changes how walking feels: Tefa's call.
- The lens flare: looking up at the sun shows a big screen-painted flare and streak (a screen effect, should be off).

## Found on the way

- **The camera's settings block** `[verified-live 2026-12-17, n=1]`: a list of tagged values (tag `00030000` =
  float), rewritten every frame: the tilt in radians twice, 1.0, **51.0 = the game's up-down view angle in degrees**
  (matches the projection's 0.4445 rad half-angle), 3.32 = the camera distance. Writing them does nothing (rewritten
  from a source not found). The tilt also lives in ten other per-frame copies, a direction vector, the camera's
  local orbit matrix (Max's pivot node, then a 4x4 with the orbit offset about (2.9, 1.5, 0.8) m) and an input total;
  none of them is the source either. Memory-scan scripts kept beside the pictures (`memscan.py`, `memdiff.py`,
  `corr.py`: snapshot, narrow by "changed / unchanged", then correlate with the log's chase pitch; doubles with `--f64`).
  The snapshot must include the 2 GB block at `0xbfff7000` (the first version skipped blocks over 256 MB).
- **A debugger kills the game**: x64dbg attached fine, but the first hardware write breakpoint ended the process
  (`STATUS_SINGLE_STEP` unhandled). Do not use hardware breakpoints on Mad Max with x64dbg.
- Lead for the field of view, not followed yet: a Nexus Mods FOV mod (mod 140) is reported to edit the camera
  tuning file `global_cameras.blo` through a `dropzone` folder (the page itself refused automated reading).

## Installed now

`dxgi.dll` `932d0f62f763` (b009), `madmax_vr.ini` back on the Virtual Desktop line (b008's), `madmax_vr_fp.txt`
= `up 1.68`, `level 1`, `hide 0.4` (the steer is on by default). Previous `dxgi.dll` kept as
`dxgi.dll.bak-2026-12-17-b008`.

## Next

1. MM-004 in the headset (when Tefa is back on hands-on): on foot, does the world stay put looking around, up and
   down; does the steer feel invisible; and with the head turned far to one side, what still disappears.
2. Tefa's call: should the game's camera also turn left-right with the head (Max then walks where you look), or keep
   the stick turn and widen the game's view instead ("draw wider")?
