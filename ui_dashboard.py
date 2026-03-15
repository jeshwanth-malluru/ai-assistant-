"""
╔══════════════════════════════════════════════════════════════╗
║         ANU AI ASSISTANT — Futuristic Dashboard UI           ║
║                                                              ║
║   Iron Man / JARVIS–inspired interface built with PyQt5.     ║
║                                                              ║
║   Features:                                                  ║
║     • Dark cyber theme with glowing cyan accents             ║
║     • Animated radar HUD with rotating sweep                 ║
║     • Audio waveform visualization                           ║
║     • Real-time command history log                          ║
║     • System status indicators                               ║
║     • Custom frameless window with drag support              ║
╚══════════════════════════════════════════════════════════════╝
"""

import math
import random
from datetime import datetime

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit, QFrame,
    QRadioButton, QButtonGroup, QApplication, QSizePolicy
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QRectF, QPointF
from PyQt5.QtGui import (
    QPainter, QPen, QColor, QBrush, QFont, QLinearGradient,
    QRadialGradient, QConicalGradient, QTextCursor
)


# ═════════════════════════════════════════════════════════════
#  COLOR PALETTE — Iron Man / JARVIS Inspired
# ═════════════════════════════════════════════════════════════

class Colors:
    """Centralized color definitions for the UI theme."""
    BG_DARK      = "#0a0a0f"
    BG_PANEL     = "#0d1117"
    BG_INPUT     = "#0d1520"
    BG_RADAR     = "#050510"
    BORDER       = "#1a3a4a"
    BORDER_GLOW  = "#00d4ff"
    CYAN         = "#00d4ff"
    CYAN_BRIGHT  = "#00ffff"
    CYAN_DIM     = "#4a6a7a"
    BLUE         = "#0080ff"
    TEXT_PRIMARY  = "#00d4ff"
    TEXT_BODY     = "#c0d0e0"
    TEXT_DIM      = "#4a6a7a"
    GREEN        = "#00ff88"
    ORANGE       = "#ffaa00"
    RED          = "#ff4444"


# ═════════════════════════════════════════════════════════════
#  RADAR HUD WIDGET — Animated Center Display
# ═════════════════════════════════════════════════════════════

