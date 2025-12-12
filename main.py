import sys
import os
import re
import tempfile
import subprocess
import shutil

from docx import Document
from docx.shared import Inches

from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QTextEdit, QFileDialog,
    QLabel, QHBoxLayout, QLineEdit, QMessageBox, QProgressBar, QScrollArea,
    QDialog, QGridLayout, QTabWidget, QFrame, QButtonGroup, QRadioButton,
    QSplitter, QGroupBox, QSizePolicy, QMenu
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QPixmap, QGuiApplication, QShortcut, QKeySequence, QAction

from google import genai
from PIL import Image
from latex2mathml.converter import convert as latex_to_mathml
from lxml import etree

# Import new modules
from config import Config, SecureKeyManager
from logger import get_logger, init_logger, ErrorTracker
from utils import (
    BatchProcessor, ExportManager, FileValidator,
    TextProcessor, format_file_size, get_safe_filename
)
from settings_dialog import SettingsDialog
from themes import get_theme, apply_theme
from history_manager import HistoryManager


# ===========================
# Dialog xem trước ảnh
# ===========================
class ImagePreviewDialog(QDialog):
    def __init__(self, images, parent=None):
        super().__init__(parent)
        self.images = images
        self.initUI()

    def initUI(self):
        self.setWindowTitle(f'🖼️ Xem trước {len(self.images)} hình ảnh')
        self.setGeometry(200, 200, 1020, 720)
        self.setStyleSheet("""
            QDialog {
                background: #f8f9fa;
            }
            QPushButton {
                padding: 10px 24px;
                border: 2px solid #e2e8f0;
                border-radius: 10px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                            stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                            stop:0 #2563eb, stop:1 #1d4ed8);
            }
        """)

        layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()
        grid = QGridLayout(content)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(16)

        r = c = 0
        for i, img in enumerate(self.images):
            try:
                img_lbl = QLabel()
                pm = QPixmap(img['path'])
                pm = pm.scaled(420, 420, Qt.AspectRatioMode.KeepAspectRatio,
                               Qt.TransformationMode.SmoothTransformation)
                img_lbl.setPixmap(pm)
                img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                img_lbl.setObjectName("previewImage")

                info = QLabel(
                    f"HÌNH ẢNH {i+1}\nKích thước: {img.get('size_info','N/A')}\nNguồn: {img.get('source','N/A')}"
                )
                info.setAlignment(Qt.AlignmentFlag.AlignCenter)
                info.setObjectName("previewInfo")

                box = QVBoxLayout()
                box.addWidget(info)
                box.addWidget(img_lbl)
                container = QWidget()
                container.setLayout(box)
                container.setObjectName("previewCard")

                grid.addWidget(container, r, c)
                c += 1
                if c >= 2:
                    c = 0
                    r += 1
            except Exception as e:
                print("Preview error:", e)

        scroll.setWidget(content)
        layout.addWidget(scroll)

        btn = QPushButton('✓ Đóng')
        btn.clicked.connect(self.accept)
        layout.addWidget(btn)


# ===========================
# Threads gọi Gemini
# ===========================
class ConversionThread(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, client, uploaded_file, prompt):
        super().__init__()
        self.client = client
        self.uploaded_file = uploaded_file
        self.prompt = prompt
        self.max_retries = 3
        self.retry_delay = 60
        self.is_running = True

    def run(self):
        for attempt in range(self.max_retries):
            if not self.is_running:
                return
            try:
                for i in range(0, 50):
                    if not self.is_running:
                        return
                    self.progress.emit(i)
                    self.msleep(30)

                # Support both file-based and text-only conversion
                if self.uploaded_file:
                    contents = [self.uploaded_file, self.prompt]
                else:
                    contents = [self.prompt]

                resp = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=contents,
                )

                for i in range(50, 101):
                    if not self.is_running:
                        return
                    self.progress.emit(i)
                    self.msleep(15)

                text = getattr(resp, "text", "") or ""
                if not text.strip():
                    raise RuntimeError("Gemini không trả về nội dung.")
                self.finished.emit(text)
                return

            except Exception as e:
                if "429" in str(e) and attempt < self.max_retries - 1:
                    self.error.emit(f"Rate limit. Thử lại sau {self.retry_delay}s...")
                    self.msleep(self.retry_delay * 1000)
                else:
                    self.error.emit(str(e))
                    return

    def stop(self):
        self.is_running = False


class ImageConversionThread(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, client, content_list):
        super().__init__()
        self.client = client
        self.content_list = content_list
        self.max_retries = 3
        self.retry_delay = 60
        self.is_running = True

    def run(self):
        for attempt in range(self.max_retries):
            if not self.is_running:
                return
            try:
                for i in range(0, 50):
                    if not self.is_running:
                        return
                    self.progress.emit(i)
                    self.msleep(30)

                resp = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=self.content_list,
                )

                for i in range(50, 101):
                    if not self.is_running:
                        return
                    self.progress.emit(i)
                    self.msleep(15)

                text = getattr(resp, "text", "") or ""
                if not text.strip():
                    raise RuntimeError("Gemini không trả về nội dung.")
                self.finished.emit(text)
                return

            except Exception as e:
                if "429" in str(e) and attempt < self.max_retries - 1:
                    self.error.emit(f"Rate limit. Thử lại sau {self.retry_delay}s...")
                    self.msleep(self.retry_delay * 1000)
                else:
                    self.error.emit(str(e))
                    return

    def stop(self):
        self.is_running = False


# ===========================
# Tab PDF
# ===========================
class WordTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_converter = parent
        self.initUI()

    def initUI(self):
        root = QVBoxLayout(self)
        root.setSpacing(12)

        header = QLabel("📄 PDF → Word")
        header.setObjectName("sectionTitle")
        root.addWidget(header)

        # Description
        desc = QLabel("Chuyển đổi file PDF thành văn bản Word với công thức toán học LaTeX")
        desc.setObjectName("sectionDesc")
        root.addWidget(desc)

        bar = QHBoxLayout()
        bar.setSpacing(10)

        self.convert_button = QPushButton('🚀 Convert PDF to Text')
        self.convert_button.setObjectName("primary")
        self.convert_button.clicked.connect(self.convert_pdf_to_text)
        self.convert_button.setEnabled(False)

        self.export_word_button = QPushButton('📥 Export DOCX')
        self.export_word_button.setObjectName("exportBtn")
        self.export_word_button.clicked.connect(self.export_to_word)
        self.export_word_button.setEnabled(False)

        self.export_pandoc_button = QPushButton('📥 Pandoc (giữ công thức)')
        self.export_pandoc_button.setObjectName("exportBtn")
        self.export_pandoc_button.clicked.connect(self.export_to_word_pandoc)
        self.export_pandoc_button.setEnabled(False)

        for w in (self.convert_button, self.export_word_button, self.export_pandoc_button):
            bar.addWidget(w)
        root.addLayout(bar)

        result_header = QLabel('📝 Kết quả:')
        result_header.setObjectName("resultHeader")
        root.addWidget(result_header)

        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setObjectName("resultBox")
        self.result_text.setPlaceholderText("Kết quả chuyển đổi sẽ hiển thị tại đây...")
        root.addWidget(self.result_text, 1)

    def convert_pdf_to_text(self):
        if not self.parent_converter.client:
            QMessageBox.warning(self, "API", "Vui lòng nhập API Key.")
            return
        if not self.parent_converter.uploaded_file:
            self.result_text.setText("Vui lòng upload PDF trước.")
            return

        prompt = """
Hãy nhận diện và gõ lại [CHÍNH XÁC] toàn bộ nội dung PDF thành văn bản, bao gồm TẤT CẢ công thức Toán học bọc trong dấu $.

[YÊU CẦU]:
- CHỈ gõ lại nội dung có trong PDF
- KHÔNG thêm nội dung mới
- Giữ nguyên cấu trúc dòng; bỏ qua hình vẽ
- Công thức phải là LaTeX và bọc trong $ ... $
"""
        self.parent_converter.start_conversion(
            prompt,
            result_widget=self.result_text,
            convert_button=self.convert_button,
            export_buttons=[self.export_word_button, self.export_pandoc_button]
        )

    def export_to_word(self):
        if not getattr(self.parent_converter, 'pdf_text', '').strip():
            QMessageBox.warning(self, "Xuất DOCX", "Vui lòng convert trước.")
            return

        out, _ = QFileDialog.getSaveFileName(self, "Lưu DOCX", "", "Word Documents (*.docx)")
        if not out:
            return
        try:
            self.parent_converter.export_with_python_docx(out)
        except Exception as e:
            QMessageBox.warning(self, "Lỗi", str(e))

    def export_to_word_pandoc(self):
        if not getattr(self.parent_converter, 'pdf_text', '').strip():
            QMessageBox.warning(self, "Xuất DOCX", "Vui lòng convert trước.")
            return
        out, _ = QFileDialog.getSaveFileName(self, "Lưu DOCX (Pandoc)", "", "Word Documents (*.docx)")
        if not out:
            return
        self._export_with_pandoc(out)

    def _export_with_pandoc(self, output_path):
        # Use NamedTemporaryFile for secure temporary file handling
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.md', encoding='utf-8', delete=False) as f:
                temp_md = f.name
                f.write(self.parent_converter.pdf_text)

            cmd = ['pandoc', temp_md, '-o', output_path, '--from=markdown', '--to=docx', '--standalone']
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode == 0:
                QMessageBox.information(self, "Hoàn tất", f"Đã xuất DOCX:\n{output_path}")
            else:
                raise RuntimeError(r.stderr or "Pandoc lỗi.")
        except FileNotFoundError:
            QMessageBox.warning(self, "Pandoc", "Chưa cài Pandoc hoặc chưa có trong PATH.")
        finally:
            try:
                if 'temp_md' in locals() and os.path.exists(temp_md):
                    os.unlink(temp_md)
            except Exception:
                pass


