"""
Brand header + footer (Qt) shared by the GFH and VDS tools.
Developed by www.3SVerse.com

Same layout as the VidaPay tools (vidapay_common/header.py), in this
brand's own colours:

    logo | accent divider | app tile + title / subtitle ........ theme toggle
    footer: copyright on the left, compact action buttons on the right

The header never recolours on theme change. Switch brands with BRAND below;
everything else in this file is identical across the GFH and VDS repos.
"""
import math
import os
import sys

from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import QPainter, QPixmap, QColor, QPen, QPolygonF, QIcon
from PySide6.QtWidgets import QWidget, QLabel, QFrame, QHBoxLayout, QVBoxLayout

_HEADER_MANAGER_QT_VERSION = "2.0.0"

BRAND = "gfh"

_BRANDS = {
    # navy band, accent (divider / focus), text on band, muted text on band
    "gfh": ("#090d26", "#e83030", "#ffffff", "#c7cbe0"),
    "vds": ("#0B0E13", "#2C5FE3", "#F5F7FA", "#b8c0d0"),
}
BRAND_NAVY, BRAND_RED, BRAND_WHITE, BAND_MUTED = _BRANDS[BRAND]

HEADER_HEIGHT = 72
LOGO_HEIGHT = 40
LOGO_MAX_WIDTH = 200
TILE_SIZE = 36
FOOTER_HEIGHT = 38

# VDS band texture: two subtle circles in the header's top-right corner and
# a teal arc in the footer's bottom-left. (fill, cx_rel, cy_rel, r_rel_to_h)
_HEADER_CIRCLES = (("#0E1728", 0.94, 0.10, 1.55), ("#101B30", 0.72, 1.15, 1.00))
_FOOTER_CIRCLES = (("#0B1919", 0.05, 1.75, 1.90), ("#0E1728", 0.38, 2.30, 1.55))


class _BandFrame(QFrame):
    """Brand band. Paints the VDS circle texture when BRAND is "vds"."""

    def __init__(self, name, circles=()):
        super().__init__()
        self.setObjectName(name)
        self._circles = circles if BRAND == "vds" else ()
        # Selector-scoped: a bare "background:" would cascade into tooltips.
        self.setStyleSheet("QFrame#%s { background: %s; }" % (name, BRAND_NAVY))

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self._circles:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        w, h = self.width(), self.height()
        for color, cx, cy, r in self._circles:
            p.setBrush(QColor(color))
            p.drawEllipse(QPointF(w * cx, h * cy), h * r, h * r)
        p.end()


def _on_band(label, css=""):
    label.setObjectName("gfhHeader")
    label.setStyleSheet("background: transparent; " + css)
    return label


class ThemeToggleGlyph(QWidget):
    """Sun (dark active, click for light) / moon (light active, click for
    dark). Focusable: Enter/Space toggles, with a visible focus ring."""

    def __init__(self, theme_manager, on_click, parent=None, size=36):
        super().__init__(parent)
        self.theme_manager = theme_manager
        self.on_click = on_click
        self.setFixedSize(size, size)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setObjectName("gfhHeader")
        self.setAttribute(Qt.WA_TranslucentBackground)
        self._hover = False
        self._sync_labels()

    def _sync_labels(self):
        dark = getattr(self.theme_manager, "current_theme", "dark") == "dark"
        text = "Switch to light theme" if dark else "Switch to dark theme"
        self.setToolTip(text + " (Ctrl+Shift+T)")
        self.setAccessibleName(text)

    def _activate(self):
        if self.on_click:
            self.on_click()
        self._sync_labels()
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._activate()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self._activate()
        else:
            super().keyPressEvent(event)

    def enterEvent(self, event):
        self._hover = True
        self.update()

    def leaveEvent(self, event):
        self._hover = False
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        cx, cy = self.width() / 2.0, self.height() / 2.0
        if self._hover or self.hasFocus():
            p.setPen(QPen(QColor("#7cc4ff"), 2) if self.hasFocus() else Qt.NoPen)
            p.setBrush(QColor(255, 255, 255, 28))
            p.drawEllipse(QRectF(2, 2, self.width() - 4, self.height() - 4))
        color = QColor(BRAND_WHITE)
        if getattr(self.theme_manager, "current_theme", "dark") != "dark":
            R, d = 8.0, 5.5
            half = math.acos(d / (2 * R))
            pts = []
            steps = 36
            sweep = 2 * math.pi - 2 * half
            for i in range(steps + 1):
                a = -half - sweep * i / steps
                pts.append(QPointF(cx + R * math.cos(a), cy + R * math.sin(a)))
            a_end = math.atan2(R * math.sin(half), R * math.cos(half) - d)
            a_start = math.atan2(R * math.sin(-half), R * math.cos(-half) - d)
            for i in range(steps + 1):
                a = a_end + (math.pi - a_end) * i / steps
                pts.append(QPointF(cx + d + R * math.cos(a), cy + R * math.sin(a)))
            for i in range(steps + 1):
                a = -math.pi + (a_start + math.pi) * i / steps
                pts.append(QPointF(cx + d + R * math.cos(a), cy + R * math.sin(a)))
            p.setBrush(color)
            p.setPen(Qt.NoPen)
            p.drawPolygon(QPolygonF(pts))
        else:
            r = 6.0
            p.setPen(QPen(color, 2))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(QRectF(cx - r, cy - r, r * 2, r * 2))
            for i in range(8):
                a = math.radians(i * 45)
                p.drawLine(QPointF(cx + math.cos(a) * (r + 2.5), cy + math.sin(a) * (r + 2.5)),
                           QPointF(cx + math.cos(a) * (r + 6.5), cy + math.sin(a) * (r + 6.5)))
        p.end()


