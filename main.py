import asyncio
import logging
import sys
import argparse
from src.bot import ArbitrageBot

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('arbitrage_bot.log', encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)

async def main():
    parser = argparse.ArgumentParser(description='DEX Arbitrage Bot')
    parser.add_argument('--network', default='mainnet', 
                       choices=['mainnet', 'arbitrum', 'polygon'],
                       help='Blockchain network to use')
    parser.add_argument('--duration', type=int, default=60,
                       help='How long to run the bot in seconds')
    parser.add_argument('--interval', type=int, default=3,
                       help='Scan interval in seconds')
    
    args = parser.parse_args()
    
    logger.info(f"Starting Arbitrage Bot on {args.network}")
    logger.info(f"Will run for {args.duration} seconds with {args.interval}s intervals")
    
    bot = ArbitrageBot(
        network=args.network,
        scan_interval=args.interval
    )
    
    try:
        await bot.start(duration=args.duration)
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot crashed: {e}")
    finally:
        bot.stop()

if __name__ == "__main__":
    asyncio.run(main())