class RadarWidget(QWidget):
    """
    The centerpiece of ANU's UI — an animated circular radar display.

    Features:
      • Concentric circles with subtle glow
      • Rotating sweep line with gradient trail
      • Radar blips that light up when sweep passes
      • Crosshair and diagonal guide lines
      • Tick marks around the outer ring
      • Center status text display
      • Pulsing glow effect when active
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(280, 280)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # ── Animation State ─────────────────────────────────
        self.sweep_angle = 0          # Current sweep rotation (degrees)
        self.pulse_value = 0          # Pulse animation counter
        self.pulse_growing = True     # Pulse direction
        self.is_active = False        # Whether ANU is listening
        self.status_text = "INITIALIZING"
        self.blips = []               # Radar blip positions

        self._generate_blips()

        # ── Animation Timer (~30 FPS) ───────────────────────
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._animate)
        self.timer.start(33)

    def _generate_blips(self):
        """Generate random radar blip positions."""
        self.blips = []
        for _ in range(10):
            angle = random.uniform(0, 360)
            distance = random.uniform(0.2, 0.85)
            brightness = random.randint(60, 200)
            self.blips.append((angle, distance, brightness))

    def _animate(self):
        """Update animation state each frame."""
        # ── Rotate Sweep ────────────────────────────────────
        speed = 3 if self.is_active else 0.8
        self.sweep_angle = (self.sweep_angle + speed) % 360

        # ── Pulse Effect ────────────────────────────────────
        if self.pulse_growing:
            self.pulse_value += 2
            if self.pulse_value >= 100:
                self.pulse_growing = False
        else:
            self.pulse_value -= 2
            if self.pulse_value <= 0:
                self.pulse_growing = True

        # ── Occasionally Regenerate Blips ───────────────────
        if random.random() < 0.005:
            self._generate_blips()

        self.update()  # Trigger repaint

    def set_active(self, active):
        """Set whether the radar is in active (listening) mode."""
        self.is_active = active

    def set_status(self, text):
        """Set the center status text."""
        self.status_text = text.upper()

    def paintEvent(self, event):
        """Custom paint — draws the entire radar HUD."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)

        # ── Calculate Dimensions ────────────────────────────
        cx = self.width() / 2
        cy = self.height() / 2
        radius = min(cx, cy) - 20
        center = QPointF(cx, cy)

        # ── Background Glow ─────────────────────────────────
        bg_grad = QRadialGradient(center, radius * 1.2)
        bg_grad.setColorAt(0, QColor(0, 20, 40, 25))
        bg_grad.setColorAt(0.7, QColor(0, 10, 20, 10))
        bg_grad.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setBrush(QBrush(bg_grad))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(center, radius + 15, radius + 15)

        # ── Concentric Circles (5 rings) ────────────────────
        for i in range(1, 6):
            r = radius * i / 5
            alpha = max(15, 55 - i * 8)
            pen = QPen(QColor(0, 212, 255, alpha))
            pen.setWidth(1)
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(center, r, r)

        # ── Crosshair Lines ─────────────────────────────────
        pen = QPen(QColor(0, 212, 255, 25))
        pen.setWidth(1)
        painter.setPen(pen)
        # Horizontal & Vertical
        painter.drawLine(QPointF(cx - radius, cy), QPointF(cx + radius, cy))
        painter.drawLine(QPointF(cx, cy - radius), QPointF(cx, cy + radius))
        # Diagonals
        d = radius * 0.707
        painter.drawLine(QPointF(cx - d, cy - d), QPointF(cx + d, cy + d))
        painter.drawLine(QPointF(cx + d, cy - d), QPointF(cx - d, cy + d))

        # ── Tick Marks Around Outer Ring ────────────────────
        pen = QPen(QColor(0, 212, 255, 40))
        pen.setWidth(1)
        painter.setPen(pen)
        for deg in range(0, 360, 10):
            inner_r = radius - (10 if deg % 30 == 0 else 5)
            x1 = cx + inner_r * math.cos(math.radians(deg))
            y1 = cy - inner_r * math.sin(math.radians(deg))
            x2 = cx + radius * math.cos(math.radians(deg))
            y2 = cy - radius * math.sin(math.radians(deg))
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        # ── Sweep Cone (gradient trail) ─────────────────────
        cone_alpha = 100 if self.is_active else 30
        gradient = QConicalGradient(center, -self.sweep_angle)
        gradient.setColorAt(0.0,  QColor(0, 212, 255, cone_alpha))
        gradient.setColorAt(0.06, QColor(0, 212, 255, int(cone_alpha * 0.5)))
        gradient.setColorAt(0.12, QColor(0, 212, 255, int(cone_alpha * 0.15)))
        gradient.setColorAt(0.2,  QColor(0, 212, 255, 0))
        gradient.setColorAt(1.0,  QColor(0, 212, 255, 0))
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(center, radius - 1, radius - 1)

        # ── Sweep Line ──────────────────────────────────────
        sweep_alpha = 200 if self.is_active else 70
        end_x = cx + radius * math.cos(math.radians(self.sweep_angle))
        end_y = cy - radius * math.sin(math.radians(self.sweep_angle))
        pen = QPen(QColor(0, 212, 255, sweep_alpha))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawLine(center, QPointF(end_x, end_y))

        # ── Radar Blips ─────────────────────────────────────
        for angle, dist, base_alpha in self.blips:
            # Blips glow brighter when the sweep passes over them
            angle_diff = abs(((self.sweep_angle - angle + 180) % 360) - 180)
            glow = max(0.0, 1.0 - angle_diff / 25.0)
            alpha = int(base_alpha * (0.2 + glow * 0.8))

            bx = cx + radius * dist * math.cos(math.radians(angle))
            by = cy - radius * dist * math.sin(math.radians(angle))

            # Blip dot
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(0, 212, 255, alpha))
            painter.drawEllipse(QPointF(bx, by), 3, 3)

            # Glow halo when bright
            if glow > 0.5:
                painter.setBrush(QColor(0, 212, 255, int(alpha * 0.25)))
                painter.drawEllipse(QPointF(bx, by), 7, 7)

        # ── Outer Glowing Ring ──────────────────────────────
        glow_alpha = int(80 + self.pulse_value * 0.6) if self.is_active else 50
        pen = QPen(QColor(0, 212, 255, glow_alpha))
        pen.setWidth(3)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(center, radius, radius)

        # ── Inner Decorative Ring ───────────────────────────
        pen = QPen(QColor(0, 212, 255, 35))
        pen.setWidth(1)
        painter.setPen(pen)
        painter.drawEllipse(center, radius * 0.12, radius * 0.12)

        # ── Center Status Text ──────────────────────────────
        painter.setPen(QColor(0, 212, 255, 230))
        font = QFont("Consolas", 14, QFont.Bold)
        painter.setFont(font)
        text_rect = QRectF(cx - 90, cy - 14, 180, 28)
        painter.drawText(text_rect, Qt.AlignCenter, self.status_text)

        # ── Sub-Status Text ─────────────────────────────────
        painter.setPen(QColor(0, 212, 255, 70))
        font = QFont("Consolas", 7)
        painter.setFont(font)
        sub_rect = QRectF(cx - 70, cy + 16, 140, 14)
        painter.drawText(sub_rect, Qt.AlignCenter, "ANU SYSTEMS v1.0")

        painter.end()


