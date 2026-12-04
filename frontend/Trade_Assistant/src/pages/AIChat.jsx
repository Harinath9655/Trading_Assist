
import { useState, useRef, useEffect } from "react";
import {
  sendChatMessage,
  confirmTrade,
  cancelTrade,
} from "../services/aiChatService";

import {
  Send,
  Bot,
  User,
  LoaderCircle,
  CheckCircle,
  XCircle,
  Clock,
} from "lucide-react";

const AIChat = () => {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: 'Hi! Ask me about any NSE stock, e.g. "How is RELIANCE doing?"',
    },
  ]);

  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [pendingTrade, setPendingTrade] = useState(null);
  const [tradeLoading, setTradeLoading] = useState(false);

  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, sending, pendingTrade]);

  // Send normal messages or create pending trade requests
  const handleSend = async (e) => {
    e.preventDefault();

    const text = input.trim();

    if (!text || sending || tradeLoading) return;

    setMessages((prev) => [
      ...prev,
      { role: "user", text },
    ]);

    setInput("");
    setSending(true);

    try {
      const response = await sendChatMessage(text);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text:
            response.reply ||
            "I couldn't generate a response. Please try again.",
        },
      ]);

      // Save pending trade information returned by backend
      if (
        response.success &&
        response.pending_trade?.confirmation_id
      ) {
        setPendingTrade(response.pending_trade);
      } else {
        setPendingTrade(null);
      }
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text:
            error.response?.data?.detail ||
            error.message ||
            "Unable to connect to AI Assistant. Please try again.",
        },
      ]);
    } finally {
      setSending(false);
    }
  };

  // Confirm BUY or SELL
  const handleConfirmTrade = async () => {
    if (!pendingTrade?.confirmation_id || tradeLoading) return;

    setTradeLoading(true);

    try {
      const result = await confirmTrade(
        pendingTrade.confirmation_id
      );

      setMessages((prev) => [
  ...prev,
  {
    role: "assistant",
    text:
      result.message ||
      `${pendingTrade.transaction_type} order executed successfully.`,
  },
]);

// Notify other pages that paper trading data has changed
window.dispatchEvent(
  new Event("paper-trade-updated")
);

setPendingTrade(null);

      setPendingTrade(null);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text:
            error.response?.data?.detail ||
            "Unable to execute the paper trade.",
        },
      ]);
    } finally {
      setTradeLoading(false);
    }
  };

  // Cancel pending trade
  const handleCancelTrade = async () => {
    if (!pendingTrade?.confirmation_id || tradeLoading) return;

    setTradeLoading(true);

    try {
      const result = await cancelTrade(
        pendingTrade.confirmation_id
      );

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: result.message || "Trade cancelled successfully.",
        },
      ]);

      setPendingTrade(null);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text:
            error.response?.data?.detail ||
            "Unable to cancel the pending trade.",
        },
      ]);
    } finally {
      setTradeLoading(false);
    }
  };

  return (
    <div className="p-6 flex flex-col h-full min-h-[calc(100vh-80px)]">

      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3">

          <div className="p-3 bg-blue-600/20 rounded-xl">
            <Bot className="text-blue-400" size={28} />
          </div>

          <div>
            <h1 className="text-2xl font-bold text-white">
              AI Trading Assistant
            </h1>

            <p className="text-slate-400 text-sm">
              Personalized stock market analysis and paper trading
            </p>
          </div>

        </div>
      </div>

      {/* Chat messages */}
      <div className="flex-1 bg-slate-800 rounded-xl p-6 space-y-5 overflow-y-auto mb-4 min-h-[400px]">

        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex items-start gap-3 ${
              message.role === "user"
                ? "justify-end"
                : "justify-start"
            }`}
          >

            {message.role === "assistant" && (
              <div className="p-2 bg-blue-600/20 rounded-lg">
                <Bot size={18} className="text-blue-400" />
              </div>
            )}

            <div
              className={`max-w-[80%] px-4 py-3 rounded-xl whitespace-pre-wrap break-words ${
                message.role === "user"
                  ? "bg-blue-600 text-white"
                  : "bg-slate-700 text-slate-100"
              }`}
            >
              {message.text}
            </div>

            {message.role === "user" && (
              <div className="p-2 bg-slate-700 rounded-lg">
                <User size={18} className="text-slate-300" />
              </div>
            )}

          </div>
        ))}

        {/* Pending trade confirmation card */}
        {pendingTrade && (
          <div className="max-w-md ml-10 border border-yellow-500/40 bg-slate-900 rounded-xl p-5 space-y-4">

            <div className="flex items-center gap-2 text-yellow-400">
              <Clock size={20} />

              <h3 className="font-semibold">
                Trade Confirmation Required
              </h3>
            </div>

            <div className="space-y-2 text-sm">

              <div className="flex justify-between">
                <span className="text-slate-400">Action</span>
                <span
                  className={
                    pendingTrade.transaction_type === "BUY"
                      ? "text-green-400 font-semibold"
                      : "text-red-400 font-semibold"
                  }
                >
                  {pendingTrade.transaction_type}
                </span>
              </div>

              <div className="flex justify-between">
                <span className="text-slate-400">Stock</span>
                <span className="text-white font-semibold">
                  {pendingTrade.symbol}
                </span>
              </div>

              <div className="flex justify-between">
                <span className="text-slate-400">Quantity</span>
                <span className="text-white font-semibold">
                  {pendingTrade.quantity} shares
                </span>
              </div>

              <div className="flex justify-between">
                <span className="text-slate-400">Session</span>
                <span className="text-white">
                  #{pendingTrade.session_id}
                </span>
              </div>

            </div>

            <p className="text-xs text-yellow-400">
              This request expires after five minutes.
              Confirm only if the stock and quantity are correct.
            </p>

            <div className="flex gap-3">

              <button
                type="button"
                onClick={handleConfirmTrade}
                disabled={tradeLoading}
                className="flex-1 flex items-center justify-center gap-2 px-4 py-2 rounded-lg bg-green-600 text-white hover:bg-green-500 disabled:opacity-50"
              >
                {tradeLoading ? (
                  <LoaderCircle size={16} className="animate-spin" />
                ) : (
                  <CheckCircle size={16} />
                )}

                Confirm
              </button>

              <button
                type="button"
                onClick={handleCancelTrade}
                disabled={tradeLoading}
                className="flex-1 flex items-center justify-center gap-2 px-4 py-2 rounded-lg bg-red-600 text-white hover:bg-red-500 disabled:opacity-50"
              >
                <XCircle size={16} />
                Cancel
              </button>

            </div>

          </div>
        )}

        {/* Loading indicator */}
        {sending && (
          <div className="flex items-center gap-2 text-slate-400 text-sm">
            <LoaderCircle size={16} className="animate-spin" />
            Analyzing stock data...
          </div>
        )}

        <div ref={messagesEndRef} />

      </div>

      {/* Message input */}
      <form onSubmit={handleSend} className="flex gap-3">

        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about a stock, e.g. Should I buy INFY?"
          className="w-full px-4 py-3 rounded-xl bg-slate-700 text-white outline-none border border-slate-600 focus:border-blue-500"
          disabled={sending || tradeLoading}
        />

        <button
          type="submit"
          disabled={sending || tradeLoading || !input.trim()}
          className="px-6 py-3 rounded-xl bg-blue-600 text-white font-semibold hover:bg-blue-500 transition disabled:opacity-50 flex items-center gap-2"
        >
          <Send size={18} />
          Send
        </button>

      </form>

      <p className="text-xs text-slate-500 mt-3">
        Paper trading is simulated. Market analysis is informational,
        not financial advice.
      </p>

    </div>
  );
};

export default AIChat;
