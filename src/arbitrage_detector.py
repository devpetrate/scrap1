from typing import Dict
import time
import logging
from config import settings

logger = logging.getLogger(__name__)

class ArbitrageDetector:
    def __init__(self, price_fetcher, min_profit_threshold: float = None):
        self.price_fetcher = price_fetcher
        self.min_profit_threshold = min_profit_threshold or settings.MIN_PROFIT_THRESHOLD
        
    def calculate_arbitrage_opportunity(self, prices: Dict[str, int], pair: str = "") -> Dict:
        """Calculate arbitrage opportunities between DEXes with enhanced validation"""
        # Filter out zero prices and create a clean dict
        valid_prices = {dex: price for dex, price in prices.items() if price > 0}
        
        if len(valid_prices) < 2:
            return None
            
        # Find best buy (lowest price) and best sell (highest price)
        best_buy_dex = min(valid_prices.items(), key=lambda x: x[1])
        best_sell_dex = max(valid_prices.items(), key=lambda x: x[1])
        
        buy_price = best_buy_dex[1]
        sell_price = best_sell_dex[1]
        
        # 🚨 NEW: Check for suspiciously small prices (decimal errors)
        if buy_price < 1000:  # Catch decimal calculation errors
            logger.warning(f"Rejecting suspicious buy price: {buy_price} for {pair}")
            return None
            
        # Calculate profit percentage
        profit_percentage = ((sell_price - buy_price) / buy_price) * 100
        
        # 🚨 NEW: Check price ratio (max 5% difference for realistic arbitrage)
        price_ratio = sell_price / buy_price
        if price_ratio > 1.05:  # More than 5% difference is unrealistic
            logger.warning(f"Rejecting unrealistic price ratio: {price_ratio:.2f} for {pair}")
            return None
        
        # 🚨 CRITICAL FIX: Add realistic profit validation
        # Reject impossible profits over 10% (real arbitrage is usually 0.1%-5%)
        if profit_percentage > 10.0:
            logger.warning(f"Rejecting unrealistic profit: {profit_percentage:.2f}% for {pair}")
            return None
        
        if profit_percentage >= self.min_profit_threshold:
            return {
                'buy_dex': best_buy_dex[0],
                'sell_dex': best_sell_dex[0],
                'buy_price': buy_price,
                'sell_price': sell_price,
                'profit_percentage': round(profit_percentage, 4),
                'timestamp': time.time()
            }
        
        return None
    
    async def scan_token_pair(self, token_in: str, token_out: str, amount_in: int) -> Dict:
        """Scan a specific token pair for arbitrage opportunities"""
        prices = await self.price_fetcher.get_prices_all_dexes(token_in, token_out, amount_in)
        opportunity = self.calculate_arbitrage_opportunity(prices)
        
        if opportunity:
            logger.info(f"Arbitrage found: {opportunity['profit_percentage']:.2f}%")
            logger.info(f"Buy on {opportunity['buy_dex']}, Sell on {opportunity['sell_dex']}")
        
        return opportunity