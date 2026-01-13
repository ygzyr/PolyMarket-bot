"""
Configuration management for the Polymarket trading bot.
Thread-safe runtime parameter updates.
"""
import os
from dotenv import load_dotenv
from threading import Lock
from typing import Dict, Any

load_dotenv()


class Config:
    """Thread-safe configuration manager"""
    
    def __init__(self):
        self._lock = Lock()
        
        # Static configuration (loaded from .env, never changes during runtime)
        self.PRIVATE_KEY = os.getenv("POLYMARKET_PRIVATE_KEY", "")
        self.FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))
        self.POLL_INTERVAL = int(os.getenv("POLL_INTERVAL_SECONDS", "10"))
        self.MIN_LIQUIDITY = float(os.getenv("MIN_LIQUIDITY", "10.0"))
        
        # Dynamic configuration (can be updated from UI)
        self._dynamic_params = {
            "MARKET_ID": os.getenv("MARKET_ID", ""),
            "PAPER_MODE": os.getenv("PAPER_MODE", "False").lower() == "true",
            "SIDE": os.getenv("SIDE", "Yes"),
            "ENTRY_PRICE": float(os.getenv("ENTRY_PRICE", "0.45")),
            "EXIT_PRICE": float(os.getenv("EXIT_PRICE", "0.55")),
            "STOP_LOSS_PRICE": float(os.getenv("STOP_LOSS_PRICE", "0.35")),
            "MAX_BET": float(os.getenv("MAX_BET", "0.1")),
            "MAX_DAILY_LOSS": float(os.getenv("MAX_DAILY_LOSS", "0.3")),
        }
        
        self._validate()
    
    def _validate(self):
        """Validate configuration"""
        if not self.PRIVATE_KEY:
            raise ValueError("POLYMARKET_PRIVATE_KEY must be set in .env file")
        
        # Validate dynamic params
        with self._lock:
            if not self._dynamic_params["MARKET_ID"]:
                raise ValueError("MARKET_ID must be set in .env file")
            
            entry = self._dynamic_params["ENTRY_PRICE"]
            exit_price = self._dynamic_params["EXIT_PRICE"]
            stop_loss = self._dynamic_params["STOP_LOSS_PRICE"]
            
            if entry >= exit_price:
                raise ValueError("ENTRY_PRICE must be less than EXIT_PRICE")
            if stop_loss >= entry:
                raise ValueError("STOP_LOSS_PRICE must be less than ENTRY_PRICE")
            
            if self._dynamic_params["SIDE"] not in ["Yes", "No"]:
                raise ValueError("SIDE must be 'Yes' or 'No'")
    
    def get(self, key: str) -> Any:
        """Get a dynamic parameter (thread-safe)"""
        with self._lock:
            return self._dynamic_params.get(key)
    
    def get_all_dynamic(self) -> Dict[str, Any]:
        """Get all dynamic parameters (thread-safe)"""
        with self._lock:
            return self._dynamic_params.copy()
    
    def update(self, params: Dict[str, Any]) -> bool:
        """Update dynamic parameters (thread-safe)"""
        with self._lock:
            # Validate before updating
            temp_params = self._dynamic_params.copy()
            temp_params.update(params)
            
            # Basic validation
            if "ENTRY_PRICE" in temp_params and "EXIT_PRICE" in temp_params:
                if temp_params["ENTRY_PRICE"] >= temp_params["EXIT_PRICE"]:
                    raise ValueError("ENTRY_PRICE must be less than EXIT_PRICE")
            
            if "STOP_LOSS_PRICE" in temp_params and "ENTRY_PRICE" in temp_params:
                if temp_params["STOP_LOSS_PRICE"] >= temp_params["ENTRY_PRICE"]:
                    raise ValueError("STOP_LOSS_PRICE must be less than ENTRY_PRICE")
            
            if "SIDE" in params and params["SIDE"] not in ["Yes", "No"]:
                raise ValueError("SIDE must be 'Yes' or 'No'")
            
            # Handle boolean conversion for PAPER_MODE if passed as string
            if "PAPER_MODE" in params and isinstance(params["PAPER_MODE"], str):
                 params["PAPER_MODE"] = params["PAPER_MODE"].lower() == "true"
            
            # All good, update
            self._dynamic_params.update(params)
            return True


# Global config instance
config = Config()
