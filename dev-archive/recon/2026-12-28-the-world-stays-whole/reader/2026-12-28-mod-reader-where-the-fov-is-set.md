# Field of view: what static reading adds (short; the question itself was solved by the data route)

**From:** the background reader of the 2026-12-28 live session. The live session found the source the same day: the
`fov` property (vertical degrees) of each `CCameraObject` in `global_cameras.blo`. I stopped there; these are the parts
still useful. Offsets are from the module base, always `0x140000000`. File: `MadMax.exe`, sha256 starting `cd719a721db92575`.

- **The game's code in `MadMax.exe` cannot be read from the file.** It is stored scrambled in `.xpdata` (code from
  `+1B38010` to about `+328BB00`) and unscrambled at start. Plain in the file: constants, class names, method tables,
  function start and end addresses `[measured]`. I did not try to undo the protection. **Correction for dossier
  section 3**, which reads `.xpdata` as embedded game data.
- **The exact lens formula** `[measured: five of five logged values match to five digits]`. The engine uses a fast sine,
  not a true tangent: `y = (4/pi)*x - (4/pi^2)*x*|x|`, `sin(x) = 0.225*(y*|y| - y) + y`, `cos(x) = sin(x + pi/2)`,
  `shared_w = (9/16) / tan(v/2)` with that sine and cosine, `v` = vertical angle, 16:9 window. It gives 51 -> 1.18090,
  56 -> 1.05894, 60 -> 0.97500, 65 -> 0.88340, 70 -> 0.80360, all as logged. Hooking the C runtime's `tanf` would
  therefore not change the lens.
- The shortcut's constants are one 64-byte block at `+1390C80` that occurs once in the file `[measured]`. Code that uses
  it is where angles become matrices; the mod could find that code at run time from this address.
- The 51.0 "settings block" of 2026-12-17 looks like the camera script's own working memory: the exe has a script
  function `SetFovParams` (`+12C44F0`) and a class `CCameraScriptModifier` `[hypothesis]`.
