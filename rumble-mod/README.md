# AnyPad-PS5 `v3.0.2` — Game Rumble + USB-Only + Virtual Pad Reconnect Mod

This directory contains the C source code, linker script, and build script for two enhanced builds of **AnyPad-PS5 v3.0.2** (based on upstream `v3.0.1`):

1. **`release/AnyPad-PS5-3.0.2-USB-RUMBLE.elf`** *(Version: `3.0.2-usb-rumble` — Recommended for 2.4 GHz / Wired USB controllers + DualSense)*
   - **Live Game Rumble (Vibration):** Polls `scePadVirtualDeviceGetRemoteSetting` from `libScePad.sprx` every 16 ms and forwards motor intensities (`strong` / `weak`) to connected USB & 2.4 GHz controllers via `usb_set_rumble()`.
   - **USB-Only Mode (Zero DualSense Interference):** Prevents AnyPad from opening the PS5's internal Bluetooth chip (`/dev/ugen0.2`), leaving the PS5's native Bluetooth 100% free so 1st, 2nd, 3rd, and 4th DualSense controllers connect, disconnect, and reconnect natively with zero `SCE_MBUS_EVENT_BT_REJECT_CONNECTION` or Bluetooth stalls.
   - **Virtual Pad Reconnect Combo (`LB + RB + L3 + R3` held for 1.5 s):** Cleanly calls `vpad_remove` + `vpad_add` so you can re-assign users or recover after a user logout/switch without unplugging your USB dongle.

2. **`release/AnyPad-PS5-3.0.2-BT-USB-RUMBLE.elf`** *(Version: `3.0.2-bt-rumble` — Bluetooth + USB + Game Rumble)*
   - Keeps full **Bluetooth** support (automatically prefers an external USB Bluetooth HCI dongle if plugged in, leaving internal PS5 Bluetooth free for DualSense).
   - **Live Game Rumble** for both **USB / 2.4 GHz** pads (`usb_set_rumble`) and **Bluetooth** pads (`host_set_output`, including DualShock 4 over Bluetooth).
   - Includes the same **`LB + RB + L3 + R3` (1.5 s)** Virtual Pad Reconnect combo.

---

## Supported Controllers & Games

- **Input & Reconnect Combo:** Works across **all PS4 and PS5 games**.
- **Game Rumble:**
  - **PS4 games** (e.g., PES 2019, etc.): Works broadly across games using standard dual-motor rumble.
  - **PS5 games:** Works in games that emit standard rumble via `libScePad`; native PS5 titles that exclusively use DualSense audio-stream Haptic Feedback / Adaptive Triggers will still play normally without rumble.
  - **Supported hardware for rumble:**
    - USB / 2.4 GHz: DualShock 4, GameSir (tested with **GameSir T4 Cyclone Pro** 2.4 GHz dongle in XInput mode `3537:1015`), 8BitDo, Xbox One/Series/Elite (GIP), Xbox 360 wired/wireless receiver, Switch Pro / Joy-Con USB, Stadia, Xbox Original.
    - Bluetooth (`BT-USB-RUMBLE` build): DualShock 4 and other Bluetooth pads supported by `host_set_output`.

---

## How It Works (Technical Summary)

- Upstream `AnyPad-PS5 v3.0.1` has `usb_set_rumble` / `host_set_output` wired only to the web panel's `/api/rumble` test button, never polling game rumble from the PS5.
- Our standalone hook (`rumble_hook.c` / `rumble_bt_hook.c`) is compiled to position-independent x86_64 code placed in the unused zero-padded gap at the end of `LOAD 0` (`0x23300..0x23b00`), preserving all ELF section headers and segments intact.
- It hooks `fx_web_poll`'s `call usb_poll` (`0x158bd`), resolves `scePadVirtualDeviceGetRemoteSetting` via `__dlopen("libScePad.sprx", RTLD_LAZY)` + `__dlsym` (with `RTLD_DEFAULT` fallback), reads `set[3]` (strong) and `set[4]` (weak) for each active virtual pad handle (`fx6_g_slot + slot * 0x68 + 0x08`), and forwards changes (with a 250 ms keep-alive refresh while non-zero).
- In the `USB-ONLY` build, `hci_usb_open`'s call to `fx_bt_open` (`0x11e6f`) is patched to `mov eax, -1; nop`, so `g_host` remains `NULL` while `fx_web_poll` and `usb_poll` continue serving all USB / 2.4 GHz controllers cleanly.

## Building from Source

Place upstream `AnyPad-PS5-3.0.1.elf` in the repository root and run (requires Python 3 and Zig 0.13+):

```bash
python3 rumble-mod/build.py
```

Outputs are written to `release/AnyPad-PS5-3.0.2-USB-RUMBLE.elf` and `release/AnyPad-PS5-3.0.2-BT-USB-RUMBLE.elf`.
