import asyncio
from typing import Dict
from web3 import Web3
import logging
from config import settings

logger = logging.getLogger(__name__)

# Uniswap V2 Router ABI (for Uniswap, Sushiswap, Pancakeswap)
UNISWAP_V2_ROUTER_ABI = [
    {
        "name": "getAmountsOut",
        "type": "function",
        "inputs": [
            {"name": "amountIn", "type": "uint256"},
            {"name": "path", "type": "address[]"}
        ],
        "outputs": [
            {"name": "amounts", "type": "uint256[]"}
        ]
    }
]

# Curve Registry ABI
CURVE_REGISTRY_ABI = [
    {
        "name": "get_best_rate",
        "type": "function",
        "inputs": [
            {"name": "_from", "type": "address"},
            {"name": "_to", "type": "address"},
            {"name": "_amount", "type": "uint256"}
        ],
        "outputs": [
            {"name": "", "type": "address"},
            {"name": "", "type": "uint256"}
        ]
    }
]

class PriceFetcher:
    def __init__(self, web3_provider):
        self.web3 = web3_provider
        self.dex_routers = settings.DEX_ROUTERS
        
    async def get_uniswap_v2_price(self, router_address: str, token_in: str, token_out: str, amount_in: int) -> int:
        """Get price from Uniswap V2 compatible DEX"""
        try:
            router_contract = self.web3.get_contract(router_address, UNISWAP_V2_ROUTER_ABI)
            
            path = [Web3.to_checksum_address(token_in), Web3.to_checksum_address(token_out)]
            
            loop = asyncio.get_event_loop()
            amounts = await loop.run_in_executor(
                None, 
                lambda: router_contract.functions.getAmountsOut(amount_in, path).call()
            )
            
            return amounts[-1]
        except Exception as e:
            logger.debug(f"V2 price error for {router_address}: {e}")
            return 0
    
    async def get_curve_price(self, token_in: str, token_out: str, amount_in: int) -> int:
        """Get price from Curve Finance"""
        try:
            curve_registry = self.web3.get_contract(self.dex_routers['curve'], CURVE_REGISTRY_ABI)
            
            loop = asyncio.get_event_loop()
            # Curve's get_best_rate returns (pool_address, amount_out)
            pool, amount_out = await loop.run_in_executor(
                None,
                lambda: curve_registry.functions.get_best_rate(
                    Web3.to_checksum_address(token_in),
                    Web3.to_checksum_address(token_out),
                    amount_in
                ).call()
            )
            
            return amount_out if amount_out > 0 else 0
        except Exception as e:
            logger.debug(f"Curve price error: {e}")
            return 0
    
    async def get_price(self, dex: str, token_in: str, token_out: str, amount_in: int) -> int:
        """Get output amount for a trade on specific DEX"""
        try:
            if dex not in self.dex_routers:
                logger.warning(f"DEX {dex} not configured")
                return 0
            
            if dex in ['uniswap_v2', 'sushiswap', 'pancakeswap']:
                return await self.get_uniswap_v2_price(self.dex_routers[dex], token_in, token_out, amount_in)
            elif dex == 'curve':
                return await self.get_curve_price(token_in, token_out, amount_in)
            else:
                return 0
                
        except Exception as e:
            logger.error(f"Error getting price from {dex}: {e}")
            return 0
    
    async def get_prices_all_dexes(self, token_in: str, token_out: str, amount_in: int) -> Dict[str, int]:
        """Get prices from all 4 DEXes simultaneously"""
        tasks = {}
        for dex in self.dex_routers.keys():
            tasks[dex] = self.get_price(dex, token_in, token_out, amount_in)
        
        results = await asyncio.gather(*tasks.values(), return_exceptions=True)
        
        prices = {}
        for dex, result in zip(tasks.keys(), results):
            if isinstance(result, Exception):
                logger.debug(f"Error fetching from {dex}: {result}")
                prices[dex] = 0
            else:
                prices[dex] = result
                
            # 🚨 ADD THIS DEBUG BLOCK
        valid_prices = {k: v for k, v in prices.items() if v > 0}
        if len(valid_prices) >= 2:
            logger.info(f"🔍 PRICE DEBUG for {token_in[:6]}->{token_out[:6]}:")
            for dex, price in valid_prices.items():
            # Convert to human readable (assuming 18 decimals)
                human_readable = price / 10**18
                logger.info(f"   {dex}: {price} (→ {human_readable:.6f} tokens)")
        
        return prices