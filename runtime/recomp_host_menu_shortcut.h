#pragma once

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

// Per-menu-shortcut state. Keep one instance for the selected controller/menu pair.
typedef struct RecompHostMenuShortcut {
    uint64_t device_id;   // stable, nonzero identity of the active input device; zero means disconnected
    int button_held;      // last physical state, tracked even while disabled or suppressed
} RecompHostMenuShortcut;

// Clear the edge history. The first sample from a connected device establishes a baseline and never fires.
void recomp_host_menu_shortcut_reset(RecompHostMenuShortcut *shortcut);

// Poll a normalized Home/Guide button state. Returns 1 only on a fresh press edge.
// State is not internally synchronized; serialize calls for each instance (DKB uses its input lock).
//
// button_down is the raw physical state and must be supplied on every poll, including while the shortcut is disabled
// or suppressed. enabled controls whether a new press can request the host menu; suppressed prevents a request while
// the host should ignore controller shortcuts (for example, while the game window is in the background). The physical
// state is still tracked in both cases, so enabling the shortcut or returning to the window while the button remains
// held cannot create a delayed, synthetic press.
//
// device_id must be stable for one device connection and unique among concurrently connected devices. Use zero when
// no active device is selected. A device change seeds the held state without firing, so a button held through device
// selection or reconnection must be released before it can trigger the menu.
int recomp_host_menu_shortcut_poll(RecompHostMenuShortcut *shortcut,
                                   uint64_t device_id,
                                   int button_down,
                                   int enabled,
                                   int suppressed);

#ifdef __cplusplus
}
#endif
