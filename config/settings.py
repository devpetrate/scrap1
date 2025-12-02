import os
from dotenv import load_dotenv

load_dotenv()

# RPC Configuration
RPC_URLS = {
    'mainnet': os.getenv('MAINNET_RPC_URL', 'https://mainnet.infura.io/v3/YOUR_INFURA_KEY'),
    'arbitrum': os.getenv('ARBITRUM_RPC_URL', 'https://arbitrum-mainnet.infura.io/v3/YOUR_INFURA_KEY'),
    'polygon': os.getenv('POLYGON_RPC_URL', 'https://polygon-mainnet.infura.io/v3/YOUR_INFURA_KEY')
}

# DEX Configuration - 4 Exchanges
DEX_ROUTERS = {
    'uniswap_v2': '0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D',
    'sushiswap': '0xd9e1cE17f2641f24aE83637ab66a2cca9C378B9F'
    # 'pancakeswap': '0xEfF92A263d31888d860bD50809A8D171709b7b1c',  # Ethereum mainnet router
    # 'curve': '0x81C46fECa27B31F3E2B818a1bB2Fac2A5fC83A9'  # Curve Registry
}

# Bot Settings - Optimized for 4 DEXes
SCAN_INTERVAL = 30  # seconds (increased to manage RPC costs)
MIN_PROFIT_THRESHOLD = 0.3  # 0.3% minimum profit (lower for more opportunities)
MAX_GAS_PRICE = 100  # gwei

# Token Addresses - Available on all 4 DEXes, no stable-stable pairs
TOKENS = {
    'WETH': '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2',
    'WBTC': '0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599',
    'LINK': '0x514910771AF9Ca656af840dff83E8264EcF986CA',
    'UNI': '0x1f9840a85d5aF5bf1D1762F925BDADdC4201F984',
    'AAVE': '0x7Fc66500c84A76Ad7e9c93437bFc5Ac33E2DDaE9',
    'CRV': '0xD533a949740bb3306d119CC777fa900bA034cd52'
}