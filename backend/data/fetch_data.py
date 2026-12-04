
import time
import logging

import yfinance as yf
import pandas as pd


logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = [
    "Open",
    "High",
    "Low",
    "Close",
    "Volume"
]

MAX_RETRIES = 2
RETRY_DELAY = 1
REQUEST_TIMEOUT = 12


def fetch_Stock_Data(symbol, period="1y"):

    if not isinstance(symbol, str) or not symbol.strip():
        logger.warning("Stock symbol is empty")
        return None

    symbol = symbol.strip().upper()

    for attempt in range(1, MAX_RETRIES + 1):

        try:

            logger.info(
                "Downloading %s - Attempt %s/%s",
                symbol,
                attempt,
                MAX_RETRIES
            )

            data = yf.download(
                symbol,
                period=period,
                interval="1d",
                progress=False,
                auto_adjust=True,
                threads=False,
                timeout=REQUEST_TIMEOUT
            )

            if data is None or data.empty:
                logger.warning("No data returned for %s", symbol)

            else:

                # Handle yfinance MultiIndex columns.
                if isinstance(data.columns, pd.MultiIndex):

                    matching_level = None

                    for level in range(data.columns.nlevels):

                        values = data.columns.get_level_values(level)

                        if symbol in values:
                            matching_level = level
                            break

                    if matching_level is not None:
                        data.columns = data.columns.get_level_values(
                            0 if matching_level != 0 else 1
                        )
                    else:
                        data.columns = data.columns.get_level_values(0)

                # Remove duplicate columns.
                data = data.loc[
                    :, ~data.columns.duplicated()
                ]

                # Validate required columns.
                missing_columns = [
                    column
                    for column in REQUIRED_COLUMNS
                    if column not in data.columns
                ]

                if missing_columns:

                    logger.warning(
                        "Missing columns for %s: %s",
                        symbol,
                        missing_columns
                    )

                else:

                    # Convert market values to numeric.
                    for column in REQUIRED_COLUMNS:
                        data[column] = pd.to_numeric(
                            data[column],
                            errors="coerce"
                        )

                    # Remove invalid data.
                    data = data.dropna(
                        subset=REQUIRED_COLUMNS
                    )

                    data = data[
                        (data["Close"] > 0) &
                        (data["High"] > 0) &
                        (data["Low"] > 0)
                    ]

                    if not data.empty:

                        logger.info(
                            "Successfully downloaded %s",
                            symbol
                        )

                        return data

                    logger.warning(
                        "No valid market data for %s",
                        symbol
                    )

        except Exception:

            logger.exception(
                "Yahoo Finance error for %s",
                symbol
            )

        if attempt < MAX_RETRIES:
            time.sleep(RETRY_DELAY)

    logger.error(
        "Failed to download %s after %s attempts",
        symbol,
        MAX_RETRIES
    )

    return None
