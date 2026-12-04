import yfinance as yf


def get_market_indices():

    symbols = {

        "NIFTY": "^NSEI",
        "SENSEX": "^BSESN",
        "BANKNIFTY": "^NSEBANK"

    }


    result = {}


    for name, symbol in symbols.items():

        try:

            data = yf.download(
                symbol,
                period="1d",
                interval="1m",
                progress=False
            )


            if not data.empty:

                price = float(
                    data["Close"].iloc[-1].values[0]
                )

                result[name] = round(price,2)


            else:

                result[name] = None


        except Exception:

            result[name] = None


    return result