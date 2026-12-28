# Culling by direction: where to look, what to change, and what static reading could not give

**From:** the background reader of the 2026-12-28 live session. **For:** the modding session.
**Files read:** `MadMax.exe` (sha256 starting `cd719a721db92575`) and the game's helper DLLs. The game was not touched.
Addresses are offsets from the module base, always `0x140000000` (no address randomising) `[measured]`.

## 1. The answer in short

- **I did not find the plane builder or the culling test themselves, and I have no byte pattern for either.** The
  game's code is stored scrambled in the exe and only becomes readable while the game runs. I did not try to undo that.
- **Best starting point, certain by name:** `CInCameraFrustum`'s test at **`+1CA89B0`**. It is the game's own "is this
  in the camera's view" check, so its code should show where the main camera keeps its view data.
- **Best candidate for the culling maths, not certain:** twelve vector-only functions at **`+255F0D0` to `+25610E3`**.
- **Best change once the builder is known:** let it run, then replace **five or six** planes for the main camera only.
  Side, top and bottom alone are **not** enough: the near plane also hides everything behind Max.
- **Works without any of this:** turn the game's own camera left-right with the head, as the mod already does up-down
  (section 6). It covers every culling path at once.

## 2. What was checked

- The exe's code (`+1B38010` to about `+328BB00`) is scrambled in the file; constants, class names, method tables and
  the function table (start, end, stack layout) are plain `[measured]`.
- The helper DLLs (`FragmentBundle_F`, `EffectFragments_F`, `GuiFragmentBundle_F`, `GuiXvmFragments_F`,
  `IOFragments_F`) are **ordinary readable code**. They hold the game's worker jobs. By their job names they do AI,
  effects, GUI, skinning and unpacking; **no job is named for culling or visibility** `[measured]`. All five were also
  searched for the usual "which planes failed" instruction (`movmskps`): none has it `[measured]`. So culling is very
  likely inside the exe `[inferred-static]`.

## 3. Separate culling paths

The classes are `[measured]`. That each has its *own* visibility test is `[inferred-static]`, from the names and the
separate managers only.

| path | what the exe shows | covers |
| --- | --- | --- |
| Models | `CModelManager` (`NModelSystem`), and an owner interface for "**BFBC** occluders" | buildings, cars, props, probably characters |
| Occluders | `COccluderHandler`, `COccluderHandlerConditional`, a render stage named `OCCLUDERS` | hides things **behind walls or hills, as seen from the game's camera** |
| Terrain | `CLandscapeManager`, `CTerrainRenderBlock`, low and high mesh patches | the ground, near and far |
| Vegetation | `CForestPatch`, `CVegetationModelPatch`; a debug line counts Trees, TreeModels, TreeBillboards and VisibleModels separately | plants |
| Streaming | `CStreamPatchManager` | what is loaded; probably by distance, not direction `[hypothesis]` |
| Particles | `CParticleCullingVolume`, `particle_clipper` | dust, smoke |

"BFBC" most likely means "brute-force box culling": every model's box tested against the view in one fast sweep. That
reading is mine, not written in the file `[hypothesis]`.

No sign of portal culling was found in the readable names `[measured]`.

**What today's live result fits:** the far ground goes while the car beside Max stays. Large boxes touching or
surrounding the camera pass any view test, so the ground patch under Max and the car survive `[hypothesis]`.

**Occluders are a second, separate problem.** They work from the game camera's *position*, behind Max. From the
first-person eye, something hidden for the chase camera may be in plain sight. Opening the planes will not bring that
back `[hypothesis]`.

## 4. The two places to read, in this order

**A. `CInCameraFrustum`, slot 3: `+1CA89B0` to `+1CA8CCD` (0x31D bytes).** `[measured]`

- The slot is `+1246FC8`; the 8 bytes there must equal `base + 1CA89B0`. That function address occurs **once** in the
  read-only data. This is the substitute for a byte pattern.
- It saves five vector registers, so it does real geometry `[measured]`. It should reveal the pointer to the active
  camera and where the matrix or planes sit inside it `[inferred-static]`.

**B. The candidate block.** `[measured]` for addresses and shape, `[hypothesis]` for the purpose.

| start | end | size | note |
| --- | --- | --- | --- |
| `+255F0D0` | `+255F267` | 0x197 | |
| `+255F270` | `+255F374` | 0x104 | |
| `+255F380` | `+255F4ED` | 0x16D | |
| `+255F4F0` | `+255F675` | 0x185 | |
| `+255F680` | `+255F82C` | 0x1AC | |
| **`+255F840`** | `+255FAE1` | 0x2A1 | near-twin of the next |
| **`+255FAF0`** | `+255FD97` | 0x2A7 | |
| **`+255FDB0`** | `+255FFEC` | 0x23C | near-twin of the next |
| **`+255FFF0`** | `+2560232` | 0x242 | |
| `+2560240` | `+2560534` | 0x2F4 | |
| `+2560550` | `+256082F` | 0x2DF | |
| `+2560F70` | `+25610E3` | 0x173 | |

Why this block:

