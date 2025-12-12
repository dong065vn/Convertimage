# 📄 Image Converter Pro

Ứng dụng chuyển đổi PDF và ảnh thành văn bản Word với công thức toán học LaTeX, sử dụng AI Gemini.

![Version](https://img.shields.io/badge/version-2.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## ✨ Tính Năng

### 🔄 Chuyển Đổi
- **PDF → Word**: Chuyển đổi file PDF thành văn bản Word với công thức LaTeX
- **Image → Word**: Nhận diện và chuyển đổi ảnh thành văn bản
- **LaTeX → MathType**: Chuyển đổi văn bản chứa LaTeX từ AI (Gemini, ChatGPT...) sang định dạng MathML để paste vào Word
- **Batch Processing**: Xử lý nhiều ảnh cùng lúc
- **OCR**: Nhận diện văn bản và công thức toán học trong ảnh

### 🖼️ Xử Lý Ảnh
- **Resize & Crop**: Thay đổi kích thước và cắt ảnh
- **Filters**: Blur, Sharpen, Grayscale, Sepia, Edge Enhance
- **Adjustments**: Brightness, Contrast, Saturation
- **Format Conversion**: PNG, JPEG, WebP, TIFF, BMP

### 📥 Xuất File
- **DOCX**: Export với python-docx (kèm ảnh gốc)
- **Pandoc**: Export với Pandoc (giữ nguyên công thức)
- **TXT**: Plain text
- **Markdown**: Markdown với metadata
- **HTML**: HTML với styling
- **LaTeX**: LaTeX document

### 🎨 Giao Diện
- **Modern UI**: Thiết kế hiện đại với gradient và animations
- **Dark Mode**: Chế độ tối (sắp có)
- **Drag & Drop**: Kéo thả file vào ứng dụng (sắp có)
- **Responsive**: Giao diện responsive, dễ sử dụng

### ⚡ Tính Năng Khác
- **Auto-save**: Tự động lưu kết quả
- **Keyboard Shortcuts**: Phím tắt tiện lợi
- **Error Tracking**: Theo dõi và quản lý lỗi
- **Logging**: Hệ thống log chi tiết
- **Settings**: Cài đặt tùy chỉnh

## 📋 Yêu Cầu

- Python 3.8 trở lên
- Windows / macOS / Linux
- API Key của Google Gemini (miễn phí tại [Google AI Studio](https://makersuite.google.com/app/apikey))
- Pandoc (tùy chọn, cho export Pandoc)

## 🚀 Cài Đặt

### 1. Clone hoặc tải về project

```bash
git clone https://github.com/yourusername/image-converter-pro.git
cd image-converter-pro
```

### 2. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### 3. (Tùy chọn) Cài đặt Pandoc

**Windows:**
- Tải từ [Pandoc Releases](https://github.com/jgm/pandoc/releases)
- Hoặc dùng Chocolatey: `choco install pandoc`

**macOS:**
```bash
brew install pandoc
```

**Linux:**
```bash
sudo apt-get install pandoc
```

## 💻 Sử Dụng

### Chạy ứng dụng

```bash
python main.py
```

### Hướng dẫn sử dụng

1. **Nhập API Key**
   - Lấy API Key miễn phí tại [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Nhập vào ô "API Key" và nhấn "Lưu Key"

2. **Chuyển đổi PDF**
   - Click "Upload PDF" để chọn file PDF
   - Click "Convert PDF to Text" để chuyển đổi
   - Click "Export DOCX" hoặc "Pandoc" để xuất file

3. **Chuyển đổi Ảnh**
   - Chuyển sang tab "Image to Word"
   - Click "Upload Images" hoặc "Paste from Clipboard"
   - Click "Preview" để xem trước
   - Click "Convert Images to Text"
   - Click "Export DOCX (kèm ảnh)" để xuất file

4. **Chuyển đổi LaTeX sang MathType**
   - Chuyển sang tab "LaTeX to MathType"
   - Paste văn bản chứa LaTeX từ AI (Ctrl+V hoặc click "Paste từ Clipboard")
   - Chọn một trong hai phương thức:
     - **Gemini AI**: Chính xác cao, tự động sửa lỗi (cần API key)
     - **Offline**: Nhanh, không cần internet
   - Copy kết quả và paste vào Word, hoặc export sang DOCX với Pandoc

5. **Xử lý ảnh** (sắp có)
   - Resize, crop, apply filters
   - Batch processing nhiều ảnh

### Phím tắt

- `Ctrl+O`: Upload file
- `Ctrl+R`: Convert
- `Ctrl+S`: Export DOCX
- `Ctrl+Shift+C`: Copy kết quả
- `Ctrl+D`: Clear
- `Ctrl+,`: Mở Settings

## 📁 Cấu Trúc Project

```
image-converter-pro/
├── main.py                 # File chính
├── config.py              # Quản lý cấu hình
├── logger.py              # Hệ thống logging
├── utils.py               # Các hàm tiện ích
├── settings_dialog.py     # Dialog cài đặt
├── requirements.txt       # Dependencies
├── README.md             # Tài liệu
├── config.json           # File cấu hình (tự động tạo)
├── api_key.txt           # API key (tự động tạo)
└── logs/                 # Thư mục logs (tự động tạo)
```

## ⚙️ Cấu Hình

File `config.json` sẽ được tạo tự động khi chạy lần đầu. Bạn có thể chỉnh sửa:

```json
{
    "theme": "light",
    "output_dir": "",
    "auto_save": true,
    "auto_save_interval": 300,
    "log_level": "INFO",
    "default_quality": 95
}
```

Hoặc dùng Settings dialog (`Ctrl+,`) để cấu hình qua giao diện.

## 🐛 Xử Lý Lỗi

### Lỗi thường gặp

**"Vui lòng nhập API Key"**
- Chưa nhập hoặc API Key không hợp lệ
- Lấy API Key mới tại Google AI Studio

**"Rate limit"**
- Đã vượt quá giới hạn API miễn phí
- Đợi 1 phút và thử lại

**"Pandoc lỗi"**
- Chưa cài Pandoc hoặc chưa có trong PATH
- Cài đặt Pandoc theo hướng dẫn ở trên

**"File ảnh không hợp lệ"**
- File ảnh bị hỏng hoặc định dạng không hỗ trợ
- Thử convert sang PNG trước

### Logs

Kiểm tra file log trong thư mục `logs/` để xem chi tiết lỗi.

## 🔒 Bảo Mật

- API Key được mã hóa đơn giản (base64) trong file `.api_keys`
- Không commit file `api_key.txt` và `.api_keys` lên Git
- File `.gitignore` đã được cấu hình sẵn

## 🤝 Đóng Góp

Mọi đóng góp đều được hoan nghênh! Vui lòng:

1. Fork project
2. Tạo branch mới (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Tạo Pull Request

## 📝 License

MIT License - xem file LICENSE để biết thêm chi tiết.

## 👨‍💻 Tác Giả

- **Your Name** - [GitHub](https://github.com/yourusername)

## 🙏 Cảm Ơn

- [Google Gemini](https://ai.google.dev/) - AI API
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) - GUI Framework
- [Pillow](https://python-pillow.org/) - Image Processing
- [python-docx](https://python-docx.readthedocs.io/) - DOCX Generation
- [latex2mathml](https://github.com/roniemartinez/latex2mathml) - LaTeX to MathML Converter

## 📞 Liên Hệ

- Email: your.email@example.com
- GitHub Issues: [Create an issue](https://github.com/yourusername/image-converter-pro/issues)

---

⭐ Nếu thấy hữu ích, hãy cho project một star nhé!