def _app_icon_path():
    """The running app's own .ico: bundled next to the exe (PyInstaller
    _MEIPASS) or next to this module. Prefers the icon named after the exe,
    so repos that ship two apps show the right one."""
    dirs = [getattr(sys, "_MEIPASS", ""), os.path.dirname(os.path.abspath(__file__))]
    exe = os.path.splitext(os.path.basename(sys.argv[0] or ""))[0].lower().replace("_qt", "")
    for d in dirs:
        if not d or not os.path.isdir(d):
            continue
        icos = [f for f in os.listdir(d) if f.lower().endswith(".ico")]
        for f in icos:
            if exe and os.path.splitext(f)[0].lower() == exe:
                return os.path.join(d, f)
        for f in icos:
            if f.lower() in ("gfh_icon.ico", "vds_icon.ico"):
                return os.path.join(d, f)
        if icos:
            return os.path.join(d, sorted(icos)[0])
    return None


def _crisp(pix, w, h, widget):
    try:
        dpr = max(1.0, float(widget.devicePixelRatioF()))
    except Exception:
        dpr = 1.0
    scaled = pix.scaled(int(w * dpr), int(h * dpr), Qt.KeepAspectRatio, Qt.SmoothTransformation)
    scaled.setDevicePixelRatio(dpr)
    return scaled, dpr