- The functions save only vector registers and use a tiny stack: pure 4-at-a-time maths, no object handling.
- They sit between `CModelManager` and `CDepthWritePass`. The render-pass classes after them are in alphabetical order
  (Depth, EnvironmentReflection, InlineLight, InlineShadow, ... PostEffect), so the code before them should come from
  files starting with A to D. "Camera" and "Culling" would fit.
- A 4:3 and a 16:9 constant sit together at `+132F0DC` and `+132F0F8`, in the read-only data that by its order belongs
  to this stretch. Each number occurs only once more in the file, in unrelated game code. Screen shapes suggest a camera.
- The bold pairs differ by 6 bytes. Building six planes and normalising them is about that size, and two versions
  would fit two depth conventions or view types.

To confirm the addresses while running: `RtlLookupFunctionEntry(base + start)` must return exactly these ends.

**How to recognise the builder:** it reads four 16-byte rows, turns them, adds and subtracts the last column with the
others, takes square roots, and writes six 16-byte results in a row. **A tester** reads six 16-byte planes, multiplies
and adds against a box or sphere, compares, and returns a small number or a bit mask.

## 5. The planes, and which change to make

Matrices here are row-vector (`clip = pos * M`), depth is reversed, near 0.1, far about 40 km (dossier). With `c0..c3`
the columns of view-times-projection, the inside is where these are positive: left `c3+c0`, right `c3-c0`,
bottom `c3+c1`, top `c3-c1`, near `c3-c2`, far `c2`; divide each by the length of its x, y, z part. The game may store
the opposite sign `[inferred-static]`.

| candidate | verdict |
| --- | --- |
| Replace planes after they are built, main camera only | **Best.** One place, serves every tester that reads those planes, drawing untouched |
| Build them from a much wider matrix | **Not enough.** Any such view stays under 180 degrees, so nothing behind Max can ever pass |
| Make the test say "visible" | **Not advised.** Probably shared with shadow and light cameras, and may be copied into several places |

How to do the first one safely:

- **Open the near plane too.** A point behind Max fails left, right *and* near; only the far plane lets it through.
- **Use real planes, not zeros:** a large upright cube centred on the camera, half-size = the far distance. The six
  normals are +-x, +-y, +-z with `d = R - normal . camera`. All-zero planes could break code that normalises them or
  works out corners from them.
- **Tell cameras apart by the matrix:** the three sun-shadow cameras have no perspective (last column `0,0,0,1`). Local
  light cameras do have perspective, so also require that the matrix equals the main one the mod already tracks.
- **Final form, cheaper than the cube:** planes built from the *head's* direction, about 20 degrees wider than the
  eye's lens. The cube is the test; this is what to ship.

**Which step runs last** `[inferred-static, standard order, not proven for this game]`: camera -> matrix -> **planes
built** -> **model, terrain, plant and particle tests** -> draw lists -> matrix uploaded (where the mod edits today).
The change must land between "built" and "tested". Writing the planes from `Present` would probably be overwritten by
the next build, so hook the *end of the builder*.

**Cost:** at the 129.5 degrees across measured today, the game draws 36% of the full circle. Opening all directions
means roughly **2.8 times** as much world, before occluders `[measured: arithmetic only]`.

**Expect afterwards** `[hypothesis]`: ground and objects at the sides without sun shadows, or with hard shadow edges,
because the shadow maps are still fitted to the chase view. The dark slabs seen on 2026-10-15 may be the same thing.

## 6. The option that needs no game code

The mod already steers the camera's up-down angle to the head through the pad's right stick (MM-004). The same servo on
the left-right axis would turn the game's **real** camera with the head. Models, terrain, plants, occluders, lights and
shadows would then all follow, with no extra drawing cost. The wide view from the data file covers the lag.

The known objection is that Max then walks where you look. The mod also supplies the **left** stick, so it can turn the
walking direction back by the same angle as the camera was turned `[hypothesis, not tried]`. In the car the left stick
steers, so no correction should be needed there. Risks: lock-on fighting and scripted cameras may fight the servo. The
2026-12-17 note leaves this choice to Tefa.

## 7. The live checks

1. **Read only.** Save the bytes of section 4 A and B (about 9 KB) once gameplay runs, then read them as code. This gives
   the byte patterns; use one only if it matches once in `+1B38010`..`+328BB00`.
2. **Find the planes by value.** Stand still, compute the six planes above from the matrix the mod tracks, and search
   memory for those 24 numbers, in both signs, also as "four x, four y, four z, four d". A match shows the layout and
   the owner. Several matches mean several paths.
3. **Prove the hook.** Wrap the builder, log only, and check that it runs before the draw calls and sees the main matrix.
   Then switch in the cube. **Pass:** head 180 degrees round, the far ground and buildings are there, `shared_w` is
   unchanged, the draw count rises by about 2 to 3 times, and the sun shadows in front look the same.
4. **Read partial results as a map:** ground back but buildings not = models use other planes; the reverse = terrain
   does; both back but single objects missing at fixed spots = occluders.

## 8. Not determined

- The plane builder, the tests, their byte patterns, and whether terrain, models and plants share one set of planes.
- Whether the candidate block is culling at all. It could be other camera or geometry maths.
- How to switch the occluders off. `COccluderHandler` slot 1 (`+236AB40`, shared by both handler classes) is a lead only.
- Whether the tests run on other threads, and whether the protection reacts to changed code.
