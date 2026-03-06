#!/usr/bin/env python3
"""Test NXBT connection to Switch. Run with sudo.
Make sure you're on the Change Grip/Order screen first.
"""

import nxbt
import time

nx = nxbt.Nxbt()
controller_idx = nx.create_controller(nxbt.PRO_CONTROLLER)
print(f"Controller created: {controller_idx}")
nx.wait_for_connection(controller_idx)
print("Connected!")
time.sleep(2)
nx.press_buttons(controller_idx, [nxbt.Buttons.A])
print("Pressed A")
time.sleep(1)
print("Test complete")
