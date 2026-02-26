from qt_shim import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QProgressBar, Qt, QTimer, QPixmap, QIcon, QSize, QStackedWidget,
    QDialog, QLineEdit, QGridLayout, QPainter, QColor, QButtonGroup
)
from i18n import t
from theme_manager import theme_manager

class BootWelcomeScreen(QWidget):
    def __init__(self, parent=None):
        super(BootWelcomeScreen, self).__init__(parent)
        self.parent = parent
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.setSpacing(30)
        self.init_ui()

    def init_ui(self):
        c = theme_manager.get_colors()
        self.setStyleSheet(f"background-color: {c['bg']};")

        # Logo
        self.logo = QLabel()
        self.logo.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/sheild.png", 120))
        self.logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.logo)
        
        # Titles
        self.title = QLabel(t("appBar.appName"))
        self.title.setStyleSheet("font-size: 32px; font-weight: 700; color: #e8f5f0;")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.title)
        
        self.subtitle = QLabel(t("boot.edition"))
        self.subtitle.setStyleSheet("color: #7abeab; font-size: 16px;")
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.subtitle)
        
        # System Summary Box
        self.summ_box = QFrame()
        self.summ_box.setFixedWidth(400)
        self.summ_box.setStyleSheet("background: #142028; border: 1px solid #1a3a30; border-radius: 8px;")
        sb_layout = QVBoxLayout(self.summ_box)
        sb_layout.setContentsMargins(20, 20, 20, 20)
        
        def add_summary_item(label_key, icon_path):
            item_layout = QHBoxLayout()
            icon = QLabel()
            pix = QPixmap(icon_path)
            if not pix.isNull():
                icon.setPixmap(pix.scaled(20, 20, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            item_layout.addWidget(icon)
            
            lbl = QLabel(t(label_key))
            lbl.setStyleSheet("color: #7abeab; font-size: 12px; border: none;")
            item_layout.addWidget(lbl)
            item_layout.addStretch()
            return item_layout

        sum_label = QLabel(t("boot.systemSummary"))
        sum_label.setStyleSheet("color: #e8f5f0; font-weight: 600; border: none;")
        sb_layout.addWidget(sum_label)
        sb_layout.addLayout(add_summary_item("boot.bootMode", "/home/nickx/Desktop/D-secure-png/pc.png"))
        sb_layout.addLayout(add_summary_item("boot.memory", "/home/nickx/Desktop/D-secure-png/chip.png"))
        sb_layout.addLayout(add_summary_item("boot.cpu", "/home/nickx/Desktop/D-secure-png/hard-disk.png"))
        
        self.main_layout.addWidget(self.summ_box)
        
        # Start Button
        self.start_btn = QPushButton(t("boot.startBtn"))
        self.start_btn.setFixedSize(400, 50)
        self.start_btn.clicked.connect(self.handle_start)
        self.main_layout.addWidget(self.start_btn)
        
        # Loader (hidden initially)
        self.loader = QLabel(t("boot.detectingHardware"))
        self.loader.setStyleSheet("color: #0e7c66; font-weight: 600;")
        self.loader.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.loader.setVisible(False)
        self.main_layout.addWidget(self.loader)

    def handle_start(self):
        if self.parent and hasattr(self.parent, "show_loading"):
            self.parent.show_loading(t("boot.detectingHardware"), 2000, lambda: self.parent.navigate("network_setup"))
        else:
            self.start_btn.setVisible(False)
            self.loader.setVisible(True)
            QTimer.singleShot(1500, lambda: self.parent.navigate("network_setup"))

    def refresh_theme(self):
        c = theme_manager.get_colors()
        self.setStyleSheet(f"BootWelcomeScreen {{ background-color: {c['bg']}; }}")
        if hasattr(self, "logo"):
             self.logo.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/sheild.png", 120))
        if hasattr(self, "summ_box"):
            self.summ_box.setStyleSheet(f"background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 8px;")

class ConnectWifiDialog(QDialog):
    def __init__(self, network_name, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Connect to {network_name}")
        self.setFixedWidth(400)
        self.network_name = network_name
        self.init_ui()

    def init_ui(self):
        c = theme_manager.get_colors()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # Header
        header = QHBoxLayout()
        icon = QLabel(); icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/wifi.png", 24))
        header.addWidget(icon)
        title = QLabel(f"Connect to {self.network_name}")
        title.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {c['text']};")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        desc = QLabel("This is an open network. Click connect to join.")
        desc.setWordWrap(True)
        desc.setStyleSheet(f"color: {c['subtext']}; font-size: 13px;")
        layout.addWidget(desc)

        # Details Grid
        details = QFrame()
        details.setStyleSheet(f"background: {c['surface']}; border-radius: 8px; border: 1px solid {c['border']};")
        grid = QGridLayout(details)
        grid.setContentsMargins(15, 15, 15, 15)
        
        def add_row(row, label, value):
            l = QLabel(label); l.setStyleSheet(f"color: {c['subtext']}; font-size: 12px;")
            v = QLabel(value); v.setStyleSheet(f"color: {c['text']}; font-weight: 600; font-size: 12px;")
            grid.addWidget(l, row, 0)
            grid.addWidget(v, row, 1, Qt.AlignmentFlag.AlignRight)

        add_row(0, "Network", self.network_name)
        add_row(1, "Signal", "85% (Excellent)")
        add_row(2, "Band", "5 GHz")
        add_row(3, "Security", "WPA2 Enterprise")
        layout.addWidget(details)

        # Actions
        btns = QHBoxLayout()
        btns.addStretch()
        cancel = QPushButton("Cancel")
        cancel.setObjectName("Secondary")
        cancel.setFixedSize(100, 40)
        cancel.clicked.connect(self.reject)
        
        self.connect_btn = QPushButton("Connect")
        self.connect_btn.setFixedSize(100, 40)
        self.connect_btn.setStyleSheet(f"background-color: {c['primary']}; font-weight: 700;")
        self.connect_btn.clicked.connect(self.accept)
        
        btns.addWidget(cancel)
        btns.addWidget(self.connect_btn)
        layout.addLayout(btns)

class NetworkSetupScreen(QWidget):
    def __init__(self, parent=None):
        super(NetworkSetupScreen, self).__init__(parent)
        self.parent = parent
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.init_ui()

    def init_ui(self):
        c = theme_manager.get_colors()
        self.setStyleSheet(f"background-color: {c['bg']};")
        
        self.dialog_frame = QFrame()
        self.dialog_frame.setFixedWidth(500)
        self.dialog_frame.setStyleSheet(f"background-color: {c['surface']}; border: 1px solid {c['border']}; border-radius: 12px;")
        dialog_layout = QVBoxLayout(self.dialog_frame)
        dialog_layout.setContentsMargins(30, 30, 30, 30)
        dialog_layout.setSpacing(20)

        header = QHBoxLayout()
        self.title_icon = QLabel(); self.title_icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/wifi.png", 20))
        header.addWidget(self.title_icon)
        self.title_lbl = QLabel(t("dashboard.networkConnection"))
        self.title_lbl.setStyleSheet(f"font-size: 18px; font-weight: 600; color: {c['text']}; border: none;")
        header.addWidget(self.title_lbl); header.addStretch()
        close_btn = QLabel("✕"); close_btn.setStyleSheet(f"color: {c['subtext']}; font-size: 16px; border: none;")
        header.addWidget(close_btn); dialog_layout.addLayout(header)
        
        self.subtitle_lbl = QLabel("Connect to a network before logging in, or skip to continue offline.")
        self.subtitle_lbl.setWordWrap(True); self.subtitle_lbl.setStyleSheet(f"color: {c['subtext']}; font-size: 12px; border: none;")
        dialog_layout.addWidget(self.subtitle_lbl)

        tabs = QHBoxLayout()
        self.wifi_tab = QPushButton("  Wi-Fi"); self.wifi_tab.setCheckable(True); self.wifi_tab.setChecked(True)
        self.lan_tab = QPushButton("  LAN / Ethernet"); self.lan_tab.setCheckable(True)
        self.wifi_tab.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.lan_tab.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        
        self.tab_group = QButtonGroup(self)
        self.tab_group.setExclusive(True)
        self.tab_group.addButton(self.wifi_tab)
        self.tab_group.addButton(self.lan_tab)
        
        self.apply_tab_styles()
        tabs.addWidget(self.wifi_tab, 1); tabs.addWidget(self.lan_tab, 1)
        dialog_layout.addLayout(tabs)

        self.tab_container = QStackedWidget()
        
        # --- Wi-Fi View ---
        self.wifi_view = QWidget()
        wifi_layout = QVBoxLayout(self.wifi_view)
        wifi_layout.setContentsMargins(0, 0, 0, 0)
        wifi_layout.setSpacing(10)
        
        list_header = QHBoxLayout()
        list_label = QLabel("Available Networks"); list_label.setStyleSheet(f"font-size: 12px; color: {c['subtext']}; border: none;")
        list_header.addWidget(list_label); list_header.addStretch()
        
        self.rescan_btn = QPushButton()
        self.rescan_btn.setFixedSize(24, 24)
        self.rescan_btn.setObjectName("Secondary")
        self.rescan_btn.setIcon(QIcon(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/refresh.png", 14)))
        self.rescan_btn.clicked.connect(self.handle_rescan)
        list_header.addWidget(self.rescan_btn); wifi_layout.addLayout(list_header)
        
        self.net_list_frame = QFrame(); self.net_list_frame.setStyleSheet(f"border: 1px solid {c['border']}; border-radius: 6px; background: transparent;")
        self.net_list_layout = QVBoxLayout(self.net_list_frame); self.net_list_layout.setSpacing(2); self.net_list_layout.setContentsMargins(2, 2, 2, 2)
        wifi_layout.addWidget(self.net_list_frame)
        self.tab_container.addWidget(self.wifi_view)
        
        # --- LAN View ---
        self.lan_view = QWidget()
        lan_layout = QVBoxLayout(self.lan_view)
        lan_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lan_layout.setSpacing(15)
        lan_icon = QLabel(); lan_icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/lan.png", 48))
        lan_layout.addWidget(lan_icon, alignment=Qt.AlignmentFlag.AlignCenter)
        lan_status = QLabel("Ethernet Cable Disconnected")
        lan_status.setStyleSheet(f"color: {c['subtext']}; font-weight: 500;")
        lan_layout.addWidget(lan_status, alignment=Qt.AlignmentFlag.AlignCenter)
        self.tab_container.addWidget(self.lan_view)
        
        dialog_layout.addWidget(self.tab_container)
        
        self.wifi_tab.clicked.connect(lambda: self.switch_tab(0))
        self.lan_tab.clicked.connect(lambda: self.switch_tab(1))
        
        self.refresh_wifi_list()
        
        actions = QHBoxLayout(); actions.addStretch()
        self.skip_btn = QPushButton("Skip"); self.skip_btn.setFixedSize(80, 35); self.skip_btn.clicked.connect(lambda: self.parent.navigate("login"))
        self.skip_btn.setObjectName("Secondary")
        actions.addWidget(self.skip_btn); dialog_layout.addLayout(actions)
        self.main_layout.addWidget(self.dialog_frame, alignment=Qt.AlignmentFlag.AlignCenter)

    def switch_tab(self, index):
        self.wifi_tab.setChecked(index == 0)
        self.lan_tab.setChecked(index == 1)
        self.tab_container.setCurrentIndex(index)
        self.apply_tab_styles()

    def refresh_wifi_list(self):
        # Clear existing
        while self.net_list_layout.count():
            item = self.net_list_layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()

        networks = [
            ("SecureTech-Corp", "5 GHz", "/home/nickx/Desktop/D-secure-png/wifi.png", True),
            ("DSec-Lab-5G", "5 GHz", "/home/nickx/Desktop/D-secure-png/lock.png", True),
            ("Guest-Network", "2.4 GHz", "/home/nickx/Desktop/D-secure-png/weak-netwrok.png", False),
        ]
        c = theme_manager.get_colors()
        for name, freq, ico, locked in networks:
            btn = QPushButton()
            btn.setMinimumHeight(45)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: transparent; border: none; border-radius: 4px; text-align: left; padding: 0 10px;
                }}
                QPushButton:hover {{
                    background: {c['surface']};
                }}
            """)
            lay = QHBoxLayout(btn)
            lay.setContentsMargins(10, 0, 10, 0)
            
            sig = QLabel(); sig.setPixmap(theme_manager.get_icon(ico, 14)); lay.addWidget(sig)
            n_lbl = QLabel(name); n_lbl.setStyleSheet(f"font-size: 13px; color: {c['text']}; font-weight: 500;"); lay.addWidget(n_lbl)
            if locked:
                lock = QLabel(); lock.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/lock.png", 10)); lay.addWidget(lock)
            lay.addStretch()
            f_lbl = QLabel(freq); f_lbl.setStyleSheet(f"font-size: 11px; color: {c['subtext']};"); lay.addWidget(f_lbl)
            
            btn.clicked.connect(lambda checked, n=name: self.open_connect_dialog(n))
            self.net_list_layout.addWidget(btn)

    def handle_rescan(self):
        if self.parent and hasattr(self.parent, "show_loading"):
            self.parent.show_loading("Scanning for networks...", 1500, self.refresh_wifi_list)
        else:
            self.refresh_wifi_list()

    def open_connect_dialog(self, name):
        dialog = ConnectWifiDialog(name, self.window())
        if dialog.exec() == QDialog.DialogCode.Accepted:
            if self.parent and hasattr(self.parent, "show_loading"):
                self.parent.show_loading(f"Connecting to {name}...", 2000, lambda: self.parent.navigate("login"))
            else:
                self.parent.navigate("login")

    def apply_tab_styles(self):
        c = theme_manager.get_colors()
        tab_style = f"QPushButton {{ background-color: {c['bg']}; border: 1px solid {c['border']}; border-radius: 6px; padding: 10px; color: {c['subtext']}; }} QPushButton:checked {{ background-color: {c['surface']}; border-color: {c['primary']}; color: {c['text']}; }}"
        self.wifi_tab.setStyleSheet(tab_style); self.lan_tab.setStyleSheet(tab_style)
        self.wifi_tab.setIcon(QIcon(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/wifi.png", 14)))
        self.lan_tab.setIcon(QIcon(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/lan.png", 14)))

    def refresh_theme(self):
        c = theme_manager.get_colors()
        self.setStyleSheet(f"NetworkSetupScreen {{ background-color: {c['bg']}; }}")
        if hasattr(self, "dialog_frame"):
            self.dialog_frame.setStyleSheet(f"background-color: {c['surface']}; border: 1px solid {c['border']}; border-radius: 12px;")
            self.title_lbl.setStyleSheet(f"font-size: 18px; font-weight: 600; color: {c['text']}; border: none;")
            self.subtitle_lbl.setStyleSheet(f"color: {c['subtext']}; font-size: 12px; border: none;")
            self.title_icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/wifi.png", 20))
            self.net_list_frame.setStyleSheet(f"border: 1px solid {c['border']}; border-radius: 6px; background: transparent;")
            self.apply_tab_styles()
            self.refresh_wifi_list()

class LicenseValidationScreen(QWidget):
    def __init__(self, parent=None):
        super(LicenseValidationScreen, self).__init__(parent)
        self.parent = parent
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.init_ui()

    def init_ui(self):
        c = theme_manager.get_colors()
        self.setStyleSheet(f"background-color: {c['bg']};")
        
        self.validating_widget = QWidget(); self.validating_widget.setFixedWidth(450)
        vw_layout = QVBoxLayout(self.validating_widget); vw_layout.setAlignment(Qt.AlignmentFlag.AlignCenter); vw_layout.setSpacing(30)
        
        self.load_icon = QLabel()
        self.load_icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/key.png", 80))
        vw_layout.addWidget(self.load_icon, alignment=Qt.AlignmentFlag.AlignCenter)
        
        self.load_text = QLabel(t("license.validating"))
        self.load_text.setStyleSheet(f"font-size: 24px; font-weight: 600; color: {c['text']};")
        vw_layout.addWidget(self.load_text, alignment=Qt.AlignmentFlag.AlignCenter)
        
        self.prog_bar_loading = QProgressBar()
        self.prog_bar_loading.setRange(0, 0)
        self.prog_bar_loading.setFixedHeight(4)
        self.prog_bar_loading.setTextVisible(False)
        self.prog_bar_loading.setStyleSheet(f"QProgressBar {{ background-color: {c['border']}; border: none; }} QProgressBar::chunk {{ background-color: {c['primary']}; }}")
        vw_layout.addWidget(self.prog_bar_loading); self.main_layout.addWidget(self.validating_widget)
        
        self.result_widget = QWidget(); self.result_widget.setFixedWidth(450); self.result_widget.setVisible(False)
        rw_layout = QVBoxLayout(self.result_widget); rw_layout.setSpacing(25); rw_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.res_icon = QLabel()
        # Use verified.png and tint with success color
        pix = theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/verify.png", 80)
        # Apply success color tint specifically for this icon
        if not pix.isNull():
            tinted = QPixmap(pix.size())
            tinted.fill(Qt.GlobalColor.transparent)
            painter = QPainter(tinted)
            painter.drawPixmap(0, 0, pix)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
            painter.fillRect(tinted.rect(), QColor(c['success']))
            painter.end()
            self.res_icon.setPixmap(tinted)
            
        rw_layout.addWidget(self.res_icon, alignment=Qt.AlignmentFlag.AlignCenter)
        self.res_title = QLabel(t("license.validated"))
        self.res_title.setStyleSheet(f"font-size: 24px; font-weight: 600; color: {c['text']};")
        self.res_title.setAlignment(Qt.AlignmentFlag.AlignCenter); rw_layout.addWidget(self.res_title)
        
        self.card = QFrame(); self.card.setFixedWidth(400)
        self.card.setStyleSheet(f"background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 12px;")
        
        c_layout = QVBoxLayout(self.card); c_layout.setContentsMargins(20, 20, 20, 20); c_layout.setSpacing(15)
        acct_label = QLabel(t("license.accountInfo"))
        acct_label.setStyleSheet(f"color: {c['subtext']}; font-size: 11px; text-transform: uppercase; border: none;"); c_layout.addWidget(acct_label)
        
        def add_info_row(label, val, icon_text="●"):
            row = QHBoxLayout()
            lbl = QLabel(f"<span style='color: {c['primary']};'>{icon_text}</span> {label}")
            lbl.setStyleSheet(f"color: {c['text']}; font-weight: 600; border: none;")
            val_lbl = QLabel(val)
            val_lbl.setStyleSheet(f"color: {c['subtext']}; border: none;")
            row.addWidget(lbl); row.addStretch(); row.addWidget(val_lbl); return row
            
        c_layout.addLayout(add_info_row("SecureTech Solutions", "Enterprise"))
        c_layout.addLayout(add_info_row("License Key", "Valid until 2026", "✓"))
        
        alloc_label = QLabel(t("license.wipeAllocation"))
        alloc_label.setStyleSheet(f"color: {c['subtext']}; font-size: 11px; margin-top: 10px; border: none;"); c_layout.addWidget(alloc_label)
        
        self.prog_bar = QProgressBar()
        self.prog_bar.setRange(0, 100); self.prog_bar.setValue(47); self.prog_bar.setFixedHeight(8); self.prog_bar.setTextVisible(False)
        self.prog_bar.setStyleSheet(f"QProgressBar {{ background-color: {c['bg']}; border: none; border-radius: 4px; }} QProgressBar::chunk {{ background-color: {c['primary']}; border-radius: 4px; }}")
        c_layout.addWidget(self.prog_bar); rw_layout.addWidget(self.card)
        
        self.cont_btn = QPushButton(t("license.continueToDashboard"))
        self.cont_btn.setFixedSize(300, 50); self.cont_btn.clicked.connect(lambda: self.parent.navigate("dashboard"))
        rw_layout.addWidget(self.cont_btn, alignment=Qt.AlignmentFlag.AlignCenter); self.main_layout.addWidget(self.result_widget)
        QTimer.singleShot(2000, self.show_result)

    def show_result(self):
        self.validating_widget.setVisible(False)
        self.result_widget.setVisible(True)
        self.refresh_theme()

    def refresh_theme(self):
        c = theme_manager.get_colors()
        self.setStyleSheet(f"LicenseValidationScreen {{ background-color: {c['bg']}; }}")
        if hasattr(self, "load_icon"):
            self.load_icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/key.png", 80))
        if hasattr(self, "load_text"):
            self.load_text.setStyleSheet(f"font-size: 24px; font-weight: 600; color: {c['text']};")
        if hasattr(self, "prog_bar_loading"):
            self.prog_bar_loading.setStyleSheet(f"QProgressBar {{ background-color: {c['border']}; border: none; }} QProgressBar::chunk {{ background-color: {c['primary']}; }}")
        
        if hasattr(self, "res_icon"):
            pix = theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/verify.png", 80)
            if not pix.isNull():
                tinted = QPixmap(pix.size())
                tinted.fill(Qt.GlobalColor.transparent)
                painter = QPainter(tinted)
                painter.drawPixmap(0, 0, pix)
                painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
                painter.fillRect(tinted.rect(), QColor(c['success']))
                painter.end()
                self.res_icon.setPixmap(tinted)
        
        if hasattr(self, "res_title"):
            self.res_title.setStyleSheet(f"font-size: 24px; font-weight: 600; color: {c['text']};")
        if hasattr(self, "card"):
            self.card.setStyleSheet(f"background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 12px;")
        if hasattr(self, "prog_bar"):
            self.prog_bar.setStyleSheet(f"QProgressBar {{ background-color: {c['bg']}; border: none; border-radius: 4px; }} QProgressBar::chunk {{ background-color: {c['primary']}; border-radius: 4px; }}")

class LoadingOverlay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(parent.size() if parent else QSize(1024, 768))
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)
        # Avoid direct stylesheet for transparency to ensure correct layered painting
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter); layout.setSpacing(20)
        
        self.spinner = QLabel()
        self.spinner.setFixedSize(120, 120)
        self.spinner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.spinner, alignment=Qt.AlignmentFlag.AlignCenter)
        
        c = theme_manager.get_colors()
        self.msg = QLabel("Processing...")
        self.msg.setStyleSheet(f"color: {c['text']}; font-size: 18px; font-weight: 500; border: none;")
        layout.addWidget(self.msg, alignment=Qt.AlignmentFlag.AlignCenter)
        
        self.timer = QTimer(self); self.rotation = 0; self.timer.timeout.connect(self.rotate_spinner)
        self.hide()

    def paintEvent(self, event):
        painter = QPainter(self)
        c = theme_manager.get_colors()
        bg = QColor(c['bg'])
        bg.setAlpha(210) # Semi-transparent
        painter.fillRect(self.rect(), bg)
        painter.end()

    def start(self, message="Processing..."):
        self.msg.setText(message)
        self.show()
        self.raise_()
        self.timer.start(50)

    def stop(self):
        self.timer.stop()
        self.hide()

    def rotate_spinner(self):
        self.rotation = (self.rotation + 15) % 360
        from qt_shim import QPainter, QPixmap
        
        if not hasattr(self, "_orig_pixmap") or self._orig_pixmap.isNull():
            self._orig_pixmap = theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/refresh.png", 64)
            
        if self._orig_pixmap.isNull():
            return

        size = 120
        buffer = QPixmap(size, size)
        buffer.fill(Qt.GlobalColor.transparent)
        
        painter = QPainter(buffer)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.translate(size/2, size/2)
        painter.rotate(self.rotation)
        pw, ph = self._orig_pixmap.width(), self._orig_pixmap.height()
        painter.drawPixmap(int(-pw/2), int(-ph/2), self._orig_pixmap)
        painter.end()
        
        self.spinner.setPixmap(buffer)

    def resizeEvent(self, event):
        if self.parent():
            self.setFixedSize(self.parent().size())
        super().resizeEvent(event)
