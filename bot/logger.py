"""
Logger for trading bot activities.
Maintains in-memory buffer for UI and file-based logging.
"""
import logging
from datetime import datetime
from threading import Lock
from typing import List, Dict
from collections import deque


class BotLogger:
    """Thread-safe logger with in-memory buffer"""
    
    def __init__(self, max_logs: int = 20):
        self._lock = Lock()
        self._log_buffer = deque(maxlen=max_logs)
        
        # Setup file logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('bot.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('PolymarketBot')
    
    def _add_to_buffer(self, level: str, message: str):
        """Add log entry to in-memory buffer"""
        with self._lock:
            entry = {
                "timestamp": datetime.now().isoformat(),
                "level": level,
                "message": message
            }
            self._log_buffer.append(entry)
    
    def info(self, message: str):
        """Log info message"""
        self.logger.info(message)
        self._add_to_buffer("INFO", message)
    
    def warning(self, message: str):
        """Log warning message"""
        self.logger.warning(message)
        self._add_to_buffer("WARNING", message)
    
    def error(self, message: str):
        """Log error message"""
        self.logger.error(message)
        self._add_to_buffer("ERROR", message)
    
    def trade(self, action: str, price: float, amount: float, side: str):
        """Log trade activity"""
        message = f"TRADE: {action} {amount:.4f} {side} @ ${price:.4f}"
        self.logger.info(message)
        self._add_to_buffer("TRADE", message)
    
    def get_recent_logs(self, count: int = 20) -> List[Dict]:
        """Get recent log entries for UI"""
        with self._lock:
            return list(self._log_buffer)[-count:]
    
    def clear(self):
        """Clear in-memory buffer"""
        with self._lock:
            self._log_buffer.clear()


# Global logger instance
bot_logger = BotLogger()
