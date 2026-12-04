
import {
  LayoutDashboard,
  ChartCandlestick,
  Bot,
  BriefcaseBusiness,
  Star,
  Newspaper,
  Settings,
} from "lucide-react";

import { NavLink } from "react-router-dom";

const menuItems = [
  { icon: LayoutDashboard, label: "Dashboard", path: "/" },
  { icon: ChartCandlestick, label: "Analysis", path: "/analysis" },
  { icon: Bot, label: "AI Chat", path: "/ai-chat" },
  { icon: BriefcaseBusiness, label: "Portfolio", path: "/portfolio" },
  { icon: Star, label: "Watchlist", path: "/watchlist" },
  { icon: Newspaper, label: "News", path: "/news" },
  { icon: Settings, label: "Settings", path: "/settings" },
];

const Sidebar = () => {
  return (
    <aside
      className="w-64 min-w-64 min-h-screen border-r p-6 transition-colors"
      style={{
        backgroundColor: "var(--card-bg)",
        borderColor: "var(--border-color)",
        color: "var(--text-color)",
      }}
    >
      <h1 className="text-2xl font-bold text-cyan-500 mb-10">
        📈 AI Trading
      </h1>

      <nav className="space-y-2">
        {menuItems.map((item) => {
          const Icon = item.icon;

          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center gap-3 p-3 rounded-lg transition-colors ${
                  isActive
                    ? "bg-cyan-500 text-white"
                    : "hover:bg-[var(--hover-bg)]"
                }`
              }
              style={({ isActive }) =>
                isActive ? {} : { color: "var(--text-color)" }
              }
            >
              <Icon size={20} />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>
    </aside>
  );
};

export default Sidebar;
