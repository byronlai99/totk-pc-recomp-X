#include "recomp_host_menu_shortcut.h"

void recomp_host_menu_shortcut_reset(RecompHostMenuShortcut *shortcut) {
    if (shortcut) *shortcut = (RecompHostMenuShortcut){0};
}

int recomp_host_menu_shortcut_poll(RecompHostMenuShortcut *shortcut,
                                   uint64_t device_id,
                                   int button_down,
                                   int enabled,
                                   int suppressed) {
    if (!shortcut) return 0;

    // A missing device cannot have a pressed button. Keep sampling its state regardless of the shortcut policy.
    int down = device_id != 0 && button_down != 0;
    if (shortcut->device_id != device_id) {
        shortcut->device_id = device_id;
        shortcut->button_held = down;
        return 0;
    }

    int pressed = enabled && !suppressed && down && !shortcut->button_held;
    shortcut->button_held = down;
    return pressed;
}
