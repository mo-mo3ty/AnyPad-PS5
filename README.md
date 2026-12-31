# AnyPad PS5 (`v3.0.2` — Game Rumble + USB-Only + Reconnect Combo)

A jailbroken PS5 resident payload for playing with **DualShock 4, Xbox, GameSir, 8BitDo, Nintendo Switch Pro, and generic USB / 2.4 GHz / Bluetooth controllers** — with a local web control panel accessible from the PS5 browser, PC, or phone.

> **Personally tested on GameSir T4 Cyclone Pro & PS5 FW `14.23` (`0x14230000`)** — should work on all compatible jailbroken firmwares (including `13.60` & `14.xx`).
> **Fork of [`brunocdasilva79-dev/AnyPad-PS5`](https://github.com/brunocdasilva79-dev/AnyPad-PS5) (`v3.0.1`)** adding live in-game vibration/rumble, a zero-interference USB-Only DualSense-safe mode, and a Virtual Pad Reconnect hotkey.

---

## What's New in `v3.0.2`

* **Live In-Game Rumble (Vibration):**
  - Polls `scePadVirtualDeviceGetRemoteSetting` from `libScePad.sprx` every 16 ms and forwards motor intensities (`strong` / `weak`) to connected controllers.
  - Works across **PS4 games** and **PS5 games** that emit standard dual-motor rumble (native PS5 titles that exclusively use DualSense audio-stream Haptics / Adaptive Triggers still play normally without rumble).
  - Supports **DualShock 4** (USB & Bluetooth), **GameSir** (tested with **GameSir T4 Cyclone Pro** 2.4 GHz dongle in XInput mode `3537:1015`), **Xbox One / Series X|S / Elite / 360**, **8BitDo**, **Switch Pro / Joy-Con USB**, **Stadia**, and generic XInput/2.4 GHz pads.
* **Virtual Pad Reconnect Combo (`LB + RB + L3 + R3` held for 1.5 s):**
  - Cleanly removes and re-adds the virtual pad (`vpad_remove` + `vpad_add`) on the PS5.
  - Lets you switch users, hand control back to a DualSense inside PS4 games, or recover after logging out a user **without unplugging your USB dongle**.
* **Two Dedicated Builds:**
  1. **[`AnyPad-PS5-3.0.2-USB-RUMBLE.elf`](release/AnyPad-PS5-3.0.2-USB-RUMBLE.elf)** *(Internal version: `3.0.2-usb-rumble` — Recommended for 2.4 GHz / Wired USB controllers + DualSense)*
     - Does **not** open the PS5's internal Bluetooth chip (`/dev/ugen0.2`).
     - Leaves native PS5 Bluetooth **100% untouched** so 1st, 2nd, 3rd, and 4th **DualSense** controllers connect, disconnect, and reconnect natively with zero `SCE_MBUS_EVENT_BT_REJECT_CONNECTION` errors or Bluetooth stalls.
     - Full USB & 2.4 GHz wireless dongle support + live game rumble + reconnect combo.
  2. **[`AnyPad-PS5-3.0.2-BT-USB-RUMBLE.elf`](release/AnyPad-PS5-3.0.2-BT-USB-RUMBLE.elf)** *(Internal version: `3.0.2-bt-rumble` — Bluetooth + USB + Game Rumble)*
     - Keeps full **Bluetooth** support (automatically prefers an external USB Bluetooth HCI dongle if plugged in, leaving PS5 internal Bluetooth free for DualSense).
     - Live game rumble for **both USB/2.4 GHz and Bluetooth** controllers (including DualShock 4 over Bluetooth) + reconnect combo.

---

## Downloads & Checksums

Grab the latest builds from the **[Releases](https://github.com/mo-mo3ty/AnyPad-PS5/releases)** page or directly from [`release/`](release/):

* [`release/AnyPad-PS5-3.0.2-USB-RUMBLE.elf`](release/AnyPad-PS5-3.0.2-USB-RUMBLE.elf)
* [`release/AnyPad-PS5-3.0.2-BT-USB-RUMBLE.elf`](release/AnyPad-PS5-3.0.2-BT-USB-RUMBLE.elf)
* [`release/SHA256-RUMBLE-MOD.txt`](release/SHA256-RUMBLE-MOD.txt)

---

## How to Use

1. **Stop any older AnyPad instance first:** Open `http://<PS5-IP>:8095/` → **System → Stop AnyPad**.
2. **Send the `.elf` payload** to your PS5 using your payload loader (`elfldr`, ShadowMount+, Payload Manager, etc.).
3. **Open the Web Panel:** Visit `http://<PS5-IP>:8095/` from your phone, PC, or PS5 browser (you can switch the UI language under **System → Language**).
4. **Connect your controller:**
   - **2.4 GHz Dongle / Wired USB** (e.g. GameSir T4 Cyclone Pro in XInput mode, Xbox USB, DualShock 4 USB): Plug it in — it is detected automatically and bound as a virtual DualSense.
   - **Bluetooth** (`BT-USB-RUMBLE` build): Go to **Connect → New controller**, put your controller in pairing mode (e.g., `SHARE + PS` on DualShock 4), and start the scan.
   - *Tip for external Bluetooth dongles:* Plug in a standard USB Bluetooth HCI adapter (e.g., TP-Link UB400/UB500, CSR 4.0) **before** launching `AnyPad-PS5-3.0.2-BT-USB-RUMBLE.elf` — AnyPad automatically uses the external dongle and leaves the PS5's internal Bluetooth 100% free for DualSense controllers.
5. **Switching Users / Reconnecting:**
   - Under **Settings → Who uses new pads**, set **PS5 asks** if you play multiplayer or frequently switch users.
   - Hold **`LB + RB + L3 + R3`** for **1.5 seconds** on your controller anytime you want to disconnect & re-add the virtual pad without unplugging the dongle.
6. **Shutting down cleanly:** Always stop AnyPad (**System → Stop AnyPad**) before turning off or restarting your PS5 (prefer **Turn Off PS5** over Restart on jailbroken consoles).

---

## Web Panel Features

* **Controllers:** Live button/stick visualizer, battery/connection status, virtual `PS` button, and **Test Mode** (test inputs without navigating the PS5 UI; hold `PS` for 2 s to exit).
* **Precision:** Stick deadzone, center, outer range, sensitivity presets, and live raw vs. adjusted output curves, plus manual **Vibration Test** buttons.
* **Settings:** User assignment mode, touchpad emulation, DS4 polling rate (4 ms / 250 Hz), Bluetooth tuning, and DualSense coexistence controls.
* **System:** Language selector (29 languages), diagnostic log viewer (`/api/log`), and **Stop AnyPad** button.

> **Known Issue — Overlay (`AnyPad-Overlay.elf`):**
> * The on-screen controller overlay is **disabled by default** and injects directly into `SceShellUI` via `ptrace` (upstream tested on FW `13.60` only).
> * **On PS5 FW `14.23` (`0x14230000`):** While the hook installs, **`SceShellUI` crashes and restarts ~7 seconds after enabling the overlay** (AnyPad detects the restart and automatically turns the overlay back off). Enabling it on unsupported firmwares also carries a risk of **kernel panic**.
> * **Recommendation:** Leave the overlay **OFF** for maximum stability, and use the live controller visualizer in the Web Panel (`http://<PS5-IP>:8095/`) instead — it never touches `SceShellUI`.

---

## Building from Source

* **Rumble + USB-Only + Reconnect Mod (`v3.0.2`):** Full C source code (`rumble_hook.c`, `rumble_bt_hook.c`), linker script (`rumble.ld`), and Python + Zig build script (`build.py`) are in [`rumble-mod/`](rumble-mod/README.md).
  ```bash
  python3 rumble-mod/build.py
  ```
* **Upstream AnyPad Core & Overlay:** Upstream sources and tests live in [`fonte/`](fonte/) (see `fonte/reproduzir.sh` and `fonte/overlay/build.sh`).

---

## Credits & License

* Upstream `AnyPad-PS5` (`v3` / `v3.0.1`): [`brunocdasilva79-dev/AnyPad-PS5`](https://github.com/brunocdasilva79-dev/AnyPad-PS5)
* Original AnyPad PS5 project: `elmonomalvad0` / `sinfiltros`
* `scePadVirtualDeviceGetRemoteSetting` rumble reference: `AnyPad-PS4` / `octet`
* Overlay base: `ps5-dualsense-overlay` (`erickdavestech`), `SimpleFPS` (`khalifa007`), `Common FPS for PS5` (`porhe911`)
* Licensed under **GPL-3.0** — see [`LICENSE`](LICENSE).
