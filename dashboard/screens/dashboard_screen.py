from qt_shim import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QGridLayout, QProgressBar,
    QScrollArea, Qt, QSize, QPixmap, QIcon, QButtonGroup
)
from i18n import t
from theme_manager import theme_manager

class DashboardScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()

    def init_ui(self):
        c = theme_manager.get_colors()
        # Main Layout
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        # Main Scrollable Area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("background: transparent; border: none;")
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        self.scroll_layout = QVBoxLayout(scroll_content)
        self.scroll_layout.setContentsMargins(40, 40, 40, 40)
        self.scroll_layout.setSpacing(32) # Matches space-y-8
        
        # --- Header Section ---
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title_section = QVBoxLayout()
        self.title_lbl = QLabel(t("dashboard.title"))
        self.title_lbl.setStyleSheet("font-size: 24px; font-weight: 500; border: none;")
        self.subtitle_lbl = QLabel("D-Secure Technologies • Enterprise License")
        self.subtitle_lbl.setStyleSheet("font-size: 14px; border: none; margin-top: 4px;")
        title_section.addWidget(self.title_lbl)
        title_section.addWidget(self.subtitle_lbl)
        header_layout.addLayout(title_section)
        
        header_layout.addStretch()
        
        btn_group = QHBoxLayout()
        btn_group.setSpacing(12)
        
        self.new_erase_btn = QPushButton("  " + t("dashboard.newErasureBtn"))
        self.new_erase_btn.setIcon(QIcon(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/hard-disk.png", 16)))
        self.new_erase_btn.setMinimumHeight(44)
        self.new_erase_btn.clicked.connect(self.handle_new_erase)
        btn_group.addWidget(self.new_erase_btn)
        
        self.view_reports_btn = QPushButton("  " + t("dashboard.viewReportsBtn"))
        self.view_reports_btn.setObjectName("Secondary")
        self.view_reports_btn.setIcon(QIcon(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/file.png", 16)))
        self.view_reports_btn.setMinimumHeight(44)
        self.view_reports_btn.clicked.connect(self.handle_view_reports)
        btn_group.addWidget(self.view_reports_btn)
        header_layout.addLayout(btn_group)
        
        self.scroll_layout.addWidget(header_widget)

        # 1. Network Status Banner (if offline)
        self.offline_banner = QFrame()
        self.offline_banner.setObjectName("OfflineBanner")
        self.offline_banner.setFixedHeight(70)
        banner_layout = QHBoxLayout(self.offline_banner)
        banner_layout.setContentsMargins(20, 0, 20, 0)
        banner_layout.setSpacing(15)
        
        self.warn_ico = QLabel()
        self.warn_ico.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/disconnected-wifi.png", 24))
        banner_layout.addWidget(self.warn_ico)
        
        banner_text_box = QVBoxLayout()
        banner_text_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        banner_title = QLabel(t("dashboard.networkDisconnected"))
        banner_title.setStyleSheet(f"font-weight: 600; color: #f2c94c; border: none; font-size: 14px;")
        banner_desc = QLabel(t("dashboard.networkDisconnectedMsg"))
        banner_desc.setStyleSheet(f"color: rgba(242, 201, 76, 0.7); font-size: 12px; border: none;")
        banner_text_box.addWidget(banner_title)
        banner_text_box.addWidget(banner_desc)
        banner_layout.addLayout(banner_text_box)
        banner_layout.addStretch()
        
        self.scroll_layout.addWidget(self.offline_banner)

        # 2. Network Connectivity Widget
        self.network_widget = QFrame()
        self.network_widget.setObjectName("SurfaceCard")
        self.network_widget.setMinimumHeight(200)
        net_main_layout = QVBoxLayout(self.network_widget)
        net_main_layout.setContentsMargins(24, 24, 24, 24)
        net_main_layout.setSpacing(20)
        
        net_title_bar = QHBoxLayout()
        net_title = QLabel(t("dashboard.networkConnection"))
        net_title.setStyleSheet("font-size: 14px; font-weight: 500; border: none;")
        net_title_bar.addWidget(net_title)
        net_title_bar.addStretch()
        
        self.net_rescan_btn = QPushButton(t("common.rescan") if hasattr(self, "t") else "Rescan")
        self.net_rescan_btn.setObjectName("Ghost")
        self.net_rescan_btn.setFixedSize(80, 30)
        self.net_rescan_btn.clicked.connect(self.handle_net_rescan)
        net_title_bar.addWidget(self.net_rescan_btn)
        net_main_layout.addLayout(net_title_bar)
        
        net_btn_grid = QHBoxLayout()
        net_btn_grid.setSpacing(16)
        
        self.net_group = QButtonGroup(self)
        self.net_group.setExclusive(True)
        
        self.wifi_btn = self.create_network_button(t("dashboard.wifiLabel"), "/home/nickx/Desktop/D-secure-png/wifi.png", True)
        self.lan_btn = self.create_network_button(t("dashboard.lanLabel"), "/home/nickx/Desktop/D-secure-png/lan.png", False)
        
        self.net_group.addButton(self.wifi_btn, 0)
        self.net_group.addButton(self.lan_btn, 1)
        self.net_group.idClicked.connect(self.handle_net_toggle)
        
        net_btn_grid.addWidget(self.wifi_btn)
        net_btn_grid.addWidget(self.lan_btn)
        net_main_layout.addLayout(net_btn_grid)
        self.scroll_layout.addWidget(self.network_widget)
        
        # Local Loading Overlay for Network
        self.net_overlay = QFrame(self.network_widget)
        self.net_overlay.setObjectName("LocalOverlay")
        self.net_overlay.hide()
        overlay_lay = QVBoxLayout(self.net_overlay)
        overlay_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.net_spinner = QLabel("Searching...")
        self.net_spinner.setStyleSheet("color: white; font-weight: 600;")
        overlay_lay.addWidget(self.net_spinner)

        # 3. Stats Grid
        stats_grid = QGridLayout()
        stats_grid.setSpacing(24)
        
        # License Card
        self.license_card = self.create_card(t("dashboard.licenseStatus"), "/home/nickx/Desktop/D-secure-png/sheild.png")
        license_layout = self.license_card.layout()
        license_layout.setSpacing(12)
        
        remain_row = QHBoxLayout()
        remain_lbl = QLabel(t("dashboard.remainingWipes"))
        remain_lbl.setStyleSheet(f"color: {c['subtext']}; font-size: 13px; border: none;")
        self.remain_val = QLabel("47 / 100")
        self.remain_val.setStyleSheet(f"font-weight: 600; color: {c['primary']}; border: none;")
        remain_row.addWidget(remain_lbl)
        remain_row.addStretch()
        remain_row.addWidget(self.remain_val)
        license_layout.addLayout(remain_row)
        
        self.license_progress = QProgressBar()
        self.license_progress.setValue(47)
        self.license_progress.setTextVisible(False)
        self.license_progress.setFixedHeight(8)
        license_layout.addWidget(self.license_progress)
        
        expiry_row = QHBoxLayout()
        exp_lbl = QLabel(t("dashboard.expires"))
        exp_lbl.setStyleSheet(f"color: {c['subtext']}; font-size: 13px; border: none;")
        expiry_val = QLabel("Dec 2026")
        expiry_val.setStyleSheet(f"font-weight: 600; color: {c['text']}; border: none;")
        expiry_row.addWidget(exp_lbl)
        expiry_row.addStretch()
        expiry_row.addWidget(expiry_val)
        license_layout.addLayout(expiry_row)
        stats_grid.addWidget(self.license_card, 0, 0)

        # Activity Card
        self.activity_card = self.create_card(t("dashboard.lastActivity"), "/home/nickx/Desktop/D-secure-png/clock.png")
        activity_layout = self.activity_card.layout()
        self.activity_info = QLabel("Last wipe: 2 hours ago\nModel: Samsung SSD 980\nStatus: Completed")
        self.activity_info.setStyleSheet(f"color: {c['subtext']}; font-size: 13px; border: none;")
        self.activity_info.setWordWrap(True)
        activity_layout.addWidget(self.activity_info)
        activity_layout.addStretch()
        stats_grid.addWidget(self.activity_card, 0, 1)

        # Statistics Card
        self.summary_card = self.create_card(t("dashboard.statistics"), "/home/nickx/Desktop/D-secure-png/chip.png")
        summary_layout = self.summary_card.layout()
        summary_layout.setSpacing(12)
        
        def add_stat_line(label, val, color):
            row = QHBoxLayout()
            lbl = QLabel(label); lbl.setStyleSheet(f"color: {c['subtext']}; font-size: 13px; border: none;")
            v = QLabel(val); v.setStyleSheet(f"font-weight: 600; color: {color}; border: none;")
            row.addWidget(lbl); row.addStretch(); row.addWidget(v)
            summary_layout.addLayout(row)

        add_stat_line(t("dashboard.completedLabel"), "53", c['success'])
        add_stat_line(t("dashboard.failedLabel"), "2", c['destructive'])
        add_stat_line(t("dashboard.wipesUsed"), "55", c['text'])
        stats_grid.addWidget(self.summary_card, 0, 2)
        
        self.scroll_layout.addLayout(stats_grid)

        # 4. Recently Wiped Table
        table_section = QVBoxLayout()
        table_section.setSpacing(16)
        recent_title = QLabel(t("dashboard.recentlyWiped"))
        recent_title.setStyleSheet(f"font-size: 14px; font-weight: 500; color: {c['text']}; border: none;")
        table_section.addWidget(recent_title)
        
        self.table_frame = QFrame()
        self.table_frame.setObjectName("SurfaceCard")
        table_layout = QVBoxLayout(self.table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(0)
        
        self.reports = [{"id": "REP-001", "model": "Samsung SSD 980 1TB", "method": "DoD 5220.22-M", "status": "completed"},
                        {"id": "REP-002", "model": "Samsung SSD 980 1TB", "method": "DoD 5220.22-M", "status": "completed"}]
        
        if not self.reports:
            self.empty_frame = QFrame()
            self.empty_frame.setMinimumHeight(200)
            empty_layout = QVBoxLayout(self.empty_frame)
            empty_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.empty_icon = QLabel(); self.empty_icon.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/hard-disk.png", 48))
            empty_layout.addWidget(self.empty_icon, alignment=Qt.AlignmentFlag.AlignCenter)
            self.empty_text = QLabel(t("dashboard.noWipesYet") + "\n" + t("dashboard.noWipesMsg"))
            self.empty_text.setStyleSheet(f"color: {c['subtext']}; font-size: 13px; border: none;")
            self.empty_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_layout.addWidget(self.empty_text)
            table_layout.addWidget(self.empty_frame)
        else:
            self.thead = QFrame()
            self.thead.setFixedHeight(45)
            self.thead.setObjectName("TableHeader")
            h_layout = QHBoxLayout(self.thead)
            h_layout.setContentsMargins(20, 0, 20, 0)
            for txt, stretch in [(t("dashboard.reportId"), 1), (t("dashboard.driveLabel"), 2), (t("dashboard.methodLabel"), 2), (t("dashboard.statusLabel"), 1)]:
                l = QLabel(txt); l.setStyleSheet(f"font-weight: 500; font-size: 12px; color: {c['subtext']}; border: none;")
                h_layout.addWidget(l, stretch)
            table_layout.addWidget(self.thead)
            for i, rep in enumerate(self.reports):
                row = QFrame()
                row.setFixedHeight(50)
                row.setStyleSheet(f"border-bottom: 1px solid {c['border']}; border-radius: 0;" if i < len(self.reports)-1 else "border: none;")
                r_lay = QHBoxLayout(row)
                r_lay.setContentsMargins(20, 0, 20, 0)
                r_lay.addWidget(QLabel(rep['id']), 1)
                r_lay.addWidget(QLabel(rep['model']), 2)
                r_lay.addWidget(QLabel(rep['method']), 2)
                st_lbl = QLabel(f"● {rep['status'].capitalize()}")
                st_lbl.setStyleSheet(f"color: {c['success'] if rep['status']=='completed' else c['destructive']}; font-weight: 600; font-size: 12px; border: none;")
                r_lay.addWidget(st_lbl, 1)
                table_layout.addWidget(row)
        
        table_section.addWidget(self.table_frame)
        self.scroll_layout.addLayout(table_section)
        self.scroll_layout.addStretch()

        self.refresh_theme()
        self.scroll.setWidget(scroll_content)
        self.layout.addWidget(self.scroll)

    def create_card(self, title_text, icon_path):
        card = QFrame()
        card.setObjectName("SurfaceCard")
        card.setMinimumHeight(180)
        card.setProperty("icon_path", icon_path)
        card.setProperty("title_text", title_text)
        
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(24, 24, 24, 24)
        card_layout.setSpacing(15)
        
        title_container = QWidget()
        title_container.setStyleSheet("border: none; background: transparent;")
        t_layout = QHBoxLayout(title_container)
        t_layout.setContentsMargins(0, 0, 0, 0)
        t_layout.setSpacing(8)
        
        icon_lbl = QLabel(); icon_lbl.setObjectName("CardIcon")
        title_lbl = QLabel(title_text); title_lbl.setObjectName("CardTitle")
        t_layout.addWidget(icon_lbl); t_layout.addWidget(title_lbl)
        card_layout.addWidget(title_container)
        return card

    def handle_net_toggle(self, btn_id):
        is_wifi = (btn_id == 0)
        self.apply_net_btn_style(self.wifi_btn, is_wifi)
        self.apply_net_btn_style(self.lan_btn, not is_wifi)

    def create_network_button(self, label, icon_path, active):
        btn = QPushButton()
        btn.setCheckable(True)
        btn.setChecked(active)
        btn.setMinimumHeight(70)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        
        btn_layout = QHBoxLayout(btn)
        btn_layout.setContentsMargins(20, 12, 20, 12)
        btn_layout.setSpacing(16)
        
        icon_lbl = QLabel()
        icon_lbl.setObjectName("NetIcon")
        icon_lbl.setProperty("icon_path", icon_path)
        btn_layout.addWidget(icon_lbl)
        
        txt_layout = QVBoxLayout()
        name_lbl = QLabel(label); name_lbl.setObjectName("NetName")
        status_box = QHBoxLayout(); status_box.setSpacing(6)
        dot = QLabel("●"); dot.setObjectName("NetDot")
        status_lbl = QLabel("Connected" if active else "Not Connected"); status_lbl.setObjectName("NetStatusText")
        status_box.addWidget(dot); status_box.addWidget(status_lbl); status_box.addStretch()
        txt_layout.addWidget(name_lbl); txt_layout.addLayout(status_box)
        btn_layout.addLayout(txt_layout)
        btn_layout.addStretch()
        
        self.apply_net_btn_style(btn, active)
        return btn

    def apply_net_btn_style(self, btn, active):
        c = theme_manager.get_colors()
        ico = btn.findChild(QLabel, "NetIcon")
        path = ico.property("icon_path") if ico else ""
        if active:
            btn.setStyleSheet(f"background-color: rgba(14, 124, 102, 0.05); border: 1.5px solid {c['primary']}; border-radius: 8px;")
            if ico and path: ico.setPixmap(theme_manager.get_icon(path, 20))
            btn.findChild(QLabel, "NetName").setStyleSheet(f"font-weight: 700; font-size: 14px; color: {c['text']}; border: none; background: transparent;")
            btn.findChild(QLabel, "NetDot").setStyleSheet("color: #2e9b4f; font-size: 12px; border: none; background: transparent;")
            btn.findChild(QLabel, "NetStatusText").setStyleSheet(f"color: {c['primary']}; font-size: 11px; border: none; background: transparent;")
        else:
            btn.setStyleSheet(f"background-color: {c['surface']}; border: 1.5px solid {c['border']}; border-radius: 8px;")
            if ico and path: ico.setPixmap(theme_manager.get_icon(path, 20))
            btn.findChild(QLabel, "NetName").setStyleSheet(f"font-weight: 500; font-size: 14px; color: {c['subtext']}; border: none; background: transparent;")
            btn.findChild(QLabel, "NetDot").setStyleSheet(f"color: {c['border']}; font-size: 12px; border: none; background: transparent;")
            btn.findChild(QLabel, "NetStatusText").setStyleSheet(f"color: {c['subtext']}; font-size: 11px; border: none; background: transparent;")

    def refresh_theme(self):
        c = theme_manager.get_colors()
        
        # Header Styling
        if hasattr(self, "title_lbl"):
            self.title_lbl.setStyleSheet(f"font-size: 24px; font-weight: 500; color: {c['text']}; border: none;")
        if hasattr(self, "subtitle_lbl"):
            self.subtitle_lbl.setStyleSheet(f"color: {c['subtext']}; font-size: 14px; border: none; margin-top: 4px;")

        # Cards and Icons
        for card in self.findChildren(QFrame, "SurfaceCard"):
            icon_path = card.property("icon_path")
            if icon_path:
                icon_lbl = card.findChild(QLabel, "CardIcon")
                if icon_lbl: icon_lbl.setPixmap(theme_manager.get_icon(icon_path, 16))
            title_lbl = card.findChild(QLabel, "CardTitle")
            if title_lbl: title_lbl.setStyleSheet(f"font-weight: 600; font-size: 13px; color: {c['text']}; border: none;")

        if hasattr(self, "thead"):
            self.thead.setStyleSheet(f"background-color: {c['surface']}; border-bottom: 1px solid {c['border']}; border-radius: 8px 8px 0 0;")
        
        if hasattr(self, "offline_banner"):
            self.offline_banner.setStyleSheet(f"background-color: rgba(242, 201, 76, 0.05); border: 1px solid rgba(242, 201, 76, 0.2); border-radius: 8px;")
            self.warn_ico.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/disconnected-wifi.png", 24))

        if hasattr(self, "wifi_btn"): self.apply_net_btn_style(self.wifi_btn, self.wifi_btn.isChecked())
        if hasattr(self, "lan_btn"): self.apply_net_btn_style(self.lan_btn, self.lan_btn.isChecked())
        
        # Primary/Secondary buttons are now better handled by global QSS, 
        # but we can keep specific overrides if needed.

    def handle_net_rescan(self):
        self.net_overlay.show()
        self.net_overlay.raise_()
        from qt_shim import QTimer
        QTimer.singleShot(1500, self._finish_net_rescan)

    def _finish_net_rescan(self):
        self.net_overlay.hide()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "net_overlay"):
            self.net_overlay.setFixedSize(self.network_widget.size())

    def handle_new_erase(self):
        if self.parent: self.parent.navigate("drive_erase")
    def handle_view_reports(self):
        if self.parent: self.parent.navigate("reports")
