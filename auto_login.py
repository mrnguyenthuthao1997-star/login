from datetime import datetime
import json
from utils.browser_manager import BrowserManager
from utils.colored_logger import ColoredLogger
from utils.memory_cleaner import MemoryCleaner
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from utils.config_loader import ConfigLoader
from utils.sec_data_manager import SecDataManager

import os
import sys
import time
import random
import requests
import logging
from selenium import webdriver

# Tắt các warning logs
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
os.environ["PYTHONIOENCODING"] = "utf-8"
if sys.platform == "win32":
    import subprocess

    subprocess.DEVNULL = open(os.devnull, "w")

# Setup logging chỉ hiển thị format cần thiết
logging.basicConfig(
    level=logging.INFO, 
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%H:%M:%S"
)

# Tắt tất cả logs không cần thiết
logging.getLogger("selenium").setLevel(logging.CRITICAL)
logging.getLogger("urllib3").setLevel(logging.CRITICAL)
logging.getLogger("requests").setLevel(logging.CRITICAL)
logging.getLogger("WDM").setLevel(logging.CRITICAL)

logger = logging.getLogger(__name__)


class AutoLogin(BrowserManager):
    def __init__(self, website_url, api_key=None, thread_id="luồng1"):
        super().__init__()
        self.website_url = website_url
        self.api_key = api_key
        self.connection_token = None
        self.current_username = None
        self.token = ""
        self.api_results = {}
        self.thread_id = thread_id
        
    def wait_for_any_element(self, selectors, timeout=3, clickable=True):
        """Chờ bất kỳ element nào xuất hiện đầu tiên"""
        try:
            # Tạo list các condition
            conditions = []
            for selector in selectors:
                if clickable:
                    conditions.append(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                else:
                    conditions.append(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
            
            # Chờ bất kỳ condition nào thỏa mãn
            def check_any_condition(driver):
                for i, condition in enumerate(conditions):
                    try:
                        element = condition(driver)
                        if element:
                            return (element, selectors[i])  # Trả về element và selector
                    except:
                        continue
                return False
            
            result = WebDriverWait(self.driver, timeout).until(check_any_condition)
            return result[0] if result else None  # Trả về element
            
        except Exception:
            return None
        
    def log_main(self, message):
        """Log thông báo chính theo format yêu cầu"""
        ColoredLogger.green(self.thread_id, self.current_username, message)
        
    def log_error_detail(self, message):
        """Log chi tiết lỗi"""
        ColoredLogger.red(self.thread_id, self.current_username, message)
        
    def log_success(self):
        """Log thành công"""
        ColoredLogger.green(self.thread_id, self.current_username, "Thành công")
        
    def log_yellow(self, message):
        """Log màu vàng"""
        ColoredLogger.yellow(self.thread_id, self.current_username, message)
        
    def log_blue(self, message):
        """Log màu xanh dương"""
        ColoredLogger.blue(self.thread_id, self.current_username, message)
        
    def log_pink(self, message):
        """Log màu hồng"""
        ColoredLogger.pink(self.thread_id, self.current_username, message)
        
    def log_orange_main(self, message):
        """Log màu cam cho main"""
        ColoredLogger.orange_thread(self.thread_id, self.current_username, message)
        
    def log_light_orange_main(self, message):
        """Log màu cam nhạt cho main"""
        ColoredLogger.light_orange_thread(self.thread_id, self.current_username, message)

    def save_api_results_to_json(self, username, results):
        """Lưu kết quả API ra file json"""
        try:
            os.makedirs("results", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"results/api_results_{username}_{timestamp}.json"

            # Convert sets to lists for JSON serialization
            def convert_sets(obj):
                if isinstance(obj, set):
                    return list(obj)
                elif isinstance(obj, dict):
                    return {k: convert_sets(v) for k, v in obj.items()}
                elif isinstance(obj, list):
                    return [convert_sets(item) for item in obj]
                return obj

            serializable_results = convert_sets(results)
            
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(serializable_results, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            logger.error(f"❌ Lỗi lưu API results: {e}")

    def step1_access_website(self):
        """Truy cập website với anti-detection"""
        try:
            if not self.create_headless_browser():
                logger.error("❌ Không thể khởi tạo trình duyệt")
                return False

            # Simulate real user behavior
            self.driver.execute_cdp_cmd(
                "Network.setUserAgentOverride",
                {
                    "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
                },
            )

            # Inject GA tracking simulation
            self.driver.execute_script(
                """
                window.gtag = function() { console.log('gtag called:', arguments); };
                window.dataLayer = window.dataLayer || [];
                window.ga = function() { console.log('ga called:', arguments); };
            """
            )

            # Truy cập website
            self.driver.get(self.website_url)
            
            # Wait for page to fully load (giảm thời gian chờ)
            WebDriverWait(self.driver, 3).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(0.5)  # Chờ ngắn hơn
            self.log_orange_main("Truy cập website thành công")
            return True

        except Exception as e:
            self.log_error_detail("Lỗi truy cập web")
            return False

    def step2_close_notifications(self):
        """Tắt thông báo với nhiều selector - Cải tiến"""
        try:
            # Thử nhấn ESC trước
            self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            time.sleep(0.3)

            # Các selector cho nút đóng
            close_selectors = [
                "span[ng-click='$ctrl.ok()'][translate='Common_Closed']",
                "span.ng-scope:contains('Đóng')",
                "._9PbX_LFgnXvcTnC_3cq6B span",
                "#rootBody > div.modal button",
                "gupw-dialog-announcement button",
                "span[ng-click='$ctrl.ok()'][translate='Common_Closed'].ng-scope",
                "i.far.fa-times-circle[data-v-bfb89b42]",
            ]

            # Sử dụng wait_for_any_element thay vì loop tuần tự
            close_btn = self.wait_for_any_element(close_selectors, timeout=2)
            if close_btn:
                close_btn.click()
                time.sleep(0.2)
                return True

            logger.info("ℹ️ Không có thông báo hoặc đã tắt")
            return True
        except Exception as e:
            logger.info(f"ℹ️ Lỗi tắt thông báo: {e}")
            return True

    def step3_click_login_button(self):
         #Nhấn nút ĐĂNG NHẬP với nhiều selector - Cải tiến
        try:
            # Các selector cho nút đăng nhập
            login_selectors = [
                "button[ng-click='$ctrl.openLoginModal()'][translate='Shared_Login']",
                "button.ng-scope._2mBNgBjbvImj-b_6WuwAFm",
                "button._2mBNgBjbvImj-b_6WuwAFm",
                "#app button.ng-scope._2mBNgBjbvImj-b_6WuwAFm",
                "button:contains('Đăng nhập')",
                "button.login[type='button']",
                "button[ng-class='$ctrl.styles.login'][ng-click='$ctrl.openLoginModal()'][type='button']",
                "#__nuxt > div > div.layout-header > header > section.header-top > div > div.flex > div.btns > div > button.login",
                "button.ng-binding._2mBNgBjbvImj-b_6WuwAFm",
            ]

            # Sử dụng wait_for_any_element thay vì loop tuần tự
            login_btn = self.wait_for_any_element(login_selectors, timeout=3)
            if login_btn:
                login_btn.click()
                time.sleep(0.3)
                return True

            self.log_error_detail("Không tìm thấy nút đăng nhập")
            return False
        except Exception as e:
            self.log_error_detail(f"Lỗi nhấn nút đăng nhập: {e}")
            return False

    def step4_fill_login_form(self, username, password):
        """Điền thông tin vào form đăng nhập - Cải tiến"""
        try:
            # Nhập tài khoản
            username_selectors = [
                "input[ng-model='$ctrl.user.account.value']",
                "input[name='username'][id='username_id']",
                "input[placeholder='Tài khoản'][type='text']",
            ]
            
            # Sử dụng wait_for_any_element
            username_input = self.wait_for_any_element(username_selectors, timeout=3, clickable=False)
            if not username_input:
                self.log_error_detail("Không tìm thấy ô nhập tài khoản")
                return False
                
            username_input.clear()
            username_input.send_keys(username)

            # Nhập mật khẩu
            password_selectors = [
                "input[ng-model='$ctrl.user.password.value']",
                "input[name='password'][id='password_id']",
                "input[placeholder='Mật khẩu'][type='password']",
            ]
            
            password_input = self.wait_for_any_element(password_selectors, timeout=3, clickable=False)
            if not password_input:
                self.log_error_detail("Không tìm thấy ô nhập mật khẩu")
                return False
                
            password_input.clear()
            password_input.send_keys(password)
            
            time.sleep(0.2)
            return True
            
        except Exception as e:
            self.log_error_detail(f"Lỗi điền form: {e}")
            return False

    def step5_solve_captcha(self):
        """Click form captcha và giải bằng API"""
        try:
            # Click vào form mã xác minh
            captcha_selectors = [
                "input[ng-model='$ctrl.code']",
                "input[placeholder='Mã xác minh'][type='text']",
            ]
            
            captcha_input = self.wait_for_any_element(captcha_selectors, timeout=2)
            if not captcha_input:
                return False
            captcha_input.click()
            time.sleep(0.5)

            # Lấy ảnh captcha
            captcha_img = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "img[ng-src*='data:image/png;base64']")
                )
            )

            captcha_src = captcha_img.get_attribute("ng-src")
            base64_data = captcha_src.split(",")[1]

            # Gọi API giải captcha
            captcha_text = self.call_autocaptcha_api(base64_data)

            if captcha_text:
                captcha_input.clear()
                captcha_input.send_keys(captcha_text)
                self.log_light_orange_main("Giải captcha thành công")
                return True
            else:
                self.log_error_detail("Lỗi captcha")
                return False

        except Exception as e:
            self.log_error_detail("Lỗi captcha")
            return False

    def call_autocaptcha_api(self, base64_image):
        """Gọi API AutoCaptcha để giải captcha"""
        try:
            url = "https://autocaptcha.pro/apiv3/process"
            payload = {
                "key": self.api_key,
                "type": "imagetotext",
                "img": f"data:image/png;base64,{base64_image}",
                "numeric": 2,
                "min_len": 4,
                "max_len": 4,
            }
            headers = {
                "Content-Type": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            }

            response = requests.post(url, json=payload, headers=headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    result = data.get("captcha", "").strip()
                    if result and len(result) == 4:
                        return result.upper()

            return None

        except Exception:
            return None

    def check_error_dialog(self):
        """Kiểm tra dialog lỗi"""
        try:
            error_dialog = WebDriverWait(self.driver, 2).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "gupw-dialog-alert"))
            )
            
            error_messages = [
                "Lỗi mã xác minh", "Tài khoản mật khẩu sai", 
                "Lỗi đăng nhập", "Tài khoản đang bị vô hiệu hóa"
            ]
            
            dialog_text = error_dialog.text
            for msg in error_messages:
                if msg in dialog_text:
                    self.log_error_detail(f"Lỗi: {msg}")
                    
                    # Click nút xác nhận để đóng dialog
                    confirm_btn = error_dialog.find_element(By.CSS_SELECTOR, "button[ng-click='$ctrl.ok()']")
                    confirm_btn.click()
                    return False
            return True
        except Exception:
            return True

    def step6_submit_login(self):
        """Nhấn nút ĐĂNG NHẬP để submit"""
        try:
            submit_selectors = [
                "button[type='submit']._1elJEDoklSJeZCRhRorPTp",
                "button.button-login[type='submit']",
                "span[ng-if='!$ctrl.loginPending'][translate='Shared_Login'].ng-scope",
                "button[type='submit']",
            ]
            
            submit_btn = self.wait_for_any_element(submit_selectors, timeout=3)
            if submit_btn:
                submit_btn.click()
                time.sleep(2)
                
                # Kiểm tra dialog lỗi
                if not self.check_error_dialog():
                    return False
                    
                return True
                    
            self.log_error_detail("Không tìm thấy nút submit")
            return False
        except Exception as e:
            self.log_error_detail(f"Lỗi submit: {e}")
            return False

    def get_signalr_token(self):
        """Fetch the SignalR connection token by negotiating with the server."""
        try:
            if self.connection_token:
                return self.connection_token

            # Get cookies from browser
            cookies = {
                cookie["name"]: cookie["value"] for cookie in self.driver.get_cookies()
            }

            # Assume base URL from current URL
            base_url = self.driver.current_url.rsplit("/", 1)[0]

            # Typical SignalR negotiate endpoint; adjust 'hub' to actual hub name if known (e.g., 'chatHub')
            negotiate_url = f"{base_url}/signalr/negotiate?clientProtocol=2.1"  # Using JSON protocol

            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36",
                "Accept": "*/*",
            }

            # Make the negotiate request
            response = requests.post(negotiate_url, headers=headers, cookies=cookies)

            if response.status_code == 200:
                data = response.json()
                self.connection_token = data.get("ConnectionToken")
                if self.connection_token:
                    return self.connection_token
                else:
                    logger.error("❌ Connection token not found in negotiate response")
            else:
                logger.error(
                    f"❌ Negotiate request failed with status: {response.status_code}"
                )

            return None
        except Exception as e:
            logger.error(f"❌ Error fetching SignalR token: {e}")
            return None

    def _get_value_by_name(self, data, target_name):
        for item in data:
            if item.get("name") == target_name:
                return item.get("value")
        return None

    def make_api_request(self, endpoint, method="GET", data=None):
        """Gọi API với ConnectionToken"""
        try:
            if not self.connection_token:
                self.get_signalr_token()
                if not self.connection_token:
                    return None

            cookies = {
                cookie["name"]: cookie["value"] for cookie in self.driver.get_cookies()
            }
            base_url = self.driver.current_url.rsplit("/", 1)[0]  # Adjusted to get base

            headers = {
                "accept": "application/json, text/plain, */*",
                "accept-encoding":'gzip, deflate, br, zstd',
                "accept-language": "vi-VN,vi;q=0.9,fr-FR;q=0.8,fr;q=0.7,en-US;q=0.6,en;q=0.5",
                "authorization": f"Bearer {self.token}",
                "cache-control": "no-cache",
                "dnt": "1",
                "pragma": "no-cache",
                "priority": "u=1, i",
                "referer": self.website_url,
                "sec-ch-ua": '"Not;A=Brand";v="99", "Chromium";v="120"',
                
                "sec-ch-ua-mobile": "?0",
                "sec-ch-ua-platform": '"Windows"',
                "sec-fetch-dest": "empty",
                "sec-fetch-mode": "cors",
                "sec-fetch-site": "same-origin",
                "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36",
                "x-requested-with": "XMLHttpRequest",
                 "x-sec-data": SecDataManager.get_sec_data(self.website_url, self.driver),
            }

            if method == "POST":
                response = requests.post(
                    f"{base_url}{endpoint}",
                    cookies=cookies,
                    headers=headers,
                    json=data or {},
                )
            else:
                response = requests.get(
                    f"{base_url}{endpoint}", cookies=cookies, headers=headers
                )

            if response.status_code == 200:
                return response.json()
            else:
                logger.error(
                    f"❌ API request failed with status: {response.status_code}"
                )
                return None
        except Exception as e:
            logger.error(f"❌ Lỗi API {endpoint}: {e}")
            return None

    def step8_get_user_info(self):
        """Lấy thông tin user và lưu kết quả"""
        data = self.make_api_request("/api/1.0/user/info")
        if data:
            self.api_results["user_info"] = data

            if data.get("Code") == 200:
                result = data.get("Result", {})
                username = result.get("Account")
                balance = result.get("Balance")
                name = result.get('Name')
                self.log_yellow(f"{name} - Balance: {balance}")

                # Save API results (silent)
                try:
                    self.save_api_results_to_json(username, self.api_results)
                except:
                    pass

                return result
        return None

    def step9_get_red_envelope(self):
        """Lấy danh sách và nhận lì xì"""
        try:
            data = self.make_api_request("/api/0.0/RedEnvelope/GetRedEnvelopList", method="POST")
            if data and data.get("Code") == 200:
                envelopes = data.get("Result", [])
                total_amount = 0
                found_envelope = False
                
                for envelope in envelopes:
                    if envelope.get("Amount") == "21":
                        total_amount += float(envelope.get("Amount", 0))
                        found_envelope = True
                
                if found_envelope:
                    self.log_main(f"Nhặt hồng bao {total_amount:.2f}")
                else:
                    self.log_blue("Không có hồng bao")
                
                return total_amount
            
            self.log_blue("Không có hồng bao")
            return 0
        except Exception as e:
            self.log_blue("Không có hồng bao")
            return 0

    def step10_close_and_output_result(self, username, password, initial_balance, red_envelope_amount):
        """Đóng trình duyệt và xuất kết quả"""
        try:
            self.close_browser()
            
            final_balance = initial_balance + red_envelope_amount
            
            if red_envelope_amount > 0:
                result = f"{username}|{password}|số dư sau khi nhặt : {final_balance:.2f}"
                self.log_main(f"Số dư sau khi nhặt {final_balance:.2f}")
            else:
                result = f"{username}|{password}|số dư : {initial_balance:.2f}"
                self.log_pink(f"Số dư {initial_balance:.2f}")
            
            # Lưu kết quả ra file
            os.makedirs("results", exist_ok=True)
            with open("results/acchoanthanh.txt", "a", encoding="utf-8") as f:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                f.write(f"{timestamp} | {result}\n")
            
            return result
        except Exception as e:
            logger.error(f"❌ Lỗi xuất kết quả: {e}")
            return None

    def execute_login_steps(self, username, password):
        """Thực hiện các bước đăng nhập"""
        if not self.step2_close_notifications():
            return False
        if not self.step3_click_login_button():
            return False
        if not self.step4_fill_login_form(username, password):
            return False
        if not self.step5_solve_captcha():
            return False
        if not self.step6_submit_login():
            return False
        return True

    def auto_login_process(self, username, password):
        """Quy trình đăng nhập tự động với retry"""
        self.current_username = username
        success = False
        
        try:
            # Lần thử đầu tiên - tạo browser mới
            if not self.create_headless_browser():
                return False
            
            if not self.step1_access_website():
                # Retry lần 1 - sử dụng lại browser
                self.log_yellow("Retry lần 1...")
                self.driver.get(self.website_url)
                time.sleep(1)
                if not self.execute_login_steps(username, password):
                    return False
            else:
                # Thực hiện đăng nhập bình thường
                if not self.execute_login_steps(username, password):
                    # Retry lần 1 - sử dụng lại browser
                    self.log_yellow("Retry lần 1...")
                    self.driver.get(self.website_url)
                    time.sleep(1)
                    if not self.execute_login_steps(username, password):
                        return False
            
            # Lấy token sau khi đăng nhập thành công
            self.token = self._get_value_by_name(self.driver.get_cookies(), "_pat") or ""
            self.log_main("Đăng nhập thành công!")

            # Lấy thông tin user
            user_info = self.step8_get_user_info()
            if not user_info:
                return False

            initial_balance = float(user_info.get("Balance", 0))
            red_envelope_amount = self.step9_get_red_envelope()
            result = self.step10_close_and_output_result(username, password, initial_balance, red_envelope_amount)
            
            if result:
                self.log_success()
                success = True
            
            MemoryCleaner.auto_cleanup_if_needed()
            return success

        except Exception as e:
            logger.error(f"❌ Lỗi quy trình đăng nhập: {e}")
            return False
        finally:
            if not success and self.driver:
                self.driver.quit()
                self.driver = None
                self.log_error_detail("❌ Thất bại sau 1 lần thử")


