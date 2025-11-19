# Delta Exchange Trading Bot - SMA Crossover with RSI Strategy

A fully configurable automated trading bot for Delta Exchange India that implements a Simple Moving Average (SMA) crossover strategy with RSI confirmation. All parameters including SMA periods, RSI thresholds, timeframes, take-profit/stop-loss levels, and more are configurable through a YAML file.

## 🎯 Features

- **Configurable SMA Crossover Strategy**: Default 9,21 SMA but can be changed to any periods (9,30, 20,50, etc.)
- **RSI Confirmation**: Optional RSI filter with configurable period and thresholds
- **N-Candle Confirmation**: Wait for N candles after crossover to confirm the signal
- **Bracket Orders**: Automatic take-profit and stop-loss with every trade
- **Multiple Timeframes**: Support for 1m, 5m, 15m, 30m, 1h, 2h, 4h, 1d candles
- **FastAPI Integration**: REST API for controlling bot and monitoring positions
- **Risk Management**: Configurable position sizing, daily loss limits, max open positions
- **Comprehensive Logging**: Colored console output and file logging with rotation
- **Real-time Monitoring**: Track positions, orders, balance, and P&L

## 📋 Requirements

- Python 3.8+
- Delta Exchange India API credentials
- Required Python packages (see requirements.txt)

## 🚀 Installation

1. **Clone the repository**:
   ```bash
   cd /Users/rahulkumar/Documents/GitHub/tradexsmapvt/1smarsitradingstrategy
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API credentials**:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your Delta Exchange credentials:
   ```
   DELTA_API_KEY=your_api_key_here
   DELTA_API_SECRET=your_api_secret_here
   ```

4. **Create data and logs directories**:
   ```bash
   mkdir -p data logs
   ```

## ⚙️ Configuration

All bot parameters are configured in `config.yaml`. Here are the key settings:

### Strategy Configuration

```yaml
strategy:
  sma:
    short_period: 9      # Short SMA period (change to 9, 20, 50, etc.)
    long_period: 21      # Long SMA period (change to 21, 30, 200, etc.)
  
  rsi:
    enabled: true
    period: 14           # RSI calculation period
    overbought: 70       # RSI overbought threshold
    oversold: 30         # RSI oversold threshold
  
  confirmation_candles: 1  # Wait N candles after crossover
```

**Example: Change to 9,30 SMA**:
```yaml
strategy:
  sma:
    short_period: 9
    long_period: 30
```

### Trading Configuration

```yaml
trading:
  symbol: "BTCUSD"           # Trading pair
  timeframe: "5m"            # Candle timeframe: 1m, 5m, 15m, 30m, 1h, 2h, 4h, 1d
  product_id: 27             # Delta Exchange product ID for BTCUSD
```

### Risk Management

```yaml
risk:
  take_profit_percent: 2.0   # Take profit at 2% gain
  stop_loss_percent: 4.0     # Stop loss at 4% loss
  
  position_sizing:
    method: "percentage"     # "fixed" or "percentage"
    percentage_of_balance: 10.0  # Use 10% of balance per trade
    fixed_size: 1.0          # Fixed contract size (if method is "fixed")
  
  max_open_positions: 1      # Maximum concurrent positions
  daily_loss_limit_percent: 10.0  # Stop trading if daily loss exceeds 10%
```

### Bot Settings

```yaml
bot:
  auto_start: true           # Start trading immediately on launch
  loop_interval: 60          # Check for signals every 60 seconds
```

## 🎮 Usage

### Running the Bot

**1. Trading Bot Only** (recommended for production):
```bash
python main.py --mode bot
```

**2. FastAPI Server Only** (for monitoring and manual control):
```bash
python main.py --mode api
```

**3. Both Bot and API** (default):
```bash
python main.py
# or
python main.py --mode both
```

### Using a Custom Config File
```bash
python main.py --config my_custom_config.yaml
```

## 🌐 API Endpoints

When running with API mode, the following endpoints are available at `http://localhost:8000`:

### Bot Control

- **POST** `/bot/start` - Start the trading bot
  ```bash
  curl -X POST http://localhost:8000/bot/start
  ```

- **POST** `/bot/stop` - Stop the trading bot
  ```bash
  curl -X POST http://localhost:8000/bot/stop
  ```

- **GET** `/bot/status` - Get bot status
  ```bash
  curl http://localhost:8000/bot/status
  ```

### Configuration Updates

- **PUT** `/bot/strategy` - Update strategy parameters
  ```bash
  curl -X PUT http://localhost:8000/bot/strategy \
    -H "Content-Type: application/json" \
    -d '{"short_sma_period": 9, "long_sma_period": 30, "rsi_period": 14}'
  ```

