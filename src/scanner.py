import asyncio
from typing import List, Dict
import logging
from config import settings

logger = logging.getLogger(__name__)

class MultiPairScanner:
    def __init__(self, arbitrage_detector):
        self.detector = arbitrage_detector
        self.popular_pairs = self._load_token_pairs()
    
    def _load_token_pairs(self) -> List[tuple]:
        """Load token pairs available on all 4 DEXes (no stable-stable)"""
        tokens = settings.TOKENS
        return [
            # Format: (token_in, token_out, amount_in, token_in_symbol, token_out_symbol)
            
            # High liquidity ETH pairs
            (tokens['WETH'], tokens['WBTC'], 1 * 10**18, 'WETH', 'WBTC'),      # 1 WETH
            (tokens['WETH'], tokens['LINK'], 1 * 10**18, 'WETH', 'LINK'),      # 1 WETH  
            (tokens['WETH'], tokens['UNI'], 1 * 10**18, 'WETH', 'UNI'),        # 1 WETH
            (tokens['WETH'], tokens['AAVE'], 1 * 10**18, 'WETH', 'AAVE'),      # 1 WETH
            (tokens['WETH'], tokens['CRV'], 1 * 10**18, 'WETH', 'CRV'),        # 1 WETH
            
            # Large cap token cross-pairs
            (tokens['WBTC'], tokens['LINK'], 0.01 * 10**8, 'WBTC', 'LINK'),     # 0.01 WBTC
            (tokens['UNI'], tokens['AAVE'], 10 * 10**18, 'UNI', 'AAVE'),      # 10 UNI
            (tokens['LINK'], tokens['UNI'], 10 * 10**18, 'LINK', 'UNI'),      # 10 LINK
            
            # DeFi bluechip pairs
            (tokens['AAVE'], tokens['CRV'], 1 * 10**18, 'AAVE', 'CRV'),       # 1 AAVE
        ]
    
    async def scan_all_pairs(self) -> List[Dict]:
        """Scan all popular pairs for arbitrage opportunities"""
        tasks = []
        for token_in, token_out, amount_in, symbol_in, symbol_out in self.popular_pairs:
            task = self.detector.scan_token_pair(token_in, token_out, amount_in)
            task_info = {
                'task': task,
                'pair': f"{symbol_in}/{symbol_out}",
                'amount_in': amount_in
            }
            tasks.append(task_info)
        
        # Execute all scans concurrently
        results = []
        for task_info in tasks:
            try:
                result = await task_info['task']
                if result:
                    result['pair'] = task_info['pair']
                    result['amount_in'] = task_info['amount_in']
                    results.append(result)
            except Exception as e:
                logger.error(f"Error scanning pair {task_info['pair']}: {e}")
        
        if results:
            logger.info(f"Found {len(results)} arbitrage opportunities")
        
        return results