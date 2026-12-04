
import { useState } from "react";

const PaperTrading = () => {
  const [capital, setCapital] = useState(10000);

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-3xl font-bold">
          Paper Trading
        </h1>
        <p className="text-gray-400 mt-2">
          Practice stock trading with virtual money.
        </p>
      </div>

      <div className="max-w-md rounded-xl p-6 border border-slate-700 bg-slate-900">
        <h2 className="text-xl font-semibold mb-4">
          Start Trading Session
        </h2>

        <label className="block text-sm mb-2">
          Starting Capital (₹)
        </label>

        <input
          type="number"
          min="1000"
          max="100000"
          value={capital}
          onChange={(e) => setCapital(Number(e.target.value))}
          className="w-full p-3 rounded-lg bg-slate-800 border border-slate-600 text-white outline-none"
        />

        <p className="text-sm text-gray-400 mt-2">
          Minimum ₹1,000 | Maximum ₹1,00,000
        </p>

        <button
          disabled={capital < 1000 || capital > 100000}
          className="w-full mt-5 bg-cyan-500 hover:bg-cyan-600 disabled:opacity-50 text-white font-semibold py-3 rounded-lg"
        >
          Start Paper Trading
        </button>
      </div>
    </div>
  );
};

export default PaperTrading;
