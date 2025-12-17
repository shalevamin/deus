import threading

import pyautogui

# Global stop event to be shared across threads (GUI and Agent)
stop_event = threading.Event()


class SafetyManager:
    def __init__(self):
        # Enable PyAutoGUI fail-safe (moving mouse to corner throws exception)
        pyautogui.FAILSAFE = True
        # Use the global event
        self._stop_event = stop_event

    def check_failsafe(self):
        """
        Periodically checks or can be called to ensure we are safe to proceed.
        If the stop event is set, raises a StopException.
        """
        if self._stop_event.is_set():
            raise KeyboardInterrupt("Safety Kill Switch Activated.")

    def trigger_stop(self):
        """
        Call this to stop all agent actions immediately.
        """
        self._stop_event.set()

    def reset(self):
        self._stop_event.clear()

    @property
    def is_running(self):
        return not self._stop_event.is_set()
