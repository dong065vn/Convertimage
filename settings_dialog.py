"""
Settings Dialog
Dialog cài đặt ứng dụng
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QLabel, QLineEdit, QPushButton, QCheckBox, QSpinBox,
    QComboBox, QFileDialog, QGroupBox, QFormLayout, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class SettingsDialog(QDialog):
    """Dialog cài đặt ứng dụng"""
    
    settings_changed = pyqtSignal()
    
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self.initUI()
        self.load_settings()
    
    def initUI(self):
        self.setWindowTitle("⚙️ Cài Đặt")
        self.setMinimumSize(600, 500)
        self.setStyleSheet("""
            QDialog {
                background: #f8f9fa;
            }
            QTabWidget::pane {
                border: 2px solid #e2e8f0;
                border-radius: 10px;
                background: white;
            }
            QTabBar::tab {
                background: #e2e8f0;
                color: #64748b;
                padding: 10px 20px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 4px;
                font-weight: 500;
            }
            QTabBar::tab:selected {
                background: white;
                color: #1e293b;
                font-weight: 600;
            }
            QGroupBox {
                border: 2px solid #e2e8f0;
                border-radius: 10px;
                margin-top: 12px;
                padding-top: 12px;
                font-weight: 600;
                color: #1e293b;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 8px;
                background: white;
            }
            QLineEdit, QSpinBox, QComboBox {
                padding: 8px 12px;
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                background: #ffffff;
                color: #1e293b;
            }
            QLineEdit:focus, QSpinBox:focus, QComboBox:focus {
                border: 2px solid #3b82f6;
            }
            QPushButton {
                padding: 10px 20px;
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                background: white;
                color: #1e293b;
                font-weight: 500;
            }
            QPushButton:hover {
                background: #f8fafc;
                border: 2px solid #cbd5e1;
            }
            QPushButton#primary {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                            stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                border: 2px solid #1d4ed8;
                font-weight: 600;
            }
            QPushButton#primary:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                            stop:0 #2563eb, stop:1 #1d4ed8);
            }
            QCheckBox {
                color: #475569;
                font-weight: 500;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #cbd5e1;
                border-radius: 4px;
                background: white;
            }
            QCheckBox::indicator:checked {
                background: #3b82f6;
                border: 2px solid #2563eb;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        
        # Title
        title = QLabel("⚙️ Cài Đặt Ứng Dụng")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Tabs
        self.tabs = QTabWidget()
        
        # General tab
        self.general_tab = self.create_general_tab()
        self.tabs.addTab(self.general_tab, "🏠 Chung")
        
        # Export tab
        self.export_tab = self.create_export_tab()
        self.tabs.addTab(self.export_tab, "📥 Xuất File")
        
        # Advanced tab
        self.advanced_tab = self.create_advanced_tab()
        self.tabs.addTab(self.advanced_tab, "🔧 Nâng Cao")
        
        layout.addWidget(self.tabs)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.save_button = QPushButton("💾 Lưu")
        self.save_button.setObjectName("primary")
        self.save_button.clicked.connect(self.save_settings)
        
        self.cancel_button = QPushButton("❌ Hủy")
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        
        layout.addLayout(button_layout)
    
    def create_general_tab(self):
        """Create general settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(16)
        
        # Appearance group
        appearance_group = QGroupBox("🎨 Giao Diện")
        appearance_layout = QFormLayout()
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Light", "Dark", "Auto"])
        appearance_layout.addRow("Theme:", self.theme_combo)
        
        self.language_combo = QComboBox()
        self.language_combo.addItems(["Tiếng Việt", "English"])
        appearance_layout.addRow("Ngôn ngữ:", self.language_combo)
        
        appearance_group.setLayout(appearance_layout)
        layout.addWidget(appearance_group)
        
        # Output group
        output_group = QGroupBox("📁 Thư Mục Xuất File")
        output_layout = QVBoxLayout()
        
        dir_layout = QHBoxLayout()
        self.output_dir_input = QLineEdit()
        self.output_dir_input.setPlaceholderText("Chọn thư mục mặc định...")
        
        self.browse_button = QPushButton("📂 Chọn")
        self.browse_button.clicked.connect(self.browse_output_dir)
        
        dir_layout.addWidget(self.output_dir_input, 1)
        dir_layout.addWidget(self.browse_button)
        
        output_layout.addLayout(dir_layout)
        output_group.setLayout(output_layout)
        layout.addWidget(output_group)
        
        # Auto-save group
        autosave_group = QGroupBox("💾 Tự Động Lưu")
        autosave_layout = QFormLayout()
        
        self.autosave_checkbox = QCheckBox("Bật tự động lưu")
        autosave_layout.addRow("", self.autosave_checkbox)
        
        self.autosave_interval = QSpinBox()
        self.autosave_interval.setRange(60, 3600)
        self.autosave_interval.setSuffix(" giây")
        self.autosave_interval.setValue(300)
        autosave_layout.addRow("Khoảng thời gian:", self.autosave_interval)
        
        autosave_group.setLayout(autosave_layout)
        layout.addWidget(autosave_group)
        
        layout.addStretch()
        return tab
    
    def create_export_tab(self):
        """Create export settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(16)
        
        # Image export group
        image_group = QGroupBox("🖼️ Xuất Ảnh")
        image_layout = QFormLayout()
        
        self.default_quality = QSpinBox()
        self.default_quality.setRange(1, 100)
        self.default_quality.setValue(95)
        self.default_quality.setSuffix("%")
        image_layout.addRow("Chất lượng mặc định:", self.default_quality)
        
        self.include_metadata = QCheckBox("Bao gồm metadata")
        self.include_metadata.setChecked(True)
        image_layout.addRow("", self.include_metadata)
        
        image_group.setLayout(image_layout)
        layout.addWidget(image_group)
        
        # Document export group
        doc_group = QGroupBox("📄 Xuất Tài Liệu")
        doc_layout = QVBoxLayout()
        
        self.preserve_formatting = QCheckBox("Giữ nguyên định dạng")
        self.preserve_formatting.setChecked(True)
        doc_layout.addWidget(self.preserve_formatting)
        
        self.include_images = QCheckBox("Bao gồm hình ảnh gốc")
        self.include_images.setChecked(True)
        doc_layout.addWidget(self.include_images)
        
        doc_group.setLayout(doc_layout)
        layout.addWidget(doc_group)
        
        layout.addStretch()
        return tab
    
    def create_advanced_tab(self):
        """Create advanced settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(16)
        
        # Processing group
        processing_group = QGroupBox("⚡ Xử Lý")
        processing_layout = QFormLayout()
        
        self.max_image_size = QSpinBox()
        self.max_image_size.setRange(1, 100)
        self.max_image_size.setValue(10)
        self.max_image_size.setSuffix(" MB")
        processing_layout.addRow("Kích thước ảnh tối đa:", self.max_image_size)
        
        self.log_level = QComboBox()
        self.log_level.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
        self.log_level.setCurrentText("INFO")
        processing_layout.addRow("Mức độ log:", self.log_level)
        
        processing_group.setLayout(processing_layout)
        layout.addWidget(processing_group)
        
        # Recent files group
        recent_group = QGroupBox("📋 File Gần Đây")
        recent_layout = QFormLayout()
        
        self.max_recent_files = QSpinBox()
        self.max_recent_files.setRange(5, 50)
        self.max_recent_files.setValue(10)
        recent_layout.addRow("Số lượng tối đa:", self.max_recent_files)
        
        recent_group.setLayout(recent_layout)
        layout.addWidget(recent_group)
        
        layout.addStretch()
        return tab
    
    def browse_output_dir(self):
        """Browse for output directory"""
        dir_path = QFileDialog.getExistingDirectory(
            self, "Chọn Thư Mục Xuất File"
        )
        if dir_path:
            self.output_dir_input.setText(dir_path)
    
    def load_settings(self):
        """Load settings from config"""
        # General
        theme = self.config.get("theme", "light")
        index = self.theme_combo.findText(theme.capitalize())
        if index >= 0:
            self.theme_combo.setCurrentIndex(index)
        
        self.output_dir_input.setText(self.config.get("output_dir", ""))
        
        # Auto-save
        self.autosave_checkbox.setChecked(self.config.get("auto_save", True))
        self.autosave_interval.setValue(self.config.get("auto_save_interval", 300))
        
        # Export
        self.default_quality.setValue(self.config.get("default_quality", 95))
        self.include_metadata.setChecked(self.config.get("export_include_metadata", True))
        
        # Advanced
        max_size_mb = self.config.get("max_image_size", 10485760) // (1024 * 1024)
        self.max_image_size.setValue(max_size_mb)
        
        log_level = self.config.get("log_level", "INFO")
        index = self.log_level.findText(log_level)
        if index >= 0:
            self.log_level.setCurrentIndex(index)
        
        self.max_recent_files.setValue(self.config.get("max_recent_files", 10))
    
    def save_settings(self):
        """Save settings to config"""
        try:
            # General
            self.config.set("theme", self.theme_combo.currentText().lower())
            self.config.set("output_dir", self.output_dir_input.text())
            
            # Auto-save
            self.config.set("auto_save", self.autosave_checkbox.isChecked())
            self.config.set("auto_save_interval", self.autosave_interval.value())
            
            # Export
            self.config.set("default_quality", self.default_quality.value())
            self.config.set("export_include_metadata", self.include_metadata.isChecked())
            
            # Advanced
            max_size_bytes = self.max_image_size.value() * 1024 * 1024
            self.config.set("max_image_size", max_size_bytes)
            self.config.set("log_level", self.log_level.currentText())
            self.config.set("max_recent_files", self.max_recent_files.value())
            
            # Emit signal
            self.settings_changed.emit()
            
            QMessageBox.information(self, "Thành Công", "Đã lưu cài đặt!")
            self.accept()
        except Exception as e:
            QMessageBox.warning(self, "Lỗi", f"Không thể lưu cài đặt: {e}")