# ═════════════════════════════════════════════════════════════
#  WAVEFORM WIDGET — Audio Visualization
# ═════════════════════════════════════════════════════════════

class WaveformWidget(QWidget):
    """
    Animated audio waveform bar visualization.
    Bars animate when ANU is actively listening.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(45)
        self.setMaximumHeight(55)

        self.num_bars = 50
        self.bars = [0.0] * self.num_bars
        self.target_bars = [0.0] * self.num_bars
        self.is_active = False

        # ── Animation Timer ─────────────────────────────────
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._animate)
        self.timer.start(45)

    def set_active(self, active):
        """Turn waveform animation on/off."""
        self.is_active = active
        if not active:
            self.target_bars = [0.0] * self.num_bars

    def _animate(self):
        """Generate new target bars and smoothly interpolate."""
        if self.is_active:
            # Create a wave-like pattern with randomness
            for i in range(self.num_bars):
                center_factor = 1.0 - abs(i - self.num_bars / 2) / (self.num_bars / 2) * 0.4
                self.target_bars[i] = random.uniform(0.1, 0.9) * center_factor

        # Smooth interpolation toward target
        for i in range(self.num_bars):
            diff = self.target_bars[i] - self.bars[i]
            self.bars[i] += diff * 0.25

        self.update()

    def paintEvent(self, event):
        """Draw the waveform bars."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()
        bar_w = max(2, (w / self.num_bars) - 2)
        spacing = (w - bar_w * self.num_bars) / max(1, self.num_bars + 1)

        for i, value in enumerate(self.bars):
            bar_h = max(2, value * (h - 8))
            x = spacing + i * (bar_w + spacing)
            y = (h - bar_h) / 2

            # Color gradient based on bar height
            intensity = min(255, int(100 + value * 155))
            color = QColor(0, min(212, 80 + intensity), 255, min(255, 80 + intensity))

            painter.setPen(Qt.NoPen)
            painter.setBrush(color)
            painter.drawRoundedRect(QRectF(x, y, bar_w, bar_h), bar_w / 2, bar_w / 2)

        painter.end()


# ═════════════════════════════════════════════════════════════
#  CUSTOM TITLE BAR
# ═════════════════════════════════════════════════════════════

