#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import queue
import os
import sys
import time
import random
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

# Import các module hiện có
from utils.config_loader import ConfigLoader
from auto_login import AutoLogin
from utils.colored_logger import ColoredLogger
from utils.memory_cleaner import MemoryCleaner

class AutoLoginGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🚀 AutoLogin Tool")
        self.root.geometry("400x600")
        self.root.resizable(False, False)
        
        # Variables
        self.website_url = tk.StringVar()
        self.api_key_file = tk.StringVar(value="config/api_key.txt")
        self.proxy_key_file = tk.StringVar(value="config/keys.txt")
        self.accounts_file = tk.StringVar(value="acc.txt")
        
        # Status variables
        self.total_accounts = 0
        self.success_count = 0
        self.failed_count = 0
        self.running_count = 0
        self.is_running = False
        
        # Queue for thread communication
        self.log_queue = queue.Queue()
        
        self.setup_ui()
        self.load_initial_config()
        self.check_queue()
        
    def setup_ui(self):
        """Thiết lập giao diện"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Config section
        config_frame = ttk.LabelFrame(main_frame, text="Cấu hình", padding="5")
        config_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Website URL
        ttk.Label(config_frame, text="Website URL:").grid(row=0, column=0, sticky=tk.W, pady=2)
        url_frame = ttk.Frame(config_frame)
        url_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 0))
        ttk.Entry(url_frame, textvariable=self.website_url, width=25).grid(row=0, column=0, sticky=(tk.W, tk.E))
        ttk.Button(url_frame, text="Test", command=self.test_connection, width=6).grid(row=0, column=1, padx=(5, 0))
        url_frame.columnconfigure(0, weight=1)
        
        # API Key file
        ttk.Label(config_frame, text="APIKeycaptcha:").grid(row=1, column=0, sticky=tk.W, pady=2)
        api_frame = ttk.Frame(config_frame)
        api_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(5, 0))
        ttk.Entry(api_frame, textvariable=self.api_key_file, width=25).grid(row=0, column=0, sticky=(tk.W, tk.E))
        ttk.Button(api_frame, text="📁", command=lambda: self.browse_file(self.api_key_file), width=6).grid(row=0, column=1, padx=(5, 0))
        api_frame.columnconfigure(0, weight=1)
        
        # Proxy Key file
        ttk.Label(config_frame, text="WWproxyKey:").grid(row=2, column=0, sticky=tk.W, pady=2)
        proxy_frame = ttk.Frame(config_frame)
        proxy_frame.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(5, 0))
        ttk.Entry(proxy_frame, textvariable=self.proxy_key_file, width=25).grid(row=0, column=0, sticky=(tk.W, tk.E))
        ttk.Button(proxy_frame, text="📁", command=lambda: self.browse_file(self.proxy_key_file), width=6).grid(row=0, column=1, padx=(5, 0))
        proxy_frame.columnconfigure(0, weight=1)
        
        # Accounts file
        ttk.Label(config_frame, text="Tài khoản:").grid(row=3, column=0, sticky=tk.W, pady=2)
        acc_frame = ttk.Frame(config_frame)
        acc_frame.grid(row=3, column=1, sticky=(tk.W, tk.E), padx=(5, 0))
        ttk.Entry(acc_frame, textvariable=self.accounts_file, width=25).grid(row=0, column=0, sticky=(tk.W, tk.E))
        ttk.Button(acc_frame, text="📁", command=lambda: self.browse_file(self.accounts_file), width=6).grid(row=0, column=1, padx=(5, 0))
        acc_frame.columnconfigure(0, weight=1)
        
        config_frame.columnconfigure(1, weight=1)
        
        # Control buttons
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.start_btn = ttk.Button(control_frame, text="🚀 Start", command=self.start_sequential)
        self.start_btn.grid(row=0, column=0, padx=(0, 5))
        
        self.parallel_btn = ttk.Button(control_frame, text="⚡ Start song song", command=self.start_parallel)
        self.parallel_btn.grid(row=0, column=1, padx=(5, 0))
        
        self.account_count_label = ttk.Label(control_frame, text="0 acc")
        self.account_count_label.grid(row=0, column=2, padx=(10, 0))
        
        # Log section
        log_frame = ttk.LabelFrame(main_frame, text="📋 LOG HOẠT ĐỘNG", padding="5")
        log_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, width=45, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # Status bar
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
        self.status_label = ttk.Label(status_frame, text="Thành công: 0 | Thất bại: 0 | Đang: 0")
        self.status_label.grid(row=0, column=0)
        
        # Configure grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
    def load_initial_config(self):
        """Load cấu hình ban đầu"""
        try:
            config = ConfigLoader()
            url = config.get_url()
            if url:
                self.website_url.set(url)
            self.update_account_count()
        except Exception:
            pass
            
    def browse_file(self, var):
        """Chọn file"""
        filename = filedialog.askopenfilename(
            title="Chọn file",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            var.set(filename)
            if var == self.accounts_file:
                self.update_account_count()
                
    def update_account_count(self):
        """Cập nhật số lượng tài khoản"""
        try:
            if os.path.exists(self.accounts_file.get()):
                with open(self.accounts_file.get(), 'r', encoding='utf-8') as f:
                    lines = [line.strip() for line in f if line.strip() and '|' in line]
                    self.total_accounts = len(lines)
                    self.account_count_label.config(text=f"{self.total_accounts} acc")
            else:
                self.total_accounts = 0
                self.account_count_label.config(text="0 acc")
        except Exception:
            self.total_accounts = 0
            self.account_count_label.config(text="0 acc")
            
    def test_connection(self):
        """Test kết nối website"""
        url = self.website_url.get().strip()
        if not url:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập Website URL")
            return
            
        def test():
            try:
                import requests
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    self.log_message("✅ Kết nối website thành công")
                else:
                    self.log_message(f"⚠️ Website trả về mã: {response.status_code}")
            except Exception as e:
                self.log_message(f"❌ Lỗi kết nối: {str(e)[:50]}...")
                
        threading.Thread(target=test, daemon=True).start()
        
    def log_message(self, message):
        """Thêm message vào log queue"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_queue.put(f"{timestamp} {message}")
        
    def check_queue(self):
        """Kiểm tra queue và cập nhật UI"""
        try:
            while True:
                message = self.log_queue.get_nowait()
                self.log_text.insert(tk.END, message + "\n")
                self.log_text.see(tk.END)
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self.check_queue)
            
    def update_status(self):
        """Cập nhật status bar"""
        self.status_label.config(
            text=f"Thành công: {self.success_count} | Thất bại: {self.failed_count} | Đang: {self.running_count}"
        )
        
    def get_accounts(self):
        """Lấy danh sách tài khoản"""
        try:
            accounts = []
            if os.path.exists(self.accounts_file.get()):
                with open(self.accounts_file.get(), 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and '|' in line:
                            parts = line.split('|')
                            if len(parts) >= 2:
                                accounts.append((parts[0].strip(), parts[1].strip()))
            return accounts
        except Exception as e:
            self.log_message(f"❌ Lỗi đọc file tài khoản: {str(e)[:50]}...")
            return []
            
    def get_api_key(self):
        """Lấy API key"""
        try:
            if os.path.exists(self.api_key_file.get()):
                with open(self.api_key_file.get(), 'r', encoding='utf-8') as f:
                    return f.read().strip()
        except:
            pass
        return None
        
    def process_single_account(self, username, password, thread_id):
        """Xử lý 1 tài khoản với retry"""
        self.running_count += 1
        self.update_status()
        
        try:
            # Sử dụng hàm xử lý tài khoản
            from main import process_account
            
            # Custom logger để gửi về GUI
            class GUILogger:
                def __init__(self, gui, username):
                    self.gui = gui
                    self.username = username
                    
                def log_message(self, message):
                    self.gui.log_message(f"{self.username} - {message}")
                    
            # Override ColoredLogger tạm thời
            original_methods = {}
            gui_logger = GUILogger(self, username)
            
            def create_log_method(icon):
                def log_method(*args):
                    if len(args) >= 3:
                        message = args[2]
                        gui_logger.log_message(f"{icon} {message}")
                return log_method
                
            # Backup original methods
            original_methods['green'] = ColoredLogger.green
            original_methods['red'] = ColoredLogger.red
            original_methods['orange'] = ColoredLogger.orange
            original_methods['yellow_info'] = ColoredLogger.yellow_info
            
            # Override với GUI logger
            ColoredLogger.green = create_log_method("✅")
            ColoredLogger.red = create_log_method("❌")
            ColoredLogger.orange = create_log_method("⚠️")
            ColoredLogger.yellow_info = create_log_method("🔄")
            
            try:
                success = process_account(
                    self.website_url.get(),
                    self.get_api_key(),
                    thread_id,
                    username,
                    password
                )
                
                if success:
                    self.success_count += 1
                    self.log_message(f"✅ {username} - Hoàn thành thành công")
                else:
                    self.failed_count += 1
                    self.log_message(f"❌ {username} - Thất bại")
                    
            finally:
                # Restore original methods
                for method_name, original_method in original_methods.items():
                    setattr(ColoredLogger, method_name, original_method)
                    
        except Exception as e:
            self.failed_count += 1
            self.log_message(f"❌ {username} - Lỗi: {str(e)[:50]}...")
        finally:
            self.running_count -= 1
            self.update_status()
            
    def start_sequential(self):
        """Chạy tuần tự"""
        if self.is_running:
            messagebox.showwarning("Cảnh báo", "Đang chạy rồi!")
            return
            
        if not self.validate_inputs():
            return
            
        def run():
            self.is_running = True
            self.start_btn.config(state='disabled')
            self.parallel_btn.config(state='disabled')
            
            accounts = self.get_accounts()
            self.log_message(f"🚀 Bắt đầu xử lý {len(accounts)} tài khoản (tuần tự)")
            
            for i, (username, password) in enumerate(accounts, 1):
                if not self.is_running:
                    break
                    
                self.process_single_account(username, password, f"luồng{i}")
                
                # Delay giữa các account
                if i < len(accounts):
                    time.sleep(random.uniform(0.5, 1.5))
                    
            self.log_message("🏁 Hoàn thành tất cả tài khoản")
            self.is_running = False
            self.start_btn.config(state='normal')
            self.parallel_btn.config(state='normal')
            
        threading.Thread(target=run, daemon=True).start()
        
    def start_parallel(self):
        """Chạy song song"""
        if self.is_running:
            messagebox.showwarning("Cảnh báo", "Đang chạy rồi!")
            return
            
        if not self.validate_inputs():
            return
            
        def run():
            self.is_running = True
            self.start_btn.config(state='disabled')
            self.parallel_btn.config(state='disabled')
            
            accounts = self.get_accounts()
            self.log_message(f"⚡ Bắt đầu xử lý {len(accounts)} tài khoản (song song)")
            
            # Sử dụng ThreadPoolExecutor
            max_workers = min(5, len(accounts))  # Tối đa 5 thread
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = []
                for i, (username, password) in enumerate(accounts, 1):
                    future = executor.submit(self.process_single_account, username, password, f"luồng{i}")
                    futures.append(future)
                    
                # Chờ tất cả hoàn thành
                for future in as_completed(futures):
                    if not self.is_running:
                        break
                        
            self.log_message("🏁 Hoàn thành tất cả tài khoản")
            self.is_running = False
            self.start_btn.config(state='normal')
            self.parallel_btn.config(state='normal')
            
        threading.Thread(target=run, daemon=True).start()
        
    def validate_inputs(self):
        """Kiểm tra input"""
        if not self.website_url.get().strip():
            messagebox.showerror("Lỗi", "Vui lòng nhập Website URL")
            return False
            
        if not os.path.exists(self.accounts_file.get()):
            messagebox.showerror("Lỗi", "File tài khoản không tồn tại")
            return False
            
        accounts = self.get_accounts()
        if not accounts:
            messagebox.showerror("Lỗi", "Không có tài khoản hợp lệ")
            return False
            
        return True
        
    def run(self):
        """Chạy GUI"""
        self.root.mainloop()

if __name__ == "__main__":
    app = AutoLoginGUI()
    app.run()