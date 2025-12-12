"""
Theme Management Module
Quản lý themes (Light/Dark mode) cho ứng dụng
"""

# ===========================
# Light Theme (Default)
# ===========================
LIGHT_THEME = """
/* Global Styles */
* {
    font-family: 'Segoe UI', 'SF Pro Display', -apple-system, BlinkMacSystemFont, Roboto, 'Helvetica Neue', Arial, sans-serif;
    font-size: 13px;
}

QWidget {
    background-color: #f8f9fa;
    color: #1a1a1a;
}

/* Main Window */
QWidget#mainWindow {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #f8f9fa, stop:1 #e9ecef);
}

/* Header Section */
#appTitle {
    font-size: 24px;
    font-weight: 700;
    color: #1e293b;
    letter-spacing: -0.5px;
}

#subtitle {
    font-size: 12px;
    color: #64748b;
    font-weight: 500;
}

#apiLabel {
    font-weight: 600;
    color: #475569;
    font-size: 13px;
}

/* Side Navigation */
QWidget#sideNav {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #ffffff, stop:1 #f8f9fa);
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 4px;
}

#sideTitle {
    font-weight: 700;
    font-size: 11px;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin: 12px 0 8px 8px;
}

#navBtn {
    text-align: left;
    padding: 14px 16px;
    border: 2px solid transparent;
    border-radius: 12px;
    background: transparent;
    color: #475569;
    font-weight: 500;
    font-size: 14px;
    margin: 2px 0;
}

#navBtn:hover {
    background: #f1f5f9;
    color: #1e293b;
}

#navBtn:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #3b82f6, stop:1 #2563eb);
    color: white;
    border: 2px solid #1d4ed8;
    font-weight: 600;
}

/* Input Fields */
QLineEdit {
    padding: 10px 14px;
    border: 2px solid #e2e8f0;
    border-radius: 10px;
    background: #ffffff;
    color: #1e293b;
    selection-background-color: #3b82f6;
    font-size: 13px;
}

QLineEdit:focus {
    border: 2px solid #3b82f6;
    background: #ffffff;
}

QLineEdit:disabled {
    background: #f1f5f9;
    color: #94a3b8;
    border: 2px solid #e2e8f0;
}

/* Buttons */
QPushButton {
    padding: 10px 18px;
    border: 2px solid #e2e8f0;
    border-radius: 10px;
    background: #ffffff;
    color: #1e293b;
    font-weight: 500;
    font-size: 13px;
    min-height: 20px;
}

QPushButton:hover {
    background: #f8fafc;
    border: 2px solid #cbd5e1;
    color: #0f172a;
}

QPushButton:pressed {
    background: #e2e8f0;
}

QPushButton:disabled {
    background: #f1f5f9;
    color: #cbd5e1;
    border: 2px solid #e2e8f0;
}

/* Primary Buttons */
QPushButton#primary {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #3b82f6, stop:1 #2563eb);
    color: white;
    border: 2px solid #1d4ed8;
    font-weight: 600;
    padding: 12px 24px;
}

QPushButton#primary:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #2563eb, stop:1 #1d4ed8);
    border: 2px solid #1e40af;
}

QPushButton#primary:pressed {
    background: #1e40af;
}

QPushButton#primary:disabled {
    background: #cbd5e1;
    border: 2px solid #94a3b8;
}

/* Button Variants */
QPushButton#successBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #10b981, stop:1 #059669);
    color: white;
    border: 2px solid #047857;
    font-weight: 600;
}

QPushButton#successBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #059669, stop:1 #047857);
}

QPushButton#successBtn:disabled {
    background: #cbd5e1;
    border: 2px solid #94a3b8;
}

QPushButton#uploadBtn {
    background: #ffffff;
    border: 2px solid #3b82f6;
    color: #3b82f6;
    font-weight: 600;
}

QPushButton#uploadBtn:hover {
    background: #eff6ff;
    border: 2px solid #2563eb;
    color: #2563eb;
}

QPushButton#exportBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #8b5cf6, stop:1 #7c3aed);
    color: white;
    border: 2px solid #6d28d9;
    font-weight: 600;
}

QPushButton#exportBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #7c3aed, stop:1 #6d28d9);
}

QPushButton#exportBtn:disabled {
    background: #cbd5e1;
    border: 2px solid #94a3b8;
}

QPushButton#dangerBtn {
    background: #ffffff;
    border: 2px solid #ef4444;
    color: #ef4444;
    font-weight: 600;
}

QPushButton#dangerBtn:hover {
    background: #fef2f2;
    border: 2px solid #dc2626;
    color: #dc2626;
}

/* Section Headers */
#sectionTitle {
    font-size: 20px;
    font-weight: 700;
    color: #0f172a;
    margin: 8px 0 6px 0;
    letter-spacing: -0.3px;
}

#sectionDesc {
    font-size: 13px;
    color: #64748b;
    margin-bottom: 12px;
    font-style: italic;
}

#resultHeader {
    font-size: 14px;
    font-weight: 600;
    color: #475569;
    margin-top: 8px;
}

#infoBox {
    background: #f8fafc;
    border: 2px solid #e2e8f0;
    border-radius: 10px;
    padding: 12px;
    color: #475569;
    font-size: 12px;
    line-height: 1.6;
}

#fileLabel, #statusLabel {
    font-weight: 500;
    color: #475569;
    padding: 8px 12px;
    background: #f8fafc;
    border-radius: 8px;
}

#imageStatus {
    font-weight: 600;
    color: #3b82f6;
    font-size: 14px;
}

/* Text Areas */
#resultBox {
    background: #ffffff;
    border: 2px solid #e2e8f0;
    border-radius: 12px;
    padding: 12px;
    color: #1e293b;
    font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
    font-size: 12px;
    line-height: 1.6;
}

QTextEdit {
    selection-background-color: #3b82f6;
    selection-color: white;
}

/* Labels */
QLabel {
    color: #334155;
}

#muted {
    color: #64748b;
    font-size: 12px;
}

/* Progress Bar */
QProgressBar {
    border: 2px solid #e2e8f0;
    border-radius: 10px;
    background: #f1f5f9;
    text-align: center;
    color: #1e293b;
    font-weight: 600;
    height: 24px;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #3b82f6, stop:0.5 #2563eb, stop:1 #1d4ed8);
    border-radius: 8px;
    margin: 2px;
}

/* Scroll Areas */
QScrollArea {
    border: none;
    background: transparent;
}

QScrollBar:vertical {
    border: none;
    background: #f1f5f9;
    width: 12px;
    border-radius: 6px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #cbd5e1;
    border-radius: 6px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #94a3b8;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    border: none;
    background: #f1f5f9;
    height: 12px;
    border-radius: 6px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background: #cbd5e1;
    border-radius: 6px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background: #94a3b8;
}

/* Preview Dialog */
#previewCard {
    background: #ffffff;
    border: 2px solid #e2e8f0;
    border-radius: 16px;
    padding: 12px;
}

#previewCard:hover {
    border: 2px solid #cbd5e1;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

#previewInfo {
    font-weight: 600;
    font-size: 12px;
    color: #475569;
    background: #f8fafc;
    border: 2px dashed #cbd5e1;
    padding: 8px;
    border-radius: 8px;
}

#previewImage {
    background: #f8fafc;
    border-radius: 8px;
}

/* Tab Widget */
QTabWidget::pane {
    border: none;
    background: transparent;
}

QTabBar::tab {
    background: #e2e8f0;
    color: #64748b;
    padding: 10px 20px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 4px;
}

QTabBar::tab:selected {
    background: #ffffff;
    color: #1e293b;
    font-weight: 600;
}

/* Message Box */
QMessageBox {
    background: #ffffff;
}

QMessageBox QPushButton {
    min-width: 80px;
}

/* Group Box */
QGroupBox {
    border: 2px solid #e2e8f0;
    border-radius: 12px;
    margin-top: 12px;
    padding-top: 12px;
    font-weight: 600;
    color: #1e293b;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 8px;
    background: #f8f9fa;
}

/* Splitter */
QSplitter::handle {
    background: #e2e8f0;
    width: 2px;
}

QSplitter::handle:hover {
    background: #cbd5e1;
}

/* Drag & Drop Zone */
#dropZone {
    border: 3px dashed #cbd5e1;
    border-radius: 12px;
    background: #f8fafc;
}

#dropZone:hover {
    border: 3px dashed #3b82f6;
    background: #eff6ff;
}
"""

