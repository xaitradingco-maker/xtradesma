"""
Technical Indicators Module
Calculates technical indicators for trading strategy

All indicators are fully configurable via parameters
"""

import logging
from typing import List, Tuple, Optional
import pandas as pd
import numpy as np


logger = logging.getLogger(__name__)


class TechnicalIndicators:
    """
    Calculate technical indicators for trading
    
    Supports:
    - Simple Moving Average (SMA) - fully configurable periods
    - Relative Strength Index (RSI) - configurable period and thresholds
    - Crossover detection
    """
    
    @staticmethod
    def sma(prices: List[float], period: int) -> List[float]:
        """
        Calculate Simple Moving Average
        
        Args:
            prices: List of prices
            period: SMA period (e.g., 9, 21, 30, 50, 200)
            
        Returns:
            List of SMA values
        """
        if len(prices) < period:
            logger.warning(f"Insufficient data for SMA({period}): got {len(prices)} prices")
            return []
        
        sma_values = []
        for i in range(period - 1, len(prices)):
            avg = sum(prices[i - period + 1:i + 1]) / period
            sma_values.append(avg)
        
        logger.debug(f"Calculated SMA({period}): {len(sma_values)} values")
        return sma_values
    
    @staticmethod
    def ema(prices: List[float], period: int) -> List[float]:
        """
        Calculate Exponential Moving Average
        
        Args:
            prices: List of prices
            period: EMA period
            
        Returns:
            List of EMA values
        """
        if len(prices) < period:
            logger.warning(f"Insufficient data for EMA({period}): got {len(prices)} prices")
            return []
        
        multiplier = 2 / (period + 1)
        ema_values = []
        
        # First EMA is SMA
        sma_first = sum(prices[:period]) / period
        ema_values.append(sma_first)
        
        # Calculate subsequent EMA values
        for i in range(period, len(prices)):
            ema = (prices[i] - ema_values[-1]) * multiplier + ema_values[-1]
            ema_values.append(ema)
        
        logger.debug(f"Calculated EMA({period}): {len(ema_values)} values")
        return ema_values
    
    @staticmethod
    def rsi(prices: List[float], period: int = 14) -> List[float]:
        """
        Calculate Relative Strength Index
        
        Args:
            prices: List of closing prices
            period: RSI period (default: 14)
            
        Returns:
            List of RSI values (0-100)
        """
        if len(prices) < period + 1:
            logger.warning(f"Insufficient data for RSI({period}): got {len(prices)} prices")
            return []
        
        # Calculate price changes
        deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
        
        # Separate gains and losses
        gains = [delta if delta > 0 else 0 for delta in deltas]
        losses = [-delta if delta < 0 else 0 for delta in deltas]
        
        rsi_values = []
        
        # Calculate first average gain and loss (SMA)
        avg_gain = sum(gains[:period]) / period
        avg_loss = sum(losses[:period]) / period
        
        # First RSI value
        if avg_loss == 0:
            rsi_values.append(100.0)
        else:
            rs = avg_gain / avg_loss
            rsi_values.append(100 - (100 / (1 + rs)))
        
        # Calculate subsequent RSI values using smoothed averages
        for i in range(period, len(deltas)):
            avg_gain = (avg_gain * (period - 1) + gains[i]) / period
            avg_loss = (avg_loss * (period - 1) + losses[i]) / period
            
            if avg_loss == 0:
                rsi_values.append(100.0)
            else:
                rs = avg_gain / avg_loss
                rsi_values.append(100 - (100 / (1 + rs)))
        
        logger.debug(f"Calculated RSI({period}): {len(rsi_values)} values, last={rsi_values[-1]:.2f}")
        return rsi_values
    
    @staticmethod
    def detect_crossover(
        short_ma: List[float], 
        long_ma: List[float],
        confirmation_candles: int = 1
    ) -> Tuple[bool, bool]:
        """
        Detect golden cross (bullish) and death cross (bearish) with confirmation
        
        Args:
            short_ma: Short-term moving average values
            long_ma: Long-term moving average values
            confirmation_candles: Number of candles to confirm crossover (default: 1)
            
        Returns:
            Tuple of (golden_cross, death_cross)
            golden_cross: True if bullish crossover detected
            death_cross: True if bearish crossover detected
        """
        if len(short_ma) < confirmation_candles + 1 or len(long_ma) < confirmation_candles + 1:
            return False, False
        
        # Get current and previous values with confirmation
        short_current = short_ma[-1]
        short_prev = short_ma[-(confirmation_candles + 1)]
        long_current = long_ma[-1]
        long_prev = long_ma[-(confirmation_candles + 1)]
        
        # Golden Cross: Short MA crosses above Long MA
        # Previous: short <= long, Current: short > long
        golden_cross = (short_prev <= long_prev) and (short_current > long_current)
        
        # Death Cross: Short MA crosses below Long MA
        # Previous: short >= long, Current: short < long
        death_cross = (short_prev >= long_prev) and (short_current < long_current)
        
        # Additional confirmation: check if crossover is sustained
        if confirmation_candles > 1:
            # Verify the trend is maintained over confirmation period
            for i in range(1, confirmation_candles + 1):
                if golden_cross and short_ma[-i] <= long_ma[-i]:
                    golden_cross = False
                    break
                if death_cross and short_ma[-i] >= long_ma[-i]:
                    death_cross = False
                    break
        
        if golden_cross:
            logger.info(f"Golden Cross detected! Short MA ({short_current:.2f}) > Long MA ({long_current:.2f})")
        if death_cross:
            logger.info(f"Death Cross detected! Short MA ({short_current:.2f}) < Long MA ({long_current:.2f})")
        
        return golden_cross, death_cross
    
    @staticmethod
    def check_rsi_confirmation(
        rsi_values: List[float],
        signal_type: str,
        oversold: float = 30.0,
        overbought: float = 70.0
    ) -> bool:
        """
        Check if RSI confirms the trading signal
        
        Args:
            rsi_values: List of RSI values
            signal_type: "buy" or "sell"
            oversold: RSI oversold threshold (default: 30)
            overbought: RSI overbought threshold (default: 70)
            
        Returns:
            True if RSI confirms the signal
        """
        if not rsi_values:
            logger.warning("No RSI values available for confirmation")
            return False
        
        current_rsi = rsi_values[-1]
        
        if signal_type == "buy":
            # For buy signal, RSI should not be overbought
            # Ideally in neutral or oversold zone
            confirmed = current_rsi < overbought
            if confirmed:
                logger.info(f"RSI confirms BUY signal: RSI={current_rsi:.2f} (not overbought)")
            else:
                logger.warning(f"RSI does NOT confirm BUY: RSI={current_rsi:.2f} (overbought)")
        
        elif signal_type == "sell":
            # For sell signal, RSI should not be oversold
            # Ideally in neutral or overbought zone
            confirmed = current_rsi > oversold
            if confirmed:
                logger.info(f"RSI confirms SELL signal: RSI={current_rsi:.2f} (not oversold)")
            else:
                logger.warning(f"RSI does NOT confirm SELL: RSI={current_rsi:.2f} (oversold)")
        
        else:
            logger.error(f"Invalid signal type: {signal_type}")
            return False
        
        return confirmed
    
    @staticmethod
    def calculate_indicators_from_candles(
        candles: List[dict],
        short_sma_period: int = 9,
        long_sma_period: int = 21,
        rsi_period: int = 14
    ) -> dict:
        """
        Calculate all indicators from candle data
        
        Args:
            candles: List of candle dictionaries with 'close' prices
            short_sma_period: Short SMA period (configurable)
            long_sma_period: Long SMA period (configurable)
            rsi_period: RSI period (configurable)
            
        Returns:
            Dictionary with calculated indicators
        """
        if not candles:
            logger.error("No candle data provided")
            return {}
        
        # Extract closing prices
        close_prices = [float(candle['close']) for candle in candles]
        
        # Calculate indicators
        short_sma = TechnicalIndicators.sma(close_prices, short_sma_period)
        long_sma = TechnicalIndicators.sma(close_prices, long_sma_period)
        rsi = TechnicalIndicators.rsi(close_prices, rsi_period)
        
        result = {
            'close_prices': close_prices,
            'short_sma': short_sma,
            'long_sma': long_sma,
            'rsi': rsi,
            'short_sma_period': short_sma_period,
            'long_sma_period': long_sma_period,
            'rsi_period': rsi_period
        }
        
        logger.info(f"Calculated indicators: SMA({short_sma_period}, {long_sma_period}), RSI({rsi_period})")
        
        return result
    
    @staticmethod
    def get_latest_values(indicators: dict) -> dict:
        """
        Get the latest values of all indicators
        
        Args:
            indicators: Dictionary of calculated indicators
            
        Returns:
            Dictionary with latest values
        """
        latest = {}
        
        if indicators.get('close_prices'):
            latest['price'] = indicators['close_prices'][-1]
        
        if indicators.get('short_sma'):
            latest['short_sma'] = indicators['short_sma'][-1]
        
        if indicators.get('long_sma'):
            latest['long_sma'] = indicators['long_sma'][-1]
        
        if indicators.get('rsi'):
            latest['rsi'] = indicators['rsi'][-1]
        
        return latest
