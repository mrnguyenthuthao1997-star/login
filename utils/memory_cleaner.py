import gc
import os
import psutil
import shutil
import tempfile
from datetime import datetime
from utils.colored_logger import ColoredLogger

class MemoryCleaner:
    """Dọn dẹp bộ nhớ và tài nguyên hệ thống"""
    
    @staticmethod
    def get_memory_usage():
        """Lấy thông tin sử dụng bộ nhớ hiện tại"""
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        return {
            'rss': memory_info.rss / 1024 / 1024,  # MB
            'vms': memory_info.vms / 1024 / 1024,  # MB
            'percent': process.memory_percent()
        }
    
    @staticmethod
    def clean_memory():
        """Dọn dẹp bộ nhớ"""
        try:
            # Force garbage collection
            collected = gc.collect()
            
            # Clear cache
            if hasattr(gc, 'set_threshold'):
                gc.set_threshold(0)
                gc.collect()
                gc.set_threshold(700, 10, 10)
            
            return collected
        except Exception:
            return 0
    
    @staticmethod
    def clean_temp_files():
        """Dọn dẹp file tạm"""
        try:
            temp_dir = tempfile.gettempdir()
            cleaned_count = 0
            
            # Dọn Chrome temp files
            chrome_temp_patterns = [
                'scoped_dir*',
                'chrome_*',
                '.com.google.Chrome*'
            ]
            
            for pattern in chrome_temp_patterns:
                try:
                    for item in os.listdir(temp_dir):
                        if pattern.replace('*', '') in item:
                            item_path = os.path.join(temp_dir, item)
                            if os.path.isdir(item_path):
                                shutil.rmtree(item_path, ignore_errors=True)
                            else:
                                os.remove(item_path)
                            cleaned_count += 1
                except Exception:
                    continue
                    
            return cleaned_count
        except Exception:
            return 0
    
    @staticmethod
    def clean_webdriver_cache():
        """Dọn dẹp cache WebDriver"""
        try:
            cache_dirs = [
                os.path.expanduser("~/.wdm"),
                os.path.expanduser("~/.cache/selenium"),
                os.path.join(tempfile.gettempdir(), "webdriver_manager")
            ]
            
            cleaned_count = 0
            for cache_dir in cache_dirs:
                if os.path.exists(cache_dir):
                    try:
                        shutil.rmtree(cache_dir)
                        cleaned_count += 1
                    except Exception:
                        continue
                        
            return cleaned_count
        except Exception:
            return 0
    
    @staticmethod
    def full_cleanup():
        """Dọn dẹp toàn bộ"""
        try:
            memory_before = MemoryCleaner.get_memory_usage()
            
            # Dọn dẹp bộ nhớ
            collected_objects = MemoryCleaner.clean_memory()
            
            # Dọn dẹp file tạm
            temp_files_cleaned = MemoryCleaner.clean_temp_files()
            
            # Dọn dẹp cache WebDriver
            cache_cleaned = MemoryCleaner.clean_webdriver_cache()
            
            memory_after = MemoryCleaner.get_memory_usage()
            memory_saved = memory_before['rss'] - memory_after['rss']
            
            # Log kết quả
            ColoredLogger.green_info(f"🧹 Dọn dẹp hoàn tất:")
            ColoredLogger.green_info(f"   • Giải phóng {collected_objects} objects")
            ColoredLogger.green_info(f"   • Xóa {temp_files_cleaned} temp files")
            ColoredLogger.green_info(f"   • Dọn {cache_cleaned} cache dirs")
            ColoredLogger.green_info(f"   • Tiết kiệm {memory_saved:.1f}MB RAM")
            
            return True
            
        except Exception as e:
            ColoredLogger.red("system", "cleaner", f"Lỗi dọn dẹp: {e}")
            return False
    
    @staticmethod
    def auto_cleanup_if_needed():
        """Tự động dọn dẹp nếu cần thiết"""
        try:
            memory_info = MemoryCleaner.get_memory_usage()
            
            # Nếu sử dụng > 500MB hoặc > 80% RAM
            if memory_info['rss'] > 500 or memory_info['percent'] > 80:
                ColoredLogger.yellow_info("⚠️ Bộ nhớ cao, bắt đầu dọn dẹp...")
                return MemoryCleaner.full_cleanup()
                
            return False
        except Exception:
            return False