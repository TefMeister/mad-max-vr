# 2026-12-05 late (`/lm`, Build PC, driven by Claude): the Quest controllers as the game's Xbox pad (MM-003)

Tefa: *"for both games, please use the xbox controller layout like you did in the darkness to map motion controller
buttons"*. Built b008 (staging `6f54741`), seen working with the simulator and VR Bench's pretend controllers.

- **The map (The Darkness b009):** sticks to sticks, triggers to triggers, grips to the bumpers, Quest A = A,
  Quest B = X, Quest X = B, Quest Y = Y, stick clicks, the menu button tapped = BACK, held 0.6 s = START.
- **How:** the game imports `XInputGetState` / `XInputSetState` from `XINPUT9_1_0.dll`; both are detoured inside that
  DLL. The controllers are read on the headset thread and published; the pad answer reads the newest state. A real
  pad keeps working beside it. If the headset thread stops publishing for 150 ms everything counts as released (no
  stuck trigger).
- **Seen** `[verified-live 2026-12-05, n=1]`: A at the title (the game switched its prompts to Xbox buttons), A on
  Resume Game, right trigger + left stick drove the car and turned it left, the menu held opened the pause menu,
  Quest X closed it. The game asked the pad ~170 times a second.
- **Offline:** `test/xr/pad_test.c` (in build.sh): 15 checks, a planted B/X swap fails as it must.
- **Also in b008:** the mod's number-pad keys no longer answer to the arrow keys, Home, End, Page Up/Down, Insert
  (Right arrow used to switch the 3D off). Num Lock must be on for them.
- **Not yet:** worn by Tefa; no D-pad in the map; rumble goes nowhere (the pad "accepts" it).
- Closing: a normal window close (WM_CLOSE) quit the game cleanly in a few seconds.
