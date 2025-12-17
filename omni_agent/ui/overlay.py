import socket
import sys
import threading
import tkinter as tk

# Configuration
UDP_IP = "127.0.0.1"
UDP_PORT = 5005
EYE_SIZE = 60
HALO_SIZE = 50
HALO_DURATION_MS = 500


class DigitalEye(tk.Tk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.overrideredirect(True)  # Frameless
        self.attributes("-topmost", True)  # Always on top
        self.attributes("-alpha", 0.8)  # Slightly transparent

        # Position: Top Right
        screen_width = self.winfo_screenwidth()
        x_pos = screen_width - EYE_SIZE - 20
        y_pos = 20
        self.geometry(f"{EYE_SIZE}x{EYE_SIZE}+{x_pos}+{y_pos}")

        # Canvas for the "Eye"
        self.canvas = tk.Canvas(
            self, width=EYE_SIZE, height=EYE_SIZE, bg="black", highlightthickness=0
        )
        self.canvas.pack()

        # Draw Eye
        # Outer
        self.canvas.create_oval(
            5, 15, EYE_SIZE - 5, EYE_SIZE - 15, outline="#00FFFF", width=2
        )
        # Pupil (Animated)
        self.pupil = self.canvas.create_oval(
            EYE_SIZE // 2 - 5,
            EYE_SIZE // 2 - 5,
            EYE_SIZE // 2 + 5,
            EYE_SIZE // 2 + 5,
            fill="#00FFFF",
        )

        self.pulsing = False
        self.pulse_step = 0
        self.animate_eye()

        # Start UDP Listener
        self.listener_thread = threading.Thread(target=self.udp_listener, daemon=True)
        self.listener_thread.start()

    def animate_eye(self):
        # Simple subtle breathing animation
        import math

        scale = 1.0 + 0.2 * math.sin(self.pulse_step)
        # Note: canvas scaling is tricky, let's just color cycle or resize pupil
        # Resizing pupil
        r = 5 + 2 * math.sin(self.pulse_step)
        center = EYE_SIZE // 2
        self.canvas.coords(self.pupil, center - r, center - r, center + r, center + r)

        self.pulse_step += 0.1
        self.after(50, self.animate_eye)

    def udp_listener(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind((UDP_IP, UDP_PORT))
        print(f"Overlay listening on {UDP_IP}:{UDP_PORT}")

        while True:
            try:
                data, addr = sock.recvfrom(1024)
                message = data.decode("utf-8")
                command, args = message.split(" ", 1)

                if command == "CLICK":
                    x, y = map(int, args.split())
                    self.show_halo(x, y)
            except Exception as e:
                print(f"UDP Error: {e}")

    def show_halo(self, x, y):
        # Spawn a transient window for the halo
        # We use 'after' to ensure thread safety with Tkinter main loop
        self.after(0, lambda: self._create_halo(x, y))

    def _create_halo(self, x, y):
        halo = tk.Toplevel(self)
        halo.overrideredirect(True)
        halo.attributes("-topmost", True)
        halo.attributes("-alpha", 0.6)

        # Center the halo on click
        hw = HALO_SIZE // 2
        halo.geometry(f"{HALO_SIZE}x{HALO_SIZE}+{x-hw}+{y-hw}")

        # Transparent background trick (Mac specific sometimes needs care)
        # For simplicity, just a blue ring on black/transparent
        # Tkinter transparency is limited. We'll make it blue.

        canvas = tk.Canvas(
            halo, width=HALO_SIZE, height=HALO_SIZE, bg="black", highlightthickness=0
        )
        canvas.pack()

        # The ring
        canvas.create_oval(
            2, 2, HALO_SIZE - 2, HALO_SIZE - 2, outline="#0000FF", width=3
        )

        # Fade out / Destroy
        halo.after(HALO_DURATION_MS, halo.destroy)


if __name__ == "__main__":
    app = DigitalEye()
    try:
        app.mainloop()
    except KeyboardInterrupt:
        sys.exit()