# ===========================
# Tab Ảnh
# ===========================
class ImageTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_converter = parent
        self.uploaded_images = []
        self.initUI()

    def initUI(self):
        root = QVBoxLayout(self)
        root.setSpacing(12)

        header = QLabel("🖼️ Image → Word")
        header.setObjectName("sectionTitle")
        root.addWidget(header)

        # Description
        desc = QLabel("Nhận diện và chuyển đổi ảnh thành văn bản Word với công thức toán học LaTeX")
        desc.setObjectName("sectionDesc")
        root.addWidget(desc)

        row1 = QHBoxLayout()
        row1.setSpacing(10)
        self.btn_upload = QPushButton('📁 Upload Images')
        self.btn_upload.setObjectName("uploadBtn")
        self.btn_upload.clicked.connect(self.upload_images)
        self.btn_clip = QPushButton('📋 Paste from Clipboard')
        self.btn_clip.clicked.connect(self.paste_from_clipboard)
        self.btn_clear = QPushButton('🗑️ Clear All')
        self.btn_clear.setObjectName("dangerBtn")
        self.btn_clear.clicked.connect(self.clear_images)
        for w in (self.btn_upload, self.btn_clip, self.btn_clear):
            row1.addWidget(w)
        root.addLayout(row1)

        row2 = QHBoxLayout()
        row2.setSpacing(10)
        self.image_status_label = QLabel("📷 Chưa có ảnh nào")
        self.image_status_label.setObjectName("imageStatus")
        self.preview_images_button = QPushButton('👁️ Preview')
        self.preview_images_button.clicked.connect(self.show_image_preview)
        self.preview_images_button.setEnabled(False)
        row2.addWidget(self.image_status_label, 1)
        row2.addWidget(self.preview_images_button)
        root.addLayout(row2)

        row3 = QHBoxLayout()
        row3.setSpacing(10)
        self.convert_button = QPushButton('🚀 Convert Images to Text')
        self.convert_button.setObjectName("primary")
        self.convert_button.clicked.connect(self.convert_images_to_text)
        self.convert_button.setEnabled(False)

        self.export_word_button = QPushButton('📥 Export DOCX (kèm ảnh)')
        self.export_word_button.setObjectName("exportBtn")
        self.export_word_button.clicked.connect(self.export_to_word)
        self.export_word_button.setEnabled(False)

        self.export_pandoc_button = QPushButton('📥 Pandoc (giữ công thức)')
        self.export_pandoc_button.setObjectName("exportBtn")
        self.export_pandoc_button.clicked.connect(self.export_to_word_pandoc)
        self.export_pandoc_button.setEnabled(False)

        for w in (self.convert_button, self.export_word_button, self.export_pandoc_button):
            row3.addWidget(w)
        root.addLayout(row3)

        result_header = QLabel('📝 Kết quả:')
        result_header.setObjectName("resultHeader")
        root.addWidget(result_header)

        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setObjectName("resultBox")
        self.result_text.setPlaceholderText("Kết quả chuyển đổi sẽ hiển thị tại đây...")
        root.addWidget(self.result_text, 1)

    # --- image helpers ---
    def upload_images(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Chọn ảnh", "", "Image Files (*.png *.jpg *.jpeg *.bmp *.gif *.tiff)"
        )
        if paths:
            self._add_images(paths)

    def paste_from_clipboard(self):
        cb = QApplication.clipboard()
        if cb.mimeData().hasImage():
            img = cb.image()
            if not img.isNull():
                # Use NamedTemporaryFile for secure temporary file handling
                try:
                    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
                        tmp = f.name
                    if img.save(tmp, 'PNG'):
                        self._add_images([tmp], source='Clipboard')
                        QMessageBox.information(self, "Clipboard", "Đã dán ảnh.")
                    else:
                        QMessageBox.warning(self, "Clipboard", "Không lưu được ảnh.")
                except Exception as e:
                    QMessageBox.warning(self, "Clipboard", f"Lỗi lưu ảnh: {e}")
        else:
            QMessageBox.information(self, "Clipboard", "Không có ảnh trong clipboard.")

    def _add_images(self, file_paths, source='Upload'):
        for p in file_paths:
            try:
                if self.parent_converter.output_dir:
                    img_dir = os.path.join(self.parent_converter.output_dir, "Images")
                    os.makedirs(img_dir, exist_ok=True)
                    filename = f"img_{len(self.uploaded_images)+1}_{os.path.basename(p)}"
                    dest = os.path.join(img_dir, filename)
                    shutil.copy2(p, dest)
                    try:
                        with Image.open(dest) as im:
                            w, h = im.size
                            size_info = f"{w}x{h}px"
                        path = dest
                    except Exception:
                        size_info = "Unknown"; path = dest
                else:
                    try:
                        with Image.open(p) as im:
                            w, h = im.size
                            size_info = f"{w}x{h}px"
                    except Exception:
                        size_info = "Unknown"
                    path = p
                    filename = os.path.basename(p)

                self.uploaded_images.append({
                    'path': path,
                    'filename': filename,
                    'source': source,
                    'size_info': size_info,
                    'index': len(self.uploaded_images) + 1
                })
            except Exception as e:
                QMessageBox.warning(self, "Ảnh", f"Lỗi xử lý: {p}\n{e}")

        self._update_status()

    def clear_images(self):
        self.uploaded_images = []
        self._update_status()

    def _update_status(self):
        has = len(self.uploaded_images)
        if has:
            self.image_status_label.setText(f"📷 Đã tải {has} ảnh")
            self.preview_images_button.setEnabled(True)
            self.convert_button.setEnabled(True)
        else:
            self.image_status_label.setText("📷 Chưa có ảnh nào")
            self.preview_images_button.setEnabled(False)
            self.convert_button.setEnabled(False)
            self.export_word_button.setEnabled(False)
            self.export_pandoc_button.setEnabled(False)

    def show_image_preview(self):
        if not self.uploaded_images:
            return
        ImagePreviewDialog(self.uploaded_images, self).exec()

    def convert_images_to_text(self):
        if not self.parent_converter.client:
            QMessageBox.warning(self, "API", "Vui lòng nhập API Key.")
            return
        if not self.uploaded_images:
            self.result_text.setText("Vui lòng upload ảnh trước.")
            return

        try:
            uploads = []
            for idx, it in enumerate(self.uploaded_images):
                try:
                    up = self.parent_converter.client.files.upload(file=it['path'])
                    uploads.append(up)
                except Exception as upload_err:
                    QMessageBox.warning(
                        self,
                        "Upload ảnh",
                        f"Lỗi upload ảnh {idx+1} ({it.get('filename', 'unknown')}): {upload_err}"
                    )
                    return

            prompt = f"""
Hãy nhận diện và gõ lại [CHÍNH XÁC] toàn bộ nội dung trong {len(self.uploaded_images)} hình ảnh,
mọi công thức Toán học phải là LaTeX và BỌC TRONG $ ... $.
Không thêm nội dung mới; giữ nguyên cấu trúc dòng; bỏ qua hình vẽ.
"""
            content_list = uploads + [prompt]
            self._start(content_list)
        except Exception as e:
            QMessageBox.warning(self, "Upload ảnh", str(e))

    def _start(self, content_list):
        self.convert_button.setEnabled(False)
        self.export_word_button.setEnabled(False)
        self.export_pandoc_button.setEnabled(False)
        self.parent_converter.progress_bar.setValue(0)
        self.result_text.setPlainText("Đang chuyển ảnh...")
        self.parent_converter.status_label.setText("Converting images...")

        self.thread = ImageConversionThread(self.parent_converter.client, content_list)
        self.thread.progress.connect(self.parent_converter.update_progress)
        self.thread.finished.connect(self._on_done)
        self.thread.error.connect(self._on_err)
        self.thread.start()

    def _on_done(self, text):
        self.parent_converter.pdf_text = self.parent_converter.process_formulas(text)
        self.result_text.setPlainText(self.parent_converter.pdf_text)
        self.convert_button.setEnabled(True)
        self.export_word_button.setEnabled(True)
        self.export_pandoc_button.setEnabled(True)
        self.parent_converter.status_label.setText("Done.")

    def _on_err(self, msg):
        self.result_text.append(f"\n[ERROR] {msg}")
        self.convert_button.setEnabled(True)
        self.parent_converter.status_label.setText("Error.")

    def export_to_word(self):
        if not getattr(self.parent_converter, 'pdf_text', '').strip():
            QMessageBox.warning(self, "Xuất DOCX", "Chưa có nội dung.")
            return
        out, _ = QFileDialog.getSaveFileName(self, "Lưu DOCX", "", "Word Documents (*.docx)")
        if not out:
            return
        try:
            # GIỮ NGUYÊN kích thước ảnh gốc (không ép width/height)
            self.parent_converter.export_with_python_docx(out, include_original_images=True)
        except Exception as e:
            QMessageBox.warning(self, "Lỗi", str(e))

    def export_to_word_pandoc(self):
        if not getattr(self.parent_converter, 'pdf_text', '').strip():
            QMessageBox.warning(self, "Xuất DOCX", "Chưa có nội dung.")
            return
        out, _ = QFileDialog.getSaveFileName(self, "Lưu DOCX (Pandoc)", "", "Word Documents (*.docx)")
        if not out:
            return
        self._export_with_pandoc(out)

    def _export_with_pandoc(self, output_path):
        # Use NamedTemporaryFile for secure temporary file handling
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.md', encoding='utf-8', delete=False) as f:
                temp_md = f.name
                f.write(self.parent_converter.pdf_text)

            cmd = ['pandoc', temp_md, '-o', output_path, '--from=markdown', '--to=docx', '--standalone']
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode == 0:
                QMessageBox.information(self, "Hoàn tất", f"Đã xuất DOCX:\n{output_path}")
            else:
                raise RuntimeError(r.stderr or "Pandoc lỗi.")
        except FileNotFoundError:
            QMessageBox.warning(self, "Pandoc", "Chưa cài Pandoc hoặc chưa có trong PATH.")
        finally:
            try:
                if 'temp_md' in locals() and os.path.exists(temp_md):
                    os.unlink(temp_md)
            except Exception:
                pass


