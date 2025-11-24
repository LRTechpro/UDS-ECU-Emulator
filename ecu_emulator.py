#!/usr/bin/env python3
import can
import struct
import random
import time
import sys
sys.stdout.reconfigure(line_buffering=True)

ECU_TX = 0x7E8  # ECU responds here
ECU_RX = 0x7DF  # ECU listens here
SECRET_KEY = 0xA5A5A5A5

seed = None

def calculate_key(seed):
    return seed ^ SECRET_KEY

bus = can.interface.Bus(channel='vcan0', interface='socketcan')

print("\n🚗 ECU Emulator Active")
print(f"Listening on 0x{ECU_RX:X}, Responding on 0x{ECU_TX:X}\n")

while True:
    msg = bus.recv()
    if msg.arbitration_id != ECU_RX:
        continue

    data = msg.data

    sid = data[1]

    # Diagnostic Session Control
    if sid == 0x10:
        print("[ECU] Diagnostic Session Started")
        bus.send(can.Message(arbitration_id=ECU_TX,
                             data=[0x50, data[2], 0, 0, 0, 0, 0, 0]))

    # Security Access Seed Request
    elif sid == 0x27 and data[2] == 0x01:
        seed = random.getrandbits(32)
        print(f"[ECU] → Generated Seed: {seed:08X}")
        resp = [0x67, 0x01] + list(struct.pack(">I", seed))
        bus.send(can.Message(arbitration_id=ECU_TX, data=resp))

    # Security Access Key Response
    elif sid == 0x27 and data[2] == 0x02:
        key = struct.unpack(">I", bytes(data[3:7]))[0]
        print(f"[ECU] Key Received: {key:08X}")

        if key == calculate_key(seed):
            print("🔓 [ECU] Security Unlock SUCCESS!")
            bus.send(can.Message(arbitration_id=ECU_TX,
                                 data=[0x67, 0x02, 0, 0, 0, 0, 0, 0]))
        else:
            print("❌ [ECU] Security Unlock FAILED!")
            bus.send(can.Message(arbitration_id=ECU_TX,
                                 data=[0x7F, 0x27, 0x35]))

    else:
        print(f"[ECU] Unsupported SID {sid:02X}")
        bus.send(can.Message(arbitration_id=ECU_TX,
                             data=[0x7F, sid, 0x11]))
