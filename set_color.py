#!/usr/bin/env python3
"""
Set MSI Mystic Light RGB color on all zones (JRGB1, JRAINBOW1, JRAINBOW2).
Communicates directly with the HID device using hidapi.

Usage:
    sudo .venv/bin/python3 set_color.py              # defaults to red
    sudo .venv/bin/python3 set_color.py FF0000        # hex color
    sudo .venv/bin/python3 set_color.py 00 FF 00      # R G B hex components
    sudo .venv/bin/python3 set_color.py off           # turn off RGB
"""

import sys
import hid

MSI_VID = 0x1462
MSI_PID = 0x7E06
REPORT_ID = 0x52
REPORT_LEN = 185

MSI_MODE_STATIC = 0x01
SPEED_BRIGHT_100 = 0x29  # brightness 100%, speed medium

ZONES = {
    "j_rgb_1":     1,
    "j_rainbow_1": 31,
    "j_rainbow_2": 42,
    "on_board_led": 74,
}


def parse_color(args):
    if len(args) == 3:
        return int(args[0], 16), int(args[1], 16), int(args[2], 16)
    if len(args) == 1:
        h = args[0].lstrip('#')
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0xFF, 0x00, 0x00


def set_zone(state, offset, r, g, b, brightness=SPEED_BRIGHT_100, color_flags=0x80):
    state[offset + 0] = MSI_MODE_STATIC
    state[offset + 1] = r
    state[offset + 2] = g
    state[offset + 3] = b
    state[offset + 4] = brightness
    state[offset + 5] = r
    state[offset + 6] = g
    state[offset + 7] = b
    state[offset + 8] = color_flags
    state[offset + 9] = 0x00


def main():
    off_mode = len(sys.argv) > 1 and sys.argv[1].lower() == "off"

    if off_mode:
        r, g, b = 0, 0, 0
        brightness = 0x00
    else:
        r, g, b = parse_color(sys.argv[1:])
        brightness = SPEED_BRIGHT_100

    dev = hid.device()
    try:
        dev.open(MSI_VID, MSI_PID)
    except OSError:
        print("Error: MSI Mystic Light device not found")
        sys.exit(1)

    state = list(dev.get_feature_report(REPORT_ID, REPORT_LEN))

    set_zone(state, ZONES["j_rgb_1"], r, g, b, brightness)
    set_zone(state, ZONES["j_rainbow_1"], r, g, b, brightness)
    set_zone(state, ZONES["j_rainbow_2"], r, g, b, brightness)
    set_zone(state, ZONES["on_board_led"], r, g, b, brightness, color_flags=0x81)

    # RainbowZoneData has an extra cycle_or_led_num byte after padding
    state[41] = 0x64  # j_rainbow_1 cycle count
    state[52] = 0x64  # j_rainbow_2 cycle count

    state[184] = 0x00  # don't save to flash

    dev.send_feature_report(state)
    dev.close()

    if off_mode:
        print("RGB turned off")
    else:
        print(f"All zones set to #{r:02X}{g:02X}{b:02X}")


if __name__ == "__main__":
    main()
