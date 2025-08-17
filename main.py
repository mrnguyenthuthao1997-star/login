#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import time
import random
from datetime import datetime

from utils.config_loader import ConfigLoader
from auto_login import AutoLogin
from utils.colored_logger import ColoredLogger
from utils.memory_cleaner import MemoryCleaner

# Tắt tất cả logs không cần thiết
import logging
logging.getLogger("selenium").setLevel(logging.CRITICAL)
logging.getLogger("urllib3").setLevel(logging.CRITICAL)
logging.getLogger("WDM").setLevel(logging.CRITICAL)
logging.getLogger("webdriver_manager").setLevel(logging.CRITICAL)
logging.getLogger("requests").setLevel(logging.CRITICAL)


def process_account(website_url, api_key, thread_id, username, password):
    """Xử lý tài khoản với retry"""
    auto_login = None
    try:
        auto_login = AutoLogin(website_url, api_key, thread_id)
        success = auto_login.auto_login_process(username, password)
        return success
    except Exception as e:
        ColoredLogger.red(f"❌ Lỗi cho {username}: {str(e)[:50]}...")
        if auto_login and auto_login.driver:
            auto_login.driver.quit()
            auto_login.driver = None
        return False


def main():
    """Hàm main chính"""
    ColoredLogger.orange("🚀 Khởi động AutoTool...")

    try:
        # Tạo thư mục results nếu chưa có
        os.makedirs("results", exist_ok=True)

        # Load config
        config = ConfigLoader()

        # Lấy URL website
        website_url = config.get_url()
        if not website_url:
            print(f"{datetime.now().strftime('%H:%M:%S,%f')[:-3]} - ERROR - ❌ Không tìm thấy URL trong url.txt")
            return False

        # Lấy API key
        api_key = config.get_api_key()

        # Lấy danh sách tài khoản
        accounts = config.get_all_accounts()
        if not accounts:
            print(f"{datetime.now().strftime('%H:%M:%S,%f')[:-3]} - ERROR - ❌ Không tìm thấy tài khoản trong accounts.txt")
            return False

        ColoredLogger.light_orange(f"🌐 Website: {website_url}")
        ColoredLogger.yellow_info(f"👤 Số tài khoản: {len(accounts)}")
        ColoredLogger.green_info(f"🔑 API Key: {'✅' if api_key else '❌'}")
        # print(f"{datetime.now().strftime('%H:%M:%S,%f')[:-3]} - INFO - ")

        # Chạy quy trình cho tất cả tài khoản
        for i, (username, password) in enumerate(accounts, 1):
            success = process_account(website_url, api_key, f"luồng{i}", username, password)
            
            # Nghỉ giữa các tài khoản
            if i < len(accounts):
                time.sleep(random.uniform(0.5, 1.5))

        # Dọn dẹp toàn bộ sau khi hoàn thành tất cả tài khoản
        MemoryCleaner.full_cleanup()
        return True

    except KeyboardInterrupt:
        print(f"{datetime.now().strftime('%H:%M:%S,%f')[:-3]} - INFO - ⏹️ Dừng bởi người dùng")
        MemoryCleaner.full_cleanup()
        return False
    except Exception as e:
        print(f"{datetime.now().strftime('%H:%M:%S,%f')[:-3]} - ERROR - ❌ Lỗi không mong muốn: {e}")
        MemoryCleaner.full_cleanup()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