def main():
    """Hàm main"""
    print(f"{datetime.now().strftime('%H:%M:%S,%f')[:-3]} - INFO - 🚀 Khởi động AutoTool...")
    
    config = ConfigLoader()
    website_url = config.get_url()
    api_key = config.get_api_key()
    accounts = config.get_all_accounts()

    if not website_url:
        print(f"{datetime.now().strftime('%H:%M:%S,%f')[:-3]} - ERROR - ❌ Không tìm thấy URL")
        return

    if not accounts:
        print(f"{datetime.now().strftime('%H:%M:%S,%f')[:-3]} - ERROR - ❌ Không tìm thấy tài khoản")
        return
    
    print(f"{datetime.now().strftime('%H:%M:%S,%f')[:-3]} - INFO - 🌐 Website: {website_url}")
    print(f"{datetime.now().strftime('%H:%M:%S,%f')[:-3]} - INFO - 👤 Số tài khoản: {len(accounts)}")
    print(f"{datetime.now().strftime('%H:%M:%S,%f')[:-3]} - INFO - 🔑 API Key: {'✅' if api_key else '❌'}")
    print(f"{datetime.now().strftime('%H:%M:%S,%f')[:-3]} - INFO - ")

    for i, (username, password) in enumerate(accounts, 1):
        print(f"🔄 [{i}/{len(accounts)}] Xử lý tài khoản")
        auto_login = AutoLogin(website_url, api_key, f"luồng{i}")
        auto_login.auto_login_process(username, password)
        time.sleep(random.uniform(1, 3))


if __name__ == "__main__":
    main()