- **PUT** `/bot/risk` - Update risk management parameters
  ```bash
  curl -X PUT http://localhost:8000/bot/risk \
    -H "Content-Type: application/json" \
    -d '{"take_profit_percent": 3.0, "stop_loss_percent": 5.0}'
  ```

### Market Data & Monitoring

- **GET** `/positions` - Get current positions
- **GET** `/orders` - Get recent orders
- **GET** `/balance` - Get wallet balance
- **GET** `/market/ticker` - Get current market ticker
- **GET** `/market/candles?limit=100` - Get historical candles

## 📊 Strategy Explanation

### SMA Crossover with RSI

1. **Golden Cross (Buy Signal)**:
   - Short SMA (default 9) crosses **above** long SMA (default 21)
   - Wait for N confirmation candles (default 1)
   - Optional: RSI must be below overbought threshold (default 70)
   - Place buy order with bracket (TP at +2%, SL at -4%)

2. **Death Cross (Sell Signal)**:
   - Short SMA crosses **below** long SMA
   - Wait for N confirmation candles
   - Optional: RSI must be above oversold threshold (default 30)
   - Place sell order with bracket (TP at -2%, SL at +4%)

### How to Customize

**Example 1: Change to 9,30 SMA with stricter RSI**
```yaml
strategy:
  sma:
    short_period: 9
    long_period: 30
  rsi:
    enabled: true
    period: 14
    overbought: 65  # More conservative
    oversold: 35    # More conservative
```

**Example 2: 20,50 SMA with 5-minute candles**
```yaml
trading:
  timeframe: "5m"

strategy:
  sma:
    short_period: 20
    long_period: 50
  confirmation_candles: 2  # Wait 2 candles (10 minutes)
```

**Example 3: Aggressive day trading on 1-hour charts**
```yaml
trading:
  timeframe: "1h"

strategy:
  sma:
    short_period: 5
    long_period: 10
  confirmation_candles: 1

risk:
  take_profit_percent: 1.5
  stop_loss_percent: 3.0
  position_sizing:
    percentage_of_balance: 20.0
```

## 🛡️ Risk Management

The bot includes several risk management features:

1. **Position Sizing**: Use fixed size or percentage of balance
2. **Bracket Orders**: Every order includes TP and SL levels
3. **Daily Loss Limit**: Stop trading if daily loss exceeds threshold
4. **Max Positions**: Limit concurrent open positions
5. **Cooldown Period**: Configurable time between signals to avoid overtrading

## 📁 Project Structure

```
.
├── main.py                   # Entry point
├── config.yaml               # Main configuration file
├── requirements.txt          # Python dependencies
├── .env                      # API credentials (not in git)
├── api/
│   ├── __init__.py
│   ├── delta_client.py      # Delta Exchange API client
│   └── fastapi_app.py       # FastAPI REST API server
├── bot/
│   ├── __init__.py
│   └── trading_bot.py       # Main trading bot orchestrator
├── strategy/
│   ├── __init__.py
│   ├── indicators.py        # Technical indicators (SMA, RSI)
│   └── trading_strategy.py  # Trading signal generation
├── risk/
│   ├── __init__.py
│   └── risk_manager.py      # Risk management and position sizing
├── utils/
│   ├── __init__.py
│   └── config_loader.py     # Configuration loader with validation
├── data/                     # Database files (created at runtime)
└── logs/                     # Log files (created at runtime)
```

## 🔧 Troubleshooting

### Import Errors
If you see import errors for `requests`, `fastapi`, etc., make sure you installed dependencies:
```bash
pip install -r requirements.txt
```

### API Authentication Errors
- Verify your API key and secret in `.env`
- Check that your Delta Exchange account has API access enabled
- Ensure your IP is whitelisted (if required by Delta Exchange)

### No Signals Generated
- Check that sufficient historical data is available (bot needs at least `long_period` candles)
- Verify timeframe setting matches available data on Delta Exchange
- Review logs in `logs/trading_bot.log` for details
- Consider adjusting `confirmation_candles` or RSI thresholds

### Bot Not Trading
- Check `bot.auto_start` is `true` in config.yaml
- Verify risk limits haven't been exceeded (daily loss limit, max positions)
- Check wallet balance is sufficient for minimum order size

## 📈 Monitoring

View logs in real-time:
```bash
tail -f logs/trading_bot.log
```

Or use the API endpoints to check status programmatically.

## ⚠️ Disclaimer

This bot is for educational purposes. Trading cryptocurrencies carries significant risk. Always:
- Test thoroughly with small amounts first
- Understand the strategy before deploying
- Monitor your bot regularly
- Never invest more than you can afford to lose

## 📝 License

See LICENSE file for details.

## 🤝 Contributing

Contributions welcome! Please open an issue or pull request.

## 📞 Support

For issues or questions, please open a GitHub issue.