class TitleBar(QWidget):
    """
    Custom frameless title bar with:
      • ANU branding and glow indicator
      • Real-time clock display
      • Minimize / Maximize / Close buttons
      • Drag-to-move window support
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.setFixedHeight(42)
        self._drag_pos = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 12, 0)
        layout.setSpacing(8)

        # ── Glowing Indicator ───────────────────────────────
        indicator = QLabel("◉")
        indicator.setStyleSheet(f"color: {Colors.CYAN}; font-size: 18px;")
        layout.addWidget(indicator)

        # ── Title Text ──────────────────────────────────────
        title = QLabel("ANU AI ASSISTANT")
        title.setStyleSheet(f"""
            color: {Colors.CYAN};
            font-family: 'Consolas';
            font-size: 14px;
            font-weight: bold;
            letter-spacing: 4px;
        """)
        layout.addWidget(title)

        layout.addStretch()

        # ── Clock Display ───────────────────────────────────
        self.clock_label = QLabel()
        self.clock_label.setStyleSheet(f"""
            color: {Colors.CYAN_DIM};
            font-family: 'Consolas';
            font-size: 11px;
        """)
        layout.addWidget(self.clock_label)

        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._update_clock)
        self._clock_timer.start(1000)
        self._update_clock()

        layout.addSpacing(25)

        # ── Window Control Buttons ──────────────────────────
        btn_data = [
            ("─", Colors.ORANGE, self._minimize),
            ("□", Colors.GREEN,  self._maximize),
            ("✕", Colors.RED,    self._close),
        ]
        for text, color, callback in btn_data:
            btn = QPushButton(text)
            btn.setFixedSize(32, 26)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: {color};
                    border: 1px solid {color}40;
                    border-radius: 4px;
                    font-size: 13px;
                    font-family: 'Consolas';
                }}
                QPushButton:hover {{
                    background: {color}25;
                    border-color: {color};
                }}
            """)
            btn.clicked.connect(callback)
            layout.addWidget(btn)

        self.setStyleSheet(f"""
            background: {Colors.BG_PANEL};
            border-bottom: 1px solid {Colors.BORDER};
        """)

    def _update_clock(self):
        self.clock_label.setText(
            datetime.now().strftime("%H:%M:%S  │  %b %d, %Y")
        )

    def _minimize(self):
        self.parent_window.showMinimized()

    def _maximize(self):
        if self.parent_window.isMaximized():
            self.parent_window.showNormal()
        else:
            self.parent_window.showMaximized()

    def _close(self):
        self.parent_window.close()

    # ── Window Dragging ─────────────────────────────────────
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.parent_window.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self._drag_pos and event.buttons() == Qt.LeftButton:
            self.parent_window.move(event.globalPos() - self._drag_pos)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None


# ═════════════════════════════════════════════════════════════
#  GLOW BUTTON — Custom Styled Button
# ═════════════════════════════════════════════════════════════

class GlowButton(QPushButton):
    """Styled button with a glowing border effect."""

    def __init__(self, text, color=Colors.CYAN, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"""
            QPushButton {{
                background: {color}10;
                color: {color};
                border: 1px solid {color}50;
                border-radius: 6px;
                padding: 8px 16px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
                letter-spacing: 1px;
            }}
            QPushButton:hover {{
                background: {color}25;
                border-color: {color};
            }}
            QPushButton:pressed {{
                background: {color}40;
            }}
            QPushButton:checked {{
                background: {color}35;
                border-color: {color};
            }}
        """)


# ═════════════════════════════════════════════════════════════
#  MAIN DASHBOARD WINDOW
# ═════════════════════════════════════════════════════════════

