import base64
import io

import mss
import mss.tools
from PIL import Image

from omni_agent.config import SCREEN_HEIGHT, SCREEN_WIDTH


class ScreenCapture:
    def __init__(self):
        self.sct = mss.mss()

    def capture_screen(self):
        """
        Captures the primary screen, resizes it to the standard resolution
        maintaining aspect ratio (letterboxing), and returns Base64.
        """
        # Capture the first monitor (monitor 1)
        monitor = self.sct.monitors[1]

        # Grab the data
        sct_img = self.sct.grab(monitor)

        # Convert to PIL Image
        img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")

        # Resize with Letterboxing (maintain aspect ratio)
        target_w, target_h = SCREEN_WIDTH, SCREEN_HEIGHT

        # Calculate aspect ratios
        img_w, img_h = img.size
        # scale = min(target_w / img_w, target_h / img_h)
        # new_w = int(img_w * scale)
        # new_h = int(img_h * scale)

        # Use PIL's ImageOps.pad? Or manual to be safe and explicit.
        # Manual approach guarantees we know the logic for Actions reverse-map.

        ratio_src = img_w / img_h
        ratio_tgt = target_w / target_h

        if ratio_src > ratio_tgt:
            # Source is wider than target: Fit to Width, Pad Height (Top/Bottom)
            new_w = target_w
            new_h = int(target_w / ratio_src)
        else:
            # Source is taller than target: Fit to Height, Pad Width (Left/Right)
            new_h = target_h
            new_w = int(target_h * ratio_src)

        img_resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

        # Create black background
        final_img = Image.new("RGB", (target_w, target_h), (0, 0, 0))

        # Paste centered
        paste_x = (target_w - new_w) // 2
        paste_y = (target_h - new_h) // 2

        final_img.paste(img_resized, (paste_x, paste_y))

        # Save to buffer as JPEG
        buffered = io.BytesIO()
        final_img.save(buffered, format="JPEG", quality=85)

        # Encode to Base64
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")

        return img_str

    def check_permissions(self):
        """
        Simple check to see if we can capture screen pixels.
        Returns True if successful, False otherwise.
        """
        try:
            # Try capturing a 1x1 pixel from the top left
            monitor = {"top": 0, "left": 0, "width": 1, "height": 1}
            self.sct.grab(monitor)
            return True
        except mss.ScreenShotError:
            return False
        except Exception:
            return False
