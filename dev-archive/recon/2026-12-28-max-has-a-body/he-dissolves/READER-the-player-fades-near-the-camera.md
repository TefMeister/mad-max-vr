# Why Max fades away when the camera is squeezed, and the switch that stops it

2026-12-28, the reader of the live session (`mod-reader`). Files only; nothing here was tried in the running game.
Speaks to: MM-015 (his own arms), ENGINE-DOSSIER sections on the cameras and on `global_cameras.blo`.

## The answer

It is a setting in the game's camera file, `global_cameras.blo`, the file `wide_cameras.py` already rewrites. Every on-foot
camera has a step of class `CCameraCollisionModifier` with these properties [measured: hashes, values, places]:

| property (name found by hashing likely words) | hash | on foot (18 cameras) | in the car and aiming from it (18) |
| --- | --- | --- | --- |
| `fade_out_player` | 08d1263c | **1** | **0** |
| `fade_out_inner_radius` | fddbe598 | 0.4 | 0.2 |
| `fade_out_outer_radius` | 8d7e0455 | 0.8 | 1.0 |

The file holds only the hashes. The three names each hash to exactly those numbers, sit in one class and fit the values, so
chance is very unlikely [inferred-static]. That the switch at 0 leaves him fully drawn is concluded from the car cameras, which
the game itself ships with 0 [inferred-static]; it needs one live look.

The measured distances (camera to head: 0.54 m gone, 0.93 m fading, 1.19 m there) are the same size as 0.4 and 0.8 but do not match
exactly. From which point of Max the game measures is not known [hypothesis: another point of the body than the head].

## The change

18 values, whole number 1 to 0, in the 347,792-byte file (the newest shipped copy and ours have the same places). Bytes there now:
`01 00 00 00`, each with `3c 26 d1 08` right before it. File offsets [measured]:

    4aa0 CameraOnGroundExploration      6c3c CameraExitVehicle           8d3c OnGroundBrutalityCamera_Light
    e03c CameraWaterSource             10184 CameraOnGroundShotgunAim   120dc OnGroundBrutalityCamera_Medium
    171ec CameraOnGroundOverShoulder   1c6e8 CameraExitVehicle          246b4 CameraOnGroundStronghold
    285bc CameraOnGroundLandmarkVista  2d03c CallSignatureVehicle       33d24 Ledge
    395ac OnGroundExplorationNarrowSpace  46474 CameraOnGroundShotgunFocusAim  483ec OnGroundBrutalityCamera_Heavy
    4ac14 CameraOnGroundCombat         5065c CameraOnGroundZipline      524ac CameraOnGroundCampVista

`wide_cameras.py` with this added gives a file that differs from the installed one in exactly these 18 bytes [measured].

It touches only the player: LOD fading, other people and the car have their own paths. If he still fades with the switch at 0, the next
thing to try is both radii at 0 [hypothesis].

## Not the cause

- **`CFadeComponent` has nothing to do with Max.** All 73 packed files that hold it were opened: 184 of them, 151 on minefield mines
  (`fade_in_time` 3 s), the rest on stronghold projects and their parts (2 s or 0.5 s), none on a character [measured]. Files over 60 MB
  and entries my reader cannot unpack were not searched.
- `fadeStart` / `fadeEnd` belong to a Havok light (`hkxLight`) [measured, neighbouring names].
- `GatingCalculateCullFade` and `FadeObject` are names in lists of script functions [measured]; no use of `FadeObject` found in the files read.

## Where the code is

Not readable. The class tables are in the clear, but the functions they point to are scrambled in the file on disk (about 7.8 bits per
byte at six addresses tried, among them exe+1e4d790 and exe+1e4abd0) [measured]. That is the game's protection and I leave it alone, so
there is no compare address and no code bytes to give.

## Other places the player's opacity is set

The camera scripts write `PlayerOpacity` (0 to 1) into the camera's result; `character.SetOpacity(player, value)` is a native function
[measured, scripts]. Four scripts touch it, none in the on-foot collision step:
- `firstperson_fade_player` (one first-person car camera): fades by how far the view is turned sideways, `min_visible_azimuth` 1.15 and
  `max_visible_azimuth` 1.9.
- `fade_out_player_vehicle`: fades the car, and Max too when `fade_player` is 1 (0 in the entry I looked at).
- `weapon_aiming`: follows the car's fade, else 1.
- `set_player_opacity_to_one`: sets 1.

## Watching it live

- **In the picture's own numbers:** pixel constant buffer b1, 672 bytes, `InstanceConsts`: `AlphaFade` is the float at byte 28, `LodFade` at
  byte 16 [measured, shader reflection]. The grain is a fixed screen pattern: a pixel is dropped when `frac(x*0.467944 - y*0.703648)` is below
  `1 - texture alpha * AlphaFade` [measured, `characterskingeneral_fade`]. So 1 = all there. The two fades are separate numbers.
- **The settings in memory:** class table of `CCameraCollisionModifier` at exe+1239238 (type exe+1794020), 36 objects expected. Field offsets
  are not known from the file; the values that tell them apart, on foot / car: radius 0.25 / 0.25, `push_in_length` 0.2 / 0,
  `push_in_start_height` 0.6 / 0, `push_up_inner_radius` 0.5 / 2.0, `push_up_outer_radius` 2.5 / 6.0, and the two fade radii above.
- The way from the player object to his opacity is not known.
- In the live session's own recording (`partfilm`, one squeeze) the eight numbers 0xd00 apart jump from 1.000 to 0.007 in ONE step at the
  moment he goes, never in between [measured, n=2 squeezes]: more likely a result of him not being drawn than the fade itself [hypothesis].
