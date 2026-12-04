
import numpy as np
import pandas as pd

from ta.momentum import RSIIndicator
from ta.trend import EMAIndicator, SMAIndicator, MACD, ADXIndicator
from ta.volatility import BollingerBands, AverageTrueRange


REQUIRED_COLUMNS = ["Close", "High", "Low", "Volume"]


def validate_data(data):

    if data is None or data.empty:
        raise ValueError("Stock data is empty.")

    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if len(data) < 35:
        raise ValueError(
            "At least 35 historical candles are required "
            "to calculate all indicators reliably."
        )

    for column in REQUIRED_COLUMNS:
        data[column] = pd.to_numeric(
            data[column].squeeze(),
            errors="coerce"
        )

    return data


def calculate_rsi(data):

    close = data["Close"]

    data["RSI"] = RSIIndicator(
        close=close,
        window=14
    ).rsi()

    return data


def calculate_ema(data):

    close = data["Close"]

    data["EMA20"] = EMAIndicator(
        close=close, window=20
    ).ema_indicator()

    data["EMA50"] = EMAIndicator(
        close=close, window=50
    ).ema_indicator()

    return data


def calculate_sma(data):

    close = data["Close"]

    data["SMA20"] = SMAIndicator(
        close=close, window=20
    ).sma_indicator()

    data["SMA50"] = SMAIndicator(
        close=close, window=50
    ).sma_indicator()

    return data


def calculate_macd(data):

    close = data["Close"]

    macd = MACD(
        close=close,
        window_fast=12,
        window_slow=26,
        window_sign=9
    )

    data["MACD"] = macd.macd()
    data["MACD_SIGNAL"] = macd.macd_signal()
    data["MACD_HIST"] = macd.macd_diff()

    return data


def calculate_bollinger(data):

    close = data["Close"]

    bb = BollingerBands(
        close=close,
        window=20,
        window_dev=2
    )

    data["BB_UPPER"] = bb.bollinger_hband()
    data["BB_MIDDLE"] = bb.bollinger_mavg()
    data["BB_LOWER"] = bb.bollinger_lband()

    return data


def calculate_atr(data):

    atr = AverageTrueRange(
        high=data["High"],
        low=data["Low"],
        close=data["Close"],
        window=14
    )

    data["ATR"] = atr.average_true_range()

    return data


def calculate_adx(data):

    adx = ADXIndicator(
        high=data["High"],
        low=data["Low"],
        close=data["Close"],
        window=14
    )

    data["ADX"] = adx.adx()
    data["+DI"] = adx.adx_pos()
    data["-DI"] = adx.adx_neg()

    return data


def calculate_volume(data):

    volume = data["Volume"]

    data["VOLUME_MA20"] = volume.rolling(20).mean()

    data["VOLUME_RATIO"] = (
        volume / data["VOLUME_MA20"].replace(0, np.nan)
    )

    data["VOLUME_RATIO"] = data["VOLUME_RATIO"].replace(
        [np.inf, -np.inf], np.nan
    )

    return data


def calculate_all_indicators(data):

    data = validate_data(data)

    data = calculate_rsi(data)
    data = calculate_ema(data)
    data = calculate_sma(data)
    data = calculate_macd(data)
    data = calculate_bollinger(data)
    data = calculate_atr(data)
    data = calculate_adx(data)
    data = calculate_volume(data)

    return data
