import platform
import socket
import subprocess
import time

import pyautogui

from omni_agent.config import SCREEN_HEIGHT, SCREEN_WIDTH
from omni_agent.execution.ui_inspector import UIInspector

# UDP Config for Overlay
UDP_IP = "127.0.0.1"
UDP_PORT = 5005


class ActionEngine:
    def __init__(self):
        # Ensure we are on a valid platform
        if platform.system() != "Darwin":
            print("Warning: unexpected OS. Some actions might fail.")
        self.inspector = UIInspector()

        # App Aliases for robustness
        self.app_aliases = {
            "word": "Microsoft Word",
            "microsoft word": "Microsoft Word",
            "excel": "Microsoft Excel",
            "microsoft excel": "Microsoft Excel",
            "powerpoint": "Microsoft PowerPoint",
            "power point": "Microsoft PowerPoint",
            "ppt": "Microsoft PowerPoint",
            "safari": "Safari",
            "chrome": "Google Chrome",
            "google chrome": "Google Chrome",
            "terminal": "Terminal",
            "notes": "Notes",
        }

        # State tracking
        self.current_app_name = None

    def _send_click_feedback(self, x: int, y: int):
        """Sends a UDP packet to the overlay to draw a halo."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            message = f"CLICK {x} {y}"
            sock.sendto(message.encode("utf-8"), (UDP_IP, UDP_PORT))
        except Exception:
            pass  # Non-critical, ignore errors

    def open_app(self, app_name: str):
        """
        Opens an application by name. Tires aliases if exact match fails.
        """
        print(f"Executing: open_app({app_name})")

        target_name = app_name

        # Check alias
        lower_name = app_name.lower()
        if lower_name in self.app_aliases:
            target_name = self.app_aliases[lower_name]
            print(f"Resolved alias '{app_name}' -> '{target_name}'")

        # Update state
        self.current_app_name = target_name

        try:
            subprocess.run(
                ["open", "-a", target_name], check=True, stderr=subprocess.PIPE
            )
            print(f"Opened '{target_name}' successfully.")
            time.sleep(3)
        except subprocess.CalledProcessError:
            print(f"Failed to open '{target_name}'.")

    def mouse_click(
        self, x: int, y: int, click_type: str = "single", explanation: str = ""
    ):
        """
        Moves the mouse to (x, y) and performs a click.
        """
        print(f"Executing: mouse_click({x}, {y}, {click_type}) - {explanation}")

        # Clamp coordinates to screen bounds (safety)
        # Note: We are using logically forced resolution 1366x768 for the AI,
        # but the actual screen might be different.

        screen_w, screen_h = pyautogui.size()

        # --- Coordinate Mapping Logic (Reverse Letterboxing) ---
        target_w, target_h = SCREEN_WIDTH, SCREEN_HEIGHT

        ratio_src = screen_w / screen_h
        ratio_tgt = target_w / target_h

        if ratio_src > ratio_tgt:
            # Vision Logic: Fitted to Width, Padded Height
            scale = target_w / screen_w
            offset_x = 0
            offset_y = (target_h - int(screen_h * scale)) // 2
        else:
            # Vision Logic: Fitted to Height, Padded Width
            scale = target_h / screen_h
            offset_x = (target_w - int(screen_w * scale)) // 2
            offset_y = 0

        # Adjust for padding
        x_content = x - offset_x
        y_content = y - offset_y

        # Scale back
        # Safety: avoid divide by zero (unlikely)
        if scale == 0:
            scale = 1

        target_real_x = int(x_content / scale)
        target_real_y = int(y_content / scale)

        # Clamp to screen bounds
        target_real_x = max(0, min(screen_w - 1, target_real_x))
        target_real_y = max(0, min(screen_h - 1, target_real_y))

        print(
            f"Mapping ({x},{y}) -> ({target_real_x},{target_real_y}) [Screen: {screen_w}x{screen_h}]"
        )

        # Move to position
        pyautogui.moveTo(target_real_x, target_real_y, duration=0.5)
        # Hover delay
        time.sleep(0.5)

        # Visual Feedback
        self._send_click_feedback(target_real_x, target_real_y)

        if click_type == "double":
            # Manual robust Click + Enter
            pyautogui.click()
            time.sleep(0.5)
            pyautogui.press("enter")
        else:
            pyautogui.click()

    def find_and_click(self, element_name: str, click_type: str = "single"):
        """
        Finds an element by name using Accessiblity API and clicks it.
        Uses `self.current_app_name` to target the inspection.
        """
        print(f"Executing: find_and_click('{element_name}', click_type='{click_type}')")
        print(f"Targeting stored app: {self.current_app_name}")

        element = self.inspector.find_element(
            element_name, target_app_name=self.current_app_name
        )
        if element:
            pos = self.inspector.get_element_position(element)
            if pos is None:
                # Fallback if position is None (e.g. element found but has no frame)
                print(f"Element '{element_name}' found but reported no position.")
                return False

            x, y = pos
            print(f"Found element '{element_name}' at ({x}, {y}). Clicking.")

            # Move and Hover
            pyautogui.moveTo(x, y, duration=0.5)
            # Critical hover delay for UI to register focus
            time.sleep(0.5)

            # Visual Feedback
            self._send_click_feedback(x, y)

            if click_type == "double":
                # User requested Click + Enter fallback
                print(f"Executing Click+Enter (robust double) at ({x}, {y})")
                pyautogui.click(x, y)
                time.sleep(0.5)  # Wait for selection to register
                pyautogui.press("enter")
            elif click_type == "right":
                pyautogui.rightClick(x, y)
            else:
                pyautogui.click(x, y)
            return True
        else:
            print(f"Element '{element_name}' not found via Accessibility.")
            return False

    def _focus_target_app(self):
        """Brings the currently targeted app to the front."""
        if self.current_app_name:
            print(f"Ensuring focus on '{self.current_app_name}'...")
            try:
                # 'open -a' brings the app to front without opening a new instance usually
                subprocess.run(
                    ["open", "-a", self.current_app_name],
                    check=True,
                    stderr=subprocess.PIPE,
                )
                time.sleep(1.0)  # Wait for animation/focus switch
            except subprocess.CalledProcessError:
                print(f"Warning: Could not focus '{self.current_app_name}'")

    def type_text(self, text: str, submit: bool = False):
        """
        Types text at the current cursor position.
        Uses clipboard paste for reliability with non-ASCII characters (e.g. Hebrew).
        """
        print(f"Executing: type_text({text}, submit={submit})")

        # CRITICAL: Ensure target app is focused before pasting!
        self._focus_target_app()

        import pyperclip

        # Copy to clipboard
        pyperclip.copy(text)
        time.sleep(0.3)  # Increased buffer

        # Paste (Cmd+V)
        # We send it blinded, relying on _focus_target_app
        pyautogui.hotkey("command", "v")

        if submit:
            time.sleep(0.5)
            pyautogui.press("enter")

    def keyboard_shortcut(self, shortcut: str):
        """
        Executes a keyboard shortcut.
        e.g., "command+c"
        """
        print(f"Executing: keyboard_shortcut({shortcut})")

        # CRITICAL: Ensure target app is focused!
        self._focus_target_app()

        keys = shortcut.split("+")
        # Map common names if necessary (pyautogui handles 'command', 'ctrl', 'shift' well)
        pyautogui.hotkey(*keys)

    def check_permissions(self):
        """
        Check if we have accessibility permissions by trying to move the mouse slightly.
        """
        try:
            x, y = pyautogui.position()
            pyautogui.move(1, 0)
            pyautogui.move(-1, 0)
            return True
        except Exception:
            return False