class FixedHeaderManagerQt:
    """Brand header + footer. Attach to the window's outer QVBoxLayout."""

    BRAND_NAVY = BRAND_NAVY
    BRAND_RED = BRAND_RED

    def __init__(self, parent_layout, title="App", height=HEADER_HEIGHT, subtitle="", icon_path=None):
        self.title = title
        self.height = min(height, HEADER_HEIGHT)
        self.theme_manager = None
        self.theme_toggle_glyph = None
        self.copyright_label = None
        self.footer_frame = None
        self._footer_actions = None

        self.header_frame = _BandFrame("gfhHeader", _HEADER_CIRCLES)
        self.header_frame.setFixedHeight(self.height)
        outer = QHBoxLayout(self.header_frame)
        outer.setContentsMargins(20, 10, 16, 10)
        outer.setSpacing(14)

        self.left_frame = QFrame()
        _on_band(self.left_frame)
        left = QHBoxLayout(self.left_frame)
        left.setContentsMargins(0, 0, 0, 0)
        left.setSpacing(14)
        self.logo_label = _on_band(QLabel(), "color: %s; font-weight: 700;" % BRAND_RED)
        left.addWidget(self.logo_label, 0, Qt.AlignVCenter)
        self.divider_frame = QFrame()
        self.divider_frame.setObjectName("gfhHeader")
        self.divider_frame.setFixedSize(3, 34)
        self.divider_frame.setStyleSheet("background: %s; border-radius: 1px;" % BRAND_RED)
        left.addWidget(self.divider_frame, 0, Qt.AlignVCenter)
        outer.addWidget(self.left_frame, 0, Qt.AlignVCenter)

        # App tile: the app's own icon, so each tool is told apart at a glance.
        self.app_tile = _on_band(QLabel())
        ico = icon_path or _app_icon_path()
        pix = QIcon(ico).pixmap(256, 256) if ico and os.path.exists(ico) else QPixmap()
        if not pix.isNull():
            scaled, _ = _crisp(pix, TILE_SIZE, TILE_SIZE, self.header_frame)
            self.app_tile.setPixmap(scaled)
            self.app_tile.setFixedSize(TILE_SIZE, TILE_SIZE)
            outer.addWidget(self.app_tile, 0, Qt.AlignVCenter)

        text_box = QFrame()
        _on_band(text_box)
        tb = QVBoxLayout(text_box)
        tb.setContentsMargins(0, 0, 0, 0)
        tb.setSpacing(0)
        self.title_label = _on_band(
            QLabel(title), "color: %s; font-size: 19px; font-weight: 600;" % BRAND_WHITE)
        self.title_label.setAccessibleName(title)
        tb.addWidget(self.title_label)
        self.subtitle_label = _on_band(QLabel(subtitle), "color: %s; font-size: 12px;" % BAND_MUTED)
        self.subtitle_label.setVisible(bool(subtitle))
        tb.addWidget(self.subtitle_label)
        outer.addWidget(text_box, 1, Qt.AlignVCenter)

        self.right_frame = QFrame()
        _on_band(self.right_frame)
        self.right_layout = QHBoxLayout(self.right_frame)
        self.right_layout.setContentsMargins(0, 0, 0, 0)
        self.right_layout.setSpacing(8)
        outer.addWidget(self.right_frame, 0, Qt.AlignVCenter)

        parent_layout.addWidget(self.header_frame)

    def set_subtitle(self, text):
        self.subtitle_label.setText(text)
        self.subtitle_label.setVisible(bool(text))

    def set_logo(self, logo_path=None, text="Logo", max_w=None, max_h=None):
        """Brand logo, scaled to LOGO_HEIGHT at the screen's real pixel
        density and sized so it is never clipped."""
        pix = QPixmap(logo_path) if logo_path and os.path.exists(logo_path) else QPixmap()
        if pix.isNull():
            self.logo_label.setText(text)
            return
        h = min(max_h or LOGO_HEIGHT, LOGO_HEIGHT)
        w = min(max_w or LOGO_MAX_WIDTH, LOGO_MAX_WIDTH)
        scaled, dpr = _crisp(pix, w, h, self.header_frame)
        self.logo_label.setPixmap(scaled)
        self.logo_label.setText("")
        self.logo_label.setFixedSize(round(scaled.width() / dpr), round(scaled.height() / dpr))
        self.logo_label.setAccessibleName(text + " logo")

    def add_theme_toggle(self, theme_manager, callback=None):
        self.theme_manager = theme_manager

        def toggle_and_callback():
            theme_manager.toggle()
            if self.theme_toggle_glyph:
                self.theme_toggle_glyph.update()
            self.update_button_text()
            if callback:
                callback()

        self.theme_toggle_glyph = ThemeToggleGlyph(theme_manager, toggle_and_callback, self.right_frame)
        self.right_layout.addWidget(self.theme_toggle_glyph, 0, Qt.AlignVCenter)
        try:
            from PySide6.QtGui import QShortcut, QKeySequence
            sc = QShortcut(QKeySequence("Ctrl+Shift+T"), self.header_frame)
            sc.setContext(Qt.ApplicationShortcut)
            sc.activated.connect(self.theme_toggle_glyph._activate)
        except Exception:
            pass  # the toggle still works by mouse and keyboard focus

    def add_header_widget(self, widget):
        """Put an extra control (e.g. a status pill) left of the theme toggle."""
        self.right_layout.insertWidget(0, widget, 0, Qt.AlignVCenter)

    def add_copyright(self, theme_manager, parent_layout):
        self.footer_frame = _BandFrame("gfhFooter", _FOOTER_CIRCLES)
        self.footer_frame.setFixedHeight(FOOTER_HEIGHT)
        lay = QHBoxLayout(self.footer_frame)
        lay.setContentsMargins(12, 0, 10, 0)
        lay.setSpacing(8)
        self.copyright_label = QLabel(theme_manager.get_copyright_text())
        self.copyright_label.setObjectName("gfhFooter")
        self.copyright_label.setStyleSheet("background: transparent; color: %s; font-size: 11px;" % BAND_MUTED)
        lay.addWidget(self.copyright_label, 0, Qt.AlignVCenter)
        lay.addStretch(1)
        self._footer_actions = lay
        parent_layout.addWidget(self.footer_frame)

    def add_footer_action(self, button):
        """Right-aligned compact footer button (Diagnostics, Run history ...)."""
        button.setProperty("variant", "link")
        button.setCursor(Qt.PointingHandCursor)
        if self._footer_actions is not None:
            self._footer_actions.addWidget(button, 0, Qt.AlignVCenter)
        return button

    def update_button_text(self):
        if self.copyright_label and self.theme_manager:
            self.copyright_label.setText(self.theme_manager.get_copyright_text())

    def update_for_theme(self, colors=None):
        self.update_button_text()
        if self.theme_toggle_glyph:
            self.theme_toggle_glyph._sync_labels()
            self.theme_toggle_glyph.update()
