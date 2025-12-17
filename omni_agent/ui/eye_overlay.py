import sys

from PyQt6.QtCore import QPoint, Qt, QTimer
from PyQt6.QtGui import QBrush, QColor, QPainter, QPen, QRadialGradient
from PyQt6.QtWidgets import QApplication, QWidget


class DigitalEyeOverlay(QWidget):
    def __init__(self):
        super().__init__()

        # --- definitions to make it non-intrusive ---
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint  # No window frame
            | Qt.WindowType.WindowStaysOnTopHint  # Always on top
            | Qt.WindowType.Tool  # No Taskbar icon
            | Qt.WindowType.WindowTransparentForInput  # <--- The Magic! Mouse passes through
        )
        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )  # Only drawing is visible
        self.setAttribute(
            Qt.WidgetAttribute.WA_ShowWithoutActivating
        )  # Doesn't steal focus

        # Size and Position
        self.resize(120, 120)
        self.center_on_screen_top()

        # Animation variables
        self.angle = 0
        self.pulse = 0
        self.pulse_direction = 1

        # Timer (60 FPS)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._animate)
        self.timer.start(16)

    def center_on_screen_top(self):
        """Places the eye at the top center of the primary screen"""
        screen = QApplication.primaryScreen()
        geo = screen.availableGeometry()
        x = (geo.width() - self.width()) // 2
        y = 50  # Little padding from top
        self.move(x, y)

    def _animate(self):
        # Rotation
        self.angle = (self.angle + 2) % 360

        # Pulse effect
        self.pulse += 0.5 * self.pulse_direction
        if self.pulse >= 10 or self.pulse <= 0:
            self.pulse_direction *= -1

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        cx, cy = w / 2, h / 2

        # 1. Outer Glow
        glow_radius = w / 2 - 5
        glow = QRadialGradient(cx, cy, glow_radius)
        glow.setColorAt(0, QColor(0, 255, 255, 40))  # Center glow
        glow.setColorAt(0.8, QColor(0, 100, 255, 20))  # Fade edges
        glow.setColorAt(1, QColor(0, 0, 0, 0))  # Transparent
        painter.setBrush(QBrush(glow))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(0, 0, w, h)

        # 2. Outer Ring (Rotating)
        painter.save()
        painter.translate(cx, cy)
        painter.rotate(self.angle)  # Clockwise

        pen = QPen(QColor(0, 255, 255, 180))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        # Draw arcs (Tech look)
        r_out = w / 2 - 15
        painter.drawArc(
            int(-r_out), int(-r_out), int(r_out * 2), int(r_out * 2), 0 * 16, 60 * 16
        )
        painter.drawArc(
            int(-r_out), int(-r_out), int(r_out * 2), int(r_out * 2), 120 * 16, 60 * 16
        )
        painter.drawArc(
            int(-r_out), int(-r_out), int(r_out * 2), int(r_out * 2), 240 * 16, 60 * 16
        )
        painter.restore()

        # 3. Inner Ring (Counter-Rotating)
        painter.save()
        painter.translate(cx, cy)
        painter.rotate(-self.angle * 1.5)  # Counter-clockwise faster

        pen.setColor(QColor(0, 150, 255, 200))
        pen.setWidth(3)
        painter.setPen(pen)
        r_in = w / 2 - 25 + (self.pulse / 2)  # Fluctuates with pulse
        painter.drawEllipse(int(-r_in), int(-r_in), int(r_in * 2), int(r_in * 2))

        # Cursor Triangle
        painter.setBrush(QColor(0, 255, 255))
        poly = [
            QPoint(0, int(-r_in + 5)),
            QPoint(-5, int(-r_in + 15)),
            QPoint(5, int(-r_in + 15)),
        ]
        painter.drawPolygon(poly)
        painter.restore()

        # 4. Pupil (Center)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 255, 255, 220))  # Bright white

        # Pupil pulses
        pupil_size = 8 + (self.pulse / 2)
        painter.drawEllipse(QPoint(int(cx), int(cy)), int(pupil_size), int(pupil_size))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    eye = DigitalEyeOverlay()
    eye.show()
    print("Eye Overlay Started. Try clicking 'through' it!")
    sys.exit(app.exec())
    print("Eye Overlay Started. Try clicking 'through' it!")
    sys.exit(app.exec())
