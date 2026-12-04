
import { useEffect, useState } from "react";

import { getMarketData } from "../services/marketService";
import { getRecommendation } from "../services/recommendationService";
import { getChartData } from "../services/chartservice";

import StockChart from "../components/StockChart";

const DEFAULT_SYMBOL = "RELIANCE.NS";

const formatNumber = (value, decimals = 2) => {
  if (value === null || value === undefined || value === "") {
    return "--";
  }

  const number = Number(value);

  if (!Number.isFinite(number)) {
    return "--";
  }

  return number.toLocaleString("en-IN", {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
};

const getLastValue = (values) => {
  if (!Array.isArray(values) || values.length === 0) {
    return null;
  }

  return values[values.length - 1];
};

const getSignalColor = (signal) => {
  const value = String(signal || "").toUpperCase();

  if (value.includes("BUY")) {
    return "text-green-500";
  }

  if (value.includes("SELL")) {
    return "text-red-500";
  }

  return "text-yellow-500";
};

const getSignalBackground = (signal) => {
  const value = String(signal || "").toUpperCase();

  if (value.includes("BUY")) {
    return "bg-green-500/10 border-green-500/20";
  }

  if (value.includes("SELL")) {
    return "bg-red-500/10 border-red-500/20";
  }

  return "bg-yellow-500/10 border-yellow-500/20";
};

function Dashboard() {
  const [market, setMarket] = useState(null);
  const [recommendation, setRecommendation] = useState(null);
  const [chartData, setChartData] = useState(null);

  const [loading, setLoading] = useState(true);
  const [errors, setErrors] = useState({});

  useEffect(() => {
    let active = true;

    async function loadDashboard() {
      setLoading(true);
      setErrors({});

      const results = await Promise.allSettled([
        getMarketData(),
        getRecommendation(DEFAULT_SYMBOL),
        getChartData(DEFAULT_SYMBOL),
      ]);

      if (!active) return;

      const newErrors = {};

      // Market data
      if (results[0].status === "fulfilled") {
        const marketResponse = results[0].value;

        if (marketResponse?.success === false) {
          newErrors.market =
            marketResponse.message || "Market data unavailable";
        } else {
          setMarket(marketResponse);
        }
      } else {
        newErrors.market =
          results[0].reason?.response?.data?.detail ||
          "Market data unavailable";
      }

      // Personalized recommendation
      if (results[1].status === "fulfilled") {
        const recommendationResponse = results[1].value;

        if (recommendationResponse?.success) {
          setRecommendation(recommendationResponse);
        } else {
          newErrors.recommendation =
            recommendationResponse?.message ||
            "Personalized recommendation unavailable";
        }
      } else {
        newErrors.recommendation =
          results[1].reason?.response?.data?.detail ||
          "Could not load personalized recommendation";
      }

      // Chart data
      if (results[2].status === "fulfilled") {
        const chartResponse = results[2].value;

        if (chartResponse?.success === false) {
          newErrors.chart =
            chartResponse.message || "Chart data unavailable";
        } else {
          setChartData(chartResponse);
        }
      } else {
        newErrors.chart =
          results[2].reason?.response?.data?.detail ||
          "Chart data unavailable";
      }

      setErrors(newErrors);
      setLoading(false);
    }

    loadDashboard();

    return () => {
      active = false;
    };
  }, []);

  // Latest technical indicator values
  const rsi = getLastValue(chartData?.rsi);
  const sma20 = getLastValue(chartData?.sma20);
  const sma50 = getLastValue(chartData?.sma50);
  const ema20 = getLastValue(chartData?.ema20);
  const ema50 = getLastValue(chartData?.ema50);

  const bullish =
    sma20 !== null &&
    sma50 !== null &&
    Number(sma20) > 0 &&
    Number(sma50) > 0 &&
    Number(sma20) > Number(sma50);

  const bearish =
    sma20 !== null &&
    sma50 !== null &&
    Number(sma20) > 0 &&
    Number(sma50) > 0 &&
    Number(sma20) < Number(sma50);

  const trend =
    bullish ? "Bullish" : bearish ? "Bearish" : "Neutral";

  const marketCards = [
    { name: "NIFTY 50", value: market?.NIFTY },
    { name: "SENSEX", value: market?.SENSEX },
    { name: "BANK NIFTY", value: market?.BANKNIFTY },
  ];

  const indicators = [
    {
      name: "RSI",
      value: rsi,
      description: "Relative Strength Index",
    },
    {
      name: "SMA 20",
      value: sma20,
      description: "20-day Simple Moving Average",
    },
    {
      name: "SMA 50",
      value: sma50,
      description: "50-day Simple Moving Average",
    },
    {
      name: "EMA 20",
      value: ema20,
      description: "20-day Exponential Moving Average",
    },
    {
      name: "EMA 50",
      value: ema50,
      description: "50-day Exponential Moving Average",
    },
  ];

  const cardStyle =
    "bg-[var(--card-bg)] border border-[var(--border-color)] rounded-xl p-5 transition-colors";

  const mutedText = "text-[var(--muted-text)]";

  return (
    <div className="min-h-screen w-full bg-[var(--page-bg)] text-[var(--text-color)] p-4 sm:p-6 lg:p-8 transition-colors">

      {/* Dashboard Heading */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold">
          Trading Dashboard
        </h1>

        <p className={`text-sm mt-2 ${mutedText}`}>
          Market overview, personalized recommendations and technical analysis.
        </p>
      </div>

      {/* Market Overview */}
      <section className="mb-8">

        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold">
            Market Overview
          </h2>

          <span className={`text-xs ${mutedText}`}>
            Data from market API
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">

          {marketCards.map((item) => (
            <div
              key={item.name}
              className={cardStyle}
            >
              <p className={`text-sm ${mutedText}`}>
                {item.name}
              </p>

              {loading && !market ? (
                <div className="h-9 mt-3 w-32 bg-[var(--hover-bg)] rounded animate-pulse" />
              ) : (
                <h3 className="text-2xl font-semibold mt-3">
                  {formatNumber(item.value)}
                </h3>
              )}

              <p className={`text-xs mt-2 ${mutedText}`}>
                Indian market index
              </p>
            </div>
          ))}

        </div>

        {errors.market && (
          <p className="text-sm text-red-500 mt-3">
            {errors.market}
          </p>
        )}

      </section>

      {/* Personalized Recommendation */}
      <section className="mb-8">

        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold">
            Personalized Stock Recommendation
          </h2>

          <span className={`text-xs ${mutedText}`}>
            {DEFAULT_SYMBOL}
          </span>
        </div>

        <div className={`${cardStyle} p-5 sm:p-6`}>

          {loading && !recommendation ? (

            <div className="animate-pulse space-y-4">
              <div className="h-5 w-40 bg-[var(--hover-bg)] rounded" />
              <div className="h-9 w-32 bg-[var(--hover-bg)] rounded" />
              <div className="h-4 w-full bg-[var(--hover-bg)] rounded" />
            </div>

          ) : recommendation ? (

            <>
              {/* Stock and Recommendation */}
              <div className="flex flex-col sm:flex-row sm:justify-between sm:items-start gap-4">

                <div>
                  <p className={`text-sm ${mutedText}`}>
                    Selected stock
                  </p>

                  <h3 className="text-2xl font-bold mt-1">
                    {recommendation.symbol || DEFAULT_SYMBOL}
                  </h3>

                  <p className="text-3xl font-semibold mt-3">
                    ₹{formatNumber(recommendation.current_price)}
                  </p>
                </div>

                <div
                  className={`border rounded-lg px-4 py-3 w-fit ${getSignalBackground(
                    recommendation.recommendation
                  )}`}
                >
                  <p className={`text-xs mb-1 ${getSignalColor(
                    recommendation.recommendation
                  )}`}>
                    PERSONALIZED SIGNAL
                  </p>

                  <p className={`text-lg font-bold ${getSignalColor(
                    recommendation.recommendation
                  )}`}>
                    {recommendation.recommendation || "N/A"}
                  </p>
                </div>

              </div>

              {/* Recommendation Statistics */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-5 mt-7 pt-5 border-t border-[var(--border-color)]">

                <div>
                  <p className={`text-sm ${mutedText}`}>
                    Personalized Score
                  </p>

                  <p className="text-2xl font-semibold mt-1">
                    {formatNumber(recommendation.score)}
                    <span className="text-sm"> / 100</span>
                  </p>
                </div>

                <div>
                  <p className={`text-sm ${mutedText}`}>
                    Signal Strength
                  </p>

                  <p className="text-2xl font-semibold mt-1">
                    {formatNumber(recommendation.confidence)}%
                  </p>
                </div>

                <div>
                  <p className={`text-sm ${mutedText}`}>
                    Overall Signal
                  </p>

                  <p className={`text-2xl font-semibold mt-1 ${getSignalColor(
                    recommendation.overall_signal
                  )}`}>
                    {recommendation.overall_signal || "N/A"}
                  </p>
                </div>

              </div>

              {/* Signal Strength Progress */}
              <div className="mt-5">

                <div className={`flex justify-between text-xs mb-2 ${mutedText}`}>
                  <span>Signal strength</span>
                  <span>
                    {formatNumber(recommendation.confidence)}%
                  </span>
                </div>

                <div className="h-2 bg-[var(--hover-bg)] rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full ${
                      String(recommendation.recommendation || "")
                        .toUpperCase()
                        .includes("SELL")
                        ? "bg-red-500"
                        : String(recommendation.recommendation || "")
                            .toUpperCase()
                            .includes("BUY")
                          ? "bg-green-500"
                          : "bg-yellow-500"
                    }`}
                    style={{
                      width: `${Math.min(
                        100,
                        Math.max(
                          0,
                          Number(recommendation.confidence) || 0
                        )
                      )}%`,
                    }}
                  />
                </div>

              </div>

              {/* Score Breakdown */}
              <div className="mt-7 pt-5 border-t border-[var(--border-color)]">

                <h3 className="font-semibold mb-4">
                  Analysis Score Breakdown
                </h3>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">

                  <div className={cardStyle}>
                    <p className={`text-sm ${mutedText}`}>
                      Technical Score
                    </p>

                    <p className="text-2xl font-bold mt-2">
                      {formatNumber(recommendation.technical_score)}
                    </p>
                  </div>

                  <div className={cardStyle}>
                    <p className={`text-sm ${mutedText}`}>
                      News Score
                    </p>

                    <p className="text-2xl font-bold mt-2">
                      {formatNumber(recommendation.news_score)}
                    </p>
                  </div>

                </div>

              </div>

              {/* Buy and Sell Signals */}
              <div className="mt-6">

                <h3 className="font-semibold mb-3">
                  Trading Signals
                </h3>

                <div className="flex flex-wrap gap-6">

                  <p>
                    Bullish Signals:{" "}
                    <span className="text-green-500 font-semibold">
                      {recommendation.buy_signals ?? 0}
                    </span>
                  </p>

                  <p>
                    Bearish Signals:{" "}
                    <span className="text-red-500 font-semibold">
                      {recommendation.sell_signals ?? 0}
                    </span>
                  </p>

                </div>

              </div>

              {/* Recommendation Reasons */}
              {recommendation.reasons?.length > 0 && (
                <div className="mt-6">

                  <h3 className="font-semibold mb-3">
                    Why This Recommendation?
                  </h3>

                  <ul className="list-disc pl-5 space-y-2 text-sm">
                    {recommendation.reasons.map((reason, index) => (
                      <li key={index}>
                        {reason}
                      </li>
                    ))}
                  </ul>

                </div>
              )}

              {/* News Analysis */}
              <div className="mt-6 pt-5 border-t border-[var(--border-color)]">

                <h3 className="font-semibold mb-3">
                  News Analysis
                </h3>

                <div className="space-y-2 text-sm">

                  <p>
                    News Status:{" "}
                    <span className="font-semibold">
                      {recommendation.news_status || "Not provided"}
                    </span>
                  </p>

                  <p>
                    News Sentiment:{" "}
                    <span className="font-semibold">
                      {recommendation.news_sentiment?.label ||
                        "Not available"}
                    </span>
                  </p>

                  {Array.isArray(recommendation.analysis_sources) &&
                    recommendation.analysis_sources.length > 0 && (
                      <p>
                        Analysis Sources:{" "}
                        {recommendation.analysis_sources.join(", ")}
                      </p>
                    )}

                </div>

              </div>

              {/* Applied Trading Preferences */}
              {recommendation.preferences && (
                <div className="mt-6 pt-5 border-t border-[var(--border-color)]">

                  <h3 className="font-semibold mb-3">
                    Applied Trading Preferences
                  </h3>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">

                    <p>
                      Trading Style:{" "}
                      {recommendation.preferences.trading_style || "N/A"}
                    </p>

                    <p>
                      Risk Level:{" "}
                      {recommendation.preferences.risk_level || "N/A"}
                    </p>

                    <p>
                      Holding Period:{" "}
                      {recommendation.preferences.holding_period || "N/A"}
                    </p>

                    <p>
                      Investment Amount: ₹
                      {formatNumber(
                        recommendation.preferences.investment_amount
                      )}
                    </p>

                  </div>

                </div>
              )}

              <p className={`text-xs mt-6 ${mutedText}`}>
                Signal strength is based on the scoring model. It is not a
                probability of profit or a guarantee of future performance.
                This information is not financial advice.
              </p>

            </>

          ) : (

            <p className="text-sm text-red-500">
              {errors.recommendation || "Recommendation unavailable"}
            </p>

          )}

        </div>

      </section>

      {/* Stock Chart */}
      <section className="mb-8">

        <div className="mb-4">
          <h2 className="text-lg font-semibold">
            Stock Price Analysis
          </h2>

          <p className={`text-sm mt-1 ${mutedText}`}>
            {DEFAULT_SYMBOL} · Closing Price and Moving Averages
          </p>
        </div>

        <div className={`${cardStyle} p-4 sm:p-6 min-h-[300px]`}>

          {chartData ? (

            <StockChart chartData={chartData} />

          ) : (

            <div className="flex items-center justify-center min-h-[260px]">
              <p className={`text-sm ${mutedText}`}>
                {loading ? "Loading chart..." : errors.chart || "Chart unavailable"}
              </p>
            </div>

          )}

          {errors.chart && chartData && (
            <p className="text-sm text-red-500 mt-3">
              {errors.chart}
            </p>
          )}

        </div>

      </section>

      {/* Technical Indicators */}
      <section className="mb-8">

        <h2 className="text-lg font-semibold mb-4">
          Technical Indicators
        </h2>

        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-5 gap-4">

          {indicators.map((item) => (
            <div
              key={item.name}
              className={cardStyle}
            >
              <p className={`text-sm ${mutedText}`}>
                {item.name}
              </p>

              <h3 className="text-2xl font-semibold mt-3">
                {formatNumber(item.value)}
              </h3>

              <p className={`text-xs mt-2 ${mutedText}`}>
                {item.description}
              </p>
            </div>
          ))}

        </div>

        {errors.chart && (
          <p className="text-sm text-red-500 mt-3">
            {errors.chart}
          </p>
        )}

      </section>

      {/* Trend Analysis */}
      <section className="mb-8">

        <h2 className="text-lg font-semibold mb-4">
          Moving Average Trend
        </h2>

        <div className={cardStyle}>

          {sma20 === null || sma50 === null ? (

            <p className={`text-sm ${mutedText}`}>
              Trend data unavailable.
            </p>

          ) : (

            <>
              <div className="flex items-center gap-3">

                <span
                  className={`w-3 h-3 rounded-full ${
                    bullish
                      ? "bg-green-500"
                      : bearish
                        ? "bg-red-500"
                        : "bg-yellow-500"
                  }`}
                />

                <h3
                  className={`text-xl font-semibold ${
                    bullish
                      ? "text-green-500"
                      : bearish
                        ? "text-red-500"
                        : "text-yellow-500"
                  }`}
                >
                  {trend} Moving Average Trend
                </h3>

              </div>

              <p className={`text-sm mt-3 ${mutedText}`}>
                {bullish
                  ? "SMA 20 is above SMA 50, indicating a bullish moving-average trend."
                  : bearish
                    ? "SMA 20 is below SMA 50, indicating a bearish moving-average trend."
                    : "The moving averages are equal or unavailable, so no clear direction is indicated."}
              </p>
            </>

          )}

        </div>

      </section>

      {/* Footer */}
      <footer className={`border-t border-[var(--border-color)] pt-5 text-xs ${mutedText}`}>
        AI Trading Assistant · Market information may be delayed.
        Always verify market data before making investment decisions.
      </footer>

    </div>
  );
}

export default Dashboard;
