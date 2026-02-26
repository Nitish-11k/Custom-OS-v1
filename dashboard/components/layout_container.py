from qt_shim import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QStackedWidget, QSpacerItem,
    QSizePolicy, Qt, QSize, QIcon, QPixmap
)
from i18n import t
from theme_manager import theme_manager

class SidebarButton(QPushButton):
    def __init__(self, key, icon_path, target_screen, parent_nav):
        super().__init__()
        self.key = key
        self.icon_path = icon_path
        self.target_screen = target_screen
        self.parent_nav = parent_nav
        self.setCheckable(True)
        self.setMinimumHeight(45)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.clicked.connect(self.handle_click)
        self.refresh_theme()

    def refresh_theme(self):
        pix = theme_manager.get_icon(self.icon_path, 18)
        if not pix.isNull():
            self.setIcon(QIcon(pix))
            self.setIconSize(QSize(18, 18))
            
        c = theme_manager.get_colors()
        collapsed = getattr(self.parent_nav, "collapsed", False)
        
        if collapsed:
            self.setText("")
            padding = "0"
            alignment = "center"
        else:
            self.setText("  " + t(self.key))
            padding = "18px"
            alignment = "left"

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {c['subtext']};
                border: none;
                border-radius: 8px;
                text-align: {alignment};
                padding-left: {padding};
                font-size: 13px;
                margin: 2px 0;
            }}
            QPushButton:hover {{
                background-color: {c['bg']};
                color: {c['text']};
            }}
            QPushButton:checked {{
                background-color: {c['primary']};
                color: white;
                font-weight: 600;
            }}
        """)

    def handle_click(self):
        self.parent_nav.navigate_to(self.target_screen)

class AppLayoutContainer(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.collapsed = False
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        # 1. Top Bar (from Layout.tsx)
        self.top_bar = self.create_top_bar()
        self.layout.addWidget(self.top_bar)

        # 2. Main Content Area (Sidebar + StackedWidget)
        self.body_layout = QHBoxLayout()
        self.body_layout.setSpacing(0)
        
        # Sidebar
        self.sidebar = self.create_sidebar()
        self.body_layout.addWidget(self.sidebar)
        
        # Content Stack
        self.content_stack = QStackedWidget()
        self.body_layout.addWidget(self.content_stack, 1)
        
        self.layout.addLayout(self.body_layout, 1)

        # 3. Bottom Status Bar
        self.status_bar = self.create_status_bar()
        self.layout.addWidget(self.status_bar)

    def create_top_bar(self):
        self.top_bar_frame = QFrame()
        self.top_bar_frame.setFixedHeight(48)
        layout = QHBoxLayout(self.top_bar_frame)
        layout.setContentsMargins(15, 0, 15, 0)
        
        self.brand_icon = QLabel()
        layout.addWidget(self.brand_icon)
        
        self.brand_label = QLabel(t("appBar.appName"))
        self.brand_label.setStyleSheet("font-weight: 600; border: none;")
        layout.addWidget(self.brand_label)
        
        layout.addStretch()
        
        self.user_info = QLabel("tech@dsecure.com")
        self.user_info.setStyleSheet("font-size: 12px; border: none;")
        layout.addWidget(self.user_info)
        
        self.wipes_label = QLabel(f"47 {t('appBar.wipesRemaining')}")
        layout.addWidget(self.wipes_label)
        
        return self.top_bar_frame

    def create_sidebar(self):
        from qt_shim import QButtonGroup # Ensure it's available
        self.sidebar_frame = QFrame()
        self.sidebar_frame.setFixedWidth(240)
        layout = QVBoxLayout(self.sidebar_frame)
        layout.setContentsMargins(12, 24, 12, 24)
        layout.setSpacing(6)
        
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        
        self.nav_buttons = {}
        nav_items = [
            ("nav.dashboard", "/home/nickx/Desktop/D-secure-png/globe.png", "dashboard"),
            ("nav.driveErase", "/home/nickx/Desktop/D-secure-png/hard-disk.png", "drive_erase"),
            ("nav.reports", "/home/nickx/Desktop/D-secure-png/file.png", "reports"),
            ("nav.settings", "/home/nickx/Desktop/D-secure-png/lock.png", "settings"),
            ("nav.about", "/home/nickx/Desktop/D-secure-png/i.png", "about"),
            ("nav.help", "/home/nickx/Desktop/D-secure-png/question-mark.png", "help"),
        ]
        
        for key, icon_path, screen_id in nav_items:
            btn = SidebarButton(key, icon_path, screen_id, self)
            layout.addWidget(btn)
            self.nav_buttons[screen_id] = btn
            self.nav_group.addButton(btn)
            
        layout.addStretch()
        
        # Version tag
        self.version_lbl = QLabel("v3.2.1-Enterprise")
        self.version_lbl.setStyleSheet("color: #4a6a5b; font-size: 10px; padding-left: 15px; border: none;")
        layout.addWidget(self.version_lbl)
        
        # Collapse toggle
        self.collapse_btn = QPushButton()
        self.collapse_btn.setObjectName("Ghost")
        self.collapse_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.collapse_btn.setMinimumHeight(40)
        self.collapse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.collapse_btn.clicked.connect(self.toggle_sidebar)
        layout.addWidget(self.collapse_btn)
        
        return self.sidebar_frame

    def toggle_sidebar(self):
        self.collapsed = not self.collapsed
        self.refresh_theme()

    def create_status_bar(self):
        self.bottom_bar_frame = QFrame()
        self.bottom_bar_frame.setFixedHeight(32)
        layout = QHBoxLayout(self.bottom_bar_frame)
        layout.setContentsMargins(15, 0, 15, 0)
        
        self.status_label = QLabel("● Ready")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        
        self.hw_label = QLabel("x86_64 • 16GB RAM")
        layout.addWidget(self.hw_label)
        
        return self.bottom_bar_frame

    def refresh_theme(self):
        c = theme_manager.get_colors()
        
        # Refresh Top Bar
        self.top_bar_frame.setFixedHeight(64)
        self.top_bar_frame.setStyleSheet(f"background-color: {c['surface']}; border-bottom: 1px solid {c['border']};")
        self.brand_icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/sheild.png", 24))
        self.brand_label.setStyleSheet(f"font-weight: 600; font-size: 16px; color: {c['text']}; border: none; margin-left: 8px;")
        self.user_info.setStyleSheet(f"color: {c['subtext']}; font-size: 13px; border: none; margin-right: 15px;")
        self.wipes_label.setStyleSheet(f"background: {c['bg']}; color: {c['primary']}; padding: 6px 12px; border-radius: 6px; font-size: 12px; font-weight: 700; border: none;")
        
        # Refresh Sidebar
        width = 64 if self.collapsed else 240
        self.sidebar_frame.setFixedWidth(width)
        self.sidebar_frame.setStyleSheet(f"background-color: {c['surface']}; border-right: 1px solid {c['border']};")
        
        for btn in self.nav_buttons.values():
            btn.refresh_theme()
            
        self.version_lbl.setVisible(not self.collapsed)
        self.version_lbl.setStyleSheet(f"color: {c['subtext']}; font-size: 10px; padding-left: 15px; border: none;")
        
        collapse_icon = "/home/nickx/Desktop/D-secure-png/expand.png" if self.collapsed else "/home/nickx/Desktop/D-secure-png/mini-mize.png"
        self.collapse_btn.setIcon(QIcon(theme_manager.get_icon(collapse_icon, 16)))
        if not self.collapsed:
            self.collapse_btn.setText("  " + t("appBar.collapseSidebar"))
        else:
            self.collapse_btn.setText("")
            
        self.collapse_btn.setStyleSheet(f"QPushButton {{ text-align: {'center' if self.collapsed else 'left'}; padding-left: {'0' if self.collapsed else '15px'}; border: none; font-size: 12px; color: {c['subtext']}; }} QPushButton:hover {{ background: {c['bg']}; }}")
            
        # Refresh Status Bar
        self.bottom_bar_frame.setFixedHeight(36)
        self.bottom_bar_frame.setStyleSheet(f"background-color: {c['surface']}; border-top: 1px solid {c['border']};")
        self.status_label.setStyleSheet(f"color: {c['success']}; font-weight: 600; font-size: 12px; border: none;")
        self.hw_label.setStyleSheet(f"color: {c['subtext']}; font-size: 11px; border: none;")

    def navigate_to(self, screen_id):
        # Update button states
        for sid, btn in self.nav_buttons.items():
            btn.setChecked(sid == screen_id)
            
        # Tell the content stack (or main window) to change
        if screen_id in self.main_window.screens:
            self.content_stack.setCurrentWidget(self.main_window.screens[screen_id])
