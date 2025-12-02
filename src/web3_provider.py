from web3 import Web3
import logging
from config import settings

logger = logging.getLogger(__name__)

class Web3Provider:
    def __init__(self, network: str = 'mainnet'):
        self.network = network
        self.rpc_url = settings.RPC_URLS.get(network)
        if not self.rpc_url:
            raise ValueError(f"RPC URL not configured for network: {network}")
        
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        if not self.w3.is_connected():
            raise Exception(f"Failed to connect to {network} node")
        
        logger.info(f"Connected to {network} at block {self.w3.eth.block_number}")
        
    def get_contract(self, address: str, abi: list):
        return self.w3.eth.contract(address=Web3.to_checksum_address(address), abi=abi)
    
    def get_gas_price(self) -> int:
        """Get current gas price in wei"""
        return self.w3.eth.gas_price