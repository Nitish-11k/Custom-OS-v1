from qt_shim import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QLineEdit, QStackedWidget, Qt, QSize,
    QIcon, QPixmap
)
from i18n import t
from theme_manager import theme_manager

class LoginScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()

    def init_ui(self):
        # Main Layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # Background Styling
        self.refresh_theme()

        # 1. Top Bar
        self.top_bar = self.create_top_bar()
        self.main_layout.addWidget(self.top_bar)

        # 2. Central Content (Form Area)
        self.content_container = QWidget()
        self.content_layout = QVBoxLayout(self.content_container)
        
        self.content_layout.addStretch(1) # Top Spacer
        
        # Form Card Area (Centered)
        self.main_container = QStackedWidget()
        self.main_container.setFixedWidth(420)
        
        self.content_layout.addWidget(self.main_container, 0, Qt.AlignmentFlag.AlignCenter)
        self.content_layout.addStretch(1) # Bottom Spacer
        
        # --- 1. ONLINE LOGIN VIEW ---
        self.online_view = QWidget()
        online_main_layout = QVBoxLayout(self.online_view)
        online_main_layout.setContentsMargins(0, 0, 0, 0)
        
        self.form_card_online = QFrame()
        self.form_card_online.setObjectName("LoginFormCard")
        # Style will be set in refresh_theme
        form_layout_online = QVBoxLayout(self.form_card_online)
        form_layout_online.setContentsMargins(30, 30, 30, 30)
        form_layout_online.setSpacing(10)

        # Logo/Icon
        self.icon_label_online = QLabel()
        self.icon_label_online.setObjectName("LogoIcon")
        self.icon_label_online.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout_online.addWidget(self.icon_label_online)

        # Title
        title_label_online = QLabel(t("login.authRequired"))
        title_label_online.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout_online.addWidget(title_label_online)

        subtitle_label_online = QLabel(t("login.enterCredentials"))
        subtitle_label_online.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout_online.addWidget(subtitle_label_online)

        # Email Input
        form_layout_online.addWidget(QLabel(t("common.emailAddress")))
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText(t("login.emailPlaceholder"))
        self.email_input.setMinimumHeight(40)
        form_layout_online.addWidget(self.email_input)

        # Password Input
        form_layout_online.addWidget(QLabel(t("common.password")))
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("••••••••")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_input.setMinimumHeight(40)
        form_layout_online.addWidget(self.pass_input)

        # Error Message
        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color: #d64545; font-size: 12px;")
        self.error_label.setVisible(False)
        form_layout_online.addWidget(self.error_label)

        # Login Button
        self.login_btn = QPushButton(t("login.loginBtn"))
        self.login_btn.setFixedHeight(45)
        self.login_btn.clicked.connect(self.handle_login)
        form_layout_online.addWidget(self.login_btn)

        # Separator
        sep_layout = QHBoxLayout()
        line1 = QFrame(); line1.setFrameShape(QFrame.Shape.HLine); line1.setStyleSheet("background: #1a3a30;")
        line2 = QFrame(); line2.setFrameShape(QFrame.Shape.HLine); line2.setStyleSheet("background: #1a3a30;")
        sep_layout.addWidget(line1)
        or_label = QLabel(t("login.orDivider"))
        or_label.setStyleSheet("color: #7abeab; font-size: 11px; padding: 0 10px;")
        sep_layout.addWidget(or_label)
        sep_layout.addWidget(line2)
        form_layout_online.addLayout(sep_layout)

        # Offline Button
        self.offline_mode_btn = QPushButton(t("login.offlineMode"))
        self.offline_mode_btn.setObjectName("Secondary")
        self.offline_mode_btn.setFixedHeight(40)
        self.offline_mode_btn.setStyleSheet("""
            QPushButton#Secondary {
                background-color: #1a3a30;
                color: #e8f5f0;
                border: 1px solid #1a3a30;
                border-radius: 6px;
            }
            QPushButton#Secondary:hover {
                background-color: #2a5a4a;
            }
        """)
        self.offline_mode_btn.clicked.connect(lambda: self.main_container.setCurrentIndex(1))
        form_layout_online.addWidget(self.offline_mode_btn)

        # Demo Hint
        demo_label = QLabel(t("login.demoCredentials"))
        demo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout_online.addWidget(demo_label)

        online_main_layout.addWidget(self.form_card_online)
        # Removed addStretch from inside card to keep it centered properly
        self.main_container.addWidget(self.online_view)

        # --- 2. OFFLINE ACTIVATION VIEW ---
        self.offline_view = QWidget()
        offline_main_layout = QVBoxLayout(self.offline_view)
        offline_main_layout.setContentsMargins(0, 0, 0, 0)

        self.form_card_offline = QFrame()
        self.form_card_offline.setObjectName("LoginFormCard")
        self.form_card_offline.setStyleSheet(self.form_card_online.styleSheet())
        form_layout_offline = QVBoxLayout(self.form_card_offline)
        form_layout_offline.setContentsMargins(30, 30, 30, 30)
        form_layout_offline.setSpacing(10)

        # Icon
        self.icon_label_off = QLabel()
        self.icon_label_off.setObjectName("OfflineIcon")
        self.icon_label_off.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout_offline.addWidget(self.icon_label_off)

        # Titles
        title_label_off = QLabel(t("login.offlineActivation"))
        title_label_off.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label_off.setStyleSheet("font-size: 24px; font-weight: 600; color: #e8f5f0;")
        form_layout_offline.addWidget(title_label_off)

        subtitle_label_off = QLabel(t("login.activateWithoutInternet"))
        subtitle_label_off.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout_offline.addWidget(subtitle_label_off)

        # Machine Code
        form_layout_offline.addWidget(QLabel(t("login.machineCode")))
        self.machine_code_input = QLineEdit("64af...3b12-98c1-da23") # Mocked hash
        self.machine_code_input.setReadOnly(True)
        self.machine_code_input.setStyleSheet("background-color: rgba(26, 58, 48, 0.3); color: #7abeab; font-family: monospace;")
        form_layout_offline.addWidget(self.machine_code_input)

        # Activation Input
        form_layout_offline.addWidget(QLabel(t("login.enterActivationCode")))
        self.activation_code_input = QLineEdit()
        self.activation_code_input.setPlaceholderText(t("login.activationCodePlaceholder"))
        self.activation_code_input.setMinimumHeight(40)
        form_layout_offline.addWidget(self.activation_code_input)

        # Verify Button
        self.verify_btn = QPushButton(t("login.verifyActivate"))
        self.verify_btn.setFixedHeight(45)
        self.verify_btn.clicked.connect(self.handle_offline_activation)
        form_layout_offline.addWidget(self.verify_btn)

        # Back to login
        self.back_btn = QPushButton(t("login.backToLogin"))
        self.back_btn.setObjectName("Ghost")
        self.back_btn.setStyleSheet("color: #7abeab; border: none; background: transparent;")
        self.back_btn.clicked.connect(lambda: self.main_container.setCurrentIndex(0))
        form_layout_offline.addWidget(self.back_btn)

        offline_main_layout.addWidget(self.form_card_offline)
        offline_main_layout.addStretch()
        self.main_container.addWidget(self.offline_view)
        # 3. Footer
        self.footer = self.create_footer()
        self.main_layout.addWidget(self.content_container, 1)
        self.main_layout.addWidget(self.footer)

    def create_top_bar(self):
        self.top_bar_frame = QFrame()
        self.top_bar_frame.setFixedHeight(50)
        # Style will be set in refresh_theme
        top_bar = self.top_bar_frame
        layout = QHBoxLayout(top_bar)
        layout.setContentsMargins(15, 0, 15, 0)

        # App Identity
        brand_layout = QHBoxLayout()
        icon = QLabel()
        pix = QPixmap("/home/nickx/Desktop/D-secure-png/sheild.png")
        if not pix.isNull():
            icon.setPixmap(pix.scaled(20, 20, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            icon.setText("🛡️")
        
        name = QLabel(t("appBar.appName"))
        name.setStyleSheet("font-weight: 600; color: #e8f5f0; border: none;")
        brand_layout.addWidget(icon)
        brand_layout.addWidget(name)
        layout.addLayout(brand_layout)

        layout.addStretch()

        # System Icons
        sys_layout = QHBoxLayout()
        wifi_btn = QPushButton()
        pix_wifi = QPixmap("/home/nickx/Desktop/D-secure-png/wifi.png")
        if not pix_wifi.isNull():
            wifi_btn.setIcon(QIcon(pix_wifi))
            wifi_btn.setIconSize(QSize(18, 18))
        else:
            wifi_btn.setText("📶")
        wifi_btn.setFixedSize(30, 30)
        wifi_btn.setStyleSheet("background: transparent; border: none;")
        wifi_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        wifi_btn.clicked.connect(lambda: self.parent.navigate("network_setup"))
        
        lan_btn = QPushButton()
        pix_lan = QPixmap("/home/nickx/Desktop/D-secure-png/lan.png")
        if not pix_lan.isNull():
            lan_btn.setIcon(QIcon(pix_lan))
            lan_btn.setIconSize(QSize(18, 18))
        else:
            lan_btn.setText("🔌")
        lan_btn.setFixedSize(30, 30)
        lan_btn.setStyleSheet("background: transparent; border: none;")
        lan_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        lan_btn.clicked.connect(lambda: self.parent.navigate("network_setup"))

        sys_layout.addWidget(wifi_btn)
        sys_layout.addWidget(lan_btn)
        layout.addLayout(sys_layout)

        sep = QFrame(); sep.setFixedWidth(1); sep.setStyleSheet("background: #1a3a30;")
        layout.addWidget(sep)

        self.status_label = QLabel(t("appBar.offlineLabel"))
        self.status_label.setStyleSheet("color: #7abeab; font-size: 12px; padding-left: 5px;")
        layout.addWidget(self.status_label)

        return top_bar

    def create_footer(self):
        footer = QFrame()
        footer.setFixedHeight(30)
        footer.setStyleSheet("background-color: #142028; border-top: 1px solid #1a3a30;")
        layout = QHBoxLayout(footer)
        layout.setContentsMargins(15, 0, 15, 0)
        
        status = QLabel("● " + t("login.statusAuth"))
        status.setStyleSheet("color: #7abeab; font-size: 11px;")
        layout.addWidget(status)
        layout.addStretch()
        
        version = QLabel("v3.2.1")
        version.setStyleSheet("color: #7abeab; font-size: 11px;")
        layout.addWidget(version)
        
        return footer

    def handle_login(self):
        email = self.email_input.text()
        password = self.pass_input.text()
        
        if email == "tech@dsecure.com" and password == "demo":
            self.error_label.setVisible(False)
            if self.parent and hasattr(self.parent, "show_loading"):
                self.parent.show_loading(t("login.authenticating"), 1500, lambda: self.parent.navigate("license_validation"))
            elif self.parent:
                self.parent.navigate("license_validation")
        else:
            self.error_label.setText(t("login.invalidCredentials"))
            self.error_label.setVisible(True)

    def handle_offline_activation(self):
        if self.parent and hasattr(self.parent, "show_loading"):
            self.parent.show_loading("Activating Offline...", 2000, lambda: self.parent.navigate("license_validation"))
        elif self.parent:
            self.parent.navigate("license_validation")

    def refresh_theme(self):
        c = theme_manager.get_colors()
        
        # 1. Update Icons
        if hasattr(self, "icon_label_online"):
            self.icon_label_online.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/sheild.png", 64))
        if hasattr(self, "icon_label_off"):
            self.icon_label_off.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/globe.png", 64))
        
        # 2. Card Styles - Restored matching SurfaceCard/LoginFormCard in QSS
        # No local setStyleSheet needed for #LoginFormCard as it's in global QSS
        
        # 3. Button Styles
        primary_btn = f"QPushButton {{ background-color: {c['primary']}; color: white; border: none; border-radius: 6px; font-weight: 700; font-size: 14px; padding: 12px; }} QPushButton:hover {{ background-color: {c['primary_hover']}; }}"
        secondary_btn = f"QPushButton {{ background-color: transparent; border: 1px solid {c['border']}; color: {c['text']}; border-radius: 6px; font-weight: 500; font-size: 13px; }} QPushButton:hover {{ background-color: {c['surface']}; border-color: {c['primary']}; }}"
        ghost_btn = f"QPushButton {{ background: transparent; border: none; color: {c['subtext']}; font-size: 13px; font-weight: 500; }} QPushButton:hover {{ color: {c['primary']}; }}"
        
        if hasattr(self, "login_btn"): self.login_btn.setStyleSheet(primary_btn)
        if hasattr(self, "verify_btn"): self.verify_btn.setStyleSheet(primary_btn)
        if hasattr(self, "offline_mode_btn"): self.offline_mode_btn.setStyleSheet(secondary_btn)
        if hasattr(self, "back_btn"): self.back_btn.setStyleSheet(ghost_btn)
        
        # 4. Input Styles
        input_style = f"QLineEdit {{ background-color: {c['bg']}; border: 1px solid {c['border']}; color: {c['text']}; border-radius: 6px; padding: 0 12px; font-size: 14px; }} QLineEdit:focus {{ border-color: {c['primary']}; }}"
        for le in self.findChildren(QLineEdit):
            le.setStyleSheet(input_style)
            
        # 5. Label Styles
        title_style = f"font-size: 20px; font-weight: 700; color: {c['text']}; border: none; background: transparent;"
        subtitle_style = f"font-size: 13px; color: {c['subtext']}; border: none; background: transparent;"
        caption_style = f"font-size: 12px; color: {c['text']}; font-weight: 600; border: none; background: transparent;"
        
        for lbl in self.findChildren(QLabel):
            if lbl.objectName() in ["LogoIcon", "OfflineIcon"]: continue
            txt = lbl.text()
            if t("login.authRequired") in txt or t("login.offlineActivation") in txt:
                lbl.setStyleSheet(title_style)
            elif t("login.enterCredentials") in txt or t("login.activateWithoutInternet") in txt:
                lbl.setStyleSheet(subtitle_style)
            elif any(k in txt for k in [t("common.emailAddress"), t("common.password"), t("login.machineCode"), t("login.enterActivationCode")]):
                lbl.setStyleSheet(caption_style)
            elif t("login.orDivider") in txt or t("login.demoCredentials") in txt:
                lbl.setStyleSheet(f"color: {c['subtext']}; font-size: 11px; font-weight: 500; border: none;")
            else:
                lbl.setStyleSheet(f"color: {c['text']}; border: none; background: transparent;")
        
        # 6. Top Bar & Footer
        if hasattr(self, "top_bar_frame"):
            self.top_bar_frame.setStyleSheet(f"background-color: {c['bg']}; border-bottom: 1px solid {c['border']};")
        if hasattr(self, "footer"):
            self.footer.setStyleSheet(f"background-color: {c['bg']}; border-top: 1px solid {c['border']};")
        
        # 7. Specific fixes
        if hasattr(self, "error_label"):
            self.error_label.setStyleSheet(f"color: {c['destructive']}; font-size: 12px; font-weight: 500; background: transparent;")
        if hasattr(self, "machine_code_input"):
            self.machine_code_input.setStyleSheet(f"background-color: {c['surface']}; border: 1px solid {c['border']}; color: {c['primary']}; font-family: monospace; padding: 8px; border-radius: 4px;")
