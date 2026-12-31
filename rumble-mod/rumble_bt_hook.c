#include <stdint.h>
#include <stddef.h>

#define HIDDEN __attribute__((visibility("hidden")))
#define RECONNECT_MASK 0x00000C06u /* L1 | R1 | L3 | R3 */
#define LINK_SIZE      0x18e8
#define LINK_OUT       0xf9c

extern void usb_poll_orig(long now, int allow_scan) HIDDEN;
extern int  usb_set_rumble_orig(int slot, int strong, int weak) HIDDEN;
extern int  fx6_host_set_output(void *h, int slot, const void *out) HIDDEN;
extern uint8_t *fx6_g_host HIDDEN;
extern void fx6_vpad_remove(int slot) HIDDEN;
extern void fx6_vpad_add(int slot, int ds4) HIDDEN;
extern void *fx6_dlopen(const char *path, int mode) HIDDEN;
extern void *fx6_dlsym(void *handle, const char *sym) HIDDEN;
extern void fx6_log_line(const char *fmt, ...) HIDDEN;
extern void *(*const got_memset)(void *, int, size_t) HIDDEN;
extern uint8_t fx6_g_slot[] HIDDEN;

typedef int (*get_remote_fn)(int handle, void *setting);

static void *g_libpad;
static get_remote_fn g_get_remote;
static int g_get_remote_tried;
static uint8_t g_last_s[4];
static uint8_t g_last_w[4];
static long g_last_send[4];
static int g_slot_diag[4];
static int g_remote_logged[4];
static long g_combo_since[4];
static long g_remote_poll_t;

static void send_rumble_any(int slot, int s, int w)
{
    uint8_t out[6], *h;
    int k;

    if (usb_set_rumble_orig(slot, s, w))
        return;
    h = fx6_g_host;
    if (!h)
        return;
    for (k = 0; k < 6; k++)
        out[k] = h[(long)slot * LINK_SIZE + LINK_OUT + k];
    out[0] = (uint8_t)s;
    out[1] = (uint8_t)w;
    fx6_host_set_output(h, slot, out);
}

__attribute__((section(".text.entry")))
void usb_poll_with_rumble(long now, int allow_scan)
{
    int i;

    usb_poll_orig(now, allow_scan);

    if (now - g_remote_poll_t < 16000L && now >= g_remote_poll_t)
        return;
    g_remote_poll_t = now;

    if (!g_get_remote_tried) {
        g_libpad = fx6_dlopen("libScePad.sprx", 1); /* RTLD_LAZY */
        if (g_libpad)
            g_get_remote = (get_remote_fn)fx6_dlsym(g_libpad, "scePadVirtualDeviceGetRemoteSetting");
        if (!g_get_remote)
            g_get_remote = (get_remote_fn)fx6_dlsym((void *)-2, "scePadVirtualDeviceGetRemoteSetting");
        g_get_remote_tried = 1;
    }

    for (i = 0; i < 4; i++) {
        uint8_t set[128];
        int st, vh, r, s, w;
        uint32_t btn;

        st = *(const int *)(fx6_g_slot + i * 0x68);
        if (st != 3) {
            g_last_s[i] = 0;
            g_last_w[i] = 0;
            g_slot_diag[i] = 0;
            g_combo_since[i] = 0;
            continue;
        }

        /* Hold L1 + R1 + L3 + R3 for 1.5s to reconnect virtual pad */
        btn = *(const uint32_t *)(fx6_g_slot + i * 0x68 + 0x18);
        if ((btn & RECONNECT_MASK) == RECONNECT_MASK) {
            if (!g_combo_since[i]) {
                g_combo_since[i] = now;
            } else if (now - g_combo_since[i] >= 1500000L) {
                g_combo_since[i] = 0;
                fx6_log_line("vpad: slot %d manual reconnect (LB+RB+L3+R3)", i);
                fx6_vpad_remove(i);
                fx6_vpad_add(i, 0);
                continue;
            }
        } else {
            g_combo_since[i] = 0;
        }

        if (!g_get_remote) {
            if (!g_slot_diag[i]) {
                g_slot_diag[i] = 1;
                fx6_log_line("rumble: slot %d libScePad=%p getRemote=0", i, g_libpad);
            }
            continue;
        }

        vh = *(const int *)(fx6_g_slot + i * 0x68 + 0x08);
        got_memset(set, 0, sizeof set);
        r = g_get_remote(vh, set);
        if (!g_slot_diag[i]) {
            g_slot_diag[i] = 1;
            fx6_log_line("rumble: slot %d lib=%p fn=%p vh=%#x r=%#x raw=%02x %02x %02x %02x %02x",
                         i, g_libpad, (void *)g_get_remote, vh, r,
                         set[0], set[1], set[2], set[3], set[4]);
        }
        if (r != 0)
            continue;

        s = set[3];
        w = set[4];
        if ((s || w) && !g_remote_logged[i]) {
            g_remote_logged[i] = 1;
            fx6_log_line("rumble: slot %d ACTIVE s=%d w=%d raw=%02x %02x %02x %02x %02x %02x %02x %02x",
                         i, s, w, set[0], set[1], set[2], set[3], set[4], set[5], set[6], set[7]);
        }
        if (s != g_last_s[i] || w != g_last_w[i] || ((s || w) && now - g_last_send[i] >= 250000L)) {
            g_last_s[i] = (uint8_t)s;
            g_last_w[i] = (uint8_t)w;
            g_last_send[i] = now;
            send_rumble_any(i, s, w);
        }
    }
}