class ANUDashboard(QMainWindow):
    """
    Main application window — the Iron Man–style futuristic dashboard.

    Layout:
    ┌──────────────────────────────────────────────────────┐
    │  ◉ ANU AI ASSISTANT              HH:MM:SS  ─ □ ✕   │
    ├────────────┬──────────────────┬──────────────────────┤
    │            │                  │                      │
    │  CONTROLS  │   RADAR / HUD   │   COMMAND HISTORY    │
    │            │                  │                      │
    │  AI Mode   │  [ Animated  ]   │   [HH:MM] YOU: ...   │
    │  ○ Ollama  │  [  Radar   ]   │   [HH:MM] ANU: ...   │
    │  ○ OpenAI  │  [ Display  ]   │                      │
    │            │                  │                      │
    │  Mic [ON]  ├──────────────────┤                      │
    │  Wake [ON] │  ▎█▌▎▌█▎▌▎█▌▎   │                      │
    │            ├──────────────────┤                      │
    │  STATUS    │ Response text... │                      │
    │            ├──────────────────┤                      │
    │            │ [Type command__] │                      │
    ├────────────┴──────────────────┴──────────────────────┤
    │  ANU v1.0 │ Mode: OLLAMA │ Status: Ready            │
    └──────────────────────────────────────────────────────┘
    """

    # ── Signals for communication with controller ───────────
    text_command_sent = pyqtSignal(str)
    mode_changed      = pyqtSignal(str)
    mic_toggled       = pyqtSignal(bool)
    wake_word_toggled = pyqtSignal(bool)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("ANU AI Assistant")
        self.setMinimumSize(1150, 700)
        self.resize(1300, 800)

        # ── Frameless Window ────────────────────────────────
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, False)

        self._build_ui()
        self._apply_global_style()

        # ── Center Window on Screen ─────────────────────────
        screen = QApplication.primaryScreen().geometry()
        self.move(
            (screen.width() - self.width()) // 2,
            (screen.height() - self.height()) // 2
        )

    # ─────────────────────────────────────────────────────────
    #  BUILD UI LAYOUT
    # ─────────────────────────────────────────────────────────

    def _build_ui(self):
        """Assemble all UI components."""
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ── Title Bar ───────────────────────────────────────
        self.title_bar = TitleBar(self)
        main_layout.addWidget(self.title_bar)

        # ── Content Area (3-column layout) ──────────────────
        content = QWidget()
        content_layout = QHBoxLayout(content)
        content_layout.setContentsMargins(8, 8, 8, 8)
        content_layout.setSpacing(8)

        # Left: Controls
        content_layout.addWidget(self._build_left_panel(), 2)

        # Center: Radar + Waveform + Input
        content_layout.addWidget(self._build_center_panel(), 4)

        # Right: Command History
        content_layout.addWidget(self._build_right_panel(), 3)

        main_layout.addWidget(content, 1)

        # ── Bottom Status Bar ───────────────────────────────
        main_layout.addWidget(self._build_status_bar())

    # ─────────────────────────────────────────────────────────
    #  LEFT PANEL — Controls
    # ─────────────────────────────────────────────────────────

    def _build_left_panel(self):
        panel = QFrame()
        panel.setObjectName("sidePanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        # ── AI Engine Section ───────────────────────────────
        layout.addWidget(self._section_header("⚡ AI ENGINE"))

        self.mode_group = QButtonGroup(self)
        modes = [("  Gemini  (Google AI)", 0), ("  Ollama  (Local LLM)", 1)]

        for label_text, mode_id in modes:
            radio = QRadioButton(label_text)
            radio.setObjectName("modeRadio")
            if mode_id == 0:
                radio.setChecked(True)
            self.mode_group.addButton(radio, mode_id)
            layout.addWidget(radio)

        self.mode_group.buttonClicked.connect(self._on_mode_changed)

        # API Key input (visible in Gemini mode for custom key)
        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("Gemini API Key (pre-configured)...")
        self.api_key_input.setEchoMode(QLineEdit.Password)
        self.api_key_input.setObjectName("inputField")
        self.api_key_input.hide()
        layout.addWidget(self.api_key_input)

        layout.addSpacing(5)

        # ── Controls Section ────────────────────────────────
        layout.addWidget(self._section_header("🎛 CONTROLS"))

        self.mic_btn = GlowButton("🎤  MICROPHONE: OFF", Colors.CYAN)
        self.mic_btn.setCheckable(True)
        self.mic_btn.clicked.connect(self._on_mic_toggled)
        layout.addWidget(self.mic_btn)

        self.wake_btn = GlowButton("👂  WAKE WORD: OFF", Colors.GREEN)
        self.wake_btn.setCheckable(True)
        self.wake_btn.setChecked(False)
        self.wake_btn.clicked.connect(self._on_wake_toggled)
        layout.addWidget(self.wake_btn)

        layout.addSpacing(5)

        # ── System Status Section ───────────────────────────
        layout.addWidget(self._section_header("📊 STATUS"))

        self.status_label = QLabel("Initializing...")
        self.status_label.setObjectName("statusText")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        self.mode_indicator = QLabel("Mode: GEMINI")
        self.mode_indicator.setObjectName("infoLabel")
        self.mode_indicator.setStyleSheet(f"color: {Colors.CYAN}; font-family: Consolas; font-size: 10px;")
        layout.addWidget(self.mode_indicator)

        self.mic_status = QLabel("Mic: INACTIVE")
        self.mic_status.setObjectName("infoLabel")
        self.mic_status.setStyleSheet(f"color: {Colors.ORANGE}; font-family: Consolas; font-size: 10px;")
        layout.addWidget(self.mic_status)

        layout.addStretch()

        # ── Version ─────────────────────────────────────────
        ver = QLabel("ANU v1.0.0  •  PyQt5 Dashboard")
        ver.setStyleSheet(f"color: {Colors.TEXT_DIM}; font-family: Consolas; font-size: 8px;")
        layout.addWidget(ver)

        return panel

    # ─────────────────────────────────────────────────────────
    #  CENTER PANEL — Radar + Waveform + Response + Input
    # ─────────────────────────────────────────────────────────

    def _build_center_panel(self):
        panel = QFrame()
        panel.setObjectName("centerPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        # ── Radar Widget ────────────────────────────────────
        self.radar = RadarWidget()
        layout.addWidget(self.radar, 5)

        # ── Waveform Widget ─────────────────────────────────
        self.waveform = WaveformWidget()
        layout.addWidget(self.waveform)

        # ── Response Display ────────────────────────────────
        self.response_label = QLabel("Initializing ANU systems...")
        self.response_label.setObjectName("responseText")
        self.response_label.setWordWrap(True)
        self.response_label.setMinimumHeight(55)
        self.response_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.response_label)

        # ── Text Input Area ─────────────────────────────────
        input_row = QHBoxLayout()

        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("Type a command or question...")
        self.text_input.setObjectName("inputField")
        self.text_input.returnPressed.connect(self._send_text_command)
        input_row.addWidget(self.text_input)

        send_btn = GlowButton("SEND ▶", Colors.CYAN)
        send_btn.setFixedWidth(100)
        send_btn.clicked.connect(self._send_text_command)
        input_row.addWidget(send_btn)

        layout.addLayout(input_row)
        return panel

    # ─────────────────────────────────────────────────────────
    #  RIGHT PANEL — Command History
    # ─────────────────────────────────────────────────────────

    def _build_right_panel(self):
        panel = QFrame()
        panel.setObjectName("sidePanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        layout.addWidget(self._section_header("📜 COMMAND LOG"))

        self.history_display = QTextEdit()
        self.history_display.setReadOnly(True)
        self.history_display.setObjectName("historyDisplay")
        layout.addWidget(self.history_display)

        clear_btn = GlowButton("CLEAR LOG", Colors.RED)
        clear_btn.clicked.connect(lambda: self.history_display.clear())
        layout.addWidget(clear_btn)

        return panel

    # ─────────────────────────────────────────────────────────
    #  BOTTOM STATUS BAR
    # ─────────────────────────────────────────────────────────

    def _build_status_bar(self):
        bar = QFrame()
        bar.setFixedHeight(28)
        bar.setObjectName("bottomBar")

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(15, 0, 15, 0)

        self.bottom_label = QLabel("ANU AI Assistant v1.0  │  Ready")
        self.bottom_label.setObjectName("bottomText")
        layout.addWidget(self.bottom_label)

        layout.addStretch()

        self.conn_label = QLabel("● ONLINE")
        self.conn_label.setStyleSheet(f"color: {Colors.GREEN}; font-family: Consolas; font-size: 10px;")
        layout.addWidget(self.conn_label)

        return bar

    # ─────────────────────────────────────────────────────────
    #  HELPER: Section Header Label
    # ─────────────────────────────────────────────────────────

    def _section_header(self, text):
        label = QLabel(text)
        label.setObjectName("sectionHeader")
        return label

    # ─────────────────────────────────────────────────────────
    #  SLOT METHODS (handle UI events)
    # ─────────────────────────────────────────────────────────

    def _on_mode_changed(self, button):
        mode = "gemini" if self.mode_group.id(button) == 0 else "ollama"
        self.mode_indicator.setText(f"Mode: {mode.upper()}")
        self.api_key_input.setVisible(mode == "gemini")
        self.mode_changed.emit(mode)

    def _on_mic_toggled(self):
        on = self.mic_btn.isChecked()
        self.mic_btn.setText(f"🎤  MICROPHONE: {'ON' if on else 'OFF'}")
        self.mic_status.setText(f"Mic: {'ACTIVE' if on else 'INACTIVE'}")
        self.mic_status.setStyleSheet(
            f"color: {Colors.GREEN if on else Colors.ORANGE}; font-family: Consolas; font-size: 10px;"
        )
        self.mic_toggled.emit(on)

    def _on_wake_toggled(self):
        on = self.wake_btn.isChecked()
        self.wake_btn.setText(f"👂  WAKE WORD: {'ON' if on else 'OFF'}")
        self.wake_word_toggled.emit(on)

    def _send_text_command(self):
        text = self.text_input.text().strip()
        if text:
            self.text_input.clear()
            self.text_command_sent.emit(text)

    # ─────────────────────────────────────────────────────────
    #  PUBLIC API (called by the controller)
    # ─────────────────────────────────────────────────────────

    def set_status(self, text):
        """Update the status label and bottom bar."""
        self.status_label.setText(text)
        self.bottom_label.setText(f"ANU AI Assistant v1.0  │  {text}")

    def set_response(self, text):
        """Update the center response display."""
        self.response_label.setText(text)

    def set_listening(self, is_listening):
        """Toggle radar and waveform active state."""
        self.radar.set_active(is_listening)
        self.waveform.set_active(is_listening)

    def set_radar_status(self, text):
        """Set the radar's center status text."""
        self.radar.set_status(text)

    def add_to_history(self, sender, message):
        """Append a timestamped entry to the command log."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        color_map = {
            "YOU":    Colors.CYAN,
            "ANU":    Colors.GREEN,
            "SYSTEM": Colors.ORANGE,
            "ERROR":  Colors.RED,
        }
        color = color_map.get(sender, Colors.TEXT_BODY)

        html = (
            f'<span style="color:{Colors.TEXT_DIM};">[{timestamp}]</span> '
            f'<span style="color:{color}; font-weight:bold;">{sender}:</span> '
            f'<span style="color:{Colors.TEXT_BODY};">{message}</span><br>'
        )

        self.history_display.moveCursor(QTextCursor.End)
        self.history_display.insertHtml(html)
        self.history_display.moveCursor(QTextCursor.End)

    # ─────────────────────────────────────────────────────────
    #  GLOBAL STYLESHEET
    # ─────────────────────────────────────────────────────────

    def _apply_global_style(self):
        self.setStyleSheet(f"""
            /* ── Window ── */
            QMainWindow {{
                background: {Colors.BG_DARK};
            }}
            QWidget {{
                background: transparent;
                color: {Colors.TEXT_BODY};
            }}

            /* ── Side Panels ── */
            #sidePanel {{
                background: {Colors.BG_PANEL};
                border: 1px solid {Colors.BORDER};
                border-radius: 8px;
            }}

            /* ── Center Panel ── */
            #centerPanel {{
                background: #07070d;
                border: 1px solid {Colors.BORDER};
                border-radius: 8px;
            }}

            /* ── Section Headers ── */
            #sectionHeader {{
                color: {Colors.CYAN};
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
                letter-spacing: 2px;
                padding-bottom: 6px;
                border-bottom: 1px solid {Colors.BORDER};
            }}

            /* ── Radio Buttons ── */
            QRadioButton {{
                color: #8ab4c8;
                font-family: 'Consolas';
                font-size: 11px;
                spacing: 8px;
                padding: 3px;
            }}
            QRadioButton::indicator {{
                width: 14px;
                height: 14px;
                border-radius: 7px;
                border: 2px solid {Colors.CYAN}50;
                background: transparent;
            }}
            QRadioButton::indicator:checked {{
                background: {Colors.CYAN};
                border-color: {Colors.CYAN};
            }}
            QRadioButton:hover {{
                color: {Colors.CYAN_BRIGHT};
            }}

            /* ── Input Fields ── */
            #inputField {{
                background: {Colors.BG_INPUT};
                color: {Colors.CYAN};
                border: 1px solid {Colors.BORDER};
                border-radius: 6px;
                padding: 10px 14px;
                font-family: 'Consolas';
                font-size: 12px;
                selection-background-color: {Colors.CYAN}30;
            }}
            #inputField:focus {{
                border-color: {Colors.CYAN};
            }}

            /* ── Response Display ── */
            #responseText {{
                color: {Colors.GREEN};
                font-family: 'Consolas';
                font-size: 12px;
                padding: 12px 15px;
                background: #080c12;
                border: 1px solid {Colors.BORDER};
                border-radius: 6px;
            }}

            /* ── History Display ── */
            #historyDisplay {{
                background: #06060c;
                border: 1px solid {Colors.BORDER};
                border-radius: 6px;
                padding: 10px;
                font-family: 'Consolas';
                font-size: 11px;
                color: {Colors.TEXT_BODY};
                selection-background-color: {Colors.CYAN}30;
            }}

            /* ── Status Text ── */
            #statusText {{
                color: #8ab4c8;
                font-family: 'Consolas';
                font-size: 11px;
                padding: 6px;
                background: #0a0f1560;
                border-radius: 4px;
            }}

            /* ── Bottom Bar ── */
            #bottomBar {{
                background: {Colors.BG_PANEL};
                border-top: 1px solid {Colors.BORDER};
            }}
            #bottomText {{
                color: {Colors.TEXT_DIM};
                font-family: 'Consolas';
                font-size: 10px;
            }}

            /* ── Scrollbars ── */
            QScrollBar:vertical {{
                background: {Colors.BG_DARK};
                width: 8px;
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical {{
                background: {Colors.BORDER};
                border-radius: 4px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: {Colors.CYAN}50;
            }}
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {{
                height: 0;
            }}
            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {{
                background: none;
            }}
        """)

    # ─────────────────────────────────────────────────────────
    #  KEYBOARD SHORTCUTS
    # ─────────────────────────────────────────────────────────

    def keyPressEvent(self, event):
        """Handle global keyboard shortcuts."""
        if event.key() == Qt.Key_Escape:
            self.showMinimized()
        elif event.modifiers() == Qt.ControlModifier:
            if event.key() == Qt.Key_M:
                self.mic_btn.click()  # Ctrl+M → Toggle mic
            elif event.key() == Qt.Key_Q:
                self.close()          # Ctrl+Q → Quit
        super().keyPressEvent(event)
