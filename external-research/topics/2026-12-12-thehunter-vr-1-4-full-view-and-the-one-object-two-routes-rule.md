# theHunter VR 1.4 (sibling Avalanche engine): a "full view" switch, and the rule behind every stereo artefact it had

**For:** the two Mad Max rows that are live now: **"graphical glitches everywhere in the headset"** (Tefa 2026-12-05,
to be listed eye by eye first) and **"make the game draw wider by itself"** (the picture covers only part of the
headset's view). Follows the 2026-09-23 topic on the same project, which predates its v1.4 releases.

## What is new since 2026-09-23

vaas993's *theHunterCotW-VR* (native per-eye VR for theHunter: Call of the Wild, Avalanche's Apex lineage, GPL-3.0)
published **v1.4.0 and v1.4.1 on 2026-09-28** `[reported]`:

- **"Full view" (experimental, off by default):** renders a picture wide enough to cover the whole headset view,
  sized from the headset's own angles, with the weapon and the HUD keeping their size. This is the same problem as our
  "draw wider" row, solved on a sibling engine `[reported]`; how it is done is not described in the release text.
- **Full-rate stereo on the game's September 2026 update** first gave a black headset and **reversed depth**; the fix
  waits for each eye's image to be shown and works out which eye each image belongs to, instead of assuming the order
  `[reported]`.
- **Alternate-eye rendering (one eye per frame) shake and flicker** got worse with the in-game panel open; fixed, plus
  "smooth stick turning": the eye not redrawn this frame is turned by the stick turn since it was drawn, the way the
  headset turns it for a head turn `[reported]`.
- Version 1.4.1: the resolution and FOV are written into the exact `settings.json` the game opens, a moment before it
  reads it, instead of guessing which account's copy it uses `[reported]`.

The repository's `docs/THE_FLICKER_POSTMORTEM.md` (scope flicker, fixed 2026-08-08) states the rule that explained
**every** visual artefact that project had, four times over `[reported]`:

> one object reached by two mechanisms, chosen by something unrelated to the object.

Its four cases, in our words: a part moved through its matrix while its stencil mask was not moved; a shift and a scale
applied in opposite orders on two paths; a value taken from "the last shift written", which on deferred contexts could be
the **other eye's**; and two draws of the same disc sent down two routes, one of which could silently fail, so the two
copies parted on some frames. The author's working rules from it: two failed theories means take a frame capture; count
every failure exit, not one; check that the instrument can show "off" before testing "off". The cross-engine library
already carries the rule in general form (`flat-to-vr-cross-engine-research`, `docs/techniques/README.md`, "Two things
that must agree must travel as ONE snapshot"); what is new here is pointing it at this game's open glitch row.

## Why it matters here

- Our Mad Max build reaches the picture by **several routes at once**: the per-object edits chosen by matrix width
  (192/128/96/64 bytes), the shared camera slot, and draw-time edits keyed on pixel shaders (near blur, decals, SSAO)
  `[inferred-static, from the board]`. "Glitches everywhere" with that shape is worth checking first for exactly this
  pattern: one thing, drawn twice or in two parts, with each part edited by a different route or not at all
  `[hypothesis]`. The board's half-done items (the decal box, SSAO edited at draw time, cloud shadows) are such
  candidates.
- The "full view" switch says the wide picture is reachable on this engine family from a mod, not only from the game's
  own FOV slider (which reached only 116.9 degrees on 2026-10-15) `[reported]`.

## Next step it unlocks

1. For the glitch list (simulator, two eyes side by side): for each glitch, note whether the broken thing is drawn by
   more than one of our edit routes; a mismatch between two routes is the first suspect.
2. For "draw wider": read, on GitHub, how the `full_view` switch sizes the picture in the theHunter source (online only,
   in its own viewer; no code copied) and compare with our planned memory write of the game's FOV value.

## Sources

- vaas993, *theHunterCotW-VR*, releases v1.4.0 and v1.4.1 (2026-09-28) —
  https://github.com/vaas993/theHunterCotW-VR/releases
- vaas993, *theHunterCotW-VR*, `docs/THE_FLICKER_POSTMORTEM.md` —
  https://github.com/vaas993/theHunterCotW-VR/blob/main/docs/THE_FLICKER_POSTMORTEM.md
