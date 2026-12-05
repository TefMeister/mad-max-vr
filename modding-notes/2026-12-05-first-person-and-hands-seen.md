# 2026-12-05 (Build PC, driven by Claude, Tefa: "after this please try to do the same with mad max")

*OpenXR Simulator as the headset, VR Bench's layer as the two controllers, the game started directly
(`/windowed /widthW=1280 /heightW=720 /motionblur=0`), Enter, RESUME GAME, R (held 0.3 s) out of the buggy, NUMPAD6
for the 3D. Two launches. Every "seen" is `[verified-live 2026-12-05, n=1]`. Build `First person/v0.1.0-b006`.*

## What the 2026-11-27 build does in the game (first time seen)

- **In the buggy, first person refuses**: the chains give a point 4.7 km away (log: "refused ... 4719.1 m"). Max seated
  is not in the slot the chains read.
- **On foot, the eye sits at Max's head**: "eye at the head from mm_fp_head_world: 3.09 m from the chase camera", level
  horizon. Both launches.
- **Our hands are drawn at the controllers** in both headset eyes, fingers posed. Looking straight ahead they are below
  the picture: the game's picture covers only about 25 deg up and down (projection fov 0.4445 rad), so with the
  controllers 30-40 cm below the eye the hands show only when the head looks down (35 deg here). The "make the game
  draw wider" row matters for this too.
- **Max's own head and shoulders** fill the bottom of the view looking down. `hide 0.4` in `madmax_vr_fp.txt` (read
  live, about once a second) leaves out about 3,100-3,500 draws whose origin is within 0.4 m of the eye: his head and
  shoulders gone, sand clean down to the hands. Nothing else seen missing in that view; not checked near walls or
  other people.

## Fixed today: the hands lay flat

The hand meshes are modelled palm-down (Hard Reset's open question of 2026-11-24), while OpenXR's grip frame has the
palm on X. With straight-ahead controllers the hands lay palms down. `mxr_hands.c` now turns each hand `palm_roll`
degrees (default 90; left +, right -) about its grip's Z before drawing (`[hands] palm_roll=`, 0 = as modelled).
Seen after: palms facing each other, thumbs up; the left controller rolled 45 deg turned only the left hand.
Self-test 286/286 (it does not cover the hands' turn; the check was the picture).

## Installed now

`dxgi.dll` `0e5c92a1ce47`, `madmax_vr.ini` with `[hands] on=1` (the earlier one in `_backup-2026-12-05`),
`madmax_vr_fp.txt` = `up 1.68`, `level 1`, `hide 0.4`, `madmax_vr_sun.txt`, the hand meshes. The proven
`13a39611011e` is in `_backup-2026-12-05`.

## Next

1. Tefa in the headset: eye height, hands (`palm_roll`, `scale`), the hide distance.
2. First person in the buggy (find Max seated, or use the cockpit camera there).
3. Hands only show when looking down: the wider game view (the ⭐⭐ "draw wider" row) brings them in.

## Evening: Tefa in the headset (Quest 3 through Virtual Desktop), and v0.1.0 published

- `madmax_vr.ini` pointed at Virtual Desktop's 64-bit runtime instead of the simulator (saved as b007). The picture
  reached the Quest first time: frames with layers, no open fails.
- Tefa's words, MM-002 `[verified-live 2026-12-05, n=1]` (`[reported]`, Tefa's observation):
  1 eye height "feel ok"; 2 "no body visible"; 3 the hands "are the ones you made for Hard Reset but they do follow
  motion controllers"; 4 "game is smooth, framerate is stable. there is all manner of graphical glitches everywhere
  though, but that is to be expected". And: "this is gonna be difficult i can tell!".
- The controllers were not located at first (located L 0 R 0) until they were woken.
- Published as the first headset build, v0.1.0 (Tefa: "please upload that build as the v0.1 into github, with all
  the usual cautions"): b007's files, the ini without this PC's runtime line (the player's active OpenXR runtime).
- Found while writing the readme: the mod's number-pad keys also answer to the arrow keys, Home, End, Page Up/Down and
  Insert (the Right arrow toggles the 3D). Fine for a development build; the readme warns players.
