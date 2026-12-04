const PortfolioCard = ({ summary }) => {
  if (!summary) return null;

  const isProfit = summary.total_pnl >= 0;

  return (
    <div className="bg-slate-800 rounded-xl p-6 grid grid-cols-1 sm:grid-cols-3 gap-4">
      <div>
        <p className="text-slate-400 text-sm">Invested</p>
        <p className="text-white text-xl font-bold">
          ₹{summary.total_invested.toLocaleString()}
        </p>
      </div>

      <div>
        <p className="text-slate-400 text-sm">Current Value</p>
        <p className="text-white text-xl font-bold">
          ₹{summary.total_current_value.toLocaleString()}
        </p>
      </div>

      <div>
        <p className="text-slate-400 text-sm">Total P&amp;L</p>
        <p
          className={`text-xl font-bold ${
            isProfit ? "text-green-400" : "text-red-400"
          }`}
        >
          {isProfit ? "+" : ""}₹{summary.total_pnl.toLocaleString()}
        </p>
      </div>
    </div>
  );
};

export default PortfolioCard;
