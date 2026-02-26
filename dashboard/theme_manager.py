import os
from qt_shim import (
    QPixmap, QPainter, QColor, Qt
)

class ThemeManager:
    _instance = None
    
    # Themes matching ThemeContext.tsx
    THEMES = ["dark", "light", "dsecure", "dsecure-light"]
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ThemeManager, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, 'current_theme'):
            self.current_theme = "dsecure" # Default to dsecure (dark)

    def set_theme(self, theme):
        if theme in self.THEMES:
            self.current_theme = theme
            # You could emit a signal here if we had a QObject, 
            # but we'll just handle it in the refresh UI calls.

    def get_theme(self):
        return self.current_theme

    def is_dark(self):
        return self.current_theme in ["dark", "dsecure"]

    def get_colors(self):
        if self.current_theme == "dsecure":
            return {
                "bg": "#0a1218", "surface": "#142028", "border": "#1a3a30",
                "text": "#e8f5f0", "subtext": "#7abeab", "primary": "#0e7c66", "primary_hover": "#19a684",
                "destructive": "#d64545", "success": "#2e9b4f"
            }
        elif self.current_theme == "dark":
            return {
                "bg": "#0f1720", "surface": "#1c2530", "border": "#2a3441",
                "text": "#f4f6f8", "subtext": "#8a95a1", "primary": "#19a684", "primary_hover": "#22c55e",
                "destructive": "#d64545", "success": "#2e9b4f"
            }
        elif self.current_theme == "light":
            return {
                "bg": "#f4f6f8", "surface": "#ffffff", "border": "#d0d5dc",
                "text": "#1c2530", "subtext": "#5a6672", "primary": "#0e7c66", "primary_hover": "#0b6352",
                "destructive": "#d64545", "success": "#2e9b4f"
            }
        else: # dsecure-light
            return {
                "bg": "#F0FDF4", "surface": "#FFFFFF", "border": "#BBF7D0",
                "text": "#052E16", "subtext": "#166534", "primary": "#16A34A", "primary_hover": "#15803D",
                "destructive": "#DC2626", "success": "#16A34A"
            }

    def get_qss_color(self, name):
        return self.get_colors().get(name, "#ff00ff")

    def get_qss(self):
        c = self.get_colors()
        qss = f"""
        QWidget {{
            background-color: {c['bg']};
            color: {c['text']};
            font-family: "Inter", "Segoe UI", sans-serif;
            font-size: 14px;
            outline: none;
        }}
        QMainWindow, QDialog, 
        LoginScreen, DashboardScreen, DriveEraseScreen, 
        ReportsScreen, SettingsScreen, AboutScreen, HelpScreen,
        BootWelcomeScreen, LicenseValidationScreen, NetworkSetupScreen {{
            background-color: {c['bg']};
        }}
        /* Cards matching Dashboard.tsx (border border-border rounded-md bg-card) */
        QFrame#SurfaceCard, QFrame.Card, QFrame#LoginFormCard, QFrame#ScreenContainer, QFrame#DialogFrame {{
            background-color: {c['surface']};
            border: 1px solid {c['border']};
            border-radius: 8px;
        }}
        QPushButton {{
            background-color: {c['primary']};
            color: #ffffff;
            border: none;
            border-radius: 6px;
            padding: 8px 16px;
            font-weight: 600;
            min-height: 32px;
        }}
        QPushButton:hover {{
            background-color: {c['primary_hover']};
        }}
        QPushButton#Secondary {{
            background-color: transparent;
            color: {c['text']};
            border: 1px solid {c['border']};
        }}
        QPushButton#Secondary:hover {{
            background-color: {c['surface']};
            border-color: {c['primary']};
        }}
        QPushButton#Ghost {{
            background-color: transparent;
            color: {c['subtext']};
            border: none;
        }}
        QPushButton#Ghost:hover {{
            background-color: {c['bg']};
            color: {c['text']};
        }}
        QLineEdit, QComboBox {{
            background-color: {c['surface']};
            border: 1px solid {c['border']};
            border-radius: 6px;
            padding: 8px 12px;
            color: {c['text']};
        }}
        QLineEdit:focus, QComboBox:focus {{
            border: 1px solid {c['primary']};
        }}
        QComboBox::drop-down {{
            border: none;
            width: 30px;
        }}
        QComboBox::down-arrow {{
            image: url(/home/nickx/Desktop/D-secure-png/expand.png);
            width: 12px;
            height: 12px;
        }}
        QComboBox QAbstractItemView, QComboBox QListView {{
            background-color: {c['surface']};
            color: {c['text']};
            selection-background-color: {c['primary']};
            selection-color: #ffffff;
            border: 1px solid {c['border']};
            outline: none;
        }}
        QComboBox QAbstractItemView::item, QComboBox QListView::item {{
            min-height: 35px;
            padding: 8px 12px;
            color: {c['text']};
            background-color: {c['surface']};
        }}
        QComboBox QAbstractItemView::item:selected, QComboBox QListView::item:selected {{
            background-color: {c['primary']};
            color: #ffffff;
        }}
        QLabel {{
            background-color: transparent;
            color: {c['text']};
            border: none;
        }}
        QLabel#Subtitle {{
            color: {c['subtext']};
        }}
        QScrollArea, QScrollArea > QWidget > QWidget {{
            background-color: transparent;
            border: none;
        }}
        QProgressBar {{
            background-color: {c['surface']};
            border: 1px solid {c['border']};
            border-radius: 4px;
            text-align: center;
            color: {c['text']};
        }}
        QProgressBar::chunk {{
            background-color: {c['primary']};
            border-radius: 3px;
        }}
        QTableWidget {{
            background-color: transparent;
            gridline-color: transparent;
            border: none;
            color: {c['text']};
        }}
        QHeaderView::section {{
            background-color: {c['surface']};
            color: {c['subtext']};
            padding: 8px;
            border: none;
            border-bottom: 1px solid {c['border']};
            font-weight: 600;
        }}
        /* Local Loading Overlays */
        QFrame#LocalOverlay {{
            background-color: rgba(0, 0, 0, 180);
            border-radius: 8px;
        }}
        """
        return qss

    def get_icon(self, path, size=None):
        """Loads an icon and tints it based on the theme."""
        if not os.path.exists(path):
            return QPixmap()
            
        pixmap = QPixmap(path)
        if pixmap.isNull():
            return pixmap
            
        # Determine tint color
        # All PNGs are black, so we want to tint them to white/light on dark theme
        if self.is_dark():
            color = QColor("#e8f5f0") # Off-white
        else:
            color = QColor("#0a1218") # Dark
            
        # Tinting logic
        result = QPixmap(pixmap.size())
        result.fill(Qt.GlobalColor.transparent)
        
        painter = QPainter(result)
        painter.drawPixmap(0, 0, pixmap)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        painter.fillRect(result.rect(), color)
        painter.end()
        
        if size:
            return result.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        return result

theme_manager = ThemeManager()
