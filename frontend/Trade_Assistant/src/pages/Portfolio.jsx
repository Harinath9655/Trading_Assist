
import { useEffect, useState } from "react";

import {
  getPortfolio,
  addHolding,
  deleteHolding,
} from "../services/portfolioService";

import paperTradingService from "../services/paperTradingService";
import PortfolioCard from "../components/PortfolioCard";

const formatCurrency = (value) => {
  if (value === null || value === undefined || Number.isNaN(Number(value))) {
    return "—";
  }

  return `₹${Number(value).toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
};

const Portfolio = () => {
  // Main tabs
  const [activeTab, setActiveTab] = useState("portfolio");

  // Real portfolio
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [symbol, setSymbol] = useState("");
  const [quantity, setQuantity] = useState("");
  const [buyPrice, setBuyPrice] = useState("");
  const [submitting, setSubmitting] = useState(false);

  // Paper trading sessions
  const [sessions, setSessions] = useState([]);
  const [sessionLoading, setSessionLoading] = useState(false);
  const [capital, setCapital] = useState(10000);
  const [sessionMessage, setSessionMessage] = useState("");
  const [sessionSubmitting, setSessionSubmitting] = useState(false);

  // Selected paper session
  const [selectedSessionId, setSelectedSessionId] = useState(null);
  const [paperPortfolio, setPaperPortfolio] = useState(null);
  const [paperPortfolioLoading, setPaperPortfolioLoading] = useState(false);
  const [paperPortfolioError, setPaperPortfolioError] = useState("");

  // Paper transactions
  const [paperTransactions, setPaperTransactions] = useState([]);

  // =====================================
  // LOAD REAL PORTFOLIO
  // =====================================

  const loadPortfolio = async () => {
    setLoading(true);

    try {
      const result = await getPortfolio();

      setData(result);
      setError(null);
    } catch (err) {
      console.error("Portfolio loading error:", err);
      setError("Could not load portfolio.");
    } finally {
      setLoading(false);
    }
  };

  // =====================================
  // LOAD PAPER TRADING SESSIONS
  // =====================================

  const loadSessions = async () => {
    setSessionLoading(true);

    try {
      const result = await paperTradingService.getSessions();

      if (result.success) {
        setSessions(result.sessions || []);
      } else {
        setSessionMessage(
          result.message || "Could not load sessions."
        );
      }
    } catch (err) {
      console.error("Sessions loading error:", err);

      setSessionMessage(
        err.response?.data?.detail ||
          "Could not load trading sessions."
      );
    } finally {
      setSessionLoading(false);
    }
  };

  // =====================================
  // LOAD SELECTED PAPER PORTFOLIO
  // =====================================

  const loadPaperPortfolio = async (sessionId) => {
    setPaperPortfolioLoading(true);
    setPaperPortfolioError("");

    try {
      // Activate the selected session for Milo
      await paperTradingService.activateSession(sessionId);

      const [portfolioResponse, transactionsResponse] =
        await Promise.all([
          paperTradingService.getPortfolio(sessionId),
          paperTradingService.getTransactions(sessionId),
        ]);

      setSelectedSessionId(sessionId);
      setPaperPortfolio(portfolioResponse);

      setPaperTransactions(
        transactionsResponse.transactions || []
      );
    } catch (err) {
      console.error("Paper portfolio loading error:", err);

      setPaperPortfolioError(
        err.response?.data?.detail ||
          "Unable to activate or load paper trading session."
      );
    } finally {
      setPaperPortfolioLoading(false);
    }
  };

  // =====================================
  // INITIAL LOADING
  // =====================================

  useEffect(() => {
    let cancelled = false;

    const initializePortfolio = async () => {
      const [portfolioResult, sessionsResult] =
        await Promise.allSettled([
          getPortfolio(),
          paperTradingService.getSessions(),
        ]);

      if (cancelled) return;

      if (portfolioResult.status === "fulfilled") {
        setData(portfolioResult.value);
        setError(null);
      } else {
        console.error(
          "Portfolio loading error:",
          portfolioResult.reason
        );

        setError("Could not load portfolio.");
      }

      if (sessionsResult.status === "fulfilled") {
        const result = sessionsResult.value;

        if (result.success) {
          setSessions(result.sessions || []);
        } else {
          setSessionMessage(
            result.message || "Could not load sessions."
          );
        }
      } else {
        console.error(
          "Session loading error:",
          sessionsResult.reason
        );

        setSessionMessage("Could not load trading sessions.");
      }

      setLoading(false);
      setSessionLoading(false);
    };

    initializePortfolio();

    return () => {
      cancelled = true;
    };
  }, []);

  // =====================================
  // REFRESH PAPER PORTFOLIO AFTER MILO TRADE
  // =====================================

  useEffect(() => {
    const handlePaperTradeUpdate = async () => {
      if (!selectedSessionId) return;

      try {
        const [portfolioResponse, transactionsResponse] =
          await Promise.all([
            paperTradingService.getPortfolio(selectedSessionId),
            paperTradingService.getTransactions(selectedSessionId),
          ]);

        setPaperPortfolio(portfolioResponse);

        setPaperTransactions(
          transactionsResponse.transactions || []
        );

        setPaperPortfolioError("");
        
        // Refresh session cash balances too
        const sessionsResponse =
          await paperTradingService.getSessions();

        if (sessionsResponse.success) {
          setSessions(sessionsResponse.sessions || []);
        }
      } catch (err) {
        console.error("Paper trading refresh failed:", err);

        setPaperPortfolioError(
          "Unable to refresh paper trading data."
        );
      }
    };

    window.addEventListener(
      "paper-trade-updated",
      handlePaperTradeUpdate
    );

    return () => {
      window.removeEventListener(
        "paper-trade-updated",
        handlePaperTradeUpdate
      );
    };
  }, [selectedSessionId]);

  // =====================================
  // ADD REAL HOLDING
  // =====================================

  const handleAdd = async (e) => {
    e.preventDefault();

    if (!symbol.trim() || !quantity || !buyPrice) {
      setError("Please fill in all holding details.");
      return;
    }

    if (Number(quantity) <= 0 || Number(buyPrice) <= 0) {
      setError(
        "Quantity and buy price must be greater than zero."
      );
      return;
    }

    setSubmitting(true);
    setError(null);

    try {
      await addHolding(
        symbol.trim(),
        Number(quantity),
        Number(buyPrice)
      );

      setSymbol("");
      setQuantity("");
      setBuyPrice("");

      await loadPortfolio();
    } catch (err) {
      console.error("Add holding error:", err);

      setError(
        err.response?.data?.detail ||
          "Could not add holding."
      );
    } finally {
      setSubmitting(false);
    }
  };

  // =====================================
  // DELETE REAL HOLDING
  // =====================================

  const handleDelete = async (id) => {
    try {
      await deleteHolding(id);
      await loadPortfolio();
    } catch (err) {
      console.error("Delete holding error:", err);
      setError("Could not delete holding.");
    }
  };

  // =====================================
  // CREATE PAPER TRADING SESSION
  // =====================================

  const handleCreateSession = async (e) => {
    e.preventDefault();

    if (capital < 1000 || capital > 100000) {
      setSessionMessage(
        "Capital must be between ₹1,000 and ₹1,00,000."
      );
      return;
    }

    setSessionSubmitting(true);
    setSessionMessage("");

    try {
      const result =
        await paperTradingService.createSession(Number(capital));

      if (!result.success) {
        setSessionMessage(
          result.message || "Could not create session."
        );
        return;
      }

      setSessionMessage(
        "Paper trading session created successfully!"
      );

      await loadSessions();

      // Automatically activate the new session
      if (result.session_id) {
        await loadPaperPortfolio(result.session_id);
      }
    } catch (err) {
      console.error("Create session error:", err);

      setSessionMessage(
        err.response?.data?.detail ||
          "Could not create paper trading session."
      );
    } finally {
      setSessionSubmitting(false);
    }
  };

  // =====================================
  // UI
  // =====================================

  return (
    <div className="p-6 min-h-screen text-white">

      {/* PAGE HEADER */}

      <div className="mb-7">
        <h1 className="text-2xl font-bold">
          Portfolio
        </h1>

        <p className="text-slate-400 mt-1">
          Track your investments and practice trading.
        </p>
      </div>

      {/* MAIN TABS */}

      <div className="flex gap-3 mb-8 border-b border-slate-700">

        <button
          onClick={() => setActiveTab("portfolio")}
          className={`px-5 py-3 font-semibold transition border-b-2 ${
            activeTab === "portfolio"
              ? "border-blue-500 text-blue-400"
              : "border-transparent text-slate-400 hover:text-white"
          }`}
        >
          My Portfolio
        </button>

        <button
          onClick={() => setActiveTab("paper")}
          className={`px-5 py-3 font-semibold transition border-b-2 ${
            activeTab === "paper"
              ? "border-blue-500 text-blue-400"
              : "border-transparent text-slate-400 hover:text-white"
          }`}
        >
          Paper Trading
        </button>

      </div>

      {/* ================================= */}
      {/* MY REAL PORTFOLIO */}
      {/* ================================= */}

      {activeTab === "portfolio" && (
        <div>

          {data && (
            <PortfolioCard summary={data.summary} />
          )}

          {/* ADD REAL HOLDING */}

          <div className="bg-slate-800 rounded-xl p-5 my-6">

            <h2 className="text-lg font-semibold mb-4">
              Add Real Holding
            </h2>

            <form
              onSubmit={handleAdd}
              className="flex flex-wrap gap-3"
            >

              <input
                type="text"
                value={symbol}
                onChange={(e) => setSymbol(e.target.value)}
                placeholder="Symbol (e.g. RELIANCE)"
                className="px-4 py-3 rounded-xl bg-slate-700 text-white outline-none flex-1 min-w-[160px]"
              />

              <input
                type="number"
                step="any"
                min="0"
                value={quantity}
                onChange={(e) => setQuantity(e.target.value)}
                placeholder="Quantity"
                className="px-4 py-3 rounded-xl bg-slate-700 text-white outline-none w-32"
              />

              <input
                type="number"
                step="any"
                min="0"
                value={buyPrice}
                onChange={(e) => setBuyPrice(e.target.value)}
                placeholder="Buy Price"
                className="px-4 py-3 rounded-xl bg-slate-700 text-white outline-none w-32"
              />

              <button
                type="submit"
                disabled={submitting}
                className="px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-500 font-semibold transition disabled:opacity-50"
              >
                {submitting ? "Adding..." : "Add Holding"}
              </button>

            </form>

          </div>

          {loading && (
            <p className="text-slate-400">
              Loading portfolio...
            </p>
          )}

          {error && (
            <p className="text-red-400 mb-4">
              {error}
            </p>
          )}

          {/* REAL HOLDINGS TABLE */}

          {!loading && data && data.holdings?.length > 0 && (
            <div className="bg-slate-800 rounded-xl p-6 overflow-x-auto">

              <h2 className="text-lg font-semibold mb-5">
                Real Holdings
              </h2>

              <table className="w-full text-left text-white">

                <thead>
                  <tr className="text-slate-400 text-sm border-b border-slate-700">
                    <th className="pb-3 pr-4">Symbol</th>
                    <th className="pb-3 pr-4">Qty</th>
                    <th className="pb-3 pr-4">Buy Price</th>
                    <th className="pb-3 pr-4">Current Price</th>
                    <th className="pb-3 pr-4">Current Value</th>
                    <th className="pb-3 pr-4">P&amp;L</th>
                    <th className="pb-3"></th>
                  </tr>
                </thead>

                <tbody>
                  {data.holdings.map((h) => (
                    <tr
                      key={h.id}
                      className="border-b border-slate-700/50"
                    >

                      <td className="py-3 pr-4">
                        {h.symbol}
                      </td>

                      <td className="py-3 pr-4">
                        {h.quantity}
                      </td>

                      <td className="py-3 pr-4">
                        {formatCurrency(h.buy_price)}
                      </td>

                      <td className="py-3 pr-4">
                        {formatCurrency(h.current_price)}
                      </td>

                      <td className="py-3 pr-4">
                        {formatCurrency(h.current_value)}
                      </td>

                      <td
                        className={`py-3 pr-4 ${
                          h.pnl === null
                            ? "text-slate-400"
                            : h.pnl >= 0
                            ? "text-green-400"
                            : "text-red-400"
                        }`}
                      >
                        {h.pnl !== null
                          ? `${h.pnl >= 0 ? "+" : ""}${formatCurrency(h.pnl)} (${h.pnl_percent}%)`
                          : "—"}
                      </td>

                      <td className="py-3">
                        <button
                          onClick={() => handleDelete(h.id)}
                          className="text-red-400 hover:text-red-300 text-sm"
                        >
                          Remove
                        </button>
                      </td>

                    </tr>
                  ))}
                </tbody>

              </table>

            </div>
          )}

          {!loading && data && data.holdings?.length === 0 && (
            <p className="text-slate-400">
              No real holdings yet. Add your first holding above.
            </p>
          )}

        </div>
      )}

      {/* ================================= */}
      {/* PAPER TRADING */}
      {/* ================================= */}

      {activeTab === "paper" && (
        <div>

          <div className="mb-6">
            <h2 className="text-xl font-semibold">
              Paper Trading
            </h2>

            <p className="text-slate-400 mt-1">
              Practice buying and selling stocks with virtual money.
              Your simulated investments stay separate from real holdings.
            </p>
          </div>

          {/* CREATE SESSION */}

          <div className="bg-slate-800 rounded-xl p-6 mb-6">

            <h3 className="text-lg font-semibold mb-4">
              Start a New Trading Session
            </h3>

            <form
              onSubmit={handleCreateSession}
              className="flex flex-wrap items-end gap-4"
            >

              <div className="flex-1 min-w-[200px]">

                <label className="block text-sm text-slate-400 mb-2">
                  Starting Virtual Capital (₹)
                </label>

                <input
                  type="number"
                  min="1000"
                  max="100000"
                  step="1000"
                  value={capital}
                  onChange={(e) =>
                    setCapital(Number(e.target.value))
                  }
                  className="w-full px-4 py-3 rounded-xl bg-slate-700 text-white outline-none"
                />

                <p className="text-xs text-slate-500 mt-2">
                  Minimum ₹1,000 · Maximum ₹1,00,000
                </p>

              </div>

              <button
                type="submit"
                disabled={sessionSubmitting}
                className="px-6 py-3 rounded-xl bg-green-600 hover:bg-green-500 font-semibold transition disabled:opacity-50"
              >
                {sessionSubmitting
                  ? "Creating..."
                  : "Create Session"}
              </button>

            </form>

            {sessionMessage && (
              <p className="mt-4 text-sm text-blue-400">
                {sessionMessage}
              </p>
            )}

          </div>

          {/* SESSION LIST */}

          <div className="bg-slate-800 rounded-xl p-6">

            <div className="flex justify-between items-center mb-5">

              <div>
                <h3 className="text-lg font-semibold">
                  Trading Sessions
                </h3>

                <p className="text-sm text-slate-400 mt-1">
                  Select an active session to use it with Milo.
                </p>
              </div>

              <button
                onClick={loadSessions}
                disabled={sessionLoading}
                className="px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600 text-sm transition disabled:opacity-50"
              >
                {sessionLoading ? "Refreshing..." : "Refresh"}
              </button>

            </div>

            {sessionMessage && (
              <p className="text-red-400 text-sm mb-4">
                {sessionMessage}
              </p>
            )}

            {sessionLoading && (
              <p className="text-slate-400">
                Loading sessions...
              </p>
            )}

            {!sessionLoading && sessions.length === 0 && (
              <div className="text-center py-10">
                <p className="text-slate-400">
                  No paper trading sessions found.
                </p>

                <p className="text-sm text-slate-500 mt-2">
                  Create your first session to start practicing.
                </p>
              </div>
            )}

            {!sessionLoading && sessions.length > 0 && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">

                {sessions.map((session) => {
                  const isActive = session.status === "active";

                  return (
                    <div
                      key={session.session_id}
                      onClick={() => {
                        if (isActive) {
                          loadPaperPortfolio(session.session_id);
                        }
                      }}
                      className={`bg-slate-700/60 rounded-xl p-5 border transition ${
                        isActive
                          ? "cursor-pointer hover:border-blue-400"
                          : "cursor-not-allowed opacity-60"
                      } ${
                        selectedSessionId === session.session_id
                          ? "border-blue-500"
                          : "border-slate-600"
                      }`}
                    >

                      <div className="flex justify-between items-center mb-4">

                        <h4 className="font-semibold">
                          Session #{session.session_id}
                        </h4>

                        <span
                          className={`text-xs px-3 py-1 rounded-full ${
                            isActive
                              ? "bg-green-500/20 text-green-400"
                              : "bg-slate-600 text-slate-300"
                          }`}
                        >
                          {session.status?.toUpperCase()}
                        </span>

                      </div>

                      <div className="space-y-2 text-sm">

                        <div className="flex justify-between">
                          <span className="text-slate-400">
                            Starting Capital
                          </span>

                          <span>
                            {formatCurrency(session.starting_capital)}
                          </span>
                        </div>

                        <div className="flex justify-between">
                          <span className="text-slate-400">
                            Cash Balance
                          </span>

                          <span>
                            {formatCurrency(session.cash_balance)}
                          </span>
                        </div>

                        <div className="flex justify-between">
                          <span className="text-slate-400">
                            Created
                          </span>

                          <span>
                            {session.created_at
                              ? new Date(session.created_at).toLocaleDateString()
                              : "—"}
                          </span>
                        </div>

                      </div>

                      <p className="text-xs mt-4">
                        {isActive
                          ? "Click to activate and view portfolio →"
                          : "This session is closed"}
                      </p>

                    </div>
                  );
                })}

              </div>
            )}

          </div>

          {/* SELECTED PAPER PORTFOLIO */}

          {selectedSessionId && (
            <div className="mt-8">

              <div className="flex flex-wrap justify-between items-center gap-3 mb-5">

                <div>
                  <h3 className="text-xl font-semibold">
                    Paper Portfolio
                  </h3>

                  <p className="text-sm text-slate-400 mt-1">
                    Session #{selectedSessionId}
                  </p>
                </div>

                <button
                  onClick={() =>
                    loadPaperPortfolio(selectedSessionId)
                  }
                  disabled={paperPortfolioLoading}
                  className="px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600 text-sm transition disabled:opacity-50"
                >
                  {paperPortfolioLoading
                    ? "Refreshing..."
                    : "Refresh Portfolio"}
                </button>

              </div>

              {paperPortfolioLoading && (
                <p className="text-slate-400">
                  Loading paper portfolio...
                </p>
              )}

              {paperPortfolioError && (
                <p className="text-red-400 mb-4">
                  {paperPortfolioError}
                </p>
              )}

              {paperPortfolio && !paperPortfolioLoading && (
                <>

                  {/* SUMMARY CARDS */}

                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">

                    <div className="bg-slate-800 rounded-xl p-5">
                      <p className="text-sm text-slate-400">
                        Virtual Cash
                      </p>

                      <p className="text-xl font-bold mt-2">
                        {formatCurrency(
                          paperPortfolio.session.cash_balance
                        )}
                      </p>
                    </div>

                    <div className="bg-slate-800 rounded-xl p-5">
                      <p className="text-sm text-slate-400">
                        Invested Value
                      </p>

                      <p className="text-xl font-bold mt-2">
                        {formatCurrency(
                          paperPortfolio.session.invested_value
                        )}
                      </p>
                    </div>

                    <div className="bg-slate-800 rounded-xl p-5">
                      <p className="text-sm text-slate-400">
                        Portfolio Value
                      </p>

                      <p className="text-xl font-bold mt-2">
                        {formatCurrency(
                          paperPortfolio.session.portfolio_value
                        )}
                      </p>
                    </div>

                    <div className="bg-slate-800 rounded-xl p-5">
                      <p className="text-sm text-slate-400">
                        Total P&amp;L
                      </p>

                      <p
                        className={`text-xl font-bold mt-2 ${
                          paperPortfolio.session.total_pnl >= 0
                            ? "text-green-400"
                            : "text-red-400"
                        }`}
                      >
                        {paperPortfolio.session.total_pnl >= 0
                          ? "+"
                          : ""}
                        {formatCurrency(
                          paperPortfolio.session.total_pnl
                        )}
                      </p>

                      <p className="text-xs text-slate-400 mt-1">
                        {paperPortfolio.session.return_percentage}%
                        return
                      </p>
                    </div>

                  </div>

                  {/* PAPER HOLDINGS */}

                  <div className="bg-slate-800 rounded-xl p-6 overflow-x-auto">

                    <h4 className="text-lg font-semibold mb-5">
                      Your Paper Holdings
                    </h4>

                    {paperPortfolio.holdings?.length > 0 ? (
                      <table className="w-full text-left text-white">

                        <thead>
                          <tr className="text-slate-400 text-sm border-b border-slate-700">
                            <th className="pb-3 pr-4">Stock</th>
                            <th className="pb-3 pr-4">Quantity</th>
                            <th className="pb-3 pr-4">Average Buy Price</th>
                            <th className="pb-3 pr-4">Current Price</th>
                            <th className="pb-3 pr-4">Current Value</th>
                            <th className="pb-3 pr-4">P&amp;L</th>
                          </tr>
                        </thead>

                        <tbody>
                          {paperPortfolio.holdings.map((holding) => (
                            <tr
                              key={holding.symbol}
                              className="border-b border-slate-700/50"
                            >

                              <td className="py-3 pr-4 font-medium">
                                {holding.symbol}
                              </td>

                              <td className="py-3 pr-4">
                                {holding.quantity}
                              </td>

                              <td className="py-3 pr-4">
                                {formatCurrency(
                                  holding.average_buy_price
                                )}
                              </td>

                              <td className="py-3 pr-4">
                                {formatCurrency(
                                  holding.current_price
                                )}
                              </td>

                              <td className="py-3 pr-4">
                                {formatCurrency(
                                  holding.current_value
                                )}
                              </td>

                              <td
                                className={`py-3 pr-4 ${
                                  holding.pnl === null
                                    ? "text-slate-400"
                                    : holding.pnl >= 0
                                    ? "text-green-400"
                                    : "text-red-400"
                                }`}
                              >
                                {holding.pnl !== null
                                  ? `${holding.pnl >= 0 ? "+" : ""}${formatCurrency(holding.pnl)}`
                                  : "—"}
                              </td>

                            </tr>
                          ))}
                        </tbody>

                      </table>
                    ) : (
                      <div className="text-center py-10">
                        <p className="text-slate-400">
                          No stocks purchased in this session yet.
                        </p>

                        <p className="text-sm text-slate-500 mt-2">
                          Your paper holdings will appear here after buying stocks.
                        </p>
                      </div>
                    )}

                  </div>

                  {/* PAPER TRANSACTION HISTORY */}

                  
{/* PAPER TRANSACTION HISTORY */}

<div className="bg-slate-800 rounded-xl p-6 mt-6">

  <h4 className="text-lg font-semibold mb-5">
    Paper Trading Transaction History
  </h4>

  {paperTransactions.length > 0 ? (
    <div className="overflow-x-auto">

      <table className="w-full text-left text-sm">

        <thead>
          <tr className="text-slate-400 border-b border-slate-700">
            <th className="py-3 px-3">Stock</th>
            <th className="py-3 px-3">Type</th>
            <th className="py-3 px-3">Quantity</th>
            <th className="py-3 px-3">Price</th>
            <th className="py-3 px-3">Total</th>
            <th className="py-3 px-3">Realized P&amp;L</th>
            <th className="py-3 px-3">Date</th>
          </tr>
        </thead>

        <tbody>
          {paperTransactions.map((transaction) => (
            <tr
              key={transaction.id}
              className="border-b border-slate-700/60"
            >
              <td className="py-3 px-3 font-semibold">
                {transaction.symbol}
              </td>

              <td
                className={`py-3 px-3 font-semibold ${
                  transaction.transaction_type === "BUY"
                    ? "text-green-400"
                    : "text-red-400"
                }`}
              >
                {transaction.transaction_type}
              </td>

              <td className="py-3 px-3">
                {transaction.quantity}
              </td>

              <td className="py-3 px-3">
                {formatCurrency(transaction.price)}
              </td>

              <td className="py-3 px-3">
                {formatCurrency(transaction.total_amount)}
              </td>

              <td
                className={`py-3 px-3 ${
                  transaction.transaction_type === "SELL"
                    ? transaction.realized_pnl >= 0
                      ? "text-green-400"
                      : "text-red-400"
                    : "text-slate-400"
                }`}
              >
                {transaction.transaction_type === "SELL"
                  ? formatCurrency(transaction.realized_pnl)
                  : "—"}
              </td>

              <td className="py-3 px-3 text-slate-400">
                {transaction.executed_at
                  ? new Date(
                      transaction.executed_at
                    ).toLocaleString()
                  : "—"}
              </td>
            </tr>
          ))}
        </tbody>

      </table>

    </div>
  ) : (
    <p className="text-slate-400">
      No paper trading transactions yet.
    </p>
  )}

</div>

                </>
              )}

            </div>
          )}

        </div>
      )}

    </div>
  );
};

export default Portfolio;
