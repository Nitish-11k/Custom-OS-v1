import sys
import os

# Add local directories to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from qt_shim import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QStackedWidget, QSpacerItem,
    QSizePolicy, Qt, QSize, QPixmap, QIcon, QFont
)
from theme_manager import theme_manager

from i18n import t

class DSecureWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(t("appBar.appName"))
        self.setMinimumSize(1024, 768)
        
        # Central Stacked Widget for Navigation
        self.central_stack = QStackedWidget()
        self.setCentralWidget(self.central_stack)
        
        # Navigation State
        self.screens = {}
        
        # Initialize Screens
        self.init_screens()
        
        # Load Initial Theme & Refresh Screens
        self.apply_theme()
        
        # Show default screen
        self.navigate("boot_welcome")

    def apply_theme(self):
        # Apply theme globally to the application instance
        app = QApplication.instance()
        if app:
            app.setStyleSheet(theme_manager.get_qss())
            
        # Refresh all initialized screens if they have a refresh_theme method
        for screen in self.screens.values():
            if hasattr(screen, "refresh_theme"):
                screen.refresh_theme()
        if hasattr(self, "app_container"):
            self.app_container.refresh_theme()

    def init_screens(self):
        # These imports are moved here to avoid circular dependencies
        from screens.login_screen import LoginScreen
        from screens.dashboard_screen import DashboardScreen
        from screens.drive_erase_screen import DriveEraseScreen
        from screens.extra_screens import ReportsScreen, SettingsScreen, AboutScreen, HelpScreen
        from screens.pre_auth_screens import BootWelcomeScreen, LicenseValidationScreen, NetworkSetupScreen, LoadingOverlay
        from components.layout_container import AppLayoutContainer
        
        # 0. Global Loading Overlay
        self.loading_overlay = LoadingOverlay(self)
        self.loading_overlay.hide()

        # 1. Standalone Screens (No Sidebar)
        self.screens["boot_welcome"] = BootWelcomeScreen(self)
        self.screens["login"] = LoginScreen(self)
        self.screens["license_validation"] = LicenseValidationScreen(self)
        self.screens["network_setup"] = NetworkSetupScreen(self)
        
        self.central_stack.addWidget(self.screens["boot_welcome"])
        self.central_stack.addWidget(self.screens["login"])
        self.central_stack.addWidget(self.screens["license_validation"])
        self.central_stack.addWidget(self.screens["network_setup"])
        
        # 2. In-App Layout Container
        self.app_container = AppLayoutContainer(self)
        self.central_stack.addWidget(self.app_container)
        
        # 3. App Screens (Inside Sidebar Layout)
        self.screens["dashboard"] = DashboardScreen(self)
        self.screens["drive_erase"] = DriveEraseScreen(self)
        self.screens["reports"] = ReportsScreen(self)
        self.screens["settings"] = SettingsScreen(self)
        self.screens["about"] = AboutScreen(self)
        self.screens["help"] = HelpScreen(self)
        
        # Add them to the app_container's stack
        for name in ["dashboard", "drive_erase", "reports", "settings", "about", "help"]:
            self.app_container.content_stack.addWidget(self.screens[name])

    def navigate(self, screen_name):
        # Decide which level of nesting to use
        standalones = ["login", "boot_welcome", "license_validation", "network_setup"]
        
        if screen_name in standalones:
            self.central_stack.setCurrentWidget(self.screens[screen_name])
        elif screen_name in self.screens:
            # First show the container
            self.central_stack.setCurrentWidget(self.app_container)
            # Then show the specific sub-screen
            self.app_container.navigate_to(screen_name)
        
        # Ensure overlay is on top after navigation
        if hasattr(self, "loading_overlay"):
            self.loading_overlay.raise_()

        print(f"Navigated to {screen_name}")

    def show_loading(self, message="Processing...", duration=1500, callback=None):
        if hasattr(self, "loading_overlay"):
            self.loading_overlay.start(message)
            from qt_shim import QTimer
            QTimer.singleShot(duration, lambda: self._finish_loading(callback))

    def _finish_loading(self, callback):
        self.loading_overlay.stop()
        if callback:
            callback()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "loading_overlay"):
            self.loading_overlay.setFixedSize(self.size())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Set App Font
    font = QFont("Inter", 10)
    app.setFont(font)
    
    window = DSecureWindow()
    window.showFullScreen()
    sys.exit(app.exec())
