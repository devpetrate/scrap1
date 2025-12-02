import asyncio
import time
import logging
from typing import List, Dict
from src.web3_provider import Web3Provider
from src.price_fetcher import PriceFetcher
from src.arbitrage_detector import ArbitrageDetector
from src.scanner import MultiPairScanner
from config import settings

logger = logging.getLogger(__name__)

class ArbitrageBot:
    def __init__(self, network: str = 'mainnet', scan_interval: int = None):
        self.network = network
        self.scan_interval = scan_interval or settings.SCAN_INTERVAL
        self.is_running = False
        
        # Initialize components
        self.web3_provider = Web3Provider(network)
        self.price_fetcher = PriceFetcher(self.web3_provider)
        self.arbitrage_detector = ArbitrageDetector(self.price_fetcher)
        self.scanner = MultiPairScanner(self.arbitrage_detector)
        
        self.opportunities_found = 0
        
    async def start(self, duration: int = None):
        """Start the arbitrage bot"""
        self.is_running = True
        logger.info(f"Arbitrage bot started on {self.network}")
        logger.info(f"Scanning {len(self.scanner.popular_pairs)} token pairs every {self.scan_interval}s")
        
        start_time = time.time()
        
        try:
            while self.is_running:
                try:
                    # Check if duration limit reached
                    if duration and (time.time() - start_time) > duration:
                        logger.info("Duration limit reached, stopping bot")
                        break
                    
                    opportunities = await self.scanner.scan_all_pairs()
                    
                    for opportunity in opportunities:
                        self.opportunities_found += 1
                        self._handle_opportunity(opportunity)
                    
                    await asyncio.sleep(self.scan_interval)
                    
                except Exception as e:
                    logger.error(f"Error in main loop: {e}")
                    await asyncio.sleep(self.scan_interval)
                    
        finally:
            self.stop()
    
    def _handle_opportunity(self, opportunity: Dict):
        """Handle detected arbitrage opportunity"""
        gas_price = self.web3_provider.get_gas_price()
        gas_price_gwei = gas_price / 10**9
        
        logger.info(f"ARBITRAGE OPPORTUNITY #{self.opportunities_found}")
        logger.info(f"   Pair: {opportunity['pair']}")
        logger.info(f"   Profit: {opportunity['profit_percentage']:.2f}%")
        logger.info(f"   Buy on: {opportunity['buy_dex']}")
        logger.info(f"   Sell on: {opportunity['sell_dex']}")
        logger.info(f"   Gas Price: {gas_price_gwei:.2f} Gwei")
        logger.info("-" * 50)
        
        # Example: Execute trade if profit is significant and gas is reasonable
        if (opportunity['profit_percentage'] > 1.0 and 
            gas_price_gwei < settings.MAX_GAS_PRICE):
            self._execute_arbitrage(opportunity)
    
    def _execute_arbitrage(self, opportunity: Dict):
        """Execute arbitrage trade (placeholder implementation)"""
        # WARNING: This is where you would implement actual trading
        # For safety, this is just a placeholder
        
        logger.info(f"WOULD EXECUTE: Buy on {opportunity['buy_dex']}, " 
                   f"Sell on {opportunity['sell_dex']} for {opportunity['profit_percentage']:.2f}% profit")
        
        # In production, you would:
        # 1. Check account balance
        # 2. Build transaction
        # 3. Estimate gas
        # 4. Submit transaction
        # 5. Monitor for confirmation
    
    def stop(self):
        """Stop the arbitrage bot"""
        self.is_running = False
        logger.info(f"Arbitrage bot stopped. Found {self.opportunities_found} opportunities total")