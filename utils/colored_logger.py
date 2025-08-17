import sys
from datetime import datetime
from colorama import init, Fore, Style

# Initialize colorama for Windows CMD support
init(autoreset=True)

class ColoredLogger:
    # Use colorama colors for better Windows CMD support
    GREEN = Fore.GREEN
    YELLOW = Fore.YELLOW
    BLUE = Fore.BLUE
    RED = Fore.RED
    ORANGE = Fore.MAGENTA  # Use magenta as orange alternative
    LIGHT_ORANGE = Fore.CYAN  # Use cyan as light orange alternative
    PINK = Fore.LIGHTMAGENTA_EX
    RESET = Style.RESET_ALL
    
    @staticmethod
    def _get_timestamp():
        """Lấy timestamp hiện tại"""
        return datetime.now().strftime('%H:%M:%S,%f')[:-3]
    
    @staticmethod
    def green(thread, username, message):
        """Log màu xanh lá"""
        timestamp = ColoredLogger._get_timestamp()
        print(f"{ColoredLogger.GREEN}{timestamp} - ({thread})- ({username}) : {message}{ColoredLogger.RESET}")
    
    @staticmethod
    def yellow(thread, username, message):
        """Log màu vàng"""
        timestamp = ColoredLogger._get_timestamp()
        print(f"{ColoredLogger.YELLOW}{timestamp} - ({thread})- ({username}) : {message}{ColoredLogger.RESET}")
    
    @staticmethod
    def blue(thread, username, message):
        """Log màu xanh dương"""
        timestamp = ColoredLogger._get_timestamp()
        print(f"{ColoredLogger.BLUE}{timestamp} - ({thread})- ({username}) : {message}{ColoredLogger.RESET}")
    
    @staticmethod
    def red(thread, username, message):
        """Log màu đỏ"""
        timestamp = ColoredLogger._get_timestamp()
        print(f"{ColoredLogger.RED}{timestamp} - ({thread})- ({username}) : {message}{ColoredLogger.RESET}")
    
    @staticmethod
    def orange(message):
        """Log màu cam"""
        timestamp = ColoredLogger._get_timestamp()
        print(f"{ColoredLogger.ORANGE}{timestamp} - INFO - {message}{ColoredLogger.RESET}")
    
    @staticmethod
    def light_orange(message):
        """Log màu cam nhạt"""
        timestamp = ColoredLogger._get_timestamp()
        print(f"{ColoredLogger.LIGHT_ORANGE}{timestamp} - INFO - {message}{ColoredLogger.RESET}")
    
    @staticmethod
    def yellow_info(message):
        """Log màu vàng cho info"""
        timestamp = ColoredLogger._get_timestamp()
        print(f"{ColoredLogger.YELLOW}{timestamp} - INFO - {message}{ColoredLogger.RESET}")
    
    @staticmethod
    def green_info(message):
        """Log màu xanh lá cho info"""
        timestamp = ColoredLogger._get_timestamp()
        print(f"{ColoredLogger.GREEN}{timestamp} - INFO - {message}{ColoredLogger.RESET}")
    
    @staticmethod
    def pink(thread, username, message):
        """Log màu hồng"""
        timestamp = ColoredLogger._get_timestamp()
        print(f"{ColoredLogger.PINK}{timestamp} - ({thread})- ({username}) : {message}{ColoredLogger.RESET}")
    
    @staticmethod
    def orange_thread(thread, username, message):
        """Log màu cam cho thread"""
        timestamp = ColoredLogger._get_timestamp()
        print(f"{ColoredLogger.ORANGE}{timestamp} - ({thread})- ({username}) : {message}{ColoredLogger.RESET}")
    
    @staticmethod
    def light_orange_thread(thread, username, message):
        """Log màu cam nhạt cho thread"""
        timestamp = ColoredLogger._get_timestamp()
        print(f"{ColoredLogger.LIGHT_ORANGE}{timestamp} - ({thread})- ({username}) : {message}{ColoredLogger.RESET}")