# ===========================
# Dark Theme
# ===========================
DARK_THEME = """
/* Global Styles - Dark */
* {
    font-family: 'Segoe UI', 'SF Pro Display', -apple-system, BlinkMacSystemFont, Roboto, 'Helvetica Neue', Arial, sans-serif;
    font-size: 13px;
}

QWidget {
    background-color: #1e1e1e;
    color: #e0e0e0;
}

/* Main Window */
QWidget#mainWindow {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #1e1e1e, stop:1 #171717);
}

/* Header Section */
#appTitle {
    font-size: 24px;
    font-weight: 700;
    color: #f8f9fa;
    letter-spacing: -0.5px;
}

#subtitle {
    font-size: 12px;
    color: #94a3b8;
    font-weight: 500;
}

#apiLabel {
    font-weight: 600;
    color: #cbd5e1;
    font-size: 13px;
}

/* Side Navigation */
QWidget#sideNav {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #2d2d2d, stop:1 #252525);
    border: 1px solid #3f3f3f;
    border-radius: 16px;
    padding: 4px;
}

#sideTitle {
    font-weight: 700;
    font-size: 11px;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin: 12px 0 8px 8px;
}

#navBtn {
    text-align: left;
    padding: 14px 16px;
    border: 2px solid transparent;
    border-radius: 12px;
    background: transparent;
    color: #cbd5e1;
    font-weight: 500;
    font-size: 14px;
    margin: 2px 0;
}

#navBtn:hover {
    background: #3a3a3a;
    color: #f8f9fa;
}

#navBtn:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #3b82f6, stop:1 #2563eb);
    color: white;
    border: 2px solid #1d4ed8;
    font-weight: 600;
}

/* Input Fields */
QLineEdit {
    padding: 10px 14px;
    border: 2px solid #3f3f3f;
    border-radius: 10px;
    background: #2d2d2d;
    color: #e0e0e0;
    selection-background-color: #3b82f6;
    font-size: 13px;
}

QLineEdit:focus {
    border: 2px solid #3b82f6;
    background: #2d2d2d;
}

QLineEdit:disabled {
    background: #252525;
    color: #6b7280;
    border: 2px solid #3f3f3f;
}

/* Buttons */
QPushButton {
    padding: 10px 18px;
    border: 2px solid #3f3f3f;
    border-radius: 10px;
    background: #2d2d2d;
    color: #e0e0e0;
    font-weight: 500;
    font-size: 13px;
    min-height: 20px;
}

QPushButton:hover {
    background: #3a3a3a;
    border: 2px solid #525252;
    color: #f8f9fa;
}

QPushButton:pressed {
    background: #252525;
}

QPushButton:disabled {
    background: #252525;
    color: #6b7280;
    border: 2px solid #3f3f3f;
}

/* Primary Buttons */
QPushButton#primary {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #3b82f6, stop:1 #2563eb);
    color: white;
    border: 2px solid #1d4ed8;
    font-weight: 600;
    padding: 12px 24px;
}

QPushButton#primary:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #2563eb, stop:1 #1d4ed8);
    border: 2px solid #1e40af;
}

QPushButton#primary:pressed {
    background: #1e40af;
}

QPushButton#primary:disabled {
    background: #3f3f3f;
    border: 2px solid #525252;
}

/* Button Variants */
QPushButton#successBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #10b981, stop:1 #059669);
    color: white;
    border: 2px solid #047857;
    font-weight: 600;
}

QPushButton#successBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #059669, stop:1 #047857);
}

QPushButton#successBtn:disabled {
    background: #3f3f3f;
    border: 2px solid #525252;
}

QPushButton#uploadBtn {
    background: #2d2d2d;
    border: 2px solid #3b82f6;
    color: #60a5fa;
    font-weight: 600;
}

QPushButton#uploadBtn:hover {
    background: #1e3a5f;
    border: 2px solid #2563eb;
    color: #93c5fd;
}

QPushButton#exportBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #8b5cf6, stop:1 #7c3aed);
    color: white;
    border: 2px solid #6d28d9;
    font-weight: 600;
}

QPushButton#exportBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #7c3aed, stop:1 #6d28d9);
}

QPushButton#exportBtn:disabled {
    background: #3f3f3f;
    border: 2px solid #525252;
}

QPushButton#dangerBtn {
    background: #2d2d2d;
    border: 2px solid #ef4444;
    color: #f87171;
    font-weight: 600;
}

QPushButton#dangerBtn:hover {
    background: #4c1d1d;
    border: 2px solid #dc2626;
    color: #fca5a5;
}

/* Section Headers */
#sectionTitle {
    font-size: 20px;
    font-weight: 700;
    color: #f8f9fa;
    margin: 8px 0 6px 0;
    letter-spacing: -0.3px;
}

#sectionDesc {
    font-size: 13px;
    color: #94a3b8;
    margin-bottom: 12px;
    font-style: italic;
}

#resultHeader {
    font-size: 14px;
    font-weight: 600;
    color: #cbd5e1;
    margin-top: 8px;
}

#infoBox {
    background: #252525;
    border: 2px solid #3f3f3f;
    border-radius: 10px;
    padding: 12px;
    color: #cbd5e1;
    font-size: 12px;
    line-height: 1.6;
}

#fileLabel, #statusLabel {
    font-weight: 500;
    color: #cbd5e1;
    padding: 8px 12px;
    background: #252525;
    border-radius: 8px;
}

#imageStatus {
    font-weight: 600;
    color: #60a5fa;
    font-size: 14px;
}

/* Text Areas */
#resultBox {
    background: #252525;
    border: 2px solid #3f3f3f;
    border-radius: 12px;
    padding: 12px;
    color: #e0e0e0;
    font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
    font-size: 12px;
    line-height: 1.6;
}

QTextEdit {
    selection-background-color: #3b82f6;
    selection-color: white;
}

/* Labels */
QLabel {
    color: #cbd5e1;
}

#muted {
    color: #94a3b8;
    font-size: 12px;
}

/* Progress Bar */
QProgressBar {
    border: 2px solid #3f3f3f;
    border-radius: 10px;
    background: #252525;
    text-align: center;
    color: #e0e0e0;
    font-weight: 600;
    height: 24px;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #3b82f6, stop:0.5 #2563eb, stop:1 #1d4ed8);
    border-radius: 8px;
    margin: 2px;
}

/* Scroll Areas */
QScrollArea {
    border: none;
    background: transparent;
}

QScrollBar:vertical {
    border: none;
    background: #252525;
    width: 12px;
    border-radius: 6px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #525252;
    border-radius: 6px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #6b7280;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    border: none;
    background: #252525;
    height: 12px;
    border-radius: 6px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background: #525252;
    border-radius: 6px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background: #6b7280;
}

/* Preview Dialog */
#previewCard {
    background: #2d2d2d;
    border: 2px solid #3f3f3f;
    border-radius: 16px;
    padding: 12px;
}

#previewCard:hover {
    border: 2px solid #525252;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5);
}

#previewInfo {
    font-weight: 600;
    font-size: 12px;
    color: #cbd5e1;
    background: #252525;
    border: 2px dashed #525252;
    padding: 8px;
    border-radius: 8px;
}

#previewImage {
    background: #252525;
    border-radius: 8px;
}

/* Tab Widget */
QTabWidget::pane {
    border: none;
    background: transparent;
}

QTabBar::tab {
    background: #3f3f3f;
    color: #94a3b8;
    padding: 10px 20px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 4px;
}

QTabBar::tab:selected {
    background: #2d2d2d;
    color: #f8f9fa;
    font-weight: 600;
}

/* Message Box */
QMessageBox {
    background: #2d2d2d;
}

QMessageBox QPushButton {
    min-width: 80px;
}

/* Group Box */
QGroupBox {
    border: 2px solid #3f3f3f;
    border-radius: 12px;
    margin-top: 12px;
    padding-top: 12px;
    font-weight: 600;
    color: #e0e0e0;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 8px;
    background: #1e1e1e;
}

/* Splitter */
QSplitter::handle {
    background: #3f3f3f;
    width: 2px;
}

QSplitter::handle:hover {
    background: #525252;
}

/* Drag & Drop Zone */
#dropZone {
    border: 3px dashed #525252;
    border-radius: 12px;
    background: #252525;
}

#dropZone:hover {
    border: 3px dashed #3b82f6;
    background: #1e3a5f;
}

/* Dialogs */
QDialog {
    background: #2d2d2d;
}
"""


def get_theme(theme_name: str = "light") -> str:
    """
    Get theme stylesheet
    
    Args:
        theme_name: "light" or "dark"
    
    Returns:
        QSS stylesheet string
    """
    if theme_name.lower() == "dark":
        return DARK_THEME
    return LIGHT_THEME


def apply_theme(widget, theme_name: str = "light"):
    """
    Apply theme to widget
    
    Args:
        widget: QWidget to apply theme to
        theme_name: "light" or "dark"
    """
    widget.setStyleSheet(get_theme(theme_name))
