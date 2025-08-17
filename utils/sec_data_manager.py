import random
import re
import requests
from urllib.parse import urlparse

class SecDataManager:
    """Quản lý x-sec-data headers cho các website khác nhau"""
    
    # Database x-sec-data cho các domain
    SEC_DATA_DB = {
        'f8beta2.com': [
            'jdTtyMJAGl/2RMv8ViwRZd7g1SaqOyh1g6Yy79XjMVPBw5egt3shkyt0sD/WYr3vQ1ro7BBCL5TWsAA0vtqRBe8NdgX44tuXl6lqc7WCHG6WX382fPDyyLPDlyQWS79UGrFh58MAWKp3L9uBbVjSxidhgVbG5mSxIOM0lzaTTGU='
        ],
        'hi8823.com': [
            'd0s1WtyLfNnlh1NfK4N6jNr7VsSNzHnqo56oFYdyHBuIRGa1FgVPBJaernW5jClVh3UXgKnTmk1ZNTEqRA231mcYz4jhs578JSprbEj8BFVFwmMFVIVq0eb6e/ehGRfk+zYBQzAswX8QNffowYRxzffq7JfgpFP7SKIdOgeesk=',
            'LRJpbHnqrHpHeeD1q4jgXGXgyHj3szc9Uumxbb9YWAHSEhEenGf2+Xac3gbOUsibmSfx5EPmF3s2Fbdq4i9oRoKB33FAfOH84u4htaebqjjIoTZizI8Bf/hcYPJ//YVzX+LVUdBuy0zPJh/9wS2y1SFjKXv7OmtCLQFxAAkml5k='
        ],
        'mb6665.top': [
            'eMPu4t2Q0dq23jg169w7jjZ4mbLWQse9c3e0K4PrcqOl9dcdtCgVBrP0xvvlcE4TGaaCScr7lX1EVKKHBAq9l/4uIu5IR3POOsxW9FIPLfaVQQypKNAe/Rfpak3usF+I01uIJ7ZSzr5aYcotvPLrFw6PxfXtNGy47MX01TBjIho=',
            'aPwi0lAhcl6LxNBRlHkL9a1ieX/Zb1HMipQtMhdl2DIpTMjcarufRdsaa8AlHp8x4BUK5d+oJyjmA5H3J+lBFb2buHcaXq35C7b6UhLoBgHRt9/YZ+ChEkRvrNATqgKTxtBy1gQ7Mlct9I9mhjUs4t0ofW+aOxTAS/srfCF9qyo='
        ],
        'nohu90.com': [
            'ktxMaapPQH0rTH1SvASevm60klpiEqhF+WzVSAmPnHDvPlyRY37ZOm0HEk70iOf8+rBkV0YZopMoZFqW6ULjHF34mBfqL1EJh7rKO22D1EFqDGPYndpoJFqPLuYvB4PoSeviCmFVMNDCz61zxYVo5DwQB22Koy0Hv2fkf5GkttM='
        ],
        'default': [
            'jdTtyMJAGl/2RMv8ViwRZd7g1SaqOyh1g6Yy79XjMVPBw5egt3shkyt0sD/WYr3vQ1ro7BBCL5TWsAA0vtqRBe8NdgX44tuXl6lqc7WCHG6WX382fPDyyLPDyyLPDlyQWS79UGrFh58MAWKp3L9uBbVjSxidhgVbG5mSxIOM0lzaTTGU='
        ]
    }
    
    @staticmethod
    def get_domain(url):
        """Lấy domain từ URL"""
        try:
            parsed = urlparse(url)
            return parsed.netloc.lower()
        except:
            return 'default'
    
    @staticmethod
    def auto_extract_sec_data(website_url, driver=None):
        """Tự động extract x-sec-data từ trang web"""
        try:
            if not driver:
                return None
                
            domain = SecDataManager.get_domain(website_url)
            page_source = driver.page_source
            
            # Tìm x-sec-data trong page source
            if 'x-sec-data' in page_source.lower():
                # Tìm các pattern đơn giản
                import re
                patterns = [
                    r'x-sec-data["\']?\s*[:=]\s*["\']([A-Za-z0-9+/=]{50,})["\']',
                    r'setRequestHeader.*x-sec-data.*["\']([A-Za-z0-9+/=]{50,})["\']'
                ]
                
                for pattern in patterns:
                    matches = re.findall(pattern, page_source, re.IGNORECASE)
                    if matches:
                        sec_data = matches[0]
                        SecDataManager.add_sec_data(domain, sec_data)
                        return sec_data
            
            return None
        except:
            return None
    
    @staticmethod
    def get_sec_data(website_url, driver=None):
        """Lấy x-sec-data cho website với auto-extract"""
        domain = SecDataManager.get_domain(website_url)
        
        # Tìm sec-data cho domain cụ thể
        if domain in SecDataManager.SEC_DATA_DB:
            sec_data_list = SecDataManager.SEC_DATA_DB[domain]
            return random.choice(sec_data_list)
        
        # Nếu không có, thử auto-extract
        if driver:
            extracted = SecDataManager.auto_extract_sec_data(website_url, driver)
            if extracted:
                return extracted
        
        # Fallback về default
        return random.choice(SecDataManager.SEC_DATA_DB['default'])
    
    @staticmethod
    def add_sec_data(domain, sec_data):
        """Thêm x-sec-data mới cho domain"""
        if domain not in SecDataManager.SEC_DATA_DB:
            SecDataManager.SEC_DATA_DB[domain] = []
        
        if sec_data not in SecDataManager.SEC_DATA_DB[domain]:
            SecDataManager.SEC_DATA_DB[domain].append(sec_data)
    
    @staticmethod
    def get_all_domains():
        """Lấy danh sách tất cả domains"""
        return list(SecDataManager.SEC_DATA_DB.keys())