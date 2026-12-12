# Credits & Attribution

This project is a reverse-engineering and modding effort built on the public
research, tools, and documentation of many people who came before us. None of
this would be possible without their work. We list every source we've drawn
on below — including work that helped only as inspiration — by name or
handle, as accurately as we could verify it.

If we have missed someone, the omission is a mistake, not a slight. Please see
the "Missing from this list?" section at the bottom.

## The game itself

This mod modifies, at runtime, the original **Mad Max** (2015) by
**Avalanche Studios**, published by **WB Games Interactive**. The game, its
engine, and all of its assets are theirs, and the game is the entire reason
this project exists. **No game files, code, or assets are distributed in any
of this project's repositories** — only code, notes, and tools we wrote
ourselves, plus third-party components whose licenses permit redistribution
(noted below).

## Prior art, tools, and research this repo draws on

| Source / Work | Creator(s) | Link |
|---|---|---|
| ScyllaHide (usermode anti-anti-debug x64dbg plugin) — its release history and dormant `master` are what settle this project's 2026-08-25 ABI dead end as stable rather than pending (2026-09-07) | mrexodia, NtQuery and the ScyllaHide contributors | https://github.com/x64dbg/ScyllaHide |
| `x64dbg-automate` — the modern-`pluginit`-ABI plugin whose correct loading is what makes the ScyllaHide ABI conflict concrete (2026-09-07) | dariushoule | https://github.com/dariushoule/x64dbg-automate |
| vorpX Mad Max compatibility reports & profiles | vorpX (Ralf Herrmann) & forum community | https://www.vorpx.com/forums/topic/mad-max/ |
| "How To: Increase FOV in First-Person" Steam guide | Cole Wolfsson | https://steamcommunity.com/sharedfiles/filedetails/?id=917610216 |
| FRAMED screenshot-community game guide for Mad Max (photo/Video Mode, hotkeys, CE-table feature list) | FRAMED. Screenshot Community | https://framedsc.com/GameGuides/MadMax.htm |
| "FOV And Camera Tweaks" mod | Nexus Mods creator | https://www.nexusmods.com/madmax/mods/140 |
| "Field of View (FOV) Changer" mod | Nexus Mods creator | https://www.nexusmods.com/madmax/mods/21 |
| "Adjusted 3rd person camera (far)" / "Camera Options" Workshop mods | Steam Workshop creators | https://steamcommunity.com/sharedfiles/filedetails/?id=818553969 |
| Apex Engine community tooling (apex-tools-launcher, deca, jc-model-renderer, apex_engine_info, Apex Resource Index) | EonZeNx, kk49, aaronkirkham | https://github.com/EonZeNx/apex-tools-launcher |
| Gibbed.MadMax modding toolkit | Gibbed (Rick Hodgin) | https://github.com/gibbed/Gibbed.MadMax |
| Mad Manager | y0xOFF | https://github.com/y0xOFF/Mad-Manager |
| Mad Max 1.03 AOB Cheat Table | FearLess Cheat Engine community | https://fearlessrevolution.com/viewtopic.php?t=15023 |
| Avalanche Engine technical interviews | DSOGaming, Avalanche Studios developers | https://www.dsogaming.com/news/avalanche-details-differences-between-mad-max-just-cause-3-engines/ |
| ReShade Mad Max compatibility notes / "Mad Max Reshade Pro" preset | ReShade community, Nexus Mods creator | https://www.nexusmods.com/madmax/mods/182 |
| Special K (SpecialK) tool documentation | Kaldaien & Special K community | https://wiki.special-k.info/en/SpecialK/Tools |
| MMConsole (command console tool) | Nexus Mods creator | https://www.nexusmods.com/madmax/mods/43 |
| Helix Mod: Mad Max (DX11) stereo-3D fix | Helix Mod community, incl. DarkStarSword | https://helixmod.blogspot.com/2015/10/mad-max-dx11.html |
| 3d_fixes / 3d-fixes repositories (public mirror of the Mad Max fix) | ThreeDeeJay, DarkStarSword, DHR3D | https://github.com/ThreeDeeJay/3d_fixes |
| Mad Max geo-11/DX11 3D fix (2024, V4) — recorded as prior art and as a per-pass break-list; nothing taken from it | Rubini, building on DHR's 2015 fix | https://helixmod.blogspot.com/2024/02/mad-max-geo11-dx11.html |
| The Helix/3Dmigoto stereoscopic-fix archive (published fix text, read online only) | DarkStarSword and the Helix Mod / 3Dmigoto community | https://github.com/DarkStarSword/3d-fixes |
| Steam community discussion threads on the game's anti-aliasing option (player reports read online; the source for the "no reported temporal pass" note, 2026-09-11) | Steam community posters | https://steamcommunity.com/app/234140/discussions/0/527274088392961906/ |

Development on this project is AI-assisted: much of the research, code, and
documentation was produced with **Claude (Anthropic)** (https://claude.com)
working alongside the project owner.

## Missing from this list?

If you — or someone whose work you know — contributed to, influenced, or
even just inspired anything used in this project and you aren't credited
here, please **open a GitHub issue on this repo** and we'll correct it as
soon as possible. We would much rather over-credit than leave anyone out.

## Respecting creators

This project exists because other people generously shared their
reverse-engineering research, tools, and modding know-how in public — we've
tried to credit every one of them by name or handle above, as accurately as
we could verify. If you are the creator or rightful owner of anything
credited or used here and you'd rather your work not be referenced in this
repo, or you want specific content removed or no longer used by the mod,
please tell us: **open a GitHub issue on this repo**. We'll act on that
request promptly — no argument, no delay — and we'll find another way to get
the job done that doesn't rely on your material. This is your work; we're
just grateful to have learned from it.

## Sources (2026-09-23)

- **phunkaeg**, VR Modding Playbook — https://github.com/phunkaeg/vr-modding-playbook
- **vaas993**, theHunterCotW-VR — https://github.com/vaas993/theHunterCotW-VR

## Sources (2026-12-12)

- **vaas993**, theHunterCotW-VR releases v1.4.0 / v1.4.1 and `docs/THE_FLICKER_POSTMORTEM.md` — https://github.com/vaas993/theHunterCotW-VR
- **erico9871**, "FOV And Camera Tweaks" mod v3.0 (`global_cameras.blo`, first-person mode) — https://www.nexusmods.com/madmax/mods/140
