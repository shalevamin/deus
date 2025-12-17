import platform

import mss
import pyautogui

print(f"OS: {platform.system()} {platform.release()}")

# PyAutoGUI Size
pg_width, pg_height = pyautogui.size()
print(f"PyAutoGUI Size (Points/Logical): {pg_width}x{pg_height}")

# MSS Size (Physical Pixels)
with mss.mss() as sct:
    # Monitor 1 is usually primary
    monitor = sct.monitors[1]
    mss_width = monitor["width"]
    mss_height = monitor["height"]
    print(f"MSS Capture Size (Pixels/Physical): {mss_width}x{mss_height}")

    # Check if there are multiple monitors
    print(f"Number of monitors: {len(sct.monitors)}")

# Calculated Scale Factor
scale_x = mss_width / pg_width
scale_y = mss_height / pg_height
print(f"Scale Factor (Physical / Logical): {scale_x:.2f}x{scale_y:.2f}")
print(f"Scale Factor (Physical / Logical): {scale_x:.2f}x{scale_y:.2f}")
