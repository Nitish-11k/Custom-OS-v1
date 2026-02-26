from qt_shim import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QLineEdit, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QScrollArea, QStackedWidget, Qt, QSize, QPixmap, QIcon, QGridLayout,
    QButtonGroup
)
from i18n import t
from theme_manager import theme_manager

class CertificateDialog(QDialog):
    def __init__(self, report_data, parent=None):
        super().__init__(parent)
        self.report = report_data
        self.setWindowTitle(t("reports.certTitle"))
        self.setMinimumSize(600, 700)
        self.init_ui()

    def init_ui(self):
        c = theme_manager.get_colors()
        self.setStyleSheet(f"background-color: {c['bg']}; color: {c['text']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(24)

        # Header
        header = QVBoxLayout()
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setSpacing(12)
        
        self.logo = QLabel()
        self.logo.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/sheild.png", 64))
        header.addWidget(self.logo, alignment=Qt.AlignmentFlag.AlignCenter)
        
        title = QLabel(t("reports.certTitle"))
        title.setStyleSheet(f"font-size: 24px; font-weight: 700; color: {c['text']}; border: none;")
        header.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        
        status_box = QLabel(" ● " + t("reports.verifiedCompliant") + " ")
        status_box.setStyleSheet(f"color: #2e9b4f; background: rgba(46, 155, 79, 0.1); padding: 6px 16px; border-radius: 15px; font-weight: 600; font-size: 12px; border: none;")
        header.addWidget(status_box, alignment=Qt.AlignmentFlag.AlignCenter)
        
        layout.addLayout(header)

        # Info Grid
        self.info_frame = QFrame()
        self.info_frame.setStyleSheet(f"background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 8px;")
        grid_layout = QVBoxLayout(self.info_frame)
        grid_layout.setContentsMargins(24, 24, 24, 24)
        grid_layout.setSpacing(16)

        sections = [
            (t("reports.reportId"), self.report[0]),
            (t("reports.driveSerial"), self.report[1]),
            (t("reports.method"), self.report[2]),
            (t("reports.date"), self.report[3]),
            (t("common.capacity"), "512 GB"),
            (t("common.interface"), "NVMe/SSD")
        ]

        for label, val in sections:
            row = QHBoxLayout()
            lbl = QLabel(label); lbl.setStyleSheet(f"color: {c['subtext']}; font-size: 13px; border: none;")
            row.addWidget(lbl)
            row.addStretch()
            val_label = QLabel(val)
            val_label.setStyleSheet(f"color: {c['text']}; font-weight: 600; font-size: 13px; border: none;")
            row.addWidget(val_label)
            grid_layout.addLayout(row)

        layout.addWidget(self.info_frame)

        # Security Hash
        self.hash_box = QFrame()
        self.hash_box.setStyleSheet(f"background: rgba(14, 124, 102, 0.05); border: 1px dashed {c['border']}; border-radius: 6px;")
        hash_layout = QVBoxLayout(self.hash_box)
        hash_layout.setContentsMargins(16, 16, 16, 16)
        h_title = QLabel(t("reports.securityIntegrity") + ":")
        h_title.setStyleSheet(f"color: {c['subtext']}; font-size: 11px; font-weight: 600; border: none;")
        hash_layout.addWidget(h_title)
        hash_label = QLabel("SHA256: 8f92c1" + "."*20 + "b92e104f")
        hash_label.setStyleSheet(f"color: {c['primary']}; font-family: monospace; font-size: 11px; border: none;")
        hash_layout.addWidget(hash_label)
        layout.addWidget(self.hash_box)

        layout.addStretch()

        # Close Button
        close_btn = QPushButton(t("common.close"))
        close_btn.setMinimumHeight(48)
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

class ReportsScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        # Main Scroll Area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        self.scroll_layout = QVBoxLayout(scroll_content)
        self.scroll_layout.setContentsMargins(40, 40, 40, 40)
        self.scroll_layout.setSpacing(32)

        # Header
        header = QVBoxLayout()
        header.setSpacing(8)
        self.title_lbl = QLabel(t("reports.title"))
        header.addWidget(self.title_lbl)
        self.subtitle_lbl = QLabel(t("reports.subtitle"))
        header.addWidget(self.subtitle_lbl)
        self.scroll_layout.addLayout(header)

        # Filters Card
        self.filter_card = QFrame()
        filter_layout = QHBoxLayout(self.filter_card)
        filter_layout.setContentsMargins(16, 16, 16, 16)
        filter_layout.setSpacing(16)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(t("reports.searchPlaceholder"))
        self.search_input.setMinimumHeight(44)
        filter_layout.addWidget(self.search_input, 1)

        self.status_filter = QComboBox()
        self.status_filter.addItems([
            t("reports.allStatuses"),
            t("reports.completed"),
            t("reports.failed"),
            t("reports.aborted")
        ])
        self.status_filter.setMinimumHeight(44)
        self.status_filter.setFixedWidth(200)
        self.status_filter.currentIndexChanged.connect(lambda: self.parent.show_loading(t("common.loading"), 1000))
        filter_layout.addWidget(self.status_filter)
        self.scroll_layout.addWidget(self.filter_card)

        # Table Section
        self.table_frame = QFrame()
        table_v_layout = QVBoxLayout(self.table_frame)
        table_v_layout.setContentsMargins(0, 0, 0, 0)
        table_v_layout.setSpacing(0)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            t("reports.reportId"),
            t("reports.driveSerial"),
            t("reports.method"),
            t("reports.date"),
            t("reports.status"),
            t("reports.action")
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(5, 120)
        self.table.horizontalHeader().setMinimumHeight(45)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        # Mock Data
        self.reports_data = [
            ("CERT-2024-02-04-0930", "S4P2NF0N123456", "NIST SP 800-88", "Feb 4, 2024", "completed"),
            ("CERT-2024-02-04-1115", "WD-WXA1E2345678", "DoD 5220.22-M", "Feb 4, 2024", "completed"),
            ("CERT-2024-02-03-1422", "USB-04012345678", "Custom", "Feb 3, 2024", "failed"),
        ]
        
        self.table.setRowCount(len(self.reports_data))
        for i, report in enumerate(self.reports_data):
            for col in range(4):
                it = QTableWidgetItem(report[col])
                it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(i, col, it)
            
            st_text = "● " + t(f"reports.{report[4]}")
            st_color = "#2e9b4f" if report[4] == "completed" else "#d64545"
            
            st_it = QTableWidgetItem(st_text)
            self.table.setItem(i, 4, st_it)
            
            st_widget = QWidget()
            st_lay = QHBoxLayout(st_widget); st_lay.setContentsMargins(20, 0, 10, 0)
            st_lbl = QLabel(st_text); st_lbl.setStyleSheet(f"color: {st_color}; font-weight: 600; font-size: 12px; border: none;")
            st_lay.addWidget(st_lbl); st_lay.addStretch()
            self.table.setCellWidget(i, 4, st_widget)
            
            btn_wid = QWidget()
            btn_lay = QHBoxLayout(btn_wid); btn_lay.setContentsMargins(10, 5, 20, 5)
            view_btn = QPushButton(t("reports.view"))
            # Make it primary for visibility in table
            view_btn.setFixedSize(80, 32)
            view_btn.clicked.connect(lambda checked, r=report: self.view_report(r))
            btn_lay.addWidget(view_btn)
            self.table.setCellWidget(i, 5, btn_wid)

        table_v_layout.addWidget(self.table)
        self.scroll_layout.addWidget(self.table_frame)
        self.scroll_layout.addStretch()
        
        self.scroll.setWidget(scroll_content)
        self.layout.addWidget(self.scroll)
        self.refresh_theme()

    def view_report(self, report):
        dialog = CertificateDialog(report, self)
        dialog.exec()

    def refresh_theme(self):
        c = theme_manager.get_colors()
        self.setStyleSheet(f"ReportsScreen {{ background-color: {c['bg']}; }}")
        self.title_lbl.setStyleSheet(f"font-size: 24px; font-weight: 600; color: {c['text']}; border: none;")
        self.subtitle_lbl.setStyleSheet(f"color: {c['subtext']}; font-size: 14px; border: none;")
        self.filter_card.setStyleSheet(f"background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 8px;")
        self.table_frame.setStyleSheet(f"background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 8px;")
        
        # Consistent Table Styling
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: transparent;
                gridline-color: transparent;
                border: none;
                color: {c['text']};
            }}
            QHeaderView::section {{
                background-color: {c['surface']};
                color: {c['subtext']};
                padding: 12px 20px;
                border: none;
                border-bottom: 1px solid {c['border']};
                font-weight: 700;
                text-transform: uppercase;
                font-size: 10px;
            }}
            QTableWidget::item {{
                padding: 10px 15px;
                border-bottom: 1px solid {c['border']};
            }}
        """)
        
        # Refresh widgets inside table
        for i in range(self.table.rowCount()):
            # Status Cell
            st_wid = self.table.cellWidget(i, 4)
            if st_wid:
                lbl = st_wid.findChild(QLabel)
                if lbl:
                    is_comp = "Completed" in lbl.text() or "completed" in lbl.text() 
                    lbl.setStyleSheet(f"color: {c['success'] if is_comp else c['destructive']}; font-weight: 600; font-size: 12px; border: none;")
            
            # Action Cell
            act_wid = self.table.cellWidget(i, 5)
            if act_wid:
                btn = act_wid.findChild(QPushButton)
                if btn:
                    btn.setStyleSheet(f"background-color: {c['primary']}; color: white; border-radius: 4px; font-weight: 600; border: none;")

class SettingsScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        self.scroll_layout = QVBoxLayout(scroll_content)
        self.scroll_layout.setContentsMargins(40, 40, 40, 40)
        self.scroll_layout.setSpacing(32)

        # Header
        header = QVBoxLayout()
        header.setSpacing(8)
        self.title_lbl = QLabel(t("settings.title"))
        header.addWidget(self.title_lbl)
        self.subtitle_lbl = QLabel(t("settings.description"))
        header.addWidget(self.subtitle_lbl)
        self.scroll_layout.addLayout(header)

        # Content Container
        self.content_container = QFrame()
        self.content_container.setObjectName("DialogFrame")
        container_layout = QHBoxLayout(self.content_container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)

        # Sidebar
        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(220)
        self.sidebar_layout = QVBoxLayout(self.sidebar)
        self.sidebar_layout.setContentsMargins(10, 20, 10, 20)
        self.sidebar_layout.setSpacing(8)
        
        self.tab_stack = QStackedWidget()
        self.tab_stack.setStyleSheet("background: transparent; border: none;")

        self.nav_btns = []
        self.nav_group = QButtonGroup(self) # Fixed: Use QButtonGroup for mutual exclusivity
        self.nav_group.setExclusive(True)
        
        self.tab_data = [
            (t("settings.tabs.general"), "/home/nickx/Desktop/D-secure-png/file.png"),
            (t("settings.tabs.account"), "/home/nickx/Desktop/D-secure-png/account.png"),
            (t("settings.tabs.network"), "/home/nickx/Desktop/D-secure-png/network.png")
        ]
        
        self.tab_widgets = [self.create_general_tab(), self.create_account_tab(), self.create_network_tab()]

        for i, (name, icon_path) in enumerate(self.tab_data):
            btn = QPushButton("  " + name)
            btn.setCheckable(True)
            btn.setMinimumHeight(44)
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            btn.clicked.connect(lambda checked, idx=i: self.switch_tab(idx))
            self.sidebar_layout.addWidget(btn)
            self.nav_btns.append(btn)
            self.nav_group.addButton(btn)
            self.tab_stack.addWidget(self.tab_widgets[i])

        self.nav_btns[0].setChecked(True)
        self.sidebar_layout.addStretch()

        container_layout.addWidget(self.sidebar)
        container_layout.addWidget(self.tab_stack, 1)
        self.scroll_layout.addWidget(self.content_container)
        self.scroll_layout.addStretch()
        
        self.scroll.setWidget(scroll_content)
        self.layout.addWidget(self.scroll)
        self.refresh_theme()

    def switch_tab(self, index):
        self.tab_stack.setCurrentIndex(index)

    def create_general_tab(self):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(35, 35, 35, 35); l.setSpacing(25)
        def add_setting(title, desc, widget):
            box = QVBoxLayout(); box.setSpacing(8)
            t_lbl = QLabel(title); t_lbl.setObjectName("SettingTitle")
            d_lbl = QLabel(desc); d_lbl.setObjectName("SettingDesc")
            box.addWidget(t_lbl); box.addWidget(d_lbl); box.addWidget(widget)
            l.addLayout(box)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["D-Secure Dark", "Standard Dark", "Enterprise Light", "D-Secure Light"])
        themes = ["dsecure", "dark", "light", "dsecure-light"]
        current = theme_manager.get_theme()
        if current in themes: self.theme_combo.setCurrentIndex(themes.index(current))
        self.theme_combo.currentIndexChanged.connect(self.handle_theme_change)
        add_setting(t("settings.general.appearance"), t("settings.general.themeDescription"), self.theme_combo)

        lang_combo = QComboBox()
        lang_combo.addItems(["English (US)", "Deutsch", "Français", "Español"])
        add_setting(t("settings.general.language"), t("settings.general.languageDescription"), lang_combo)
        l.addStretch()
        return w

    def handle_theme_change(self, index):
        themes = ["dsecure", "dark", "light", "dsecure-light"]
        theme_manager.set_theme(themes[index])
        if self.window() and hasattr(self.window(), "apply_theme"):
            self.window().apply_theme()

    def create_account_tab(self):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(35, 35, 35, 35); l.setSpacing(20)
        self.acc_title = QLabel(t("settings.account.userInfo"))
        l.addWidget(self.acc_title)
        self.acc_rows = []
        for lb, val in [(t("settings.account.name"), "Technician User"), (t("settings.account.email"), "tech@dsecure.com"), (t("settings.account.organization"), "SecureTech Solutions")]:
            row_wid = QWidget(); row = QHBoxLayout(row_wid); row.setContentsMargins(0,0,0,0)
            ll = QLabel(lb); row.addWidget(ll); row.addStretch()
            vv = QLabel(val); row.addWidget(vv); l.addWidget(row_wid)
            self.acc_rows.append((ll, vv))
        
        self.sync_btn = QPushButton("  " + t("settings.account.syncBtn"))
        self.sync_btn.setMinimumHeight(44)
        self.sync_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.sync_btn.clicked.connect(self.handle_sync_license)
        l.addWidget(self.sync_btn)
        l.addStretch()
        return w

    def handle_sync_license(self):
        if self.parent and hasattr(self.parent, "show_loading"):
            self.parent.show_loading(t("license.syncing"), 2000)

    def create_network_tab(self):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(35, 35, 35, 35); l.setSpacing(20)
        self.net_title = QLabel(t("settings.network.wifiNetworks"))
        l.addWidget(self.net_title); l.addStretch()
        return w

    def refresh_theme(self):
        c = theme_manager.get_colors()
        self.title_lbl.setStyleSheet(f"font-size: 24px; font-weight: 600; color: {c['text']}; border: none;")
        self.subtitle_lbl.setStyleSheet(f"color: {c['subtext']}; font-size: 14px; border: none;")
        self.content_container.setStyleSheet(f"QFrame#DialogFrame {{ background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 12px; }}")
        self.sidebar.setStyleSheet(f"background: {c['surface']}; border-right: 1px solid {c['border']}; border-radius: 0;")
        
        for i, btn in enumerate(self.nav_btns):
            btn.setIcon(QIcon(theme_manager.get_icon(self.tab_data[i][1], 16)))
            btn.setStyleSheet(f"""
                QPushButton {{ 
                    text-align: left; padding-left: 15px; border: none; border-radius: 6px; color: {c['subtext']}; background: transparent; 
                }} 
                QPushButton:hover {{ background: {c['bg']}; color: {c['text']}; }} 
                QPushButton:checked {{ background: {c['primary']}; color: white; font-weight: 600; }}
            """)
            
        for w in self.findChildren(QLabel):
            if w.objectName() == "SettingTitle": w.setStyleSheet(f"font-weight: 600; color: {c['text']}; border: none;")
            elif w.objectName() == "SettingDesc": w.setStyleSheet(f"font-size: 12px; color: {c['subtext']}; border: none;")
        
        if hasattr(self, "acc_title"): self.acc_title.setStyleSheet(f"font-size: 16px; font-weight: 600; color: {c['text']}; border: none;")
        if hasattr(self, "acc_rows"):
            for ll, vv in self.acc_rows:
                ll.setStyleSheet(f"color: {c['text']}; border: none;")
                vv.setStyleSheet(f"font-weight: 600; color: {c['subtext']}; border: none;")
        if hasattr(self, "sync_btn"): self.sync_btn.setIcon(QIcon(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/refresh.png", 16)))
        if hasattr(self, "net_title"): self.net_title.setStyleSheet(f"font-size: 16px; font-weight: 600; color: {c['text']}; border: none;")

class AboutScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        scroll_content = QWidget(); scroll_content.setStyleSheet("background: transparent;")
        self.scroll_layout = QVBoxLayout(scroll_content)
        self.scroll_layout.setContentsMargins(40, 40, 40, 40)
        self.scroll_layout.setSpacing(32)

        header = QVBoxLayout(); header.setAlignment(Qt.AlignmentFlag.AlignCenter); header.setSpacing(12)
        self.logo_lbl = QLabel()
        header.addWidget(self.logo_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        self.title_lbl = QLabel(t("about.productName"))
        header.addWidget(self.title_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        self.edition_lbl = QLabel(t("about.edition") + " v3.2.1-LTS")
        header.addWidget(self.edition_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        self.scroll_layout.addLayout(header)

        self.info_card = QFrame()
        self.info_card.setFixedWidth(700)
        self.info_card_layout = QVBoxLayout(self.info_card)
        self.info_card_layout.setContentsMargins(30, 30, 30, 30)
        self.info_card_layout.setSpacing(20)
        self.desc_lbl = QLabel(t("about.description")); self.desc_lbl.setWordWrap(True)
        self.info_card_layout.addWidget(self.desc_lbl)
        
        info_grid = QGridLayout()
        self.grid_items = []
        info_specs = [(t("about.version"), "3.2.1"), (t("about.license"), "Enterprise"), (t("about.support"), "support@dsecure.com"), (t("about.website"), "www.dsecure.com")]
        for i, (lab, val) in enumerate(info_specs):
            l = QLabel(lab); v = QLabel(val); info_grid.addWidget(l, i, 0); info_grid.addWidget(v, i, 1); self.grid_items.append((l, v))
        self.info_card_layout.addLayout(info_grid)
        self.scroll_layout.addWidget(self.info_card, alignment=Qt.AlignmentFlag.AlignCenter)
        self.scroll.setWidget(scroll_content)
        layout.addWidget(self.scroll)
        self.refresh_theme()

    def refresh_theme(self):
        c = theme_manager.get_colors()
        self.setStyleSheet(f"AboutScreen {{ background-color: {c['bg']}; }}")
        self.logo_lbl.setPixmap(theme_manager.get_icon("/home/nickx/Desktop/D-secure-png/sheild.png", 80))
        self.title_lbl.setStyleSheet(f"font-size: 28px; font-weight: 700; color: {c['text']}; border: none;")
        self.edition_lbl.setStyleSheet(f"color: {c['primary']}; font-size: 16px; font-weight: 600; border: none;")
        self.info_card.setStyleSheet(f"background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 12px;")
        self.desc_lbl.setStyleSheet(f"color: {c['text']}; font-size: 14px; line-height: 1.6; border: none;")
        for l, v in self.grid_items: l.setStyleSheet(f"color: {c['subtext']}; font-weight: 600;"); v.setStyleSheet(f"color: {c['text']};")

class HelpScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        scroll_content = QWidget(); scroll_content.setStyleSheet("background: transparent;")
        self.scroll_layout = QVBoxLayout(scroll_content)
        self.scroll_layout.setContentsMargins(40, 40, 40, 40)
        self.scroll_layout.setSpacing(32)

        header = QVBoxLayout(); header.setSpacing(8)
        self.title_lbl = QLabel(t("help.title")); header.addWidget(self.title_lbl)
        self.subtitle_lbl = QLabel(t("help.subtitle")); header.addWidget(self.subtitle_lbl)
        self.scroll_layout.addLayout(header)

        grid = QGridLayout(); grid.setSpacing(20)
        self.help_cards = []
        support_items = [(t("help.documentation"), t("help.docDesc"), "/home/nickx/Desktop/D-secure-png/file.png"), (t("help.faq"), t("help.faqDesc"), "/home/nickx/Desktop/D-secure-png/search.png")]
        for i, (title, desc, icon) in enumerate(support_items):
            card = QFrame(); card_lay = QVBoxLayout(card); card_lay.setContentsMargins(20, 20, 20, 20); card_lay.setSpacing(10)
            ico = QLabel(); tl = QLabel(title); ds = QLabel(desc); ds.setWordWrap(True)
            card_lay.addWidget(ico); card_lay.addWidget(tl); card_lay.addWidget(ds)
            grid.addWidget(card, 0, i); self.help_cards.append((card, ico, tl, ds, icon))
        self.scroll_layout.addLayout(grid)
        self.scroll.setWidget(scroll_content); layout.addWidget(self.scroll)
        self.refresh_theme()

    def refresh_theme(self):
        c = theme_manager.get_colors()
        self.setStyleSheet(f"HelpScreen {{ background-color: {c['bg']}; }}")
        self.title_lbl.setStyleSheet(f"font-size: 24px; font-weight: 600; color: {c['text']}; border: none;")
        self.subtitle_lbl.setStyleSheet(f"color: {c['subtext']}; font-size: 14px; border: none;")
        for card, ico, tl, ds, icon_path in self.help_cards:
            card.setStyleSheet(f"background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 12px;")
            ico.setPixmap(theme_manager.get_icon(icon_path, 32))
            tl.setStyleSheet(f"font-size: 16px; font-weight: 600; color: {c['text']}; border: none;")
            ds.setStyleSheet(f"color: {c['subtext']}; font-size: 13px; border: none;")
