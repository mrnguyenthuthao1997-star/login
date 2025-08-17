from pathlib import Path


class ConfigLoader:
    def __init__(self, config_dir=""):
        self.config_dir = Path(config_dir)

    def read_file(self, filename):
        try:
            file_path = self.config_dir / filename
            if file_path.exists():
                return file_path.read_text(encoding="utf-8").strip()
            return None
        except Exception:
            return None

    def get_url(self):
        return self.read_file("config/url.txt")

    def get_account(self):
        acc_data = self.read_file("acc.txt")
        if acc_data and "|" in acc_data:
            username, password = acc_data.split("|", 1)
            return username.strip(), password.strip()
        return None, None

    def get_all_accounts(self):
        """Lấy tất cả tài khoản từ file acc.txt"""
        try:
            file_path = self.config_dir / "acc.txt"
            if not file_path.exists():
                return []

            accounts = []
            with open(file_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "|" in line:
                        username, password = line.split("|", 1)
                        accounts.append((username.strip(), password.strip()))
            return accounts
        except Exception:
            return []

    def get_api_key(self):
        return self.read_file("config/api_key.txt")
