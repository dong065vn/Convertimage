"""
History Manager Module
Quản lý lịch sử file và conversions
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path


class HistoryManager:
    """Quản lý lịch sử conversions"""
    
    def __init__(self, history_file: str = "history.json", max_entries: int = 50):
        self.history_file = history_file
        self.max_entries = max_entries
        self.history: List[Dict] = []
        self.load()
    
    def load(self) -> bool:
        """Load history from file"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
                return True
        except Exception as e:
            print(f"Error loading history: {e}")
        return False
    
    def save(self) -> bool:
        """Save history to file"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving history: {e}")
            return False
    
    def add_entry(self, file_path: str, conversion_type: str, 
                  result_text: Optional[str] = None, success: bool = True):
        """
        Add conversion entry to history
        
        Args:
            file_path: Path to converted file
            conversion_type: "PDF" or "Image"
            result_text: Conversion result (optional, can be large)
            success: Whether conversion succeeded
        """
        entry = {
            'file_path': file_path,
            'file_name': os.path.basename(file_path),
            'conversion_type': conversion_type,
            'timestamp': datetime.now().isoformat(),
            'success': success,
            'result_preview': result_text[:200] if result_text else None  # Only save preview
        }
        
        # Add to beginning
        self.history.insert(0, entry)
        
        # Limit size
        if len(self.history) > self.max_entries:
            self.history = self.history[:self.max_entries]
        
        self.save()
    
    def get_recent(self, count: int = 10, conversion_type: Optional[str] = None) -> List[Dict]:
        """
        Get recent conversions
        
        Args:
            count: Number of entries to return
            conversion_type: Filter by type ("PDF" or "Image"), None for all
        
        Returns:
            List of history entries
        """
        if conversion_type:
            filtered = [e for e in self.history if e.get('conversion_type') == conversion_type]
            return filtered[:count]
        return self.history[:count]
    
    def get_by_file(self, file_path: str) -> List[Dict]:
        """Get all conversions for a specific file"""
        return [e for e in self.history if e.get('file_path') == file_path]
    
    def clear(self):
        """Clear all history"""
        self.history = []
        self.save()
    
    def remove_entry(self, index: int) -> bool:
        """Remove entry by index"""
        try:
            if 0 <= index < len(self.history):
                self.history.pop(index)
                self.save()
                return True
        except Exception:
            pass
        return False
    
    def get_statistics(self) -> Dict:
        """Get conversion statistics"""
        total = len(self.history)
        successful = len([e for e in self.history if e.get('success', False)])
        pdf_count = len([e for e in self.history if e.get('conversion_type') == 'PDF'])
        image_count = len([e for e in self.history if e.get('conversion_type') == 'Image'])
        
        return {
            'total_conversions': total,
            'successful': successful,
            'failed': total - successful,
            'success_rate': (successful / total * 100) if total > 0 else 0,
            'pdf_conversions': pdf_count,
            'image_conversions': image_count
        }
    
    def export_to_csv(self, output_path: str) -> bool:
        """Export history to CSV"""
        try:
            import csv
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                if not self.history:
                    return False
                
                fieldnames = ['timestamp', 'file_name', 'conversion_type', 'success']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                writer.writeheader()
                for entry in self.history:
                    writer.writerow({
                        'timestamp': entry.get('timestamp', ''),
                        'file_name': entry.get('file_name', ''),
                        'conversion_type': entry.get('conversion_type', ''),
                        'success': entry.get('success', False)
                    })
            return True
        except Exception as e:
            print(f"Error exporting history: {e}")
            return False
