
import { Bell, UserCircle, Sun, Moon } from "lucide-react";
import SearchBar from "./SearchBar";
import { useLocation } from "react-router-dom";
import { useAuth } from "../context/useAuth";
import { useTheme } from "../context/ThemeContext";

const titles = {
  "/": "Dashboard",
  "/analysis": "Analysis",
  "/ai-chat": "AI Chat",
  "/portfolio": "Portfolio",
  "/watchlist": "Watchlist",
  "/news": "News",
  "/settings": "Settings",
};

const Navbar = () => {
  const location = useLocation();
  const { user } = useAuth();
  const { darkMode, toggleTheme } = useTheme();

  const displayName =
    user?.name || user?.full_name || user?.username || "User";

  return (
    <header
  className="relative z-50 w-full h-20 px-6 flex items-center justify-between border-b transition-colors"
  style={{
    backgroundColor: "var(--card-bg)",
    color: "var(--text-color)",
    borderColor: "var(--border-color)",
  }}
>
      <div>
        <h1 className="text-xl font-bold text-[var(--text-color)]">
          📈 AI Trading Assistant
        </h1>
        <h2 className="text-sm font-semibold text-[var(--muted-text)]">
          {titles[location.pathname] || "Trading Assistant"}
        </h2>
      </div>

      <div className="w-96">
        <SearchBar />
      </div>

      <div className="flex items-center gap-5">
        <button
          onClick={toggleTheme}
          className="p-2 rounded-lg hover:bg-[var(--hover-bg)] text-[var(--text-color)]"
          title="Toggle theme"
        >
          {darkMode ? <Sun size={21} /> : <Moon size={21} />}
        </button>
        <div className="text-xl font-bold text-[var(--text-color)]"></div>
        <div className="text-[var(--text-color)] font-medium"></div>

        <Bell className="text-[var(--text-color)] cursor-pointer" />

        <div className="flex items-center gap-2">
          <UserCircle size={30} className="text-cyan-500" />
          <span className="text-[var(--text-color)] font-medium">
            {displayName}
          </span>
        </div>
      </div>
    </header>
  );
};

export default Navbar;
