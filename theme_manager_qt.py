"""Design tokens and the app-wide Qt stylesheet for the GFH and VDS tools.
Developed by www.3SVerse.com

Same design system as the VidaPay tools (vidapay_common/theme.py): one
spacing scale, one type scale, primary / secondary / danger / ghost button
variants, drawn checkbox and radio indicators, real tabs, stat cards. Only
the palette is the brand's own; switch brands with BRAND below.

App code must not hard-code hex values: ask ThemeManagerQt.get_colors()
(or status_colors()) for a token, so light and dark stay in step.
"""
import json
import os
from datetime import datetime

_THEME_MANAGER_QT_VERSION = "2.0.0"

BRAND = "gfh"

SPACE = {"xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24}
TYPE = {"display": 22, "title": 16, "body": 13, "small": 12, "caption": 11}
FONT_UI = '"Segoe UI Variable Text", "Segoe UI"'
FONT_MONO = '"Cascadia Mono", "Consolas"'

_STATUS_LIGHT = {
    "success": "#0f7a4d", "success_soft": "#e2f4eb",
    "warning": "#8a5a00", "warning_soft": "#fcf0d6",
    "danger": "#c0262d", "danger_soft": "#fce6e5",
    "info": "#1d5fa8", "info_soft": "#e2edfa",
}
_STATUS_DARK = {
    "success": "#3ccf91", "success_soft": "#0f2a22",
    "warning": "#f5b544", "warning_soft": "#33280f",
    "danger": "#ff6b5e", "danger_soft": "#3a1714",
    "info": "#7cc4ff", "info_soft": "#10233d",
}

if BRAND == "vds":
    BRAND_NAVY, BRAND_ACCENT, BRAND_WHITE = "#0B0E13", "#2C5FE3", "#ffffff"
    _ACCENT = {"accent": BRAND_ACCENT, "accent_hover": "#4474ee", "accent_press": "#2250c4",
               "on_accent": BRAND_WHITE}
    _LIGHT = {"bg": "#E6E7E8", "panel": "#ffffff", "panel_alt": "#D6D9DC", "text": "#2A3641",
              "text_dim": "#52657a", "input": "#ffffff", "border": "#C5C8CC",
              "border_strong": "#a9aeb5", "selection": "#dfe7fc", "log_bg": "#ffffff",
              "log_fg": "#1E252C", "table_header_bg": "#D6D9DC", "table_header_fg": "#2A3641",
              "row_alt": "#f3f4f5"}
    _DARK = {"bg": "#0B0E13", "panel": "#171A1F", "panel_alt": "#2A2C31", "text": "#F5F7FA",
             "text_dim": "#8A93A0", "input": "#1E2228", "border": "#262B33",
             "border_strong": "#3a414c", "selection": "#16244a", "log_bg": "#10141B",
             "log_fg": "#C9D1DC", "table_header_bg": BRAND_NAVY, "table_header_fg": "#F5F7FA",
             "row_alt": "#13161b"}
else:
    BRAND_NAVY, BRAND_ACCENT, BRAND_WHITE = "#090d26", "#e83030", "#ffffff"
    _ACCENT = {"accent": BRAND_ACCENT, "accent_hover": "#f04545", "accent_press": "#c92424",
               "on_accent": BRAND_WHITE}
    _LIGHT = {"bg": "#f4f5f9", "panel": "#ffffff", "panel_alt": "#eceef5", "text": "#141b33",
              "text_dim": "#545d73", "input": "#ffffff", "border": "#d3d7e3",
              "border_strong": "#b4bacb", "selection": "#fde2e2", "log_bg": "#ffffff",
              "log_fg": "#141b33", "table_header_bg": "#e6e9f2", "table_header_fg": "#141b33",
              "row_alt": "#f8f9fc"}
    _DARK = {"bg": "#0b1020", "panel": "#121935", "panel_alt": "#1a2245", "text": "#e8ecf7",
             "text_dim": "#a3acc6", "input": "#0e1430", "border": "#283260",
             "border_strong": "#3b4780", "selection": "#3a1518", "log_bg": "#070a16",
             "log_fg": "#cfd6e8", "table_header_bg": BRAND_NAVY, "table_header_fg": "#e8ecf7",
             "row_alt": "#141c3b"}

BRAND_RED = BRAND_ACCENT  # legacy name


def _theme(base, status, ring, neutral_soft):
    t = dict(base, **_ACCENT, **status)
    t.update(ring=ring, navy=BRAND_NAVY, red=BRAND_ACCENT,  # navy/red: legacy keys
             neutral=base["text_dim"], neutral_soft=neutral_soft)
    return t


THEMES = {
    "light": _theme(_LIGHT, _STATUS_LIGHT, "#1d5fa8", _LIGHT["panel_alt"]),
    "dark": _theme(_DARK, _STATUS_DARK, "#7cc4ff", _DARK["panel_alt"]),
}

STATUS_KINDS = ("success", "warning", "danger", "info", "neutral")


def _qss_asset_dir():
    d = os.path.join(os.path.expanduser("~"), ".config", "gfh-telecom", "_ui_assets")
    os.makedirs(d, exist_ok=True)
    return d


def _indicator_assets(colors, theme_name):
    """Render the checkbox tick / radio dot PNGs QSS needs (Qt cannot draw a
    tick from a stylesheet alone). Returns {} if no QApplication yet."""
    try:
        from PySide6.QtCore import Qt, QPointF
        from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPolygonF
        from PySide6.QtWidgets import QApplication
        if QApplication.instance() is None:
            return {}
        out = {}
        d = _qss_asset_dir()
        size = 32  # drawn at 2x, shown at 16px
        for name in ("check", "check_disabled", "dot", "dot_disabled", "arrow_down"):
            img = QImage(size, size, QImage.Format_ARGB32)
            img.fill(Qt.transparent)
            p = QPainter(img)
            p.setRenderHint(QPainter.Antialiasing)
            col = QColor(colors["text_dim"] if name.endswith("disabled") or name == "arrow_down"
                         else colors["on_accent"])
            if name.startswith("check"):
                p.setPen(QPen(col, 4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
                p.drawPolyline(QPolygonF([QPointF(8, 17), QPointF(14, 23), QPointF(25, 10)]))
            elif name.startswith("dot"):
                p.setPen(Qt.NoPen)
                p.setBrush(col)
                p.drawEllipse(QPointF(16, 16), 7, 7)
            else:
                p.setPen(QPen(col, 3.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
                p.drawPolyline(QPolygonF([QPointF(9, 13), QPointF(16, 20), QPointF(23, 13)]))
            p.end()
            path = os.path.join(d, "%s_%s.png" % (name, theme_name))
            img.save(path)
            out[name] = path.replace("\\", "/")
        return out
    except Exception:
        return {}


class ThemeManagerQt:
    """Light/dark theme state for one app, applied as one QSS stylesheet."""

    BRAND_NAVY = BRAND_NAVY
    BRAND_RED = BRAND_ACCENT        # legacy name kept for callers
    BRAND_ACCENT = BRAND_ACCENT
    BRAND_WHITE = BRAND_WHITE
    THEMES = THEMES

    def __init__(self, default="dark", app_name="GFH"):
        self.app_name = app_name
        # Same path the older builds used, so a saved choice carries over.
        self.CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".config", "gfh-telecom", app_name)
        self.CONFIG_FILE = os.path.join(self.CONFIG_DIR, "theme.json")
        os.makedirs(self.CONFIG_DIR, exist_ok=True)
        self.current_theme = self._load_theme() or default
        if self.current_theme not in THEMES:
            self.current_theme = default
        self._listeners = []

    def _load_theme(self):
        try:
            with open(self.CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f).get("theme")
        except (OSError, ValueError):
            return None

    def save_theme(self, theme_name):
        self.current_theme = theme_name
        try:
            with open(self.CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump({"theme": theme_name}, f)
        except OSError:
            pass

    @property
    def is_dark(self):
        return self.current_theme == "dark"

    def get_colors(self):
        return dict(THEMES.get(self.current_theme, THEMES["dark"]))

    def status_colors(self, kind):
        """(foreground, soft background) for a status kind."""
        c = self.get_colors()
        kind = kind if kind in STATUS_KINDS else "neutral"
        return c[kind], c[kind + "_soft"]

    def on_change(self, fn):
        """Register a callback run after every theme switch."""
        self._listeners.append(fn)

    def toggle(self):
        self.current_theme = "light" if self.is_dark else "dark"
        self.save_theme(self.current_theme)
        return self.current_theme

    def build_qss(self):
        c = self.get_colors()
        a = _indicator_assets(c, self.current_theme)
        check = "image: url(%s);" % a["check"] if "check" in a else ""
        check_dis = "image: url(%s);" % a["check_disabled"] if "check_disabled" in a else ""
        dot = "image: url(%s);" % a["dot"] if "dot" in a else ""
        arrow = "image: url(%s); width: 12px; height: 12px;" % a["arrow_down"] if "arrow_down" in a else ""
        s = SPACE
        t = TYPE
        return f"""
        QWidget {{
            background: {c['bg']};
            color: {c['text']};
            font-family: {FONT_UI};
            font-size: {t['body']}px;
        }}
        QWidget#gfhHeader, QWidget#gfhHeader QWidget,
        QWidget#gfhFooter, QWidget#gfhFooter QWidget {{
            background: {BRAND_NAVY};
            color: {BRAND_WHITE};
        }}
        /* Qt styles a widget's tooltip in that widget's scope, so the navy
           header/footer rule above also painted their tooltips navy - a
           dark box in the light theme. Re-assert the themed tooltip here
           with matching specificity (QToolTip rule below has none). */
        QWidget#gfhHeader QToolTip, QWidget#gfhFooter QToolTip {{
            background: {c['panel']};
            color: {c['text']};
            border: 1px solid {c['border_strong']};
            padding: 4px {s['sm']}px;
            border-radius: 4px;
        }}
        QMainWindow, QDialog {{ background: {c['bg']}; }}
        QLabel {{ background: transparent; }}
        QLabel[role="h1"] {{ font-size: {t['display']}px; font-weight: 600; }}
        QLabel[role="h2"] {{ font-size: {t['title']}px; font-weight: 600; }}
        QLabel[role="caption"] {{ font-size: {t['caption']}px; color: {c['text_dim']}; }}
        QLabel[role="dim"] {{ color: {c['text_dim']}; }}
        QLabel[role="hint"] {{ color: {c['text_dim']}; font-size: {t['small']}px; }}
        QLabel[role="error"] {{ color: {c['danger']}; font-size: {t['small']}px; }}

        QFrame#gfhPanel, QFrame[card="true"] {{
            background: {c['panel']};
            border: 1px solid {c['border']};
            border-radius: 8px;
        }}
        QFrame[card="true"] QLabel {{ background: transparent; }}

        /* ---- buttons: primary / secondary (default) / danger / ghost ---- */
        QPushButton, QToolButton {{
            background: {c['panel_alt']};
            color: {c['text']};
            border: 1px solid {c['border']};
            border-radius: 6px;
            padding: 6px {s['md']}px;
            min-height: 20px;
        }}
        QPushButton:hover, QToolButton:hover {{
            border-color: {c['border_strong']};
            background: {c['panel']};
        }}
        QPushButton:pressed, QToolButton:pressed {{ background: {c['border']}; }}
        QPushButton:focus, QToolButton:focus {{ border: 2px solid {c['ring']}; padding: 5px {s['md'] - 1}px; }}
        QPushButton:disabled, QToolButton:disabled {{
            color: {c['text_dim']};
            background: {c['panel_alt']};
            border-color: {c['border']};
        }}
        QPushButton[variant="primary"] {{
            background: {c['accent']};
            color: {c['on_accent']};
            border: 1px solid {c['accent']};
            font-weight: 600;
        }}
        QPushButton[variant="primary"]:hover {{ background: {c['accent_hover']}; border-color: {c['accent_hover']}; }}
        QPushButton[variant="primary"]:pressed {{ background: {c['accent_press']}; }}
        QPushButton[variant="primary"]:focus {{ border: 2px solid {c['ring']}; }}
        QPushButton[variant="primary"]:disabled {{
            background: {c['panel_alt']}; color: {c['text_dim']}; border-color: {c['border']};
        }}
        QPushButton[variant="danger"] {{
            background: transparent;
            color: {c['danger']};
            border: 1px solid {c['danger']};
            font-weight: 600;
        }}
        QPushButton[variant="danger"]:hover {{ background: {c['danger_soft']}; }}
        QPushButton[variant="danger"]:disabled {{ color: {c['text_dim']}; border-color: {c['border']}; }}
        QPushButton[variant="ghost"], QToolButton[variant="ghost"] {{
            background: transparent;
            border: 1px solid transparent;
            color: {c['text_dim']};
        }}
        QPushButton[variant="ghost"]:hover, QToolButton[variant="ghost"]:hover {{
            color: {c['text']};
            background: {c['panel_alt']};
        }}
        QPushButton[variant="link"], QPushButton#DeactivateLink, QPushButton#FooterDimText {{
            background: transparent;
            border: 1px solid transparent;
            color: #c7cbe0;
            padding: 2px {s['sm']}px;
            min-height: 0px;
            text-decoration: underline;
            font-size: {t['caption']}px;
        }}
        QPushButton[variant="link"]:hover, QPushButton#DeactivateLink:hover,
        QPushButton#FooterDimText:hover {{ color: {BRAND_WHITE}; }}
        QPushButton[variant="link"]:focus, QPushButton#DeactivateLink:focus,
        QPushButton#FooterDimText:focus {{ border: 1px solid {c['ring']}; }}
        QPushButton::menu-indicator, QToolButton::menu-indicator {{
            subcontrol-origin: padding; subcontrol-position: center right; right: 6px; {arrow}
        }}
        QPushButton[hasMenu="true"] {{ padding-right: 24px; }}

        /* ---- inputs ---- */
        QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QComboBox, QDateEdit, QTimeEdit {{
            background: {c['input']};
            color: {c['text']};
            border: 1px solid {c['border']};
            border-radius: 6px;
            padding: 5px {s['sm']}px;
            selection-background-color: {c['accent']};
            selection-color: {c['on_accent']};
        }}
        QLineEdit:hover, QComboBox:hover, QSpinBox:hover, QPlainTextEdit:hover, QTextEdit:hover {{
            border-color: {c['border_strong']};
        }}
        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus,
        QComboBox:focus, QDateEdit:focus, QTimeEdit:focus {{
            border: 2px solid {c['ring']};
            padding: 4px {s['sm'] - 1}px;
        }}
        QLineEdit[invalid="true"], QComboBox[invalid="true"], QSpinBox[invalid="true"], QPlainTextEdit[invalid="true"] {{ border: 2px solid {c['danger']}; }}
        QLabel#fieldError {{ background: {c['danger_soft']}; color: {c['danger']}; border-radius: 4px; padding: 2px 6px; }}
        QLineEdit:disabled, QComboBox:disabled {{ color: {c['text_dim']}; background: {c['panel_alt']}; }}
        QComboBox::drop-down {{ border: none; width: 22px; }}
        QComboBox::down-arrow {{ {arrow} }}
        QComboBox QAbstractItemView {{
            background: {c['panel']};
            color: {c['text']};
            border: 1px solid {c['border']};
            selection-background-color: {c['selection']};
            selection-color: {c['text']};
        }}
        QPlainTextEdit#logView, QTextEdit#logView, QPlainTextEdit[log="true"], QTextEdit[log="true"] {{
            background: {c['log_bg']};
            color: {c['log_fg']};
            font-family: {FONT_MONO};
            font-size: {t['small']}px;
        }}

        /* ---- checkbox / radio ---- */
        QCheckBox, QRadioButton {{ background: transparent; spacing: {s['sm']}px; }}
        QCheckBox::indicator, QRadioButton::indicator {{
            width: 16px; height: 16px;
            background: {c['input']};
            border: 1px solid {c['border_strong']};
        }}
        QCheckBox::indicator {{ border-radius: 4px; }}
        QRadioButton::indicator {{ border-radius: 9px; }}
        QCheckBox::indicator:hover, QRadioButton::indicator:hover {{ border-color: {c['accent']}; }}
        QCheckBox:focus, QRadioButton:focus {{ color: {c['text']}; }}
        QCheckBox::indicator:focus, QRadioButton::indicator:focus {{ border: 2px solid {c['ring']}; }}
        QCheckBox::indicator:checked {{ background: {c['accent']}; border-color: {c['accent']}; {check} }}
        QCheckBox::indicator:checked:disabled {{ background: {c['panel_alt']}; {check_dis} }}
        QRadioButton::indicator:checked {{ background: {c['accent']}; border-color: {c['accent']}; {dot} }}

        /* ---- tabs ---- */
        QTabWidget::pane {{ border: 1px solid {c['border']}; border-radius: 6px; background: {c['bg']}; top: -1px; }}
        /* Real tabs: every tab is a visible box, so a second tab never looks
           like plain text. The selected one joins the pane below it. */
        QTabBar::tab {{
            background: {c['panel_alt']};
            color: {c['text_dim']};
            padding: {s['sm']}px {s['xl']}px;
            margin-right: 4px;
            border: 1px solid {c['border']};
            border-bottom: none;
            border-top-left-radius: 6px;
            border-top-right-radius: 6px;
            font-weight: 600;
            min-width: 90px;
        }}
        QTabBar::tab:hover {{ color: {c['text']}; background: {c['panel']}; }}
        QTabBar::tab:selected {{
            color: {c['text']};
            background: {c['bg']};
            border-top: 3px solid {c['accent']};
        }}
        QTabBar::tab:focus {{ color: {c['text']}; text-decoration: underline; }}

        /* ---- tables / lists ---- */
        QTableWidget, QTableView, QTreeWidget, QListWidget {{
            background: {c['panel']};
            alternate-background-color: {c['row_alt']};
            color: {c['text']};
            gridline-color: {c['border']};
            border: 1px solid {c['border']};
            border-radius: 6px;
            selection-background-color: {c['selection']};
            selection-color: {c['text']};
        }}
        QTableWidget:focus, QTableView:focus, QTreeWidget:focus, QListWidget:focus {{
            border: 1px solid {c['ring']};
        }}
        QHeaderView::section {{
            background: {c['table_header_bg']};
            color: {c['table_header_fg']};
            padding: 6px {s['sm']}px;
            border: none;
            border-right: 1px solid {c['border']};
            font-weight: 600;
        }}
        QTableCornerButton::section {{ background: {c['table_header_bg']}; border: none; }}

        /* ---- scrollbars ---- */
        QScrollBar:vertical {{ background: transparent; width: 12px; margin: 2px; }}
        QScrollBar:horizontal {{ background: transparent; height: 12px; margin: 2px; }}
        QScrollBar::handle:vertical, QScrollBar::handle:horizontal {{
            background: {c['border']}; border-radius: 4px; min-height: 28px; min-width: 28px;
        }}
        QScrollBar::handle:hover {{ background: {c['border_strong']}; }}
        QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
        QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

        QProgressBar {{
            background: {c['panel_alt']};
            border: none;
            border-radius: 5px;
            text-align: center;
            min-height: 10px;
            font-size: {t['caption']}px;
        }}
        QProgressBar::chunk {{ background: {c['accent']}; border-radius: 5px; }}

        QGroupBox {{
            border: 1px solid {c['border']};
            border-radius: 8px;
            margin-top: 14px;
            padding-top: {s['sm']}px;
            font-weight: 600;
        }}
        QGroupBox::title {{ subcontrol-origin: margin; left: {s['md']}px; padding: 0 {s['xs']}px; color: {c['text']}; }}
        QSplitter::handle {{ background: {c['border']}; }}
        QSplitter::handle:hover {{ background: {c['accent']}; }}
        QToolTip {{
            background: {c['panel']};
            color: {c['text']};
            border: 1px solid {c['border_strong']};
            padding: 4px {s['sm']}px;
            border-radius: 4px;
        }}
        QMenu {{ background: {c['panel']}; border: 1px solid {c['border']}; padding: 4px; }}
        QMenu::item {{ padding: 6px 24px 6px 12px; border-radius: 4px; }}
        QMenu::item:selected {{ background: {c['selection']}; color: {c['text']}; }}
        QMenu::separator {{ height: 1px; background: {c['border']}; margin: 4px 8px; }}

        /* ---- shared widgets (ui_kit) ---- */
        QFrame#statCard {{ background: {c['panel']}; border: 1px solid {c['border']}; border-radius: 8px; }}
        QFrame#statCard QLabel#statCaption {{ color: {c['text_dim']}; font-size: {t['caption']}px; font-weight: 600; }}
        QFrame#statCard QLabel#statValue {{ font-size: {t['display']}px; font-weight: 600; }}
        QFrame#statCard[tone="success"] QLabel#statValue {{ color: {c['success']}; }}
        QFrame#statCard[tone="danger"] QLabel#statValue {{ color: {c['danger']}; }}
        QFrame#statCard[tone="warning"] QLabel#statValue {{ color: {c['warning']}; }}
        QFrame#statCard[tone="info"] QLabel#statValue {{ color: {c['info']}; }}
        QFrame#emptyState {{ background: transparent; border: 1px dashed {c['border_strong']}; border-radius: 8px; }}
        QFrame#emptyState QLabel {{ color: {c['text_dim']}; }}
        QFrame#emptyState QLabel#emptyTitle {{ color: {c['text']}; font-size: {t['title']}px; font-weight: 600; }}
        QFrame#toast {{ border-radius: 8px; border: 1px solid {c['border_strong']}; background: {c['panel']}; }}
        QFrame#toast QLabel {{ background: transparent; color: {c['text']}; }}
        QFrame#toast QLabel#toastTitle {{ font-weight: 600; }}
        QFrame#toast[tone="success"] {{ border-left: 4px solid {c['success']}; }}
        QFrame#toast[tone="danger"] {{ border-left: 4px solid {c['danger']}; }}
        QFrame#toast[tone="warning"] {{ border-left: 4px solid {c['warning']}; }}
        QFrame#toast[tone="info"] {{ border-left: 4px solid {c['info']}; }}
        QLabel[pill="true"] {{ border-radius: 9px; padding: 1px 8px; font-size: {t['caption']}px; font-weight: 600; }}

        /* ---- footer actions: real buttons, not underlined links ---- */
        QFrame#gfhFooter QPushButton {{
            background: rgba(255, 255, 255, 0.06);
            color: #e4e7f2;
            border: 1px solid rgba(255, 255, 255, 0.22);
            border-radius: 6px;
            padding: 3px 12px;
            min-height: 0px;
            text-decoration: none;
            font-size: {t['caption']}px;
            font-weight: 600;
        }}
        QFrame#gfhFooter QPushButton:hover {{
            background: rgba(255, 255, 255, 0.14);
            border-color: rgba(255, 255, 255, 0.40);
            color: {BRAND_WHITE};
        }}
        QFrame#gfhFooter QPushButton:pressed {{ background: rgba(255, 255, 255, 0.22); }}
        QFrame#gfhFooter QPushButton:focus {{ border: 1px solid {c['ring']}; }}
        QFrame#gfhFooter QPushButton#DeactivateLink {{
            color: {c['danger']};
            border-color: {BRAND_ACCENT};
        }}
        QFrame#gfhFooter QPushButton#DeactivateLink:hover {{
            background: {c['danger_soft']};
            border-color: {BRAND_ACCENT};
            color: {BRAND_WHITE};
        }}
        """

    def apply_theme_to_app(self, app):
        app.setStyleSheet(self.build_qss())
        try:
            import ui_tooltips_qt
            ui_tooltips_qt.install(app)
        except Exception:
            pass  # tooltips are cosmetic, never block the theme
        # Already-rendered scroll areas/group boxes do not always re-polish
        # on setStyleSheet(); force it so nothing keeps the old theme.
        for w in app.allWidgets():
            try:
                w.style().unpolish(w)
                w.style().polish(w)
                w.update()
            except RuntimeError:
                continue
        try:
            from native_titlebar_qt import sync_titlebar_qt
            for w in app.topLevelWidgets():
                sync_titlebar_qt(w, dark=self.is_dark)
        except Exception:  # cosmetic only (non-Windows / old Windows)
            pass
        for fn in list(self._listeners):
            try:
                fn(self.current_theme)
            except Exception:
                pass  # a listener must never break the theme switch

    @staticmethod
    def get_copyright_year():
        return datetime.now().year

    @staticmethod
    def get_copyright_text():
        return "Developed by www.3SVerse.com | Copyright (c) %d | All rights reserved." % datetime.now().year


def apply_theme_to_app(app, theme_manager=None):
    if theme_manager is None:
        theme_manager = ThemeManagerQt()
    theme_manager.apply_theme_to_app(app)
    return theme_manager


def get_copyright_year():
    return ThemeManagerQt.get_copyright_year()