# ===========================
# Tab LaTeX to MathType
# ===========================
class LaTeXTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_converter = parent
        self.latex_text = ""
        self.mathml_result = ""
        self.initUI()

    def initUI(self):
        root = QVBoxLayout(self)
        root.setSpacing(12)

        header = QLabel("🔢 LaTeX → MathType")
        header.setObjectName("sectionTitle")
        root.addWidget(header)

        # Description
        desc = QLabel("Sử dụng Gemini AI để chuyển đổi văn bản LaTeX từ AI sang định dạng Word-compatible MathML")
        desc.setObjectName("sectionDesc")
        root.addWidget(desc)

        # Instruction box
        instruction = QLabel(
            "💡 Hướng dẫn:\n"
            "1. Nhập API Key Gemini trước (nếu chưa có)\n"
            "2. Copy văn bản từ AI (có thể chứa công thức $...$ hoặc $$...$$)\n"
            "3. Paste vào ô bên dưới hoặc click 'Paste từ Clipboard'\n"
            "4. Click 'Chuyển đổi' - Gemini AI sẽ xử lý LaTeX thành MathML\n"
            "5. Copy kết quả và paste vào Word (Ctrl+V)"
        )
        instruction.setObjectName("infoBox")
        instruction.setWordWrap(True)
        root.addWidget(instruction)

        # Button row 1
        row1 = QHBoxLayout()
        row1.setSpacing(10)

        self.btn_paste = QPushButton('📋 Paste từ Clipboard')
        self.btn_paste.clicked.connect(self.paste_from_clipboard)

        self.btn_clear_input = QPushButton('🗑️ Xóa Input')
        self.btn_clear_input.setObjectName("dangerBtn")
        self.btn_clear_input.clicked.connect(self.clear_input)

        self.btn_sample = QPushButton('📝 Load Mẫu')
        self.btn_sample.clicked.connect(self.load_sample)

        for w in (self.btn_paste, self.btn_clear_input, self.btn_sample):
            row1.addWidget(w)
        root.addLayout(row1)

        # Input text area
        input_header = QLabel('📥 Văn bản LaTeX từ AI:')
        input_header.setObjectName("resultHeader")
        root.addWidget(input_header)

        self.input_text = QTextEdit()
        self.input_text.setObjectName("resultBox")
        self.input_text.setPlaceholderText(
            "Paste văn bản có chứa công thức LaTeX vào đây...\n\n"
            "Ví dụ:\n"
            "Phương trình bậc hai: $ax^2 + bx + c = 0$\n"
            "Nghiệm: $x = \\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}$\n\n"
            "Tích phân: $$\\int_0^\\infty e^{-x^2} dx = \\frac{\\sqrt{\\pi}}{2}$$"
        )
        root.addWidget(self.input_text, 1)

        # Button row 2
        row2 = QHBoxLayout()
        row2.setSpacing(10)

        self.btn_convert = QPushButton('🚀 Chuyển đổi với Gemini AI')
        self.btn_convert.setObjectName("primary")
        self.btn_convert.clicked.connect(self.convert_latex)
        self.btn_convert.setToolTip("Sử dụng Gemini AI để chuyển đổi LaTeX sang MathML (Khuyến nghị)")

        self.btn_convert_offline = QPushButton('⚡ Chuyển đổi nhanh (Offline)')
        self.btn_convert_offline.clicked.connect(self.convert_latex_offline)
        self.btn_convert_offline.setToolTip("Chuyển đổi cục bộ không cần API (Nhanh nhưng có thể kém chính xác)")

        row2.addWidget(self.btn_convert)
        row2.addWidget(self.btn_convert_offline)
        root.addLayout(row2)

        # Output text area
        output_header = QLabel('📤 Kết quả MathML (copy và paste vào Word):')
        output_header.setObjectName("resultHeader")
        root.addWidget(output_header)

        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setObjectName("resultBox")
        self.output_text.setPlaceholderText("Kết quả MathML sẽ hiển thị tại đây...")
        root.addWidget(self.output_text, 1)

        # Button row 3
        row3 = QHBoxLayout()
        row3.setSpacing(10)

        self.btn_copy_result = QPushButton('📋 Copy MathML')
        self.btn_copy_result.clicked.connect(self.copy_result)
        self.btn_copy_result.setEnabled(False)

        self.btn_copy_plain = QPushButton('📄 Copy Plain Text')
        self.btn_copy_plain.clicked.connect(self.copy_plain_text)
        self.btn_copy_plain.setEnabled(False)

        self.btn_export_word = QPushButton('📥 Export DOCX (Pandoc)')
        self.btn_export_word.setObjectName("exportBtn")
        self.btn_export_word.clicked.connect(self.export_to_word)
        self.btn_export_word.setEnabled(False)
        self.btn_export_word.setToolTip("Export với Pandoc - giữ nguyên công thức LaTeX thành Word native")

        for w in (self.btn_copy_result, self.btn_copy_plain, self.btn_export_word):
            row3.addWidget(w)
        root.addLayout(row3)

        # Statistics
        self.stats_label = QLabel('📊 Thống kê: Chưa có dữ liệu')
        self.stats_label.setObjectName("muted")
        root.addWidget(self.stats_label)

    def paste_from_clipboard(self):
        """Paste text from clipboard with auto-cleaning and auto-wrap math"""
        cb = QGuiApplication.clipboard()
        text = cb.text()
        if text:
            # Auto-clean text from web
            original_len = len(text)
            cleaned_text = self._clean_text(text)
            cleaned_len = len(cleaned_text)

            # Auto-wrap math expressions
            wrapped_text, wrapped_count = self._auto_wrap_math(cleaned_text)

            self.input_text.setPlainText(wrapped_text)
            self.latex_text = wrapped_text  # Store for export
            # Enable export button immediately after paste
            self.btn_export_word.setEnabled(True)
            self.btn_copy_plain.setEnabled(True)

            # Build info message
            info_parts = ["✓ Đã paste văn bản\n"]

            if cleaned_len < original_len:
                removed = original_len - cleaned_len
                info_parts.append(f"Đã làm sạch: {removed} ký tự dư thừa")

            if wrapped_count > 0:
                info_parts.append(f"Đã tự động wrap {wrapped_count} công thức toán học vào $...$")

            info_parts.append(f"\nTổng: {len(wrapped_text)} ký tự")

            QMessageBox.information(self, "Clipboard", "\n".join(info_parts))
        else:
            QMessageBox.information(self, "Clipboard", "Clipboard trống hoặc không có text.")

    def _clean_text(self, text):
        """Clean text from web - remove quotes, special chars, etc."""
        import re

        # Replace smart quotes with regular quotes
        text = text.replace('\u201c', '"').replace('\u201d', '"')  # Smart double quotes
        text = text.replace('\u2018', "'").replace('\u2019', "'")  # Smart single quotes
        text = text.replace('\u201e', '"').replace('\u201f', '"')  # German quotes
        text = text.replace('\u00ab', '"').replace('\u00bb', '"')  # French quotes
        text = text.replace('\u2039', "'").replace('\u203a', "'")  # Single angle quotes

        # Replace special dashes with regular dash
        text = text.replace('\u2014', '-').replace('\u2013', '-')  # Em dash, en dash

        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)

        # Replace non-breaking spaces with regular spaces
        text = text.replace('\xa0', ' ')
        text = text.replace('\u202f', ' ')  # Narrow no-break space

        # Remove zero-width characters
        text = text.replace('\u200b', '')  # Zero-width space
        text = text.replace('\u200c', '')  # Zero-width non-joiner
        text = text.replace('\u200d', '')  # Zero-width joiner
        text = text.replace('\ufeff', '')  # Zero-width no-break space (BOM)

        # Clean up multiple newlines (max 2 consecutive)
        text = re.sub(r'\n{3,}', '\n\n', text)

        # Remove trailing spaces on each line
        lines = text.split('\n')
        lines = [line.rstrip() for line in lines]
        text = '\n'.join(lines)

        # Remove leading/trailing whitespace
        text = text.strip()

        return text

    def _auto_wrap_math(self, text):
        """Auto-detect and wrap math expressions with $ delimiters"""
        import re

        # Skip if already has LaTeX delimiters
        if '$' in text or '\\[' in text or '\\(' in text:
            return text, 0

        wrapped_text = text
        wrapped_count = 0

        # Pattern for equation format: variable = expression (e.g., y_k=s_k+n_k)
        # Stop at word boundaries, punctuation, or end of line
        equation_pattern = r'([a-zA-Z][_a-zA-Z0-9]*\s*=\s*[a-zA-Z0-9_+\-*/^()\s]+?)(?=\s+[a-zA-Z]{2,}|\s*[.,;:!?]|\s*$|\n)'
        matches = list(re.finditer(equation_pattern, wrapped_text))

        if matches:
            # Process matches in reverse order to preserve positions
            for match in reversed(matches):
                expr = match.group(1).strip()
                # Don't wrap if already in $...$
                start_pos = match.start(1)
                if start_pos > 0 and wrapped_text[start_pos-1] == '$':
                    continue

                wrapped_text = wrapped_text[:match.start(1)] + f'${expr}$' + wrapped_text[match.end(1):]
                wrapped_count += 1

        return wrapped_text, wrapped_count

    def clear_input(self):
        """Clear input text"""
        self.input_text.clear()
        self.output_text.clear()
        self.stats_label.setText('📊 Thống kê: Chưa có dữ liệu')
        self.btn_copy_result.setEnabled(False)
        self.btn_copy_plain.setEnabled(False)
        self.btn_export_word.setEnabled(False)

    def load_sample(self):
        """Load sample LaTeX text"""
        sample = """# Ví dụ về công thức toán học từ AI

## 1. Phương trình bậc hai
Phương trình tổng quát: $ax^2 + bx + c = 0$

Công thức nghiệm: $x = \\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}$

## 2. Vi tích phân
Đạo hàm: $\\frac{d}{dx}(x^n) = nx^{n-1}$

Tích phân cơ bản: $\\int x^n dx = \\frac{x^{n+1}}{n+1} + C$

Tích phân xác định: $$\\int_0^1 x^2 dx = \\left[\\frac{x^3}{3}\\right]_0^1 = \\frac{1}{3}$$

## 3. Ma trận và định thức
Ma trận 2×2: $A = \\begin{pmatrix} a & b \\\\ c & d \\end{pmatrix}$

Định thức: $\\det(A) = ad - bc$

## 4. Chuỗi và giới hạn
Chuỗi Taylor: $e^x = \\sum_{n=0}^{\\infty} \\frac{x^n}{n!} = 1 + x + \\frac{x^2}{2!} + \\frac{x^3}{3!} + \\cdots$

Giới hạn: $\\lim_{x \\to 0} \\frac{\\sin x}{x} = 1$

## 5. Xác suất
Phân phối chuẩn: $f(x) = \\frac{1}{\\sigma\\sqrt{2\\pi}} e^{-\\frac{(x-\\mu)^2}{2\\sigma^2}}$

Kỳ vọng: $E[X] = \\int_{-\\infty}^{\\infty} x f(x) dx$
"""
        self.input_text.setPlainText(sample)
        self.latex_text = sample  # Store for export
        # Enable export button after loading sample
        self.btn_export_word.setEnabled(True)
        self.btn_copy_plain.setEnabled(True)

    def convert_latex(self):
        """Convert LaTeX to clean text using Gemini AI"""
        if not self.parent_converter.client:
            QMessageBox.warning(self, "API", "Vui lòng nhập API Key trước.")
            return

        self.latex_text = self.input_text.toPlainText().strip()
        if not self.latex_text:
            QMessageBox.warning(self, "Chuyển đổi", "Vui lòng nhập văn bản LaTeX.")
            return

        # Use Gemini AI to process LaTeX
        prompt = """
Bạn là chuyên gia chuyển đổi công thức LaTeX sang định dạng MathML cho Microsoft Word.

NHIỆM VỤ:
1. Đọc văn bản có chứa công thức LaTeX (được bọc trong $...$ hoặc $$...$$)
2. Chuyển đổi CHÍNH XÁC các công thức LaTeX sang MathML
3. GIỮ NGUYÊN văn bản thường, CHỈ chuyển đổi các công thức
4. Đảm bảo MathML output tương thích với Microsoft Word

QUY TẮC:
- Công thức inline $...$ → MathML inline
- Công thức display $$...$$ → MathML display
- Giữ nguyên format và cấu trúc văn bản
- MathML phải chuẩn xmlns="http://www.w3.org/1998/Math/MathML"
- KHÔNG thêm giải thích, CHỈ trả về văn bản đã chuyển đổi

VÍ DỤ:
Input: "Công thức: $x^2 + y^2 = r^2$"
Output: "Công thức: <math xmlns="http://www.w3.org/1998/Math/MathML"><mrow>...</mrow></math>"

Hãy xử lý văn bản sau:
"""

        self._start_conversion(prompt)

    def convert_latex_offline(self):
        """Convert LaTeX to MathML offline using latex2mathml"""
        self.latex_text = self.input_text.toPlainText().strip()
        if not self.latex_text:
            QMessageBox.warning(self, "Chuyển đổi", "Vui lòng nhập văn bản LaTeX.")
            return

        try:
            # Find all LaTeX formulas (inline $...$ and display $$...$$)
            import re

            converted_text = self.latex_text
            formula_count = 0
            error_count = 0

            # Process display math $$...$$ first
            def replace_display_math(match):
                nonlocal formula_count, error_count
                latex = match.group(1).strip()
                try:
                    mathml = latex_to_mathml(latex)
                    formula_count += 1
                    return f"\n{mathml}\n"
                except Exception as e:
                    error_count += 1
                    return f"\n[ERROR: {str(e)}]\n$$${latex}$$$\n"

            # Process inline math $...$
            def replace_inline_math(match):
                nonlocal formula_count, error_count
                latex = match.group(1).strip()
                try:
                    mathml = latex_to_mathml(latex)
                    formula_count += 1
                    return mathml
                except Exception as e:
                    error_count += 1
                    return f"[ERROR: {str(e)}]${latex}$"

            # Replace display math first (to avoid conflict with inline)
            converted_text = re.sub(r'\$\$(.+?)\$\$', replace_display_math, converted_text, flags=re.DOTALL)

            # Then replace inline math
            converted_text = re.sub(r'\$(.+?)\$', replace_inline_math, converted_text, flags=re.DOTALL)

            # Update output
            self.mathml_result = converted_text
            self.output_text.setPlainText(self.mathml_result)

            # Update statistics
            self.stats_label.setText(
                f'📊 Thống kê: {formula_count} công thức chuyển đổi thành công, {error_count} lỗi | '
                f'Độ dài: {len(self.mathml_result)} ký tự'
            )

            # Enable buttons
            self.btn_copy_result.setEnabled(True)
            self.btn_copy_plain.setEnabled(True)
            self.btn_export_word.setEnabled(True)

            if error_count > 0:
                QMessageBox.warning(
                    self, "Chuyển đổi",
                    f"✓ Đã chuyển đổi {formula_count} công thức thành công.\n"
                    f"⚠ Có {error_count} công thức bị lỗi (xem kết quả để biết chi tiết).\n\n"
                    "Lưu ý: Chế độ offline có thể không xử lý được công thức phức tạp.\n"
                    "Thử dùng 'Chuyển đổi với Gemini AI' để được kết quả tốt hơn."
                )
            else:
                QMessageBox.information(
                    self, "Hoàn tất",
                    f"✓ Đã chuyển đổi thành công {formula_count} công thức LaTeX sang MathML!\n\n"
                    "Bạn có thể:\n"
                    "1. Copy MathML và paste vào Word\n"
                    "2. Export sang file DOCX"
                )

        except Exception as e:
            QMessageBox.warning(self, "Lỗi", f"Lỗi khi chuyển đổi:\n{str(e)}")
            if hasattr(self.parent_converter, 'logger'):
                self.parent_converter.logger.error(f"LaTeX offline conversion error: {e}")

    def _start_conversion(self, prompt):
        """Start conversion using Gemini AI"""
        self.btn_convert.setEnabled(False)
        self.btn_convert_offline.setEnabled(False)
        self.btn_copy_result.setEnabled(False)
        self.btn_copy_plain.setEnabled(False)
        self.btn_export_word.setEnabled(False)

        self.parent_converter.progress_bar.setValue(0)
        self.output_text.setPlainText("Đang xử lý với Gemini AI...")
        self.parent_converter.status_label.setText("Processing LaTeX...")

        # Create thread for AI conversion
        full_prompt = prompt + "\n\n" + self.latex_text
        self.thread = ConversionThread(
            self.parent_converter.client,
            None,  # No file upload needed
            full_prompt
        )

        # Connect signals
        self.thread.progress.connect(self.parent_converter.update_progress)
        self.thread.finished.connect(self._on_conversion_done)
        self.thread.error.connect(self._on_conversion_error)
        self.thread.start()

    def _on_conversion_done(self, text):
        """Handle successful conversion"""
        # Process the result
        self.mathml_result = text.strip()
        self.output_text.setPlainText(self.mathml_result)

        # Count formulas in result
        import re
        formula_count = len(re.findall(r'<math[^>]*>.*?</math>', self.mathml_result, re.DOTALL))

        # Update statistics
        self.stats_label.setText(
            f'📊 Thống kê: {formula_count} công thức đã được xử lý | '
            f'Độ dài: {len(self.mathml_result)} ký tự'
        )

        # Enable buttons
        self.btn_convert.setEnabled(True)
        self.btn_convert_offline.setEnabled(True)
        self.btn_copy_result.setEnabled(True)
        self.btn_copy_plain.setEnabled(True)
        self.btn_export_word.setEnabled(True)

        self.parent_converter.status_label.setText("Done.")

        QMessageBox.information(
            self, "Hoàn tất",
            f"✓ Đã xử lý thành công với Gemini AI!\n\n"
            f"Tìm thấy {formula_count} công thức toán học.\n\n"
            "Bạn có thể:\n"
            "1. Copy kết quả và paste vào Word\n"
            "2. Export sang file DOCX"
        )

    def _on_conversion_error(self, error_msg):
        """Handle conversion error"""
        self.output_text.append(f"\n\n[LỖI] {error_msg}")
        self.btn_convert.setEnabled(True)
        self.btn_convert_offline.setEnabled(True)
        self.parent_converter.status_label.setText("Error.")

        QMessageBox.warning(
            self, "Lỗi xử lý",
            f"Không thể xử lý văn bản:\n{error_msg}\n\n"
            "Vui lòng thử lại hoặc kiểm tra API Key."
        )

    def copy_result(self):
        """Copy MathML result to clipboard"""
        if self.mathml_result:
            QGuiApplication.clipboard().setText(self.mathml_result)
            QMessageBox.information(self, "Copy", "Đã copy MathML vào clipboard.\nBạn có thể paste vào Word.")
        else:
            QMessageBox.warning(self, "Copy", "Chưa có kết quả để copy.")

    def copy_plain_text(self):
        """Copy plain text (with LaTeX) to clipboard"""
        if self.latex_text:
            QGuiApplication.clipboard().setText(self.latex_text)
            QMessageBox.information(self, "Copy", "Đã copy văn bản gốc vào clipboard.")
        else:
            QMessageBox.warning(self, "Copy", "Chưa có văn bản để copy.")

    def export_to_word(self):
        """Export to Word document using Pandoc"""
        if not self.latex_text:
            QMessageBox.warning(self, "Export", "Chưa có văn bản LaTeX gốc để export.")
            return

        out, _ = QFileDialog.getSaveFileName(self, "Lưu DOCX", "", "Word Documents (*.docx)")
        if not out:
            return

        self._export_with_pandoc(out)

    def _export_with_pandoc(self, output_path):
        """Export using Pandoc to preserve LaTeX formulas"""
        try:
            # Create temporary markdown file with LaTeX
            with tempfile.NamedTemporaryFile(mode='w', suffix='.md', encoding='utf-8', delete=False) as f:
                temp_md = f.name
                # Write original LaTeX text (not MathML)
                f.write(self.latex_text)

            # Use Pandoc to convert markdown with LaTeX to DOCX
            cmd = [
                'pandoc',
                temp_md,
                '-o', output_path,
                '--from=markdown',
                '--to=docx',
                '--standalone'
            ]

            r = subprocess.run(cmd, capture_output=True, text=True)

            if r.returncode == 0:
                QMessageBox.information(
                    self, "Hoàn tất",
                    f"✓ Đã xuất DOCX thành công:\n{output_path}\n\n"
                    "Pandoc đã chuyển đổi LaTeX thành công thức Word native.\n"
                    "Công thức sẽ hiển thị đúng trong Microsoft Word."
                )
            else:
                raise RuntimeError(r.stderr or "Pandoc conversion failed.")

        except FileNotFoundError:
            QMessageBox.warning(
                self, "Pandoc",
                "Chưa cài Pandoc hoặc chưa có trong PATH.\n\n"
                "Cài đặt Pandoc:\n"
                "- Windows: choco install pandoc\n"
                "- macOS: brew install pandoc\n"
                "- Linux: sudo apt-get install pandoc"
            )
        except Exception as e:
            QMessageBox.warning(self, "Lỗi", f"Không thể export:\n{str(e)}")
        finally:
            # Clean up temp file
            try:
                if 'temp_md' in locals() and os.path.exists(temp_md):
                    os.unlink(temp_md)
            except Exception:
                pass


