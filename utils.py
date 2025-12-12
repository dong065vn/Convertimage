"""
Utility Functions and Classes
Các hàm tiện ích cho xử lý file, text, image và export
"""

import os
import re
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime
from PIL import Image, ImageFilter, ImageEnhance
import logging


def format_file_size(size_bytes: int) -> str:
    """
    Format file size to human readable string
    
    Args:
        size_bytes: Size in bytes
    
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"


def get_safe_filename(filename: str, max_length: int = 255) -> str:
    """
    Get safe filename by removing invalid characters
    
    Args:
        filename: Original filename
        max_length: Maximum filename length
    
    Returns:
        Safe filename
    """
    # Remove invalid characters
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Limit length
    if len(safe_name) > max_length:
        name, ext = os.path.splitext(safe_name)
        safe_name = name[:max_length - len(ext)] + ext
    
    return safe_name


class FileValidator:
    """Validate files before processing"""
    
    def __init__(self, max_size: int = 10485760):  # 10MB default
        self.max_size = max_size
        self.supported_image_formats = ['png', 'jpg', 'jpeg', 'bmp', 'gif', 'tiff', 'webp']
        self.supported_doc_formats = ['pdf', 'docx', 'doc']
    
    def validate_image(self, file_path: str) -> Tuple[bool, str]:
        """
        Validate image file
        
        Returns:
            (is_valid, error_message)
        """
        if not os.path.exists(file_path):
            return False, "File không tồn tại"
        
        # Check size
        size = os.path.getsize(file_path)
        if size > self.max_size:
            return False, f"File quá lớn (max {format_file_size(self.max_size)})"
        
        # Check extension
        ext = os.path.splitext(file_path)[1].lower().lstrip('.')
        if ext not in self.supported_image_formats:
            return False, f"Định dạng không hỗ trợ. Chỉ hỗ trợ: {', '.join(self.supported_image_formats)}"
        
        # Try to open image
        try:
            with Image.open(file_path) as img:
                img.verify()
            return True, ""
        except Exception as e:
            return False, f"File ảnh không hợp lệ: {str(e)}"
    
    def validate_document(self, file_path: str) -> Tuple[bool, str]:
        """Validate document file"""
        if not os.path.exists(file_path):
            return False, "File không tồn tại"
        
        ext = os.path.splitext(file_path)[1].lower().lstrip('.')
        if ext not in self.supported_doc_formats:
            return False, f"Định dạng không hỗ trợ. Chỉ hỗ trợ: {', '.join(self.supported_doc_formats)}"
        
        return True, ""


class TextProcessor:
    """Process and format text"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove leading/trailing whitespace from lines
        text = '\n'.join(line.strip() for line in text.split('\n'))
        return text.strip()
    
    @staticmethod
    def extract_formulas(text: str) -> List[str]:
        """Extract LaTeX formulas from text"""
        return re.findall(r'\$(.+?)\$', text, flags=re.DOTALL)
    
    @staticmethod
    def count_words(text: str) -> int:
        """Count words in text"""
        return len(re.findall(r'\b\w+\b', text))
    
    @staticmethod
    def count_lines(text: str) -> int:
        """Count non-empty lines"""
        return len([line for line in text.split('\n') if line.strip()])


