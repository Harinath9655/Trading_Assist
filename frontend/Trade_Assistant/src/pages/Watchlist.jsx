
import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";

import {
  Plus,
  Trash2,
  RefreshCw,
  Star,
  TrendingUp,
  TrendingDown,
  BarChart3
} from "lucide-react";

import api from "../services/api";

const Watchlist = () => {
  const navigate = useNavigate();

  const [stocks, setStocks] = useState([]);
  const [prices, setPrices] = useState({});
  const [symbol, setSymbol] = useState("");

  const [loading, setLoading] = useState(true);
  const [priceLoading, setPriceLoading] = useState(false);
  const [adding, setAdding] = useState(false);
  const [removing, setRemoving] = useState("");

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  // Fetch prices for all saved stocks
  const fetchPrices = useCallback(async (stockList) => {
    if (!stockList.length) {
      setPrices({});
      return;
    }

    setPriceLoading(true);

    try {
      const results = await Promise.all(
        stockList.map(async (stock) => {
          try {
            const response = await api.get(
              `/stock-price/${encodeURIComponent(stock.symbol)}`
            );

            return [stock.symbol, response.data];
          } catch (err) {
            console.error(
              `Price fetch failed for ${stock.symbol}:`,
              err
            );

            return [
              stock.symbol,
              {
                success: false,
                message: "Price unavailable"
              }
            ];
          }
        })
      );

      setPrices(Object.fromEntries(results));
    } finally {
      setPriceLoading(false);
    }
  }, []);

  // Fetch saved watchlist
  const fetchWatchlist = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("/watchlist/");

      const stockList = Array.isArray(response.data)
        ? response.data
        : Array.isArray(response.data?.data)
          ? response.data.data
          : [];

      setStocks(stockList);

      await fetchPrices(stockList);
    } catch (err) {
      console.error("Watchlist fetch error:", err);

      setError(
        err.response?.data?.detail ||
        "Unable to load your watchlist."
      );
    } finally {
      setLoading(false);
    }
  }, [fetchPrices]);

  useEffect(() => {
    fetchWatchlist();
  }, [fetchWatchlist]);

  // Add stock
  const handleAddStock = async (e) => {
    e.preventDefault();

    let enteredSymbol = symbol.trim().toUpperCase();

    // Remove NSE suffix if the user entered it
    if (enteredSymbol.endsWith(".NS")) {
      enteredSymbol = enteredSymbol.slice(0, -3);
    }

    if (!enteredSymbol) {
      setError("Please enter a stock symbol.");
      return;
    }

    // Validate NSE symbol format
    if (!/^[A-Z0-9&.-]+$/.test(enteredSymbol)) {
      setError("Please enter a valid NSE stock symbol.");
      return;
    }

    setAdding(true);
    setError("");
    setMessage("");

    try {
      await api.post("/watchlist/", {
        symbol: enteredSymbol
      });

      setSymbol("");
      setMessage("Stock added successfully!");

      await fetchWatchlist();
    } catch (err) {
      console.error("Add stock error:", err);

      setError(
        err.response?.data?.detail ||
        "Unable to add this stock."
      );
    } finally {
      setAdding(false);
    }
  };

  // Remove stock
  const handleRemoveStock = async (stockSymbol) => {
    const confirmed = window.confirm(
      `Remove ${stockSymbol} from your watchlist?`
    );

    if (!confirmed) return;

    setRemoving(stockSymbol);
    setError("");
    setMessage("");

    try {
      await api.delete(
        `/watchlist/${encodeURIComponent(stockSymbol)}`
      );

      setMessage(`${stockSymbol} removed successfully!`);

      await fetchWatchlist();
    } catch (err) {
      console.error("Remove stock error:", err);

      setError(
        err.response?.data?.detail ||
        "Unable to remove this stock."
      );
    } finally {
      setRemoving("");
    }
  };

  // Navigate to stock analysis
  const handleAnalyze = (stockSymbol) => {
    navigate(
      `/analysis?symbol=${encodeURIComponent(stockSymbol)}`
    );
  };

  // Safely format stock price
  const formatPrice = (value) => {
    const number = Number(value);

    if (!Number.isFinite(number)) {
      return "N/A";
    }

    return `₹${number.toLocaleString("en-IN", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    })}`;
  };

  // Safely format percentage
  const formatChange = (value) => {
    const number = Number(value);

    if (!Number.isFinite(number)) {
      return "N/A";
    }

    return `${number > 0 ? "+" : ""}${number.toFixed(2)}%`;
  };

  return (
    <div
      className="min-h-screen p-6 md:p-8"
      style={{
        backgroundColor: "var(--page-bg)",
        color: "var(--text-color)"
      }}
    >
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-8">
        <div>
          <h1 className="text-3xl font-bold">
            My Watchlist
          </h1>

          <p
            className="mt-2"
            style={{ color: "var(--muted-text)" }}
          >
            Track your favorite NSE stocks and market movements.
          </p>
        </div>

        <button
          onClick={fetchWatchlist}
          disabled={loading || priceLoading}
          className="flex items-center justify-center gap-2 rounded-lg border px-4 py-2 hover:opacity-80 transition disabled:opacity-50"
          style={{
            borderColor: "var(--border-color)",
            backgroundColor: "var(--card-bg)"
          }}
        >
          <RefreshCw
            size={17}
            className={
              loading || priceLoading ? "animate-spin" : ""
            }
          />

          Refresh Prices
        </button>
      </div>

      {/* Add Stock */}
      <div
        className="rounded-xl border p-6 mb-6"
        style={{
          backgroundColor: "var(--card-bg)",
          borderColor: "var(--border-color)"
        }}
      >
        <h2 className="text-lg font-semibold mb-4">
          Add Stock
        </h2>

        <form
          onSubmit={handleAddStock}
          className="flex flex-col sm:flex-row gap-3"
        >
          <input
            type="text"
            value={symbol}
            onChange={(e) => setSymbol(e.target.value)}
            placeholder="Enter NSE symbol (e.g. RELIANCE, TCS)"
            className="flex-1 rounded-lg border px-4 py-3 outline-none"
            style={{
              backgroundColor: "var(--input-bg)",
              color: "var(--text-color)",
              borderColor: "var(--border-color)"
            }}
            disabled={adding}
          />

          <button
            type="submit"
            disabled={adding}
            className="flex items-center justify-center gap-2 rounded-lg bg-cyan-600 px-6 py-3 font-semibold text-white hover:bg-cyan-700 disabled:opacity-50 transition"
          >
            <Plus size={18} />

            {adding ? "Adding..." : "Add Stock"}
          </button>
        </form>

        <p
          className="text-xs mt-3"
          style={{ color: "var(--muted-text)" }}
        >
          NSE symbols only. Example: RELIANCE, TCS, INFY.
          You can also enter symbols with .NS.
        </p>
      </div>

      {/* Error Message */}
      {error && (
        <div className="rounded-lg bg-red-500/10 border border-red-500/30 text-red-500 p-3 mb-5">
          {error}
        </div>
      )}

      {/* Success Message */}
      {message && (
        <div className="rounded-lg bg-green-500/10 border border-green-500/30 text-green-500 p-3 mb-5">
          {message}
        </div>
      )}

      {/* Watchlist Table */}
      <div
        className="rounded-xl border overflow-hidden"
        style={{
          backgroundColor: "var(--card-bg)",
          borderColor: "var(--border-color)"
        }}
      >
        {/* Table Header */}
        <div
          className="flex items-center justify-between p-5 border-b"
          style={{
            borderColor: "var(--border-color)"
          }}
        >
          <div className="flex items-center gap-2">
            <Star size={19} className="text-yellow-500" />

            <h2 className="text-lg font-semibold">
              Saved Stocks
            </h2>
          </div>

          <span
            className="text-sm"
            style={{ color: "var(--muted-text)" }}
          >
            {stocks.length} stocks
          </span>
        </div>

        {/* Loading */}
        {loading ? (
          <div
            className="p-10 text-center"
            style={{ color: "var(--muted-text)" }}
          >
            Loading your watchlist...
          </div>
        ) : stocks.length === 0 ? (
          /* Empty State */
          <div className="p-12 text-center">
            <Star
              size={38}
              className="mx-auto mb-3 text-gray-400"
            />

            <h3 className="font-semibold text-lg">
              Your watchlist is empty
            </h3>

            <p
              className="mt-2 text-sm"
              style={{ color: "var(--muted-text)" }}
            >
              Add your favorite NSE stocks to start tracking them.
            </p>
          </div>
        ) : (
          /* Stocks */
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead>
                <tr
                  className="text-sm"
                  style={{
                    color: "var(--muted-text)",
                    backgroundColor: "var(--hover-bg)"
                  }}
                >
                  <th className="px-5 py-4">Stock</th>
                  <th className="px-5 py-4">Price</th>
                  <th className="px-5 py-4">Daily Change</th>
                  <th className="px-5 py-4">Added On</th>
                  <th className="px-5 py-4 text-right">
                    Actions
                  </th>
                </tr>
              </thead>

              <tbody>
                {stocks.map((stock) => {
                  const price = prices[stock.symbol];

                  const changeValue = Number(
                    price?.change_percent
                  );

                  const validChange =
                    Number.isFinite(changeValue);

                  const positive =
                    validChange && changeValue >= 0;

                  const currentPrice = Number(
                    price?.current_price
                  );

                  const validPrice =
                    Number.isFinite(currentPrice);

                  const addedDate = stock.created_at
                    ? new Date(stock.created_at)
                    : null;

                  return (
                    <tr
                      key={stock.id ?? stock.symbol}
                      className="border-t hover:opacity-90"
                      style={{
                        borderColor: "var(--border-color)"
                      }}
                    >
                      {/* Stock Symbol */}
                      <td className="px-5 py-4 font-semibold">
                        {stock.symbol}

                        <div
                          className="text-xs font-normal mt-1"
                          style={{
                            color: "var(--muted-text)"
                          }}
                        >
                          NSE
                        </div>
                      </td>

                      {/* Current Price */}
                      <td className="px-5 py-4 font-semibold">
                        {price?.success && validPrice
                          ? formatPrice(currentPrice)
                          : priceLoading
                            ? "Loading..."
                            : "--"}
                      </td>

                      {/* Daily Change */}
                      <td className="px-5 py-4">
                        {price?.success && validChange ? (
                          <span
                            className={`inline-flex items-center gap-1 font-semibold ${
                              positive
                                ? "text-green-500"
                                : "text-red-500"
                            }`}
                          >
                            {positive ? (
                              <TrendingUp size={16} />
                            ) : (
                              <TrendingDown size={16} />
                            )}

                            {formatChange(changeValue)}
                          </span>
                        ) : (
                          <span
                            className="text-sm"
                            style={{
                              color: "var(--muted-text)"
                            }}
                          >
                            {price?.message ||
                              (priceLoading
                                ? "Loading..."
                                : "N/A")}
                          </span>
                        )}
                      </td>

                      {/* Added Date */}
                      <td
                        className="px-5 py-4 text-sm"
                        style={{
                          color: "var(--muted-text)"
                        }}
                      >
                        {addedDate &&
                        !Number.isNaN(addedDate.getTime())
                          ? addedDate.toLocaleDateString("en-IN")
                          : "-"}
                      </td>

                      {/* Actions */}
                      <td className="px-5 py-4">
                        <div className="flex justify-end items-center gap-2">
                          <button
                            onClick={() =>
                              handleAnalyze(stock.symbol)
                            }
                            title="Analyze stock"
                            className="inline-flex items-center gap-2 rounded-lg px-3 py-2 text-cyan-500 hover:bg-cyan-500/10 transition"
                          >
                            <BarChart3 size={17} />

                            <span className="hidden md:inline">
                              Analyze
                            </span>
                          </button>

                          <button
                            onClick={() =>
                              handleRemoveStock(stock.symbol)
                            }
                            disabled={
                              removing === stock.symbol
                            }
                            title="Remove stock"
                            className="inline-flex items-center gap-2 rounded-lg px-3 py-2 text-red-500 hover:bg-red-500/10 disabled:opacity-50 transition"
                          >
                            <Trash2 size={17} />

                            <span className="hidden md:inline">
                              {removing === stock.symbol
                                ? "Removing..."
                                : "Remove"}
                            </span>
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default Watchlist;
