import { useState } from "react";
import { getCompanyNews } from "../services/newsService";

const News = () => {
  const [company, setCompany] = useState("");
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!company.trim()) return;

    setLoading(true);
    setError(null);

    try {
      const data = await getCompanyNews(company.trim());
      setReport(data);
    } catch (err) {
      setError("Could not load news right now. Please try again.");
      setReport(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold text-white mb-6">Company News</h1>

      <form onSubmit={handleSearch} className="flex gap-3 mb-6">
        <input
          type="text"
          value={company}
          onChange={(e) => setCompany(e.target.value)}
          placeholder="Search company (e.g. Reliance, Infosys)..."
          className="w-full px-4 py-3 rounded-xl bg-slate-700 text-white outline-none"
        />
        <button
          type="submit"
          className="px-6 py-3 rounded-xl bg-blue-600 text-white font-semibold hover:bg-blue-500 transition"
        >
          Search
        </button>
      </form>

      {loading && <p className="text-slate-400">Loading news...</p>}
      {error && <p className="text-red-400">{error}</p>}

      {report && (
        <div className="bg-slate-800 rounded-xl p-6">
          <div className="flex items-center justify-between mb-5">
            <h2 className="text-xl font-bold text-white">{report.company}</h2>
            <div className="flex gap-4 text-sm">
              <span className="text-green-400">
                Positive: {report.sentiment.positive}
              </span>
              <span className="text-red-400">
                Negative: {report.sentiment.negative}
              </span>
              <span className="text-slate-400">
                Neutral: {report.sentiment.neutral}
              </span>
            </div>
          </div>

          {report.news.length === 0 ? (
            <p className="text-slate-400">No news found.</p>
          ) : (
            <ul className="space-y-4">
              {report.news.map((article, i) => (
                <li key={i} className="border-b border-slate-700 pb-4">
                  <a
                    href={article.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-white font-semibold hover:underline"
                  >
                    {article.title}
                  </a>
                  <p className="text-slate-400 text-sm mt-1">
                    {article.source} &middot; {article.published}
                  </p>
                  {article.description && (
                    <p className="text-slate-300 text-sm mt-2">
                      {article.description}
                    </p>
                  )}
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
};

export default News;
