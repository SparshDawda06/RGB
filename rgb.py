import os
import time

DEVICE = "/dev/hidraw1"

# ==== helper ====
def send(packet):
    with open(DEVICE, "wb") as f:
        f.write(bytes(packet))

# ==== packets (reverse-engineered MSI Mystic Light basic) ====

def set_static(r, g, b):
    # 65-byte HID report
    pkt = [0]*65

    pkt[0] = 0x00          # report id
    pkt[1] = 0xB0          # command
    pkt[2] = 0x01          # set mode
    pkt[3] = 0x01          # static mode

    pkt[4] = r
    pkt[5] = g
    pkt[6] = b

    send(pkt)

def off():
    set_static(0,0,0)

def red():
    set_static(255,0,0)

def blue():
    set_static(0,0,255)

def green():
    set_static(0,255,0)

# ==== run ====
print("Turning RGB off…")
off()
