"""
Delta Exchange Trading Bot - Main Entry Point

This is the main entry point for running the trading bot.
You can run either:
1. Trading Bot only: python main.py --mode bot
2. FastAPI Server only: python main.py --mode api
3. Both (default): python main.py
"""

import argparse
import logging
import sys
import threading
import uvicorn
from bot.trading_bot import TradingBot, setup_logging
from utils import ConfigLoader


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Delta Exchange Trading Bot')
    parser.add_argument(
        '--mode',
        choices=['bot', 'api', 'both'],
        default='both',
        help='Run mode: bot (trading only), api (FastAPI only), both (default)'
    )
    parser.add_argument(
        '--config',
        default='config.yaml',
        help='Path to configuration file'
    )
    
    args = parser.parse_args()
    
    # Load configuration
    config_loader = ConfigLoader(args.config)
    config = config_loader.config
    
    # Setup logging
    setup_logging(config)
    logger = logging.getLogger(__name__)
    
    logger.info("="*70)
    logger.info("DELTA EXCHANGE TRADING BOT - SMA CROSSOVER WITH RSI")
    logger.info("="*70)
    logger.info(f"Mode: {args.mode.upper()}")
    logger.info(f"Symbol: {config['trading']['symbol']}")
    logger.info(f"Timeframe: {config['trading']['timeframe']}")
    logger.info(f"Strategy: SMA({config['strategy']['sma']['short_period']},{config['strategy']['sma']['long_period']}) + RSI({config['strategy']['rsi']['period']})")
    logger.info("="*70)
    
    try:
        if args.mode == 'bot':
            # Run trading bot only
            bot = TradingBot(args.config)
            bot.start()
        
        elif args.mode == 'api':
            # Run FastAPI server only
            logger.info(f"Starting FastAPI server on {config['api']['host']}:{config['api']['port']}")
            from api.fastapi_app import app
            uvicorn.run(
                app,
                host=config['api']['host'],
                port=config['api']['port'],
                log_level="info"
            )
        
        elif args.mode == 'both':
            # Run both bot and API server
            bot = TradingBot(args.config)
            
            # Start bot in background thread if auto_start is enabled
            if config['bot']['auto_start']:
                bot_thread = threading.Thread(target=bot.start, daemon=True)
                bot_thread.start()
                logger.info("Trading bot started in background")
            else:
                logger.info("Trading bot initialized but not started (use /bot/start API endpoint)")
            
            # Run FastAPI server in main thread
            logger.info(f"Starting FastAPI server on {config['api']['host']}:{config['api']['port']}")
            from api.fastapi_app import app
            uvicorn.run(
                app,
                host=config['api']['host'],
                port=config['api']['port'],
                log_level="info"
            )
    
    except KeyboardInterrupt:
        logger.info("\nShutdown requested by user")
        sys.exit(0)
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