class ImageProcessor:
    """Process and manipulate images"""
    
    def __init__(self):
        self.logger = logging.getLogger("ImageConverter")
    
    def resize(self, image_path: str, width: Optional[int] = None, 
               height: Optional[int] = None, maintain_aspect: bool = True) -> Image.Image:
        """
        Resize image
        
        Args:
            image_path: Path to image
            width: Target width
            height: Target height
            maintain_aspect: Maintain aspect ratio
        
        Returns:
            Resized PIL Image
        """
        img = Image.open(image_path)
        
        if width is None and height is None:
            return img
        
        if maintain_aspect:
            if width and height:
                img.thumbnail((width, height), Image.Resampling.LANCZOS)
            elif width:
                ratio = width / img.width
                height = int(img.height * ratio)
                img = img.resize((width, height), Image.Resampling.LANCZOS)
            elif height:
                ratio = height / img.height
                width = int(img.width * ratio)
                img = img.resize((width, height), Image.Resampling.LANCZOS)
        else:
            if width and height:
                img = img.resize((width, height), Image.Resampling.LANCZOS)
        
        return img
    
    def crop(self, image_path: str, left: int, top: int, 
             right: int, bottom: int) -> Image.Image:
        """Crop image"""
        img = Image.open(image_path)
        return img.crop((left, top, right, bottom))
    
    def apply_filter(self, image_path: str, filter_name: str) -> Image.Image:
        """
        Apply filter to image
        
        Supported filters: blur, sharpen, edge_enhance, grayscale, sepia
        """
        img = Image.open(image_path)
        
        if filter_name == 'blur':
            return img.filter(ImageFilter.BLUR)
        elif filter_name == 'sharpen':
            return img.filter(ImageFilter.SHARPEN)
        elif filter_name == 'edge_enhance':
            return img.filter(ImageFilter.EDGE_ENHANCE)
        elif filter_name == 'grayscale':
            return img.convert('L')
        elif filter_name == 'sepia':
            return self._apply_sepia(img)
        else:
            return img
    
    def _apply_sepia(self, img: Image.Image) -> Image.Image:
        """Apply sepia tone effect"""
        img = img.convert('RGB')
        pixels = img.load()
        
        for i in range(img.width):
            for j in range(img.height):
                r, g, b = pixels[i, j]
                
                tr = int(0.393 * r + 0.769 * g + 0.189 * b)
                tg = int(0.349 * r + 0.686 * g + 0.168 * b)
                tb = int(0.272 * r + 0.534 * g + 0.131 * b)
                
                pixels[i, j] = (min(tr, 255), min(tg, 255), min(tb, 255))
        
        return img
    
    def adjust_brightness(self, image_path: str, factor: float) -> Image.Image:
        """Adjust brightness (factor: 0.0 to 2.0, 1.0 = original)"""
        img = Image.open(image_path)
        enhancer = ImageEnhance.Brightness(img)
        return enhancer.enhance(factor)
    
    def adjust_contrast(self, image_path: str, factor: float) -> Image.Image:
        """Adjust contrast (factor: 0.0 to 2.0, 1.0 = original)"""
        img = Image.open(image_path)
        enhancer = ImageEnhance.Contrast(img)
        return enhancer.enhance(factor)
    
    def adjust_saturation(self, image_path: str, factor: float) -> Image.Image:
        """Adjust saturation (factor: 0.0 to 2.0, 1.0 = original)"""
        img = Image.open(image_path)
        enhancer = ImageEnhance.Color(img)
        return enhancer.enhance(factor)
    
    def convert_format(self, image_path: str, output_path: str, 
                      format: str = 'PNG', quality: int = 95) -> bool:
        """
        Convert image format
        
        Args:
            image_path: Source image path
            output_path: Output image path
            format: Target format (PNG, JPEG, WebP, etc.)
            quality: Quality for lossy formats (1-100)
        
        Returns:
            Success status
        """
        try:
            img = Image.open(image_path)
            
            # Convert RGBA to RGB for JPEG
            if format.upper() == 'JPEG' and img.mode == 'RGBA':
                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                rgb_img.paste(img, mask=img.split()[3])
                img = rgb_img
            
            img.save(output_path, format=format.upper(), quality=quality)
            self.logger.info(f"Converted {image_path} to {format}")
            return True
        except Exception as e:
            self.logger.error(f"Error converting image: {e}")
            return False


