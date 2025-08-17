import os
import time
import logging
import platform
import shutil
import requests
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from .memory_cleaner import MemoryCleaner

# Tắt logs không quan trọng
logging.getLogger("selenium").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("WDM").setLevel(logging.WARNING)


class BrowserManager:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.session = requests.Session()

    def create_headless_browser(self):
        """Tạo browser headless"""
        try:
            options = Options()
            options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--disable-software-rasterizer")
            options.add_argument("--disable-background-timer-throttling")
            options.add_argument("--disable-backgrounding-occluded-windows")
            options.add_argument("--disable-renderer-backgrounding")
            options.add_argument("--disable-features=TranslateUI")
            options.add_argument("--disable-ipc-flooding-protection")
            options.add_argument("--window-size=1920,1080")
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_experimental_option(
                "excludeSwitches", ["enable-automation", "enable-logging"]
            )
            options.add_experimental_option("useAutomationExtension", False)
            options.add_experimental_option("detach", True)
            options.add_argument("--log-level=3")
            options.add_argument("--silent")
            options.add_argument("--disable-logging")
            options.add_argument("--disable-extensions")
            options.add_argument("--no-first-run")
            options.add_argument("--disable-default-apps")
            options.add_argument("--disable-component-extensions-with-background-pages")
            options.add_argument(
                # "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36"
                "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )

            # Tắt hoàn toàn các logs
            options.add_experimental_option(
                "excludeSwitches", ["enable-logging", "enable-automation"]
            )
            options.add_experimental_option("useAutomationExtension", False)

            # Tắt stderr logs
            import sys                                                                                                                                                                                                                                                                                                                                                                                                           nnnnnnnnnnnnnnnnnnnnnnnnnnnnn                                                                                                                                                                                                                                                   

            if hasattr(sys, "_getframe"):
                os.environ["PYTHONIOENCODING"] = "utf-8"
            os.environ["CHROME_LOG_FILE"] = os.devnull

            # Thử nhiều cách để tạo ChromeDriver
            driver_created = False

            # Method 1: Try system Chrome first
            try:
                service = Service()
                service.log_path = os.devnull  # Tắt log ChromeDriver
                service.creation_flags = 0x08000000  # CREATE_NO_WINDOW on Windows
                self.driver = webdriver.Chrome(service=service, options=options)
                driver_created = True
                # logging.info("✅ Sử dụng Chrome từ system")
            except Exception as e1:
                logging.warning(f"⚠️ System Chrome failed: {e1}")

                # Method 2: Force download win64 ChromeDriver
                try:
                    # Xóa cache cũ
                    cache_dir = os.path.expanduser("~/.wdm")
                    if os.path.exists(cache_dir):
                        shutil.rmtree(cache_dir)
                        logging.info("🗑️ Xóa cache cũ")

                    # Force win64 architecture
                    os.environ["WDM_ARCHITECTURE"] = "64"
                    service = Service(ChromeDriverManager().install())
                    service.log_path = os.devnull  # Tắt log ChromeDriver
                    service.creation_flags = 0x08000000  # CREATE_NO_WINDOW on Windows
                    self.driver = webdriver.Chrome(service=service, options=options)
                    driver_created = True
                    # logging.info("✅ ChromeDriver win64 thành công")
                except Exception as e2:
                    logging.error(f"❌ All methods failed: {e2}")
                    return False

            if driver_created:
                self.driver.execute_script(
                    "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
                )
                self.wait = WebDriverWait(self.driver, 10)
                return True

            return False

        except Exception as e:
            logging.error(f"❌ Lỗi tạo browser: {e}")
            return False

    def setup_headers(self):
        """Setup browser headers"""
        self.session.headers.update(
            {
                "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36",
                "accept": "application/json, text/plain, */*",
                "accept-language": "vi-VN,vi;q=0.9,fr-FR;q=0.8,fr;q=0.7,en-US;q=0.6,en;q=0.5",
                "accept-encoding": "gzip, deflate, br, zstd",
                "connection": "keep-alive",
            }
        )

    def fix_403_error(self, url):
        """Fix 403 error"""
        try:
            response = self.session.get(url)
            return response.status_code == 200
        except:
            return False

    def get_captcha(self, url):
        """Get captcha"""
        try:
            if self.fix_403_error(url):
                return "test_captcha"
            return None
        except:
            return None

    def reload_website(self, url):
        """Reload website cho retry"""
        try:
            if self.driver:
                self.driver.get(url)
                return True
            return False
        except Exception:
            return False

    def close_browser(self):
        """Đóng browser và dọn dẹp bộ nhớ"""
        if self.driver:
            self.driver.quit()
            self.driver = None
            self.wait = None
            
        # Dọn dẹp bộ nhớ
        MemoryCleaner.clean_memory()
