import os
import sys

# Ensure the current directory is in the path so omni_agent is importable
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

import subprocess

from omni_agent.main import OmniAgent

if __name__ == "__main__":
    # Launch the Digital Eye Overlay (Tkinter + UDP Listener)
    # This replaces the PyQt6 version which was causing crashes on macOS.
    subprocess.Popen([sys.executable, "omni_agent/ui/overlay.py"])

    # Start the Main Agent (Tkinter)
    agent = OmniAgent()
    agent.start_gui()