# ===========================
# Ứng dụng chính (UI mới)
# ===========================
class PDFToTextConverter(QWidget):
    def __init__(self):
        super().__init__()
        
        # Initialize new components
        self.config = Config()
        self.key_manager = SecureKeyManager()
        self.logger = init_logger(self.config.get("log_level", "INFO"))
        self.error_tracker = ErrorTracker()
        self.batch_processor = BatchProcessor()
        self.export_manager = ExportManager()
        self.history_manager = HistoryManager()
        
        self.api_key = ""
        self.file_path = None
        self.uploaded_file = None
        self.client = None
        self.pdf_text = ""
        self.output_dir = self.config.get("output_dir", "")
        self.conversion_thread = None
        self.current_theme = self.config.get("theme", "light")
        
        # Auto-save timer
        self.auto_save_timer = QTimer(self)
        self.auto_save_timer.timeout.connect(self._auto_save)
        if self.config.get("auto_save", True):
            interval = self.config.get("auto_save_interval", 300) * 1000
            self.auto_save_timer.start(interval)

        self._buildUI()
        self._setup_shortcuts()
        self._load_api_key()
        self._restore_window_geometry()
        
        self.logger.info("Application started")

    def _buildUI(self):
        self.setWindowTitle("PDF & Image → Word Converter")
        self.resize(1320, 900)
        
        # Apply theme
        self.setStyleSheet(get_theme(self.current_theme))
        
        # Enable drag & drop
        self.setAcceptDrops(True)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)

        # ---------- Header ----------
        header = QHBoxLayout()
        header.setSpacing(12)

        # App title with icon
        title_container = QHBoxLayout()
        title = QLabel("📄 PDF & Image to Word Converter")
        title.setObjectName("appTitle")
        subtitle = QLabel("Powered by Gemini AI")
        subtitle.setObjectName("subtitle")

        title_layout = QVBoxLayout()
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        title_layout.setSpacing(2)

        header.addLayout(title_layout)
        header.addStretch(1)

        # API Key section with better styling
        api_label = QLabel("🔑 API Key:")
        api_label.setObjectName("apiLabel")

        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("Nhập Gemini API Key của bạn...")
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key_input.setMinimumWidth(250)

        self.btn_set_key = QPushButton("✓ Lưu Key")
        self.btn_set_key.setObjectName("successBtn")
        self.btn_edit_key = QPushButton("✎ Sửa")
        self.btn_edit_key.setEnabled(False)
        self.btn_set_key.clicked.connect(self._set_api_key)
        self.btn_edit_key.clicked.connect(self._edit_key)

        header.addWidget(api_label)
        header.addWidget(self.api_key_input)
        header.addWidget(self.btn_set_key)
        header.addWidget(self.btn_edit_key)
        
        # Theme toggle button
        self.btn_theme = QPushButton("🌙" if self.current_theme == "light" else "☀️")
        self.btn_theme.setToolTip("Toggle Dark/Light Mode")
        self.btn_theme.setFixedSize(40, 40)
        self.btn_theme.clicked.connect(self._toggle_theme)
        header.addWidget(self.btn_theme)

        root.addLayout(header)

        # ---------- Toolbar ----------
        bar = QHBoxLayout()
        bar.setSpacing(10)

        self.btn_upload_pdf = QPushButton("📁 Upload PDF")
        self.btn_upload_pdf.setObjectName("uploadBtn")
        self.btn_upload_pdf.clicked.connect(self._upload_pdf)

        self.file_label = QLabel("📄 Chưa chọn file")
        self.file_label.setObjectName("fileLabel")

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedWidth(280)
        self.progress_bar.setFormat("⏳ %p%")

        self.status_label = QLabel("⚡ Sẵn sàng")
        self.status_label.setObjectName("statusLabel")

        bar.addWidget(self.btn_upload_pdf)
        bar.addWidget(self.file_label, 1)
        bar.addWidget(self.status_label)
        bar.addWidget(self.progress_bar)

        # Toolbar actions - right side
        toolbar_actions = QHBoxLayout()
        toolbar_actions.setSpacing(8)

        self.btn_docx = QPushButton("📥 Export DOCX")
        self.btn_docx.setObjectName("exportBtn")
        self.btn_docx.clicked.connect(self._export_docx_active)

        self.btn_pandoc = QPushButton("📥 Pandoc Export")
        self.btn_pandoc.setObjectName("exportBtn")
        self.btn_pandoc.clicked.connect(self._export_pandoc_active)

        self.btn_copy = QPushButton("📋 Copy")
        self.btn_copy.clicked.connect(self._copy_text_active)

        toolbar_actions.addWidget(self.btn_docx)
        toolbar_actions.addWidget(self.btn_pandoc)
        toolbar_actions.addWidget(self.btn_copy)

        bar.addLayout(toolbar_actions)
        root.addLayout(bar)

        # ---------- Body: SideNav + Content ----------
        body = QSplitter()
        body.setOrientation(Qt.Orientation.Horizontal)

        # Side nav (nút chuyển màn)
        nav = QFrame()
        nav.setObjectName("sideNav")
        nv = QVBoxLayout(nav)
        nv.setContentsMargins(16, 16, 16, 16)
        nv.setSpacing(10)

        lbl = QLabel("⚙️ CHỨC NĂNG")
        lbl.setObjectName("sideTitle")
        nv.addWidget(lbl)

        self.btn_nav_pdf = QPushButton("📄 PDF to Word")
        self.btn_nav_img = QPushButton("🖼️ Image to Word")
        self.btn_nav_latex = QPushButton("🔢 LaTeX to MathType")
        for b in (self.btn_nav_pdf, self.btn_nav_img, self.btn_nav_latex):
            b.setCheckable(True)
            b.setAutoExclusive(True)
            b.setObjectName("navBtn")
            nv.addWidget(b)
        self.btn_nav_pdf.setChecked(True)

        nv.addSpacing(20)

        # Add info section
        info_label = QLabel("ℹ️ THÔNG TIN")
        info_label.setObjectName("sideTitle")
        nv.addWidget(info_label)

        info_box = QLabel("Version: 2.0\nModel: Gemini 2.5 Flash")
        info_box.setObjectName("infoBox")
        info_box.setWordWrap(True)
        nv.addWidget(info_box)

        nv.addStretch(1)

        # Content (stacked bằng QTabWidget ẩn tabbar)
        content = QFrame()
        cv = QVBoxLayout(content)
        self.tabs = QTabWidget()
        self.tabs.tabBar().hide()  # Ẩn tab bar như anh yêu cầu
        self.word_tab = WordTab(self)
        self.image_tab = ImageTab(self)
        self.latex_tab = LaTeXTab(self)
        self.tabs.addTab(self.word_tab, "PDF")
        self.tabs.addTab(self.image_tab, "Image")
        self.tabs.addTab(self.latex_tab, "LaTeX")
        cv.addWidget(self.tabs)

        body.addWidget(nav)
        body.addWidget(content)
        body.setSizes([220, 1060])

        root.addWidget(body, 1)

        # nav switching
        self.btn_nav_pdf.clicked.connect(lambda: self.tabs.setCurrentWidget(self.word_tab))
        self.btn_nav_img.clicked.connect(lambda: self.tabs.setCurrentWidget(self.image_tab))
        self.btn_nav_latex.clicked.connect(lambda: self.tabs.setCurrentWidget(self.latex_tab))

    # ---------- Toolbar actions ----------
    def _export_docx_active(self):
        if self.tabs.currentWidget() is self.word_tab:
            self.word_tab.export_to_word()
        else:
            self.image_tab.export_to_word()

    def _export_pandoc_active(self):
        if self.tabs.currentWidget() is self.word_tab:
            self.word_tab.export_to_word_pandoc()
        else:
            self.image_tab.export_to_word_pandoc()

    def _copy_text_active(self):
        widget = self.tabs.currentWidget()
        text = ""
        if widget is self.word_tab:
            text = self.word_tab.result_text.toPlainText()
        else:
            text = self.image_tab.result_text.toPlainText()
        QGuiApplication.clipboard().setText(text or "")
        self.status_label.setText("Đã copy nội dung.")

    # ---------- API key ----------
    def _set_api_key(self):
        key = self.api_key_input.text().strip()
        if not key:
            QMessageBox.warning(self, "API Key", "Vui lòng nhập API Key.")
            return
        self.api_key = key
        try:
            self.client = genai.Client(api_key=self.api_key)
            _ = getattr(self.client, "models", None)
            self.api_key_input.setEnabled(False)
            self.btn_set_key.setEnabled(False)
            self.btn_edit_key.setEnabled(True)
            self._save_api_key()
            QMessageBox.information(self, "Gemini", "Đã thiết lập API Key.")
        except Exception as e:
            self.client = None
            QMessageBox.warning(self, "Gemini", f"Không khởi tạo được client:\n{e}")

    def _edit_key(self):
        self.api_key_input.setEnabled(True)
        self.btn_set_key.setEnabled(True)
        self.btn_edit_key.setEnabled(False)

    def _save_api_key(self):
        try:
            with open('api_key.txt', 'w', encoding='utf-8') as f:
                f.write(self.api_key)
        except Exception:
            pass

    def _load_api_key(self):
        try:
            if os.path.exists('api_key.txt'):
                with open('api_key.txt', 'r', encoding='utf-8') as f:
                    self.api_key = f.read().strip()
                if self.api_key:
                    self.api_key_input.setText(self.api_key)
                    self._set_api_key()
        except Exception:
            pass

    # ---------- PDF upload & convert ----------
    def _upload_pdf(self):
        if not self.client:
            QMessageBox.warning(self, "API", "Vui lòng Set Key trước.")
            return
        path, _ = QFileDialog.getOpenFileName(self, "Chọn PDF", "", "PDF Files (*.pdf)")
        if not path:
            return
        self.file_path = path
        self.output_dir = os.path.dirname(path)
        self.file_label.setText(os.path.basename(path))
        self._process_pdf()

    def _process_pdf(self):
        self.status_label.setText("Uploading PDF…")
        try:
            if not os.path.exists(self.file_path):
                raise FileNotFoundError("Đường dẫn PDF không tồn tại.")
            # Use normpath for proper path handling on all platforms
            safe = os.path.normpath(self.file_path)
            self.uploaded_file = self.client.files.upload(file=safe)
            self.word_tab.convert_button.setEnabled(True)
            self.status_label.setText("PDF sẵn sàng.")
        except Exception as e:
            self.uploaded_file = None
            QMessageBox.warning(self, "Upload PDF", str(e))

    # ---------- dùng chung ----------
    def start_conversion(self, prompt, result_widget=None, convert_button=None, export_buttons=None):
        if convert_button:
            convert_button.setEnabled(False)
        if export_buttons:
            for b in export_buttons:
                b.setEnabled(False)

        self.progress_bar.setValue(0)
        if result_widget:
            result_widget.setPlainText("Đang chuyển đổi…")
        self.status_label.setText("Converting…")

        self.conversion_thread = ConversionThread(self.client, self.uploaded_file, prompt)
        self.conversion_thread.progress.connect(self.update_progress)
        self.conversion_thread.finished.connect(
            lambda t: self._on_done(t, result_widget, convert_button, export_buttons)
        )
        self.conversion_thread.error.connect(
            lambda e: self._on_err(e, result_widget, convert_button)
        )
        self.conversion_thread.start()

    def update_progress(self, v):
        self.progress_bar.setValue(v)

    def _on_done(self, text, result_widget, convert_button, export_buttons):
        self.pdf_text = self.process_formulas(text)
        if result_widget:
            result_widget.setPlainText(self.pdf_text)
        if convert_button:
            convert_button.setEnabled(True)
        if export_buttons:
            for b in export_buttons:
                b.setEnabled(True)
        self.status_label.setText("Done.")
        
        # Add to history
        if self.file_path:
            conversion_type = "PDF" if self.file_path.endswith('.pdf') else "Image"
            self.history_manager.add_entry(
                self.file_path, conversion_type, self.pdf_text, success=True
            )

    def _on_err(self, err, result_widget, convert_button):
        if result_widget:
            result_widget.append(f"\n[ERROR] {err}")
        if convert_button:
            convert_button.setEnabled(True)
        self.status_label.setText("Error.")
        
        # Add to history as failed
        if self.file_path:
            conversion_type = "PDF" if self.file_path.endswith('.pdf') else "Image"
            self.history_manager.add_entry(
                self.file_path, conversion_type, None, success=False
            )
        
        # Track error
        self.error_tracker.add_error("Conversion Error", str(err))

    # ---------- xử lý công thức ----------
    def process_formulas(self, text: str) -> str:
        def _f(m):
            c = m.group(1)
            c = c.replace('π', '\\pi')
            # Handle √{...} first, then √digit to avoid conflicts
            c = re.sub(r'√\{([^}]+)\}', r'\\sqrt{\1}', c)
            c = re.sub(r'√(\d+)', r'\\sqrt{\1}', c)
            c = c.replace('≠', '\\neq')
            c = c.replace('*', '')
            return f'${c}$'
        return re.sub(r'\$(.+?)\$', _f, text, flags=re.DOTALL)

    # ---------- export DOCX (giữ nguyên ảnh) ----------
    def export_with_python_docx(self, output_path, include_original_images=False):
        doc = Document()
        doc.add_heading('Converted Document', 0)

        lines = (self.pdf_text or "").split('\n')
        i = 0

        if include_original_images and hasattr(self.image_tab, 'uploaded_images'):
            doc.add_heading('Original Images', level=1)
            for img in self.image_tab.uploaded_images:
                try:
                    path = img['path']
                    if os.path.exists(path):
                        # thêm ghi chú kích thước/ DPI (không ép scale)
                        try:
                            with Image.open(path) as im:
                                dpi = im.info.get('dpi', (96, 96))
                                w, h = im.size
                                note = f"{w}x{h}px @ {dpi[0]}dpi"
                        except Exception:
                            note = ""
                        doc.add_paragraph(f"Image {img['index']}: {img['filename']} {note}")
                        doc.add_picture(path)  # KHÔNG chỉ định width/height ⇒ giữ nguyên
                        doc.add_paragraph("")
                except Exception as e:
                    print("Add image error:", e)
                    doc.add_paragraph(f"[Error: Cannot insert image {img.get('index','?')}]")
            doc.add_heading('Extracted Text', level=1)

        while i < len(lines):
            line = lines[i].strip()
            if not line:
                i += 1; continue

            if '|' in line and len(line.split('|')) > 2:
                tbl = []
                j = i
                while j < len(lines):
                    cur = lines[j].strip()
                    if '|' in cur and len(cur.split('|')) > 2:
                        # bỏ separator |---|---|
                        if not re.match(r'^\s*\|[\s\-\:\|]*\|\s*$', cur):
                            tbl.append(cur)
                        j += 1
                    else:
                        break
                if tbl:
                    self._create_word_table(doc, tbl)
                    i = j
                else:
                    doc.add_paragraph(line); i += 1
            else:
                doc.add_paragraph(line); i += 1

        doc.save(output_path)
        msg = f"Đã xuất DOCX:\n{output_path}\n\n- Số dòng văn bản: {len(lines)}"
        if include_original_images and hasattr(self.image_tab, 'uploaded_images'):
            msg += f"\n- Ảnh gốc đính kèm: {len(self.image_tab.uploaded_images)}"
        QMessageBox.information(self, "Hoàn tất", msg)

    def _create_word_table(self, doc, table_lines):
        data = []
        for ln in table_lines:
            cells = [c.strip() for c in ln.split('|') if c.strip() != ""]
            if cells: data.append(cells)
        if not data:
            for l in table_lines:
                doc.add_paragraph(l)
            return
        rows, cols = len(data), max(len(r) for r in data)
        table = doc.add_table(rows=rows, cols=cols)
        table.style = 'Table Grid'
        for i, row in enumerate(data):
            for j, cell in enumerate(row):
                table.rows[i].cells[j].text = cell.replace('\n', ' ').replace('\r', '')
        doc.add_paragraph("")

    # ---------- New enhanced features ----------
    def _setup_shortcuts(self):
        """Setup keyboard shortcuts"""
        try:
            shortcuts_config = self.config.get("shortcuts", {})
            
            # Upload PDF
            QShortcut(QKeySequence(shortcuts_config.get("upload_pdf", "Ctrl+O")), 
                     self, self._upload_pdf)
            
            # Convert
            QShortcut(QKeySequence(shortcuts_config.get("convert", "Ctrl+R")), 
                     self, self._trigger_convert)
            
            # Export
            QShortcut(QKeySequence(shortcuts_config.get("export_docx", "Ctrl+S")), 
                     self, self._export_docx_active)
            
            # Copy
            QShortcut(QKeySequence(shortcuts_config.get("copy", "Ctrl+Shift+C")), 
                     self, self._copy_text_active)
            
            # Clear
            QShortcut(QKeySequence(shortcuts_config.get("clear", "Ctrl+D")), 
                     self, self._trigger_clear)
            
            # Settings
            QShortcut(QKeySequence("Ctrl+,"), self, self._open_settings)
            
            self.logger.info("Keyboard shortcuts initialized")
        except Exception as e:
            self.logger.error(f"Error setting up shortcuts: {e}")
    
    def _trigger_convert(self):
        """Trigger conversion for active tab"""
        widget = self.tabs.currentWidget()
        if widget is self.word_tab:
            if self.word_tab.convert_button.isEnabled():
                self.word_tab.convert_pdf_to_text()
        else:
            if self.image_tab.convert_button.isEnabled():
                self.image_tab.convert_images_to_text()
    
    def _trigger_clear(self):
        """Trigger clear for active tab"""
        widget = self.tabs.currentWidget()
        if widget is self.image_tab:
            self.image_tab.clear_images()
    
    def _open_settings(self):
        """Open settings dialog"""
        try:
            dialog = SettingsDialog(self.config, self)
            dialog.settings_changed.connect(self._on_settings_changed)
            dialog.exec()
        except Exception as e:
            self.logger.error(f"Error opening settings: {e}")
            QMessageBox.warning(self, "Settings", f"Cannot open settings: {e}")
    
    def _on_settings_changed(self):
        """Handle settings changes"""
        self.logger.info("Settings changed, applying new configuration")
        # Reload any config-dependent settings
        if self.config.get("auto_save", True):
            interval = self.config.get("auto_save_interval", 300) * 1000
            self.auto_save_timer.start(interval)
        else:
            self.auto_save_timer.stop()
        
        self.status_label.setText("⚙️ Settings applied")
    
    def _auto_save(self):
        """Auto-save current result"""
        try:
            if not self.pdf_text or not self.pdf_text.strip():
                return
            
            output_dir = self.config.get("output_dir", "")
            if not output_dir or not os.path.exists(output_dir):
                output_dir = os.path.join(os.getcwd(), "output")
                os.makedirs(output_dir, exist_ok=True)
            
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            autosave_path = os.path.join(output_dir, f"autosave_{timestamp}.txt")
            
            with open(autosave_path, 'w', encoding='utf-8') as f:
                f.write(self.pdf_text)
            
            self.logger.info(f"Auto-saved to {autosave_path}")
        except Exception as e:
            self.logger.error(f"Auto-save failed: {e}")
    
    def _export_txt_active(self):
        """Export to TXT format"""
        if not self.pdf_text or not self.pdf_text.strip():
            QMessageBox.warning(self, "Export TXT", "No content to export")
            return
        
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Save as TXT", "", "Text Files (*.txt)"
        )
        if output_path:
            try:
                success = self.export_manager.export_to_txt(self.pdf_text, output_path)
                if success:
                    QMessageBox.information(self, "Success", f"Exported to:\n{output_path}")
                    self.logger.info(f"Exported TXT: {output_path}")
                else:
                    raise Exception("Export failed")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Export failed: {e}")
                self.logger.error(f"TXT export error: {e}")
    
    def _export_md_active(self):
        """Export to Markdown format"""
        if not self.pdf_text or not self.pdf_text.strip():
            QMessageBox.warning(self, "Export Markdown", "No content to export")
            return
        
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Save as Markdown", "", "Markdown Files (*.md)"
        )
        if output_path:
            try:
                include_meta = self.config.get("export_include_metadata", True)
                success = self.export_manager.export_to_markdown(
                    self.pdf_text, output_path, include_meta
                )
                if success:
                    QMessageBox.information(self, "Success", f"Exported to:\n{output_path}")
                    self.logger.info(f"Exported Markdown: {output_path}")
                else:
                    raise Exception("Export failed")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Export failed: {e}")
                self.logger.error(f"Markdown export error: {e}")
    
    def _export_html_active(self):
        """Export to HTML format"""
        if not self.pdf_text or not self.pdf_text.strip():
            QMessageBox.warning(self, "Export HTML", "No content to export")
            return
        
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Save as HTML", "", "HTML Files (*.html)"
        )
        if output_path:
            try:
                success = self.export_manager.export_to_html(
                    self.pdf_text, output_path, "Converted Document"
                )
                if success:
                    QMessageBox.information(self, "Success", f"Exported to:\n{output_path}")
                    self.logger.info(f"Exported HTML: {output_path}")
                else:
                    raise Exception("Export failed")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Export failed: {e}")
                self.logger.error(f"HTML export error: {e}")
    
    def _export_latex_active(self):
        """Export to LaTeX format"""
        if not self.pdf_text or not self.pdf_text.strip():
            QMessageBox.warning(self, "Export LaTeX", "No content to export")
            return
        
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Save as LaTeX", "", "LaTeX Files (*.tex)"
        )
        if output_path:
            try:
                success = self.export_manager.export_to_latex(self.pdf_text, output_path)
                if success:
                    QMessageBox.information(self, "Success", f"Exported to:\n{output_path}")
                    self.logger.info(f"Exported LaTeX: {output_path}")
                else:
                    raise Exception("Export failed")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Export failed: {e}")
                self.logger.error(f"LaTeX export error: {e}")
    
    def _restore_window_geometry(self):
        """Restore window size and position from config"""
        try:
            geom = self.config.get("window_geometry", {})
            width = geom.get("width", 1320)
            height = geom.get("height", 900)
            self.resize(width, height)
            
            x = geom.get("x")
            y = geom.get("y")
            if x is not None and y is not None:
                self.move(x, y)
        except Exception as e:
            self.logger.error(f"Error restoring geometry: {e}")
    
    
    def _save_window_geometry(self):
        """Save window size and position to config"""
        try:
            geom = self.geometry()
            self.config.set("window_geometry.width", geom.width())
            self.config.set("window_geometry.height", geom.height())
            self.config.set("window_geometry.x", geom.x())
            self.config.set("window_geometry.y", geom.y())
        except Exception as e:
            self.logger.error(f"Error saving geometry: {e}")
    
    # ---------- Drag & Drop ----------
    def dragEnterEvent(self, event):
        """Handle drag enter event"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            # Visual feedback
            self.setStyleSheet(self.styleSheet() + "\nQWidget { border: 3px dashed #3b82f6; }")
    
    def dragLeaveEvent(self, event):
        """Handle drag leave event"""
        # Remove visual feedback
        self.setStyleSheet(get_theme(self.current_theme))
    
    def dropEvent(self, event):
        """Handle drop event"""
        # Remove visual feedback
        self.setStyleSheet(get_theme(self.current_theme))
        
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        if not files:
            return
        
        # Handle dropped files
        self._handle_dropped_files(files)
    
    def _handle_dropped_files(self, files):
        """Process dropped files"""
        for file_path in files:
            if not os.path.exists(file_path):
                continue
            
            ext = os.path.splitext(file_path)[1].lower()
            
            # PDF files
            if ext == '.pdf':
                if not self.client:
                    QMessageBox.warning(self, "API", "Vui lòng Set Key trước.")
                    return
                self.file_path = file_path
                self.output_dir = os.path.dirname(file_path)
                self.file_label.setText(os.path.basename(file_path))
                self._process_pdf()
                self.tabs.setCurrentWidget(self.word_tab)
                break
            
            # Image files
            elif ext in ['.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.webp']:
                # Switch to image tab
                self.tabs.setCurrentWidget(self.image_tab)
                # Add images
                self.image_tab._add_images([file_path])
        
        self.status_label.setText(f"📁 Đã thêm {len(files)} file(s)")
        self.logger.info(f"Dropped {len(files)} file(s)")
    
    # ---------- Theme Toggle ----------
    def _toggle_theme(self):
        """Toggle between light and dark theme"""
        # Switch theme
        self.current_theme = "dark" if self.current_theme == "light" else "light"
        
        # Apply new theme
        self.setStyleSheet(get_theme(self.current_theme))
        
        # Update button icon
        self.btn_theme.setText("🌙" if self.current_theme == "light" else "☀️")
        
        # Save to config
        self.config.set("theme", self.current_theme)
        
        # Log
        self.logger.info(f"Theme switched to {self.current_theme}")
        self.status_label.setText(f"🎨 Theme: {self.current_theme.capitalize()}")

    # ---------- cleanup ----------
    def closeEvent(self, e):
        try:
            # Save window geometry
            self._save_window_geometry()
            
            # Stop conversion thread if running
            if self.conversion_thread and self.conversion_thread.isRunning():
                self.conversion_thread.stop()
                self.conversion_thread.wait()
            
            # Stop auto-save timer
            if self.auto_save_timer:
                self.auto_save_timer.stop()
            
            self.logger.info("Application closed")
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")
        finally:
            super().closeEvent(e)


# ===========================
# StyleSheet (QSS) - Modern Professional Design
# ===========================
APP_QSS = """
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
"""

# ===========================
# Main
# ===========================
if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = PDFToTextConverter()
    win.show()
    sys.exit(app.exec())
