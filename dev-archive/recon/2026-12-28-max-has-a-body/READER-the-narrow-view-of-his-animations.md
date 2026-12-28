# Mad Max: the narrow view while he gets out of the car is a camera BLEND, not a clip

From: the background reader, 2026-12-28. Files and the mod's own log only; nothing was launched, no game file was changed.

**Short answer.** No clip and no single "50" setting was found behind it. While the game glides from one camera to another
it shows **180 minus the angle we set**: 130 up and down becomes 50, 129 becomes 51. The game's own angles (51 to 56) are
under 90, where this does not show. So our wide angles cause the narrow view, in every blend.

## What was measured (from the mod's log, the exact lens number `shared_w`)

- [measured] Settled: car 130.06 degrees up and down, on foot 129.06. During a blend: 50.005 and 51.009.
- [measured] Getting out, 24 samples over 15 exits: exactly 50.005 for about the first 1.35 s, then a smooth rise to 51.000 at
  the end (3.08 to 3.23 s, mostly 3.17). It starts at the car's angle folded (130 -> 50) and ends at the foot angle folded
  (129 -> 51).
- [measured] The same log holds older runs with the game's own angles. There getting out read 56.03 first (the car's own
  56), then 54.9 / 53.0 / 51.2, then 50.94 on foot (3 exits, one or two samples each). So the first part follows the CAR's angle.
- [measured] 51.0 is not special to getting in: every shotgun raise and lower reads 51.009 for 0.42 to 0.53 s. The camera
  file's blend time there is 0.5 s, and for on foot -> car 1.0 s (seen: 0.98 to 1.01 s).
- [measured] Leaving the binoculars has blend time 0 in the file, and the log shows no narrow moment after them.
- [inferred-static] The fold "180 minus the angle". It fits every sample inside the narrow moments, but only two wide angles (129 and
  130) were ever tried, so it is not proven. Left unexplained: a few samples of 123.6 to 126.5 in the car this morning, over 90 and
  not folded; perhaps the car's own speed lens, not checked. The code that does it was not found: the program's code is scrambled on disk.
- [inferred-static] Getting out is probably two steps (about 1.4 s, then about 1.7 to 1.8 s). Which blend records make them is not
  settled: 1.5 s (car -> CameraExitVehicle), 1.7 s and 1.8 s are all in the file.

## Ruled out

