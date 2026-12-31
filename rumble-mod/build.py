#!/usr/bin/env python3
"""
Builds AnyPad-PS5-3.0.1-USB-RUMBLE.elf and AnyPad-PS5-3.0.1-BT-USB-RUMBLE.elf
from the upstream AnyPad-PS5-3.0.1.elf release binary.

Requirements:
  - Python 3
  - Zig 0.13+ on PATH (or pass ZIG=/path/to/zig)
  - Upstream AnyPad-PS5-3.0.1.elf placed in the repo root (or passed as arg 1)
"""
import os, shutil, struct, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ZIG = os.environ.get("ZIG") or shutil.which("zig") or "zig"
SRC_ELF = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "AnyPad-PS5-3.0.1.elf")
OUT_DIR = os.path.join(ROOT, "release")

def run(cmd):
    r = subprocess.run(cmd, cwd=HERE)
    if r.returncode != 0:
        sys.exit(r.returncode)

def build_variant(c_file, out_name, ver_str, usb_only, extra_defsyms):
    obj = c_file.replace(".c", ".o")
    elf = c_file.replace(".c", ".elf")
    run([
        ZIG, "cc", "-target", "x86_64-linux-musl",
        "-Oz", "-fPIE", "-fvisibility=hidden", "-ffreestanding",
        "-fno-builtin", "-fno-stack-protector", "-fno-asynchronous-unwind-tables",
        "-mno-red-zone", "-fno-jump-tables", "-Wall", "-Wextra",
        "-c", c_file, "-o", obj
    ])
    ld_cmd = [
        ZIG, "ld.lld", "-static", "-T", "rumble.ld", "-e", "usb_poll_with_rumble",
        "-o", elf, obj,
        "--defsym=usb_poll_orig=0x285dbd",
        "--defsym=usb_set_rumble_orig=0x2860f2",
        "--defsym=fx6_vpad_remove=0x15540",
        "--defsym=fx6_vpad_add=0x147a0",
        "--defsym=fx6_dlopen=0x1edb0",
        "--defsym=fx6_dlsym=0x1ef10",
        "--defsym=fx6_log_line=0xf0",
        "--defsym=got_memset=0x2bb50",
        "--defsym=fx6_g_slot=0x98a50",
    ] + [f"--defsym={d}" for d in extra_defsyms]
    run(ld_cmd)

    hook_data = open(os.path.join(HERE, elf), "rb").read()
    e_phoff = struct.unpack_from("<Q", hook_data, 32)[0]
    e_phentsize, e_phnum = struct.unpack_from("<HH", hook_data, 54)
    blob = None
    for i in range(e_phnum):
        p_type, p_flags, p_off, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = struct.unpack_from(
            "<IIQQQQQQ", hook_data, e_phoff + i * e_phentsize
        )
        if p_type == 1 and p_vaddr == 0x23300:
            blob = hook_data[p_off:p_off + p_filesz]
    assert blob is not None and len(blob) < 0x600, "Hook blob missing or too large"

    # Ensure zero .got sections in the standalone hook
    e_shoff = struct.unpack_from("<Q", hook_data, 40)[0]
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", hook_data, 58)
    shs = [struct.unpack_from("<IIQQQQIIQQ", hook_data, e_shoff + i * e_shentsize) for i in range(e_shnum)]
    shstr = shs[e_shstrndx][4]
    for sh in shs:
        nm = hook_data[shstr + sh[0]:hook_data.find(b"\0", shstr + sh[0])].decode()
        assert ".got" not in nm, f"Unexpected GOT section: {nm}"

    img = bytearray(open(SRC_ELF, "rb").read())
    img[0x27300:0x27b00] = b"\x00" * 0x800
    img[0x27300:0x27300 + len(blob)] = blob

    phoff = struct.unpack_from("<Q", img, 32)[0]
    phentsize, phnum = struct.unpack_from("<HH", img, 54)
    for i in range(phnum):
        off = phoff + i * phentsize
        p_type, p_flags, p_off, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = struct.unpack_from(
            "<IIQQQQQQ", img, off
        )
        if p_type == 1 and p_vaddr == 0:
            struct.pack_into("<Q", img, off + 32, 0x23b00)
            struct.pack_into("<Q", img, off + 40, 0x23b00)
            break

    # Retarget call usb_poll at VA 0x158bd -> 0x23300
    call_foff = 0x198bd
    assert img[call_foff] == 0xe8
    old_rel = struct.unpack_from("<i", img, call_foff + 1)[0]
    assert 0x158bd + 5 + old_rel == 0x285dbd
    struct.pack_into("<i", img, call_foff + 1, 0x23300 - (0x158bd + 5))

    if usb_only:
        # Patch call fx_bt_open at VA 0x11e6f -> mov eax, -1; nop (leave PS5 internal BT 100% untouched)
        assert img[0x15e6f:0x15e71] == bytes.fromhex("67e8")
        img[0x15e6f:0x15e75] = bytes.fromhex("b8ffffffff90")

    # Update internal version markers (20-byte slots at 0x337a5 and 0x60b6f)
    ver_bytes = ver_str.encode("ascii")
    assert len(ver_bytes) <= 20
    for pos in (0x337a5, 0x60b6f):
        img[pos:pos + 20] = ver_bytes.ljust(20, b"\x00")

    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = os.path.join(OUT_DIR, out_name)
    open(out_path, "wb").write(img)
    print(f"Built {out_path} (ver={ver_str}, hook={len(blob)} bytes, usb_only={usb_only})")

if __name__ == "__main__":
    if not os.path.exists(SRC_ELF):
        print(f"Missing base ELF: {SRC_ELF}", file=sys.stderr)
        sys.exit(1)
    build_variant("rumble_hook.c", "AnyPad-PS5-3.0.2-USB-RUMBLE.elf", "3.0.2-usb-rumble", True, [])
    build_variant(
        "rumble_bt_hook.c",
        "AnyPad-PS5-3.0.2-BT-USB-RUMBLE.elf",
        "3.0.2-bt-rumble",
        False,
        ["fx6_host_set_output=0x9290", "fx6_g_host=0x99038"],
    )
