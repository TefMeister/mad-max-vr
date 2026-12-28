# Max's bones (MM-015, 2026-12-28)

- `scan.py files.json` lists every packed file of the installed game (6 s); `get.py <regex> <folder>` takes files out (never commit them); `bsk.py <file.bsk>`
  reads a skeleton (Havok 2013.2, 64-bit): names, parents, rest pose, places in metres `[measured]`.
- Max = `animations/skeletons/skel012_biped_reference.bsk`, **171 bones with plain names** (`RightArm` 70, `RightForeArm` 71, `RightHand` 72, `LeftArm` 101,
  `LeftForeArm` 102, `LeftHand` 103, `Neck` 6, `Head` 7, three joints a finger). Y up, he looks along -Z, right is +X. Upper arm 26.9 cm, forearm 25.5 cm.
  Extra spots: knife, shotgun holster, canteen, binoculars. Full list: `max-bones-at-rest.txt`.
- One of the bone tables seen live is 8208 bytes = 171 rows of 48: so a row's number is probably the bone's number `[inferred, to be checked live]`.
- His meshes: `models/a00/character/madmax/` (six jackets, heads, knuckledusters, wristguards, shotguns).
