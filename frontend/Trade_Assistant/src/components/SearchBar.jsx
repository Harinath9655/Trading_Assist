
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Search } from "lucide-react";

const SearchBar = () => {
  const [symbol, setSymbol] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleSearch = (e) => {
    e.preventDefault();

    let stockSymbol = symbol.trim().toUpperCase();

    if (!stockSymbol) {
      setError("Please enter a stock symbol");
      return;
    }

    // Accept RELIANCE or RELIANCE.NS
    if (!stockSymbol.endsWith(".NS")) {
      stockSymbol += ".NS";
    }

    if (!/^[A-Z0-9&.-]+\.NS$/.test(stockSymbol)) {
      setError("Enter a valid NSE stock symbol");
      return;
    }

    setError("");
    navigate(`/analysis?symbol=${encodeURIComponent(stockSymbol)}`);
  };

  return (
    <div className="w-full">
      <form
        onSubmit={handleSearch}
        className="flex items-center gap-2"
      >
        <div className="flex flex-1 items-center gap-2 rounded-lg border border-[var(--border-color)] bg-[var(--input-bg)] px-3">
          <Search size={18} className="text-[var(--muted-text)]" />

          <input
            type="text"
            value={symbol}
            onChange={(e) => setSymbol(e.target.value)}
            placeholder="Search NSE stock..."
            className="w-full bg-transparent py-3 text-sm text-[var(--text-color)] outline-none"
          />
        </div>

        <button
          type="submit"
          className="rounded-lg bg-cyan-600 px-4 py-3 text-sm font-medium text-white hover:bg-cyan-700 transition"
        >
          Search
        </button>
      </form>

      {error && (
        <p className="mt-1 text-xs text-red-500">{error}</p>
      )}
    </div>
  );
};

export default SearchBar;