- [measured] No camera clip is named for getting in or out of the car, and Max's own enter/exit clips have no `float_fov` track.
- [measured] The `fov` of the six CameraOnGroundAnimated* cameras (the main session's test with 127).
- [inferred-static] CameraDenyInteraction (50): its own timer ends it after 0.1 s.
- [inferred-static] The jerrycan pair takeout + takeout_exit (0.467 + 2.700 = 3.167 s, both 50.0) fits the time by chance: a constant
  50.0 cannot give the rise to 51.0.
- [inferred-static] `exploration.xvmc` starts its smoothed lens at 50, but it would climb in well under a second.

## Next steps, cheapest first

1. **Prove the fold, one run:** car cameras at 120 instead of 130, get out once. Fold: the first second reads 91.5 degrees
   sideways (60 up and down). Anything else supplying the 50: it stays 79.3.
2. **The fix to try [hypothesis]:** blend time 0 (property `time`) in the blends INTO the cameras we widened. 577 records in the
   installed camera file, same file length. The game ships zeros itself, so the value is legal. Price: the game's camera jumps instead
   of gliding; in first person the eye is not on that camera, but the flat picture will show it, and what the game
   draws or hides may change in one step.
3. **Without touching blends:** a set angle of 96 gives 84 in a blend: 116 degrees sideways (the eye needs 104), but 84 up and
   down where the eye uses 96, and the settled view drops from 150 to 126 sideways, so less room for head turns.

## The clips with an angle of their own

These DO narrow the view by themselves (take-downs, parries, squeezing through, drinking). All in `global_cameras.bl` (package
ef3d7e9b, archives_win64/game1), one package each. They go into the dropzone the way the shake clips do:
`dropzone/animations/cameras/sk999/<name>.ban`, then a restart. That route is proven for the six shake clips only.
Not checked: whether an animation list outside the camera package names the same clips.
Blending in and out of them will still fold while the angle is over 90.

Constant angles, 40 to 65 degrees. Place = byte offset of the angle inside the clip (a little-endian float).

| clip | angle | seconds | places |
| --- | --- | --- | --- |
| sk999_sp_ledge_shimmy | 65.0 | 5.77 | 1332, 1688, 2048 and 9 more |
| mission_specific/3010/sk999_ms_3010_glorrycarry_squeeze_through | 51.0 | 15.53 | 1532, 1900, 2268 and 29 more |
| sk999_brutality_critical_necksnap_back_camera_1 | 51.0 | 3.30 | 1420, 1868, 2316 and 4 more |
| sk999_brutality_critical_necksnap_back_camera_2 | 51.0 | 3.30 | 1420, 1868, 2316 and 4 more |
| sk999_brutality_critical_necksnap_back_camera_3 | 51.0 | 3.30 | 1420, 1868, 2316 and 4 more |
| sk999_brutality_critical_necksnap_back_camera_4 | 51.0 | 3.30 | 1420, 1868, 2316 and 4 more |
| sk999_brutality_critical_necksnap_front_camera_1 | 51.0 | 2.53 | 1468, 1908, 2356 and 3 more |
| sk999_brutality_critical_necksnap_front_camera_2 | 51.0 | 2.53 | 1468, 1916, 2364 and 3 more |
| sk999_brutality_critical_necksnap_front_camera_3 | 51.0 | 2.53 | 1468, 1916, 2364 and 3 more |
| sk999_brutality_critical_necksnap_front_camera_4 | 51.0 | 2.53 | 1468, 1916, 2364 and 3 more |
| sk999_brutality_knife_backleft_camera | 51.0 | 2.40 | 1532, 2092, 2540 and 2 more |
| sk999_brutality_knife_backright_camera | 51.0 | 2.40 | 1532, 2092, 2324 and 2 more |
| sk999_brutality_knife_frontleft_camera | 51.0 | 2.40 | 1532, 2084, 2540 and 2 more |
| sk999_brutality_knife_frontright_camera | 51.0 | 2.40 | 1532, 2092, 2652 and 2 more |
| sk999_combat_perfect_parry_armbreak_knee_front_left | 51.0 | 3.13 | 1532, 2092, 2652 and 4 more |
| sk999_combat_perfect_parry_armbreak_knee_front_right | 51.0 | 3.13 | 1532, 2092, 2652 and 4 more |
| sk999_combat_perfect_parry_armbreak_knee_rear_left | 51.0 | 3.13 | 1532, 2092, 2652 and 4 more |
| sk999_combat_perfect_parry_armbreak_knee_rear_right | 51.0 | 3.13 | 1532, 2092, 2652 and 4 more |
| sk999_combat_perfect_parry_leg_break_front_left | 51.0 | 2.00 | 1388, 1836, 2284 and 1 more |
| sk999_combat_perfect_parry_leg_break_front_right | 51.0 | 2.00 | 1388, 1836, 2284 and 1 more |
| sk999_combat_perfect_parry_leg_break_rear_left | 51.0 | 2.00 | 1388, 1836, 2284 and 1 more |
| sk999_combat_perfect_parry_leg_break_rear_right | 51.0 | 2.00 | 1388, 1836, 2284 and 1 more |
| sk999_mark_scrapbag_end | 51.0 | 1.20 | 1380, 1772, 1844 |
| sk999_mark_scrapbag_into | 51.0 | 0.73 | 1388, 1668 |
| sk999_mark_scrapbag_middle | 51.0 | 1.40 | 1316, 1716, 2076 |
| sk999_special_gutslice_camera_1 | 51.0 | 2.67 | 1420, 1868, 2316 and 3 more |
| sk999_special_gutslice_camera_2 | 51.0 | 2.67 | 1420, 1868, 2316 and 3 more |
| sk999_special_gutslice_camera_3 | 51.0 | 2.67 | 1420, 1868, 2316 and 3 more |
| sk999_special_gutslice_camera_4 | 51.0 | 2.67 | 1420, 1868, 2280 and 3 more |
| sk999_special_kill_topdog_camera_rear | 51.0 | 8.80 | 1516, 1964, 2412 and 15 more |
| sk999_special_shotgun_execution_camera_1 | 51.0 | 1.83 | 1240, 1628, 2012 and 1 more |
| sk999_special_shotgun_execution_camera_2 | 51.0 | 1.83 | 1344, 1744, 2144 and 1 more |
| sk999_special_shotgun_execution_camera_3 | 51.0 | 1.83 | 1344, 1744, 2144 and 1 more |
| sk999_special_shotgun_execution_camera_4 | 51.0 | 1.83 | 1344, 1744, 2144 and 1 more |
| sk999_squeeze_through | 51.0 | 4.43 | 1416, 1820, 2204 and 6 more |
| mission_specific/sk999_ms_1012_watersource_fill_canteen_low_end_rgt | 50.0 | 2.90 | 1532, 2092, 2652 and 3 more |
| mission_specific/sk999_ms_1012_watersource_fill_canteen_low_into_rgt | 50.0 | 2.00 | 1500, 2060, 2620 and 1 more |
| mission_specific/sk999_ms_1012_watersource_fill_canteen_low_loop_rgt | 50.0 | 6.67 | 1536, 2064, 2556 and 11 more |
| sk999_jerrycan_putaway | 50.0 | 1.03 | 1500, 2044, 2204 |
| sk999_jerrycan_putaway_exit | 50.0 | 2.13 | 1532, 2060, 2484 and 2 more |
| sk999_jerrycan_takeout | 50.0 | 0.47 | 1364 |
| sk999_jerrycan_takeout_exit | 50.0 | 2.70 | 1532, 2072, 2636 and 3 more |
| sk999_max_flare_shoot | 50.0 | 4.13 | 1544, 2108, 2612 and 6 more |
| sk999_watersource_fill_canteen_low_end_rgt | 50.0 | 1.67 | 1500, 2060, 2620 and 1 more |
| sk999_watersource_fill_canteen_low_into_rgt | 50.0 | 2.00 | 1500, 2060, 2620 and 1 more |
| sk999_watersource_fill_canteen_low_loop_rgt | 50.0 | 6.67 | 1552, 2080, 2564 and 11 more |
| sk999_camera_depleted_idle | 47.2 | 6.67 | 1424, 1840, 2232 and 11 more |
| sk999_camera_depleted_to_relaxed | 47.2 | 2.37 | 1420, 1868, 2316 and 2 more |
| mission_specific/1012/sk999_ms_1012_grab_wire | 40.0 | 4.33 | 1564, 2124, 2684 and 6 more |
| mission_specific/1021/sk999_ms_1021_grab_harpoon | 40.0 | 4.40 | 1556, 2116, 2684 and 6 more |
| mission_specific/1032/sk999_ms_1032_grab_firing_mechanism | 40.0 | 4.47 | 1564, 2116, 2676 and 6 more |
| mission_specific/1034/sk999_ms_1034_grab_welding_wire | 40.0 | 3.87 | 1532, 2084, 2652 and 5 more |
| mission_specific/2010/sk999_ms_2010_grab_light_bulbs | 40.0 | 4.33 | 1564, 2104, 2668 and 6 more |
| mission_specific/2010/sk999_ms_2010_grab_torch | 40.0 | 6.20 | 1548, 2104, 2640 and 10 more |
| mission_specific/3010/sk999_ms_3010_idle_glorycarry_put_in_passenger | 40.0 | 14.00 | 1448, 1768, 2088 and 25 more |
| sk999_camera_wi_giving_water_to_wanderer_r | 40.0 | 12.93 | 1652, 2164, 2684 and 23 more |
| sk999_camera_wi_giving_water_to_wanderer_r_exit | 40.0 | 1.17 | 1088, 1156, 1236 |
| sk999_camera_wi_giving_water_to_wanderer_r_into | 40.0 | 1.00 | 1464, 2008 |
| sk999_interact_disarm_mine | 40.0 | 8.87 | 1628, 2188, 2748 and 15 more |
| sk999_interact_disarm_mine_upgr | 40.0 | 6.57 | 1596, 2156, 2716 and 11 more |
| sk999_jerrycan_siphon_exit | 40.0 | 4.83 | 1564, 2124, 2684 and 7 more |
| sk999_jerrycan_siphon_loop | 40.0 | 6.00 | 1564, 2116, 2668 and 9 more |
| sk999_jerrycan_siphon_start | 40.0 | 6.67 | 1596, 2156, 2716 and 11 more |
| sk999_jimmy_bunker_lft | 40.0 | 5.00 | 1564, 2124, 2684 and 7 more |
| sk999_jimmy_bunker_rgt | 40.0 | 5.00 | 1564, 2124, 2684 and 7 more |
| sk999_shotgun_smash_bunker_lft | 40.0 | 4.03 | 1564, 2124, 2684 and 6 more |
| sk999_shotgun_smash_bunker_rgt | 40.0 | 4.03 | 1564, 2124, 2684 and 6 more |
| sk999_watersource_fill_canteen_tap_end_rgt | 40.0 | 2.00 | 1500, 2060, 2620 and 1 more |
| sk999_watersource_fill_canteen_tap_into_rgt | 40.0 | 3.00 | 1532, 2092, 2652 and 3 more |
| sk999_watersource_fill_canteen_tap_loop_rgt | 40.0 | 3.23 | 1532, 2072, 2636 and 4 more |

In the same package, but not for this edit: real zooms (curve), close-ups under 40, additive clips (0), and the six shakes (already wide).

| clip | angle(s), first few | seconds |
| --- | --- | --- |
| sk999_bunker_escape_small | 32 | 6.03 |
| sk999_camera_wi_interact_eat_maggots | curve, 40 | 5.53 |
| sk999_cmbt_shake_critical | 51 | 1.00 |
| sk999_cmbt_shake_heavy | 51 | 0.47 |
| sk999_cmbt_shake_hit_on_max | 51 | 0.17 |
| sk999_cmbt_shake_idle | 51 | 0.03 |
| sk999_cmbt_shake_light | 51 | 0.17 |
| sk999_cmbt_shake_medium | 51 | 0.33 |
| sk999_fill_generator_end | 51 (not in the float_fov slot) | 3.57 |
| sk999_fill_generator_middle | 51 (not in the float_fov slot) | 2.47 |
| sk999_fill_generator_start | 51 (not in the float_fov slot) | 1.77 |
| sk999_interact_eat_canned_food | 35 | 8.43 |
| sk999_interact_eat_critter | curve, 32.2, 32.2, 40 | 9.33 |
| sk999_jerrycan_pour_end | 32 | 3.50 |
| sk999_jerrycan_pour_loop | 32 | 5.47 |
| sk999_jerrycan_pour_start | 32 | 4.13 |
| sk999_special_kill_topdog_camera_front | curve, 43.7, 51 | 6.33 |
| sk999_upgrade_idle_add | 0 | 6.67 |
| sk999_upgrade_idle_chassis | 25 | 0.33 |
| sk999_upgrade_idle_chum | 25 | 0.33 |
| sk999_upgrade_idle_engine | 25 | 0.33 |
| sk999_upgrade_idle_flamethrower | 25 | 0.33 |
| sk999_upgrade_idle_harpoon | 25 | 0.33 |
| sk999_upgrade_idle_sniper | 25 | 0.33 |
| sk999_upgrade_idle_wheel | 25 | 0.33 |
| sk999_upgrade_transition_chassis_to_engine | 25 | 1.00 |
| sk999_upgrade_transition_chassis_to_wheel | 25 | 1.00 |
| sk999_upgrade_transition_chum_to_engine | 25 | 1.00 |
| sk999_upgrade_transition_chum_to_sniper | 25 | 1.00 |
| sk999_upgrade_transition_engine_to_chassis | 25 | 1.00 |
| sk999_upgrade_transition_engine_to_chum | 25 | 1.00 |
| sk999_upgrade_transition_flamethrower_to_harpoon | 25 | 1.00 |
| sk999_upgrade_transition_flamethrower_to_wheel | 25 | 1.00 |
| sk999_upgrade_transition_harpoon_to_flamethrower | 25 | 1.00 |
| sk999_upgrade_transition_harpoon_to_sniper | 25 | 1.00 |
| sk999_upgrade_transition_sniper_to_chum | 25 | 1.00 |
| sk999_upgrade_transition_sniper_to_harpoon | 25 | 1.00 |
| sk999_upgrade_transition_wheel_to_chassis | 25 | 1.00 |
| sk999_upgrade_transition_wheel_to_flamethrower | 25 | 1.00 |
| sk999_vantage_point_binoculars_equip | none | 5.53 |

In other packages (missions and places):

| clip | angle(s), first few | package |
| --- | --- | --- |
| mission_specific/1012/sk999_ms_1012_chum_camp_door_closed_idle | 45 | 26e4ff72 |
| mission_specific/1012/sk999_ms_1012_chum_camp_door_open | 45 | 26e4ff72 |
| mission_specific/1012/sk999_ms_1012_chum_camp_door_open_idle | 45 | 26e4ff72 |
| mission_specific/1012/sk999_ms_1012_dog_trapped_in_cage_idle_loop | 45 | 121411ce |
| mission_specific/1012/sk999_ms_1012_dog_trapped_in_cage_idle_variant1 | 45 | 121411ce |
| mission_specific/1012/sk999_ms_1012_dog_trapped_in_cage_idle_variant2 | 45 | 121411ce |
| sk999_handheld_shake_loop_add | 0 | 040b62bc, 06cbd8f8 and 77 more |

Eight more loose clips without a known name (archives_win64/game4) are all constant 51.0. For climbing there is only
sk999_sp_ledge_shimmy (65).

## A correction to my earlier notes

[measured] My old archive reader skipped archives that hold very big files. The "whole game" scan behind the note on Max fading near
the camera covered 40,724 of 47,603 files. The live test of that fix held, so nothing there changes.
