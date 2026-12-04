
import { useState, useEffect } from "react";
import { useSearchParams } from "react-router-dom";

import { getRecommendation } from "../services/recommendationService";
import { getPrediction } from "../services/mlService";

const Analysis = () => {
  const [searchParams] = useSearchParams();

  const [symbol, setSymbol] = useState("");
  const [recommendation, setRecommendation] = useState(null);
  const [prediction, setPrediction] = useState(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [predictionError, setPredictionError] = useState(null);

  // Normalize NSE stock symbols
  const normalizeSymbol = (value) => {
    let stockSymbol = value.trim().toUpperCase();

    if (!stockSymbol) return "";

    if (!stockSymbol.endsWith(".NS")) {
      stockSymbol += ".NS";
    }

    return stockSymbol;
  };

  // Format numeric values safely
  const formatNumber = (value, decimals = 2) => {
    if (value === null || value === undefined || value === "") {
      return "N/A";
    }

    const number = Number(value);

    return Number.isFinite(number)
      ? number.toFixed(decimals)
      : "N/A";
  };

  // Get signal styling
  const getSignalColor = (signal) => {
    const value = String(signal || "").toUpperCase();

    if (value.includes("BUY") || value === "UP") {
      return "text-green-500";
    }

    if (value.includes("SELL") || value === "DOWN") {
      return "text-red-500";
    }

    return "text-yellow-500";
  };

  // Analyze stock
  const analyzeStock = async (stockSymbol) => {
    const formattedSymbol = normalizeSymbol(stockSymbol);

    if (!formattedSymbol) {
      setError("Please enter a stock symbol.");
      return;
    }

    if (!/^[A-Z0-9&.-]+\.NS$/.test(formattedSymbol)) {
      setError("Please enter a valid NSE stock symbol.");
      return;
    }

    setSymbol(formattedSymbol);
    setLoading(true);

    setError(null);
    setPredictionError(null);

    setRecommendation(null);
    setPrediction(null);

    try {
      const [recResult, predResult] = await Promise.allSettled([
        getRecommendation(formattedSymbol),
        getPrediction(formattedSymbol),
      ]);

      // Personalized recommendation
      if (recResult.status === "fulfilled") {
        const rec = recResult.value;

        if (rec?.success) {
          setRecommendation(rec);
        } else {
          setError(
            rec?.message ||
              "Personalized recommendation is unavailable."
          );
        }
      } else {
        console.error(
          "Recommendation error:",
          recResult.reason
        );

        setError(
          recResult.reason?.response?.data?.detail ||
            "Could not generate the personalized recommendation."
        );
      }

      // ML prediction
      if (predResult.status === "fulfilled") {
        const pred = predResult.value;

        if (pred?.success) {
          setPrediction(pred);
        } else {
          setPredictionError(
            pred?.message || "ML prediction is unavailable."
          );
        }
      } else {
        console.error("ML prediction error:", predResult.reason);

        setPredictionError(
          predResult.reason?.response?.data?.detail ||
            "Could not generate the ML prediction."
        );
      }

    } catch (err) {
      console.error("Stock analysis error:", err);

      setError(
        err.response?.data?.detail ||
          "Could not analyze this stock. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  // Automatically analyze stock from Navbar SearchBar
  const searchedSymbol = searchParams.get("symbol");

  useEffect(() => {
    if (!searchedSymbol) return;

    const timeoutId = setTimeout(() => {
      analyzeStock(searchedSymbol);
    }, 0);

    return () => clearTimeout(timeoutId);
  }, [searchedSymbol]);

  // Manual analysis
  const handleAnalyze = (e) => {
    e.preventDefault();
    analyzeStock(symbol);
  };

  return (
    <div
      className="min-h-screen p-6"
      style={{
        backgroundColor: "var(--page-bg)",
        color: "var(--text-color)",
      }}
    >
      <h1 className="text-2xl font-bold mb-6">
        Stock Analysis
      </h1>

      {/* Search Form */}
      <form
        onSubmit={handleAnalyze}
        className="flex flex-col sm:flex-row gap-3 mb-6"
      >
        <input
          type="text"
          value={symbol}
          onChange={(e) => setSymbol(e.target.value)}
          placeholder="Enter NSE symbol (e.g. TCS)"
          className="w-full px-4 py-3 rounded-xl border outline-none"
          style={{
            backgroundColor: "var(--input-bg)",
            color: "var(--text-color)",
            borderColor: "var(--border-color)",
          }}
        />

        <button
          type="submit"
          disabled={loading}
          className="px-6 py-3 rounded-xl bg-blue-600 text-white font-semibold hover:bg-blue-500 disabled:opacity-50 transition"
        >
          {loading ? "Analyzing..." : "Analyze"}
        </button>
      </form>

      {/* Loading */}
      {loading && (
        <p
          className="mb-5"
          style={{ color: "var(--muted-text)" }}
        >
          Fetching stock data, technical indicators, news and ML prediction...
        </p>
      )}

      {/* Recommendation Error */}
      {error && (
        <p className="text-red-500 mb-5">
          {error}
        </p>
      )}

      {/* Personalized Recommendation */}
      {recommendation?.success && (
        <div
          className="rounded-xl border p-6 mb-6"
          style={{
            backgroundColor: "var(--card-bg)",
            borderColor: "var(--border-color)",
          }}
        >
          <h2 className="text-xl font-bold mb-4">
            {recommendation.symbol}
          </h2>

          <p className="text-lg mb-2">
            Current Price: ₹
            {formatNumber(recommendation.current_price)}
          </p>

          <p className="mb-3">
            Personalized Recommendation:{" "}
            <span
              className={`font-bold ${getSignalColor(
                recommendation.recommendation
              )}`}
            >
              {recommendation.recommendation}
            </span>
          </p>

          <p
            className="mb-5"
            style={{ color: "var(--muted-text)" }}
          >
            Personalized Score:{" "}
            {formatNumber(recommendation.score)}
            {" / 100"}
            {" | "}
            Signal Strength:{" "}
            {formatNumber(recommendation.confidence)}%
          </p>

          {/* Score Breakdown */}
          <h3 className="font-semibold text-lg mb-3">
            Score Breakdown
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">

            <div
              className="rounded-xl p-4 border"
              style={{ borderColor: "var(--border-color)" }}
            >
              <p style={{ color: "var(--muted-text)" }}>
                Technical Score
              </p>

              <p className="text-2xl font-bold mt-2">
                {formatNumber(recommendation.technical_score)}
              </p>
            </div>

            <div
              className="rounded-xl p-4 border"
              style={{ borderColor: "var(--border-color)" }}
            >
              <p style={{ color: "var(--muted-text)" }}>
                News Score
              </p>

              <p className="text-2xl font-bold mt-2">
                {formatNumber(recommendation.news_score)}
              </p>
            </div>

            <div
              className="rounded-xl p-4 border"
              style={{ borderColor: "var(--border-color)" }}
            >
              <p style={{ color: "var(--muted-text)" }}>
                Overall Signal
              </p>

              <p
                className={`text-2xl font-bold mt-2 ${getSignalColor(
                  recommendation.overall_signal
                )}`}
              >
                {recommendation.overall_signal || "N/A"}
              </p>
            </div>

          </div>

          {/* Trading Signals */}
          <div className="mb-6">
            <h3 className="font-semibold mb-3">
              Trading Signals
            </h3>

            <div className="flex flex-wrap gap-4">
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

          {/* Personalized Reasons */}
          {recommendation.reasons?.length > 0 && (
            <div className="mb-6">
              <h3 className="font-semibold mb-3">
                Why This Recommendation?
              </h3>

              <ul className="list-disc pl-5 space-y-2">
                {recommendation.reasons.map((reason, index) => (
                  <li key={index}>
                    {reason}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Technical Indicators */}
          {recommendation.details?.length > 0 && (
            <div className="mb-6">
              <h3 className="font-semibold mb-3">
                Technical Indicators
              </h3>

              <div>
                {recommendation.details.map((detail, index) => (
                  <div
                    key={`${detail.indicator}-${index}`}
                    className="flex flex-col sm:flex-row sm:justify-between gap-2 border-b py-3 text-sm"
                    style={{
                      borderColor: "var(--border-color)",
                    }}
                  >
                    <span
                      className="font-medium"
                      style={{ color: "var(--muted-text)" }}
                    >
                      {detail.indicator}
                    </span>

                    <span
                      className={getSignalColor(detail.signal)}
                    >
                      {detail.signal} — {detail.reason}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* News Sentiment */}
          <div className="mb-6">
            <h3 className="font-semibold mb-3">
              News Analysis
            </h3>

            <p>
              News Status:{" "}
              <span className="font-semibold">
                {recommendation.news_status || "Not provided"}
              </span>
            </p>

            <p className="mt-2">
              News Sentiment:{" "}
              <span
                className={`font-semibold ${getSignalColor(
                  recommendation.news_sentiment?.label
                )}`}
              >
                {recommendation.news_sentiment?.label ||
                  "Not available"}
              </span>
            </p>

            {recommendation.analysis_sources?.length > 0 && (
              <p className="mt-2">
                Sources:{" "}
                {recommendation.analysis_sources.join(", ")}
              </p>
            )}
          </div>

          {/* User Preferences */}
          {recommendation.preferences && (
            <div
              className="border-t pt-4"
              style={{ borderColor: "var(--border-color)" }}
            >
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

          <p
            className="text-xs mt-5"
            style={{ color: "var(--muted-text)" }}
          >
            This recommendation is based on rule-based analysis and available
            market/news data. Signal strength is not a probability of profit.
            It is not financial advice.
          </p>
        </div>
      )}

      {/* ML Prediction Error */}
      {predictionError && (
        <p className="text-red-500 mb-5">
          ML Prediction: {predictionError}
        </p>
      )}

      {/* ML Prediction Results */}
      {prediction?.success && (
        <div
          className="rounded-xl border p-6 mb-6"
          style={{
            backgroundColor: "var(--card-bg)",
            borderColor: "var(--border-color)",
          }}
        >
          <h2 className="text-xl font-bold mb-4">
            Short-term Trend Prediction
          </h2>

          <p className="mb-3">
            Current Price: ₹
            {formatNumber(prediction.current_price)}
          </p>

          <p className="mb-3">
            Predicted Next Close: ₹
            {formatNumber(prediction.predicted_next_close)}
          </p>

          <p className="mb-3">
            Direction:{" "}
            <span
              className={`font-semibold ${getSignalColor(
                prediction.trend_direction
              )}`}
            >
              {prediction.trend_direction || "N/A"}
            </span>
          </p>

          <p className="mb-3">
            Prediction Confidence:{" "}
            {formatNumber(prediction.confidence)}%
          </p>

          <p
            className="text-sm mt-3"
            style={{ color: "var(--muted-text)" }}
          >
            Based on a linear fit over the last{" "}
            {prediction.lookback_days ?? "available"} trading days.
            This is a statistical trend estimate, not necessarily a trained
            machine learning model.
          </p>
        </div>
      )}

      {/* No Results */}
      {!loading &&
        !error &&
        !predictionError &&
        !recommendation &&
        !prediction && (
          <p style={{ color: "var(--muted-text)" }}>
            Enter an NSE stock symbol to view its analysis and prediction.
          </p>
        )}
    </div>
  );
};

export default Analysis;
