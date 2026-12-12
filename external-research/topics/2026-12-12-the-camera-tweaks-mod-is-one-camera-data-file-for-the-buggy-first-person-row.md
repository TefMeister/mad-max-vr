# The "FOV And Camera Tweaks" mod is one camera data file: a data route for the buggy's first-person camera

**For:** the board row **"first person in the buggy"**: the chains miss Max while he is seated, so the plan is to find
his seated position or use the game's own cockpit camera (`V`, `vehicle_fp_cam`) there.

## What it is

erico9871's *FOV And Camera Tweaks* (Nexus, Mad Max mod 140, v3.0) was first noted here on 2026-08-25 for its FOV
options and its experimental first-person mode. What its page says about how it is built `[reported, read through a
search summary; Nexus refuses automated fetch]`:

- The whole mod is **one file, `global_cameras.blo`, placed in the `dropzone/global` folder**; uninstalling is deleting
  that file. So the game's camera rigs (field of view, distances, the static car camera, and the experimental
  first-person mode) are **data**, loaded from that file and overridable through the dropzone without any code.
- The first-person mode comes in two forms, body hidden or visible, and does **not** turn Max's body with the camera.

## Why it matters here

- If the camera rigs live in `global_cameras.blo` in the game's own archives, the **cockpit camera's eye position and
  field of view are written down there** `[hypothesis]`. Reading our own copy of the game's file (with the community's
  Mad Max archive tools, credited in the 2026-08-25 asset-modding topic) could give the seated eye's offset from the car
  without chasing Max's bones while he sits.
- A dropzone copy of that file could also nudge the cockpit camera (eye height, field of view) before any code runs,
  a cheap test lever `[hypothesis]`.

## Next step it unlocks

`/pd`, no game: find `global_cameras.blo` in the installed game's archives, see whether the archive tools read it, and
look for an entry that matches the cockpit camera's known 102.43-degree FOV (measured 2026-10-12). If found, its
offsets are the seated eye for the "first person in the buggy" row.

## Sources

- erico9871, *FOV And Camera Tweaks* (Nexus Mods, Mad Max mod 140, v3.0) — https://www.nexusmods.com/madmax/mods/140
