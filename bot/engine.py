"""
Main trading bot engine with mean reversion strategy.
Single market, single side, controlled risk.
"""
import time
from collections import deque
from threading import Thread, Event
from datetime import datetime
from typing import Optional, Dict, Any
from .config import config
from .logger import bot_logger
import random
import math
from .polymarket_client import PolymarketClient


class TradingBot:
    """Mean reversion trading bot for Polymarket"""
    
    def __init__(self):
        self.client: Optional[PolymarketClient] = None
        self.is_running = False
        self.is_paused = False
        self._stop_event = Event()
        self._thread: Optional[Thread] = None
        
        # State tracking
        self.current_position: Optional[Dict[str, Any]] = None
        self.virtual_position: Optional[Dict[str, Any]] = None
        self.price_history = deque(maxlen=100)
        self.virtual_balance = 1000.0
        self.daily_loss = 0.0
        self.last_reset_date = datetime.now().date()
        self.current_price: Optional[float] = None
        self.current_balance: Optional[float] = None
        self.trade_history = [] 
        
    def get_trades(self):
        """Get trade history"""
        return self.trade_history

    def get_history(self):
        """Get price history for chart"""
        return list(self.price_history)

    def generate_demo_data(self):
        """Generate fake data for demo purposes"""
        bot_logger.info("🎨 Generating DEMO data...")
        
        # 1. Reset State
        self.stop()
        self.is_running = True
        self.is_paused = False
        self.price_history.clear()
        self.trade_history = []
        self.daily_loss = 0.0
        
        # 2. Generate Price History (Sine wave with noise)
        base_price = 0.50
        now = datetime.now()
        start_ts = now.timestamp() - 3600  # 1 hour ago
        
        for i in range(100):
            t = start_ts + (i * 36)
            # Sine wave pattern: base + amplitude * sin(frequency * t) + noise
            price = base_price + 0.15 * math.sin(i * 0.1) + random.uniform(-0.02, 0.02)
            price = max(0.01, min(0.99, price)) # Clamp between 0-1
            
            dt_str = datetime.fromtimestamp(t).strftime("%H:%M:%S")
            self.price_history.append({
                "time": dt_str,
                "price": round(price, 4)
            })
            
        self.current_price = self.price_history[-1]["price"]
        
        # 3. Generate Trade History
        for i in range(5):
            t_offset = random.randint(100, 3000)
            entry_p = 0.45 + random.uniform(-0.05, 0.05)
            exit_p = entry_p + random.uniform(-0.1, 0.15)
            pnl = (exit_p - entry_p) * 100 # Approx 100 shares
            
            self.trade_history.append({
                "date": datetime.fromtimestamp(now.timestamp() - t_offset).strftime("%Y-%m-%d %H:%M:%S"),
                "side": "Yes" if random.random() > 0.5 else "No",
                "entry": entry_p,
                "exit": exit_p,
                "pnl": pnl,
                "reason": "TAKE_PROFIT" if pnl > 0 else "STOP_LOSS"
            })
            
        # 4. Generate Logs
        log_msgs = [
            ("INFO", "Market analysis started for Token: 0x8f...2a"),
            ("INFO", "Connection established with Polymarket CLOB"),
            ("WARNING", "High volatility detected, adjusting risk parameters"),
            ("TRADE", "Order #8823 filled: BUY 100 shares @ $0.48"),
            ("INFO", "Position secured, monitoring exit conditions"),
            ("TRADE", "Order #8823 closed: SELL 100 shares @ $0.55 (P&L: +$7.00)"),
            ("INFO", "Waiting for next entry signal...")
        ]
        
        for level, msg in log_msgs:
            bot_logger._add_to_buffer(level, msg) # Directly log to buffer
            
        # 5. Set Virtual Status
        self.virtual_balance = 1250.50
        self.current_balance = 1250.50
        
        # 6. Create an active position
        self.current_position = {
            "order_id": "demo_order_999",
            "entry_price": 0.42,
            "shares": 500,
            "amount": 210.0,
            "side": "Yes",
            "opened_at": datetime.now().isoformat()
        }
        
        bot_logger.info("✅ Demo data generated successfully")
        return True

    def start(self):
        """Start the trading bot"""
        if self.is_running:
            bot_logger.warning("Bot is already running")
            return False
        
        try:
            # Initialize Polymarket client
            self.client = PolymarketClient(config.PRIVATE_KEY, mode="prod")
            
            # Reset state
            self._stop_event.clear()
            self.is_running = True
            self.is_paused = False
            
            # Start trading loop in separate thread
            self._thread = Thread(target=self._trading_loop, daemon=True)
            self._thread.start()
            
            bot_logger.info(f"✅ Trading bot started on Market: {config.get('MARKET_ID')}")
            return True
            
        except Exception as e:
            bot_logger.error(f"Failed to start bot: {e}")
            self.is_running = False
            return False
    
    def stop(self):
        """Stop the trading bot gracefully"""
        if not self.is_running:
            bot_logger.warning("Bot is not running")
            return False
        
        bot_logger.info("🛑 Stopping bot...")
        self._stop_event.set()
        self.is_running = False
        
        if self._thread:
            self._thread.join(timeout=5)
        
        bot_logger.info("Bot stopped")
        return True
    
    def pause(self):
        """Pause bot (stop trading but keep running)"""
        self.is_paused = True
        bot_logger.warning("⏸️ Bot paused")
    
    def resume(self):
        """Resume bot from pause"""
        self.is_paused = False
        bot_logger.info("▶️ Bot resumed")
    
    def emergency_stop(self):
        """Emergency stop - close all positions and stop bot"""
        bot_logger.warning("🚨 EMERGENCY STOP ACTIVATED")
        
        try:
            # Close any open position
            if self.current_position:
                self._close_position("EMERGENCY")
            
            # Stop the bot
            self.stop()
            bot_logger.info("Emergency stop completed")
            
        except Exception as e:
            bot_logger.error(f"Error during emergency stop: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current bot status for UI"""
        is_paper = config.get("PAPER_MODE")
        
        return {
            "is_running": self.is_running,
            "is_paused": self.is_paused,
            "balance": self.virtual_balance if is_paper else self.current_balance,
            "current_price": self.current_price,
            "position": self.virtual_position if is_paper else self.current_position,
            "daily_loss": self.daily_loss,
            "max_daily_loss": config.get("MAX_DAILY_LOSS"),
            "side": config.get("SIDE"),
            "entry_price": config.get("ENTRY_PRICE"),
            "exit_price": config.get("EXIT_PRICE"),
            "stop_loss_price": config.get("STOP_LOSS_PRICE"),
            "market_id": config.get("MARKET_ID"),
            "paper_mode": is_paper,
        }
    
    def _reset_daily_loss_if_needed(self):
        """Reset daily loss counter if it's a new day"""
        today = datetime.now().date()
        if today > self.last_reset_date:
            bot_logger.info(f"New day - resetting daily loss (was: ${self.daily_loss:.4f})")
            self.daily_loss = 0.0
            self.last_reset_date = today
    
    def _check_daily_loss_limit(self) -> bool:
        """Check if daily loss limit has been reached"""
        max_loss = config.get("MAX_DAILY_LOSS")
        if self.daily_loss >= max_loss:
            bot_logger.error(f"🛑 Daily loss limit reached: ${self.daily_loss:.4f} / ${max_loss:.4f}")
            self.pause()
            return True
        return False
    
    def _get_token_id(self) -> str:
        """Get the token ID for the configured side"""
        return config.get("MARKET_ID")
    
    def _trading_loop(self):
        """Main trading loop"""
        bot_logger.info("Trading loop started")
        
        while not self._stop_event.is_set():
            try:
                # Check if paused
                if self.is_paused:
                    time.sleep(config.POLL_INTERVAL)
                    continue
                
                # Reset daily loss if new day
                self._reset_daily_loss_if_needed()
                
                # Check daily loss limit
                if self._check_daily_loss_limit():
                    time.sleep(config.POLL_INTERVAL)
                    continue
                
                # Update balance
                self.current_balance = self.client.get_balance()
                
                # Get token ID for our side
                token_id = self._get_token_id()
                
                # Check liquidity
                if not self.client.check_liquidity(token_id, config.MIN_LIQUIDITY):
                    bot_logger.warning("Insufficient liquidity, waiting...")
                    time.sleep(config.POLL_INTERVAL)
                    continue
                
                # Get current market price
                self.current_price = self.client.get_market_price(token_id, "BUY")
                
                if self.current_price is None:
                    bot_logger.warning("Could not get market price")
                    time.sleep(config.POLL_INTERVAL)
                    continue
                
                # Buffer price for chart
                self.price_history.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "price": self.current_price
                })
                
                # Execute trading strategy
                self._execute_strategy(token_id)
                
                # Wait before next iteration
                time.sleep(config.POLL_INTERVAL)
                
            except Exception as e:
                bot_logger.error(f"Error in trading loop: {e}")
                self.pause()
                time.sleep(config.POLL_INTERVAL)
        
        bot_logger.info("Trading loop ended")
    
    def _execute_strategy(self, token_id: str):
        """Execute mean reversion strategy"""
        entry_price = config.get("ENTRY_PRICE")
        exit_price = config.get("EXIT_PRICE")
        stop_loss_price = config.get("STOP_LOSS_PRICE")
        max_bet = config.get("MAX_BET")
        
        is_paper = config.get("PAPER_MODE")
        position = self.virtual_position if is_paper else self.current_position
        
        # If we have no position
        if not position:
            # Check if price is at or below entry price (BUY signal)
            if self.current_price <= entry_price:
                bot_logger.info(f"📈 Entry signal: price ${self.current_price:.4f} <= entry ${entry_price:.4f}")
                self._open_position(token_id, max_bet)
        
        # If we have an open position
        else:
            # Check for exit (take profit)
            if self.current_price >= exit_price:
                bot_logger.info(f"💰 Exit signal: price ${self.current_price:.4f} >= exit ${exit_price:.4f}")
                self._close_position("TAKE_PROFIT")
            
            # Check for stop loss
            elif self.current_price <= stop_loss_price:
                bot_logger.warning(f"📉 Stop loss triggered: price ${self.current_price:.4f} <= stop ${stop_loss_price:.4f}")
                self._close_position("STOP_LOSS")
    
    def _open_position(self, token_id: str, amount: float):
        """Open a new position"""
        if config.get("PAPER_MODE"):
            # Simulation
            shares = amount / self.current_price
            self.virtual_position = {
                "order_id": f"sim_{int(datetime.now().timestamp())}",
                "entry_price": self.current_price,
                "shares": shares,
                "amount": amount,
                "side": config.get("SIDE"),
                "opened_at": datetime.now().isoformat()
            }
            self.virtual_balance -= amount
            bot_logger.info(f"🧪 [PAPER] Position opened: {shares:.4f} shares @ ${self.current_price:.4f}")
            return

        try:
            # Calculate shares to buy (amount / price)
            shares = amount / self.current_price
            
            # Place buy order
            order_id = self.client.place_order(
                token_id=token_id,
                side="BUY",
                price=self.current_price,
                size=shares
            )
            
            if order_id:
                self.current_position = {
                    "order_id": order_id,
                    "entry_price": self.current_price,
                    "shares": shares,
                    "amount": amount,
                    "side": config.get("SIDE"),
                    "opened_at": datetime.now().isoformat()
                }
                bot_logger.info(f"✅ Position opened: {shares:.4f} shares @ ${self.current_price:.4f}")
            
        except Exception as e:
            bot_logger.error(f"Failed to open position: {e}")
    
    def _close_position(self, reason: str):
        """Close current position"""
        if config.get("PAPER_MODE"):
            if not self.virtual_position: return
            
            # Simulation
            entry_price = self.virtual_position["entry_price"]
            pnl = (self.current_price - entry_price) * self.virtual_position["shares"]
            
            amount_returned = self.virtual_position["amount"] + pnl
            self.virtual_balance += amount_returned
            
            bot_logger.info(
                f"🧪 [PAPER] Position closed ({reason}): "
                f"P&L ${pnl:+.4f} | Entry ${entry_price:.4f} → Exit ${self.current_price:.4f}"
            )
            
            self.trade_history.append({
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "side": self.virtual_position["side"],
                "entry": entry_price,
                "exit": self.current_price,
                "pnl": pnl,
                "reason": reason + " (PAPER)"
            })
            
            self.virtual_position = None
            return

        if not self.current_position:
            return
        
        try:
            # Get token ID
            token_id = self._get_token_id()
            
            # Place sell order
            order_id = self.client.place_order(
                token_id=token_id,
                side="SELL",
                price=self.current_price,
                size=self.current_position["shares"]
            )
            
            if order_id:
                # Calculate P&L
                entry_price = self.current_position["entry_price"]
                pnl = (self.current_price - entry_price) * self.current_position["shares"]
                
                # Update daily loss if negative
                if pnl < 0:
                    self.daily_loss += abs(pnl)
                
                bot_logger.info(
                    f"✅ Position closed ({reason}): "
                    f"P&L ${pnl:+.4f} | Entry ${entry_price:.4f} → Exit ${self.current_price:.4f}"
                )
                
                # Add to history
                self.trade_history.append({
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "side": self.current_position["side"],
                    "entry": entry_price,
                    "exit": self.current_price,
                    "pnl": pnl,
                    "reason": reason
                })
                
                # Clear position
                self.current_position = None
            
        except Exception as e:
            bot_logger.error(f"Failed to close position: {e}")


# Global bot instance
trading_bot = TradingBot()
