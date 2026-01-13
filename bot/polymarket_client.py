"""
Polymarket API client wrapper.
Simple interface for price checking, balance, and order placement.
"""
import time
from typing import Optional, Dict, Any
from py_clob_client.client import ClobClient
from py_clob_client.clob_types import OrderArgs, OrderType
from .logger import bot_logger


class PolymarketClient:
    """Wrapper for Polymarket CLOB client"""
    
    def __init__(self, private_key: str, mode: str = "prod"):
        """
        Initialize Polymarket client
        
        Args:
            private_key: Ethereum private key
            mode: "prod" or "test" (amoy testnet)
        """
        try:
            # Initialize the CLOB client
            host = "https://clob.polymarket.com" if mode == "prod" else "https://clob-amoy.polymarket.com"
            chain_id = 137 if mode == "prod" else 80002  # Polygon mainnet or Amoy testnet
            
            self.client = ClobClient(
                host=host,
                key=private_key,
                chain_id=chain_id
            )
            
            bot_logger.info(f"Polymarket client initialized in {mode} mode")
            
        except Exception as e:
            bot_logger.error(f"Failed to initialize Polymarket client: {e}")
            raise
    
    def get_market_price(self, token_id: str, side: str = "BUY") -> Optional[float]:
        """
        Get current market price for a token
        
        Args:
            token_id: Token ID to check price for
            side: "BUY" or "SELL"
            
        Returns:
            Current price or None if error
        """
        try:
            # Get order book
            book = self.client.get_order_book(token_id)
            
            if side == "BUY":
                # Best ask price (what we'd pay to buy)
                if book.get("asks") and len(book["asks"]) > 0:
                    return float(book["asks"][0]["price"])
            else:
                # Best bid price (what we'd get if selling)
                if book.get("bids") and len(book["bids"]) > 0:
                    return float(book["bids"][0]["price"])
            
            return None
            
        except Exception as e:
            bot_logger.error(f"Error getting market price: {e}")
            return None
    
    def get_balance(self) -> Optional[float]:
        """Get USDC balance"""
        try:
            balance_info = self.client.get_balance_allowance()
            if balance_info and "balance" in balance_info:
                return float(balance_info["balance"])
            return None
        except Exception as e:
            bot_logger.error(f"Error getting balance: {e}")
            return None
    
    def get_positions(self, market_id: str) -> list:
        """Get open positions for a market"""
        try:
            positions = self.client.get_positions()
            # Filter by market
            return [p for p in positions if p.get("market") == market_id]
        except Exception as e:
            bot_logger.error(f"Error getting positions: {e}")
            return []
    
    def check_liquidity(self, token_id: str, min_liquidity: float = 10.0) -> bool:
        """
        Check if market has sufficient liquidity
        
        Args:
            token_id: Token ID to check
            min_liquidity: Minimum required liquidity in USD
            
        Returns:
            True if liquidity is sufficient
        """
        try:
            book = self.client.get_order_book(token_id)
            
            # Calculate total liquidity on both sides
            total_bid_liquidity = sum(float(bid["size"]) * float(bid["price"]) 
                                     for bid in book.get("bids", []))
            total_ask_liquidity = sum(float(ask["size"]) * float(ask["price"]) 
                                     for ask in book.get("asks", []))
            
            total_liquidity = total_bid_liquidity + total_ask_liquidity
            
            if total_liquidity < min_liquidity:
                bot_logger.warning(f"Low liquidity: ${total_liquidity:.2f} (min: ${min_liquidity:.2f})")
                return False
            
            return True
            
        except Exception as e:
            bot_logger.error(f"Error checking liquidity: {e}")
            return False
    
    def place_order(self, token_id: str, side: str, price: float, size: float) -> Optional[str]:
        """
        Place a limit order
        
        Args:
            token_id: Token ID to trade
            side: "BUY" or "SELL"
            price: Limit price
            size: Order size in shares
            
        Returns:
            Order ID if successful, None otherwise
        """
        try:
            order_args = OrderArgs(
                token_id=token_id,
                price=price,
                size=size,
                side=side,
                order_type=OrderType.GTC  # Good Till Cancelled
            )
            
            response = self.client.create_order(order_args)
            
            if response and "orderID" in response:
                order_id = response["orderID"]
                bot_logger.trade(side, price, size, token_id)
                return order_id
            
            bot_logger.error(f"Order placement failed: {response}")
            return None
            
        except Exception as e:
            bot_logger.error(f"Error placing order: {e}")
            return None
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an open order"""
        try:
            self.client.cancel(order_id)
            bot_logger.info(f"Cancelled order {order_id}")
            return True
        except Exception as e:
            bot_logger.error(f"Error cancelling order: {e}")
            return False
    
    def get_market_info(self, market_id: str) -> Optional[Dict[str, Any]]:
        """Get market information including close time"""
        try:
            # This would need to query Polymarket's info API
            # For now, we'll return a placeholder
            # You may need to implement this based on Polymarket's data API
            return {"market_id": market_id, "status": "ACTIVE"}
        except Exception as e:
            bot_logger.error(f"Error getting market info: {e}")
            return None
