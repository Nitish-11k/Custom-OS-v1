import time
from qt_shim import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QProgressBar, QLineEdit,
    QComboBox, QScrollArea, QStackedWidget, QListWidget,
    Qt, QSize, QTimer, QPixmap, QIcon, QButtonGroup
)
from i18n import t
from theme_manager import theme_manager

class DriveEraseScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.step = 1
        self.selected_drive = None
        self.wipe_method = None
        self.verification = None
        self.indicator_labels = [] # Initialize early to avoid AttributeError
        self.init_ui()
    def init_ui(self):
        # Main Layout
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        # 1. Scroll Area for entire content
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setStyleSheet("background: transparent;")
        
        self.scroll_content = QWidget()
        self.scroll_content.setStyleSheet("background: transparent;")
        self.scroll_layout = QHBoxLayout(self.scroll_content)
        self.scroll_layout.setContentsMargins(0, 0, 0, 0)
        
        # Centering Wrapper
        self.scroll_layout.addStretch(1)
        
        self.centered_content = QWidget()
        self.centered_content.setMaximumWidth(1000)
        self.centered_content.setMinimumWidth(800)
        self.centered_content.setStyleSheet("background: transparent;")
        self.c_layout = QVBoxLayout(self.centered_content)
        self.c_layout.setContentsMargins(20, 0, 20, 40)
        self.c_layout.setSpacing(32)
        
        # 2. Main content stack (the steps)
        self.step_stack = QStackedWidget()
        
        # Steps
        self.step0_widget = self.create_step_scanning()
        self.step1_widget = self.create_step1()
        self.step2_widget = self.create_step2()
        self.step3_widget = self.create_step3()
        self.step4_widget = self.create_step4()
        self.step5_widget = self.create_step5()
        
        self.step_stack.addWidget(self.step0_widget)
        self.step_stack.addWidget(self.step1_widget)
        self.step_stack.addWidget(self.step2_widget)
        self.step_stack.addWidget(self.step3_widget)
        self.step_stack.addWidget(self.step4_widget)
        self.step_stack.addWidget(self.step5_widget)

        self.indicator_layout = self.create_step_indicator()
        self.c_layout.addLayout(self.indicator_layout)
        self.c_layout.addWidget(self.step_stack)
        
        self.scroll_layout.addWidget(self.centered_content)
        self.scroll_layout.addStretch(1)
        
        self.scroll_area.setWidget(self.scroll_content)
        self.layout.addWidget(self.scroll_area)
        self.refresh_theme()
        
    def showEvent(self, event):
        super().showEvent(event)
        if not hasattr(self, "_initial_loaded"):
            self._initial_loaded = True
            # Start local scanning animation
            self.step_stack.setCurrentIndex(0)
            QTimer.singleShot(2000, self._finish_initial_load)

    def _finish_initial_load(self):
        self.step = 1
        self.update_indicators()
        self.step_stack.setCurrentIndex(1)
        self.refresh_theme()

    def create_step_scanning(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)
        
        self.scan_spinner = QLabel()
        self.scan_spinner.setFixedSize(80, 80)
        self.scan_spinner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # We'll use a timer for this local spinner too
        self.scan_rotation = 0
        self.scan_timer = QTimer(self)
        self.scan_timer.timeout.connect(self._rotate_scan_spinner)
        self.scan_timer.start(50)
        layout.addWidget(self.scan_spinner)
        
        c = theme_manager.get_colors()
        msg_box = QVBoxLayout()
        scan_title = QLabel(t("driveErase.detectingDevices"))
        scan_title.setStyleSheet(f"font-size: 18px; font-weight: 600; color: {c['primary']};")
        scan_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        scan_sub = QLabel("Scanning system buses and storage devices...")
        scan_sub.setStyleSheet(f"color: {c['subtext']}; font-size: 13px;")
        scan_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        msg_box.addWidget(scan_title)
        msg_box.addWidget(scan_sub)
        layout.addLayout(msg_box)
        
        return widget

    def _rotate_scan_spinner(self):
        self.scan_rotation = (self.scan_rotation + 15) % 360
        from qt_shim import QPainter, QPixmap
        pix = theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/refresh.png", 48)
        if pix.isNull(): return
        
        size = 80
        buffer = QPixmap(size, size)
        buffer.fill(Qt.GlobalColor.transparent)
        painter = QPainter(buffer)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.translate(size/2, size/2)
        painter.rotate(self.scan_rotation)
        painter.drawPixmap(-24, -24, pix)
        painter.end()
        self.scan_spinner.setPixmap(buffer)

    # --- Step Indicator UI ---
    def create_step_indicator(self):
        layout = QHBoxLayout()
        layout.setSpacing(10)
        
        self.indicator_labels = []
        step_keys = [
            'driveErase.steps.driveDetection',
            'driveErase.steps.wipeConfig',
            'driveErase.steps.destructiveConfirm',
            'driveErase.steps.wipeProgress',
            'driveErase.steps.completion',
        ]
        
        for i, key in enumerate(step_keys):
            if i > 0:
                sep = QFrame(); sep.setFixedHeight(1); sep.setStyleSheet("background: #1a3a30;")
                layout.addWidget(sep, 1)
                
            container = QHBoxLayout()
            num_label = QLabel(str(i+1))
            num_label.setFixedSize(28, 28)
            num_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            num_label.setObjectName(f"StepNum_{i+1}")
            
            text_label = QLabel(t(key))
            text_label.setStyleSheet("font-size: 11px;")
            
            container.addWidget(num_label)
            container.addWidget(text_label)
            layout.addLayout(container)
            self.indicator_labels.append((num_label, text_label))
            
        self.update_indicators()
        return layout

    def update_indicators(self):
        c = theme_manager.get_colors()
        for i, (num, text) in enumerate(self.indicator_labels):
            idx = i + 1
            if idx == self.step:
                num.setStyleSheet(f"background: {c['primary']}; color: white; border-radius: 14px; font-weight: 600;")
                text.setStyleSheet(f"color: {c['text']}; font-weight: 600;")
            elif idx < self.step:
                num.setStyleSheet(f"background: rgba(14, 124, 102, 0.2); color: {c['primary']}; border-radius: 14px;")
                num.setText("✓")
                text.setStyleSheet(f"color: {c['subtext']};")
            else:
                num.setStyleSheet(f"background: {c['surface']}; color: {c['subtext']}; border-radius: 14px; border: 1px solid {c['border']};")
                num.setText(str(idx))
                text.setStyleSheet(f"color: {c['subtext']};")

    # --- Step 1: Drive Detection UI ---
    def create_step1(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        c = theme_manager.get_colors()
        title = QLabel(t("driveErase.selectDrive"))
        title.setStyleSheet(f"font-size: 24px; font-weight: 700; color: {c['text']}; border: none;")
        layout.addWidget(title)
        
        desc = QLabel(t("driveErase.selectDriveDesc"))
        desc.setStyleSheet(f"color: {c['subtext']}; font-size: 13px; border: none;")
        layout.addWidget(desc)
        
        layout.addSpacing(10) # Minimal gap
        
        # 1. System Drive Warning
        self.warning_banner = QFrame()
        self.warning_banner.setObjectName("WarningBanner")
        wb_layout = QHBoxLayout(self.warning_banner)
        wb_layout.setContentsMargins(15, 10, 15, 10)
        
        warn_icon = QLabel()
        warn_icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/error.png", 20))
        wb_layout.addWidget(warn_icon)
        
        warn_text = QVBoxLayout()
        warn_title = QLabel("System Drive Warning")
        warn_title.setStyleSheet("font-weight: 600; color: #f2c94c; border: none;")
        warn_desc = QLabel("Drives marked as SYSTEM contain the current boot environment. Wiping will make the system unbootable.")
        warn_desc.setStyleSheet("color: rgba(242, 201, 76, 0.8); font-size: 11px; border: none;")
        warn_text.addWidget(warn_title)
        warn_text.addWidget(warn_desc)
        wb_layout.addLayout(warn_text)
        wb_layout.addStretch()
        
        self.warning_banner.setStyleSheet("""
            QFrame#WarningBanner {
                background-color: rgba(242, 201, 76, 0.05);
                border: 1px solid rgba(242, 201, 76, 0.2);
                border-radius: 8px;
            }
        """)
        layout.addWidget(self.warning_banner)

        # 2. Drive List (Custom Cards)
        self.drive_container = QFrame()
        self.drive_layout = QVBoxLayout(self.drive_container)
        self.drive_layout.setSpacing(10)
        self.drive_layout.setContentsMargins(0, 0, 0, 0)
        
        self.drive_group = QButtonGroup(self)
        self.drive_group.setExclusive(True)
        
        # Mocking drives
        self.drives = [
            {"id": "nvme0", "model": "Samsung 970 EVO Plus", "cap": "1 TB", "type": "NVMe", "sys": True, "sn": "S1P2NF8N123456"},
            {"id": "sata0", "model": "WD Blue 3D NAND", "cap": "512 GB", "type": "SATA", "sn": "WD-NXA1E123456789"},
            {"id": "usb0", "model": "SanDisk Ultra USB 3.0", "cap": "1 TB", "type": "USB", "sn": "USB-0401234567890"},
        ]
        
        for d in self.drives:
            card = self.create_drive_card(d)
            self.drive_layout.addWidget(card)
            self.drive_group.addButton(card)
            
        layout.addWidget(self.drive_container)
        
        # Local Loading Overlay for Drives
        self.drive_overlay = QFrame(self.drive_container)
        self.drive_overlay.setObjectName("LocalOverlay")
        self.drive_overlay.hide()
        d_overlay_lay = QVBoxLayout(self.drive_overlay)
        d_overlay_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.drive_spinner = QLabel("Enumerating Drives...")
        self.drive_spinner.setStyleSheet("color: white; font-weight: 600;")
        d_overlay_lay.addWidget(self.drive_spinner)
        
        # Actions
        btn_layout = QHBoxLayout()
        self.rescan_btn = QPushButton("  " + t("driveErase.rescanDrives"))
        self.rescan_btn.setIcon(QIcon(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/refresh.png", 16)))
        self.rescan_btn.setObjectName("Secondary")
        self.rescan_btn.setMinimumHeight(45)
        self.rescan_btn.clicked.connect(self.handle_rescan)
        btn_layout.addWidget(self.rescan_btn)
        
        self.next_btn = QPushButton(t("driveErase.continueWithDrive"))
        self.next_btn.setMinimumHeight(45)
        # Explicit primary color for visibility
        self.next_btn.clicked.connect(self.go_to_step2)
        btn_layout.addWidget(self.next_btn, 1)
        layout.addLayout(btn_layout)
        
        layout.addStretch() # Push everything up
        return widget

    def create_drive_card(self, d):
        card = QPushButton() # Use button for selection
        card.setCheckable(True)
        card.setMinimumHeight(70)
        card.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        c = theme_manager.get_colors()
        
        layout = QHBoxLayout(card)
        layout.setContentsMargins(15, 10, 15, 10)
        
        icon = QLabel()
        icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/hard-disk.png", 24))
        layout.addWidget(icon)
        
        info = QVBoxLayout()
        model = QLabel(d['model'])
        model.setStyleSheet("font-weight: 600; font-size: 13px; border: none;")
        sn = QLabel(d.get('sn', 'Unknown S/N'))
        sn.setStyleSheet(f"color: {c['subtext']}; font-size: 11px; border: none;")
        info.addWidget(model)
        info.addWidget(sn)
        layout.addLayout(info)
        
        layout.addStretch()
        
        cap = QLabel(d['cap'])
        cap.setStyleSheet(f"color: {c['subtext']}; font-size: 12px; border: none;")
        layout.addWidget(cap)
        
        type_lbl = QLabel(d['type'])
        type_lbl.setStyleSheet(f"background: {c['border']}; color: {c['text']}; padding: 2px 8px; border-radius: 4px; font-size: 10px; border: none;")
        layout.addWidget(type_lbl)
        
        if d.get('sys'):
            sys_badge = QLabel("SYSTEM")
            sys_badge.setStyleSheet("background: #f2c94c; color: #000; padding: 2px 8px; border-radius: 4px; font-size: 10px; font-weight: 700; border: none;")
            layout.addWidget(sys_badge)
            
        card.setStyleSheet(f"""
            QPushButton {{
                background-color: {c['surface']};
                border: 1px solid {c['border']};
                border-radius: 8px;
                text-align: left;
            }}
            QPushButton:hover {{
                border-color: {c['primary']};
            }}
            QPushButton:checked {{
                border-color: {c['primary']};
                background-color: rgba(14, 124, 102, 0.05);
            }}
        """)
        return card

    # --- Step 2: Configuration UI ---
    def create_step2(self):
        c = theme_manager.get_colors()
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(25)
        layout.setContentsMargins(50, 20, 50, 20)
        
        header = QVBoxLayout()
        title = QLabel(t("driveErase.configureWipe"))
        title.setStyleSheet(f"font-size: 22px; font-weight: 600; color: {c['text']}; border: none;")
        subtitle = QLabel("Select your preferred data sanitization method and verification level.")
        subtitle.setStyleSheet(f"color: {c['subtext']}; font-size: 13px; border: none;")
        header.addWidget(title)
        header.addWidget(subtitle)
        layout.addLayout(header)
        
        self.config_card = QFrame()
        self.config_card.setStyleSheet(f"""
            QFrame {{
                background-color: {c['surface']};
                border: 1px solid {c['border']};
                border-radius: 12px;
            }}
        """)
        form_layout = QVBoxLayout(self.config_card)
        form_layout.setContentsMargins(30, 30, 30, 30)
        form_layout.setSpacing(20)
        
        # Method Selection
        method_group = QVBoxLayout()
        method_label = QLabel(t("driveErase.erasureMethod"))
        method_label.setStyleSheet(f"font-weight: 600; font-size: 12px; color: {c['text']}; border: none;")
        method_group.addWidget(method_label)
        
        self.method_combo = QComboBox()
        self.method_combo.addItems([
            "NIST SP 800-88 Rev1 (Purge)",
            "DoD 5220.22-M (3-pass)",
            "DoD 5220.22-M (7-pass)",
            "Gutmann (35-pass)"
        ])
        self.method_combo.setMinimumHeight(45)
        method_group.addWidget(self.method_combo)
        form_layout.addLayout(method_group)
        
        # Verification Selection
        verify_group = QVBoxLayout()
        verify_label = QLabel(t("driveErase.verificationLevel"))
        verify_label.setStyleSheet(f"font-weight: 600; font-size: 12px; color: {c['text']}; border: none;")
        verify_group.addWidget(verify_label)
        
        self.verify_combo = QComboBox()
        self.verify_combo.addItems([
            t("driveErase.fullVerification"),
            t("driveErase.sampleVerification"),
            t("driveErase.noVerification")
        ])
        self.verify_combo.setMinimumHeight(45)
        verify_group.addWidget(self.verify_combo)
        form_layout.addLayout(verify_group)

        # Quick Tip
        tip = QFrame()
        tip.setStyleSheet(f"background: rgba(14, 124, 102, 0.05); border: 1px solid rgba(14, 124, 102, 0.1); border-radius: 6px;")
        tip_layout = QHBoxLayout(tip)
        tip_icon = QLabel()
        tip_icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/chip.png", 16))
        tip_layout.addWidget(tip_icon)
        tip_text = QLabel("NIST SP 800-88 is recommended for modern SSDs and NVMe drives.")
        tip_text.setStyleSheet(f"color: {c['primary']}; font-size: 11px; border: none;")
        tip_layout.addWidget(tip_text)
        tip_layout.addStretch()
        form_layout.addWidget(tip)
        
        layout.addWidget(self.config_card)
        
        # Actions
        btn_layout = QHBoxLayout()
        self.back_to_1 = QPushButton(t("common.back"))
        self.back_to_1.setObjectName("Secondary")
        self.back_to_1.setMinimumHeight(45)
        self.back_to_1.clicked.connect(self.go_to_step1)
        btn_layout.addWidget(self.back_to_1, 1)
        
        self.to_confirm_btn = QPushButton(t("driveErase.proceedToConfirm"))
        self.to_confirm_btn.setMinimumHeight(45)
        self.to_confirm_btn.clicked.connect(self.go_to_step3)
        btn_layout.addWidget(self.to_confirm_btn, 2)
        layout.addLayout(btn_layout)
        
        return widget

    # --- Step 3: Confirmation UI ---
    def create_step3(self):
        c = theme_manager.get_colors()
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(30)
        
        self.danger_card = QFrame()
        self.danger_card.setFixedWidth(550)
        self.danger_card.setStyleSheet(f"""
            QFrame {{
                background-color: {c['surface']};
                border: 2px solid #d64545;
                border-radius: 12px;
            }}
        """)
        db_layout = QVBoxLayout(self.danger_card)
        db_layout.setContentsMargins(40, 40, 40, 40)
        db_layout.setSpacing(25)
        
        header_layout = QVBoxLayout()
        self.warn_icon = QLabel()
        self.warn_icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/error.png", 64))
        self.warn_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(self.warn_icon)
        
        warn_title = QLabel(t("driveErase.destructiveOp"))
        warn_title.setStyleSheet("color: #d64545; font-size: 24px; font-weight: 700; border: none;")
        warn_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(warn_title)
        db_layout.addLayout(header_layout)
        
        warn_desc = QLabel(t("driveErase.destructiveOpMsg"))
        warn_desc.setWordWrap(True)
        warn_desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        warn_desc.setStyleSheet(f"color: {c['text']}; font-size: 14px; border: none;")
        db_layout.addWidget(warn_desc)
        
        confirm_instruct = QLabel(f"{t('driveErase.typeToConfirm')} <b style='color:#d64545;'>WIPE CONFIRM</b>")
        confirm_instruct.setAlignment(Qt.AlignmentFlag.AlignCenter)
        confirm_instruct.setStyleSheet(f"color: {c['subtext']}; font-size: 12px; border: none;")
        db_layout.addWidget(confirm_instruct)
        
        self.confirm_input = QLineEdit()
        self.confirm_input.setPlaceholderText("WIPE CONFIRM")
        self.confirm_input.setMinimumHeight(50)
        self.confirm_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.confirm_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {c['bg']};
                border: 1px solid {c['border']};
                border-radius: 6px;
                color: #d64545;
                font-family: 'Courier New', monospace;
                font-size: 18px;
                font-weight: 700;
                letter-spacing: 2px;
            }}
            QLineEdit:focus {{
                border-color: #d64545;
            }}
        """)
        db_layout.addWidget(self.confirm_input)
        
        layout.addWidget(self.danger_card)
        
        # Actions
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        self.cancel_wipe = QPushButton(t("common.cancel"))
        self.cancel_wipe.setObjectName("Secondary")
        self.cancel_wipe.setMinimumHeight(45)
        self.cancel_wipe.clicked.connect(self.go_to_step2)
        btn_layout.addWidget(self.cancel_wipe, 1)
        
        self.confirm_begin_btn = QPushButton(t("driveErase.confirmBeginWipe"))
        self.confirm_begin_btn.setMinimumHeight(45)
        self.confirm_begin_btn.setStyleSheet("background-color: #d64545; font-weight: 700;")
        self.confirm_begin_btn.clicked.connect(self.start_wipe)
        btn_layout.addWidget(self.confirm_begin_btn, 2)
        
        layout.addLayout(btn_layout)
        layout.addStretch()
        return widget

    # --- Step 4: Progress UI ---
    def create_step4(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(30)
        
        title = QLabel(t("driveErase.sanitizationInProgress"))
        title.setStyleSheet("font-size: 22px; font-weight: 600;")
        layout.addWidget(title)
        
        self.prog_bar = QProgressBar()
        self.prog_bar.setFixedHeight(30)
        self.prog_bar.setStyleSheet("""
            QProgressBar {
                background-color: #142028;
                border: 1px solid #1a3a30;
                border-radius: 15px;
                text-align: center;
                color: white;
                font-weight: 700;
            }
            QProgressBar::chunk {
                background-color: #0e7c66;
                border-radius: 14px;
            }
        """)
        layout.addWidget(self.prog_bar)
        
        self.wipe_log = QListWidget()
        self.wipe_log.setMinimumHeight(200)
        self.wipe_log.setStyleSheet("""
            background-color: #0a1218;
            border: 1px solid #1a3a30;
            color: #7abeab;
            font-family: monospace;
            font-size: 12px;
            padding: 10px;
        """)
        layout.addWidget(self.wipe_log)
        
        self.abort_btn = QPushButton(t("driveErase.abortWipe"))
        self.abort_btn.setObjectName("Secondary")
        self.abort_btn.setStyleSheet("color: #d64545; font-weight: 600;")
        self.abort_btn.setMinimumHeight(45)
        self.abort_btn.clicked.connect(self.handle_abort)
        layout.addWidget(self.abort_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        layout.addStretch()
        return widget

    # --- Step 5: Completion UI ---
    def create_step5(self):
        c = theme_manager.get_colors()
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(35)
        
        icon_box = QVBoxLayout()
        self.success_icon = QLabel()
        self.success_icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/sheild.png", 100))
        self.success_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_box.addWidget(self.success_icon)
        
        # Add a small checkmark overlay if possible, or just a subtitle
        self.success_badge = QLabel("SANITIZE SUCCESS")
        self.success_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.success_badge.setStyleSheet(f"background: rgba(46, 155, 79, 0.1); color: #2e9b4f; padding: 4px 12px; border-radius: 10px; font-weight: 700; font-size: 10px; border: none;")
        icon_box.addWidget(self.success_badge, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addLayout(icon_box)
        
        text_box = QVBoxLayout()
        text_box.setSpacing(10)
        title = QLabel(t("driveErase.wipeCompleted"))
        title.setStyleSheet(f"font-size: 28px; font-weight: 700; color: {c['text']}; border: none;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        desc = QLabel(t("driveErase.driveVerified"))
        desc.setStyleSheet(f"color: {c['subtext']}; font-size: 16px; border: none;")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        text_box.addWidget(title)
        text_box.addWidget(desc)
        layout.addLayout(text_box)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(20)
        self.view_rep_btn = QPushButton(t("driveErase.viewReport"))
        self.view_rep_btn.setFixedSize(200, 48)
        self.view_rep_btn.clicked.connect(lambda: self.parent.navigate("reports"))
        btn_layout.addWidget(self.view_rep_btn)
        
        self.wipe_another_btn = QPushButton(t("driveErase.wipeAnother"))
        self.wipe_another_btn.setObjectName("Secondary")
        self.wipe_another_btn.setFixedSize(200, 48)
        self.wipe_another_btn.clicked.connect(self.go_to_step1)
        btn_layout.addWidget(self.wipe_another_btn)
        
        layout.addLayout(btn_layout)
        return widget

    # --- Navigation Logic ---
    def go_to_step1(self):
        self.step = 1
        self.update_indicators()
        self.step_stack.setCurrentIndex(1)

    def go_to_step2(self):
        self.step = 2
        self.update_indicators()
        self.step_stack.setCurrentIndex(2)

    def go_to_step3(self):
        self.step = 3
        self.update_indicators()
        self.step_stack.setCurrentIndex(3)

    def start_wipe(self):
        if self.confirm_input.text().upper() != "WIPE CONFIRM":
            return
            
        if self.parent and hasattr(self.parent, "show_loading"):
            self.parent.show_loading(t("driveErase.sanitizationInProgress"), 2000, self._actually_start_wipe)
        else:
            self._actually_start_wipe()

    def _actually_start_wipe(self):
        self.step = 4
        self.update_indicators()
        self.step_stack.setCurrentIndex(4)
        
        # Simulation
        self.progress_val = 0
        self.wipe_log.clear()
        self.add_log("Preparing sanitization engine...")
        self.add_log("Locking target storage device...")
        self.add_log("Starting Overwrite Pass 1 of 3...")
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_progress)
        self.timer.start(100) # Fast simulation

    def update_progress(self):
        self.progress_val += 1
        self.prog_bar.setValue(self.progress_val)
        
        if self.progress_val == 30: self.add_log("Pass 1 complete. Starting Pass 2...")
        if self.progress_val == 60: self.add_log("Pass 2 complete. Starting Pass 3...")
        if self.progress_val == 90: self.add_log("Overwrite complete. Verifying sectors...")
        
        if self.progress_val >= 100:
            self.timer.stop()
            self.go_to_step5()

    def go_to_step5(self):
        self.step = 5
        self.update_indicators()
        self.step_stack.setCurrentIndex(5)

    def handle_abort(self):
        self.timer.stop()
        if self.parent and hasattr(self.parent, "show_loading"):
            self.parent.show_loading(t("driveErase.abortConfirmTitle"), 1000, self.go_to_step1)
        else:
            self.go_to_step1()

    def handle_rescan(self):
        self.drive_overlay.show()
        self.drive_overlay.raise_()
        self.drive_overlay.setFixedSize(self.drive_container.size())
        QTimer.singleShot(1500, self._finish_rescan)

    def _finish_rescan(self):
        self.drive_overlay.hide()
        self._finish_initial_load()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "drive_overlay") and hasattr(self, "drive_container"):
            self.drive_overlay.setFixedSize(self.drive_container.size())

    def add_log(self, text):
        curr_time = time.strftime("%H:%M:%S")
        self.wipe_log.addItem(f"[{curr_time}] {text}")
        self.wipe_log.scrollToBottom()
    def refresh_theme(self):
        if not hasattr(self, "indicator_labels"):
            return
        c = theme_manager.get_colors()
        # Rely on global QSS for DriveEraseScreen background
        
        # Update Step Indicator
        for i, (num_label, text_label) in enumerate(self.indicator_labels):
            is_active = (i+1 == self.step)
            if is_active:
                num_label.setStyleSheet(f"background-color: {c['primary']}; color: white; border-radius: 14px;")
            else:
                num_label.setStyleSheet(f"background-color: {c['surface']}; color: {c['subtext']}; border-radius: 14px; border: 1px solid {c['border']};")
        
        # Update Warning Banner
        if hasattr(self, "warning_banner"):
            self.warning_banner.setStyleSheet(f"""
                QFrame#WarningBanner {{
                    background-color: rgba(242, 201, 76, 0.05);
                    border: 1px solid rgba(242, 201, 76, 0.2);
                    border-radius: 8px;
                }}
            """)
            
        # Update Drive Cards
        if hasattr(self, "drive_container"):
            for i in range(self.drive_layout.count()):
                item = self.drive_layout.itemAt(i)
                if item and item.widget():
                    card = item.widget()
                    card.setStyleSheet(f"""
                        QPushButton {{
                            background-color: {c['surface']};
                            border: 1px solid {c['border']};
                            border-radius: 8px;
                            text-align: left;
                        }}
                        QPushButton:hover {{
                            border-color: {c['primary']};
                        }}
                        QPushButton:checked {{
                            border-color: {c['primary']};
                            background-color: rgba(14, 124, 102, 0.05);
                        }}
                    """)
        
        if hasattr(self, "rescan_btn"):
            self.rescan_btn.setStyleSheet(f"background-color: transparent; border: 1px solid {c['border']}; color: {c['text']}; border-radius: 6px;")
        if hasattr(self, "next_btn"):
            self.next_btn.setStyleSheet(f"background-color: {c['primary']}; color: white; border-radius: 6px; font-weight: 600;")
        if hasattr(self, "abort_btn"):
            self.abort_btn.setStyleSheet(f"background-color: transparent; border: 1px solid {c['destructive']}; color: {c['destructive']}; border-radius: 6px; font-weight: 600;")
        if hasattr(self, "view_rep_btn"):
            self.view_rep_btn.setStyleSheet(f"background-color: {c['primary']}; color: white; border-radius: 6px; font-weight: 600;")
        if hasattr(self, "wipe_another_btn"):
            self.wipe_another_btn.setStyleSheet(f"background-color: transparent; border: 1px solid {c['border']}; color: {c['text']}; border-radius: 6px;")

        if hasattr(self, "config_card"):
            self.config_card.setStyleSheet(f"""
                QFrame {{
                    background-color: {c['surface']};
                    border: 1px solid {c['border']};
                    border-radius: 12px;
                }}
            """)
            if hasattr(self, "confirm_input"):
                self.confirm_input.setStyleSheet(f"""
                    QLineEdit {{
                        background-color: {c['bg']};
                        border: 1px solid {c['border']};
                        border-radius: 6px;
                        color: #d64545;
                        font-family: 'Courier New', monospace;
                        font-size: 18px;
                        font-weight: 700;
                        letter-spacing: 2px;
                    }}
                """)

        # Update Danger Card
        if hasattr(self, "danger_card"):
            self.danger_card.setStyleSheet(f"""
                QFrame {{
                    background-color: {c['surface']};
                    border: 2px solid #d64545;
                    border-radius: 12px;
                }}
            """)

        # Update Icons
        if hasattr(self, "warn_icon"):
            self.warn_icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/error.png", 64))
        if hasattr(self, "success_icon"):
            self.success_icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/sheild.png", 100))

        # Update progress bar
        if hasattr(self, "prog_bar"):
            self.prog_bar.setStyleSheet(f"""
                QProgressBar {{ 
                    background-color: {c['bg']}; 
                    border: 1px solid {c['border']}; 
                    border-radius: 15px; 
                    text-align: center;
                    color: white;
                }}
                QProgressBar::chunk {{ background-color: {c['primary']}; border-radius: 14px; }}
            """)
        
        # Update wipe log
        if hasattr(self, "wipe_log"):
            self.wipe_log.setStyleSheet(f"""
                background-color: {c['bg']};
                border: 1px solid {c['border']};
                color: {c['primary']};
                font-family: monospace;
            """)