class BatchProcessor:
    """Process multiple files in batch"""
    
    def __init__(self):
        self.logger = logging.getLogger("ImageConverter")
        self.image_processor = ImageProcessor()
    
    def batch_resize(self, image_paths: List[str], width: int, height: int,
                    output_dir: str, maintain_aspect: bool = True) -> List[str]:
        """Batch resize images"""
        results = []
        
        os.makedirs(output_dir, exist_ok=True)
        
        for img_path in image_paths:
            try:
                img = self.image_processor.resize(img_path, width, height, maintain_aspect)
                
                filename = os.path.basename(img_path)
                output_path = os.path.join(output_dir, f"resized_{filename}")
                
                img.save(output_path)
                results.append(output_path)
                self.logger.info(f"Resized: {filename}")
            except Exception as e:
                self.logger.error(f"Error resizing {img_path}: {e}")
        
        return results
    
    def batch_convert(self, image_paths: List[str], output_format: str,
                     output_dir: str, quality: int = 95) -> List[str]:
        """Batch convert image format"""
        results = []
        
        os.makedirs(output_dir, exist_ok=True)
        
        for img_path in image_paths:
            try:
                filename = os.path.splitext(os.path.basename(img_path))[0]
                ext = output_format.lower()
                output_path = os.path.join(output_dir, f"{filename}.{ext}")
                
                success = self.image_processor.convert_format(
                    img_path, output_path, output_format, quality
                )
                
                if success:
                    results.append(output_path)
            except Exception as e:
                self.logger.error(f"Error converting {img_path}: {e}")
        
        return results
    
    def batch_apply_filter(self, image_paths: List[str], filter_name: str,
                          output_dir: str) -> List[str]:
        """Batch apply filter to images"""
        results = []
        
        os.makedirs(output_dir, exist_ok=True)
        
        for img_path in image_paths:
            try:
                img = self.image_processor.apply_filter(img_path, filter_name)
                
                filename = os.path.basename(img_path)
                output_path = os.path.join(output_dir, f"{filter_name}_{filename}")
                
                img.save(output_path)
                results.append(output_path)
                self.logger.info(f"Applied {filter_name} to: {filename}")
            except Exception as e:
                self.logger.error(f"Error applying filter to {img_path}: {e}")
        
        return results


class ExportManager:
    """Manage various export formats"""
    
    def __init__(self):
        self.logger = logging.getLogger("ImageConverter")
    
    def export_to_txt(self, text: str, output_path: str) -> bool:
        """Export text to TXT file"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text)
            self.logger.info(f"Exported to TXT: {output_path}")
            return True
        except Exception as e:
            self.logger.error(f"Error exporting to TXT: {e}")
            return False
    
    def export_to_markdown(self, text: str, output_path: str, 
                          include_metadata: bool = True) -> bool:
        """Export text to Markdown file"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                if include_metadata:
                    f.write(f"---\n")
                    f.write(f"title: Converted Document\n")
                    f.write(f"date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"---\n\n")
                
                f.write(text)
            
            self.logger.info(f"Exported to Markdown: {output_path}")
            return True
        except Exception as e:
            self.logger.error(f"Error exporting to Markdown: {e}")
            return False
    
    def export_to_html(self, text: str, output_path: str, title: str = "Document") -> bool:
        """Export text to HTML file"""
        try:
            html_content = f"""<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            max-width: 800px;
            margin: 40px auto;
            padding: 20px;
            line-height: 1.6;
            color: #333;
        }}
        pre {{
            background: #f5f5f5;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <pre>{text}</pre>
</body>
</html>"""
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            self.logger.info(f"Exported to HTML: {output_path}")
            return True
        except Exception as e:
            self.logger.error(f"Error exporting to HTML: {e}")
            return False
    
    def export_to_latex(self, text: str, output_path: str) -> bool:
        """Export text to LaTeX file"""
        try:
            latex_content = f"""\\documentclass{{article}}
\\usepackage[utf8]{{inputenc}}
\\usepackage{{amsmath}}
\\usepackage{{amssymb}}

\\title{{Converted Document}}
\\date{{\\today}}

\\begin{{document}}

\\maketitle

{text}

\\end{{document}}"""
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(latex_content)
            
            self.logger.info(f"Exported to LaTeX: {output_path}")
            return True
        except Exception as e:
            self.logger.error(f"Error exporting to LaTeX: {e}")
            return False
