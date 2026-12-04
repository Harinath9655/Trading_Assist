
import { useEffect, useState } from "react";
import {
  SlidersHorizontal,
  UserRound,
  Bot,
  Save,
  ShieldCheck,
} from "lucide-react";

import tradingPreferencesService from "../services/tradingPreferencesService";
import accountService from "../services/accountService";
import aiPreferencesService from "../services/aiPreferencesService";

const sections = [
  { id: "trading", label: "Trading Preferences", icon: SlidersHorizontal },
  { id: "account", label: "Account Settings", icon: UserRound },
  { id: "ai", label: "AI Preferences", icon: Bot },
];

const sectors = [
  "IT",
  "Banking",
  "Pharma",
  "Automobile",
  "Energy",
  "FMCG",
  "Metals",
  "Infrastructure",
];

const inputClass =
  "w-full rounded-lg border border-slate-700 bg-slate-900 px-4 py-3 text-white outline-none focus:border-blue-500";

const labelClass = "mb-2 block text-sm text-slate-400";

export default function Settings() {
  const [activeSection, setActiveSection] = useState("trading");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const [message, setMessage] = useState("");
  const [messageType, setMessageType] = useState("success");

  const [tradingPreferences, setTradingPreferences] = useState({
    riskTolerance: "Medium",
    investmentAmount: 10000,
    tradingStyle: "Swing Trading",
    sectors: ["IT", "Banking"],
  });

  const [account, setAccount] = useState({
    name: "",
    email: "",
    currentPassword: "",
    newPassword: "",
    confirmPassword: "",
  });

  const [aiPreferences, setAiPreferences] = useState({
    recommendationStyle: "Balanced",
    technicalAnalysis: true,
    newsAnalysis: true,
    explanationLevel: "Detailed",
  });

  useEffect(() => {
    loadSettings();
  }, []);

  const showMessage = (text, type = "success") => {
    setMessage(text);
    setMessageType(type);
  };

  const loadSettings = async () => {
    setLoading(true);

    try {
      const [tradingResult, accountResult, aiResult] =
        await Promise.allSettled([
          tradingPreferencesService.getPreferences(),
          accountService.getProfile(),
          aiPreferencesService.getPreferences(),
        ]);

      if (tradingResult.status === "fulfilled") {
        const data = tradingResult.value.data;

        if (data) {
          setTradingPreferences({
            riskTolerance: data.risk_level || "Medium",
            investmentAmount: data.investment_amount ?? 10000,
            tradingStyle: data.trading_style || "Swing Trading",
            sectors: data.preferred_sectors || ["IT", "Banking"],
          });
        }
      }

      if (accountResult.status === "fulfilled") {
        const data = accountResult.value;

        setAccount((previous) => ({
          ...previous,
          name: data.name || "",
          email: data.email || "",
        }));
      }

      if (aiResult.status === "fulfilled") {
        const data = aiResult.value.data;

        if (data) {
          setAiPreferences({
            recommendationStyle:
              data.recommendation_style || "Balanced",
            technicalAnalysis: data.technical_analysis ?? true,
            newsAnalysis: data.news_analysis ?? true,
            explanationLevel: data.explanation_level || "Detailed",
          });
        }
      }

      const failedRequests = [
        tradingResult,
        accountResult,
        aiResult,
      ].filter((result) => result.status === "rejected");

      if (failedRequests.length > 0) {
        console.error("Some settings could not be loaded:", failedRequests);
        showMessage(
          "Some settings could not be loaded. Please check your connection.",
          "error"
        );
      }
    } catch (error) {
      console.error("Settings loading error:", error);
      showMessage("Unable to load settings.", "error");
    } finally {
      setLoading(false);
    }
  };

  const handleTradingChange = (field, value) => {
    setTradingPreferences((previous) => ({
      ...previous,
      [field]: value,
    }));
  };

  const handleSectorChange = (sector) => {
    setTradingPreferences((previous) => {
      const selected = previous.sectors.includes(sector);

      return {
        ...previous,
        sectors: selected
          ? previous.sectors.filter((item) => item !== sector)
          : [...previous.sectors, sector],
      };
    });
  };

  const handleAccountChange = (field, value) => {
    setAccount((previous) => ({
      ...previous,
      [field]: value,
    }));
  };

  const handleAIChange = (field, value) => {
    setAiPreferences((previous) => ({
      ...previous,
      [field]: value,
    }));
  };

  const saveTradingPreferences = async () => {
    const payload = {
      trading_style: tradingPreferences.tradingStyle,
      risk_level: tradingPreferences.riskTolerance,
      investment_amount: Number(tradingPreferences.investmentAmount),
      preferred_sectors: tradingPreferences.sectors,
    };

    await tradingPreferencesService.savePreferences(payload);
  };

  const saveAccountSettings = async () => {
    if (!account.name.trim() || !account.email.trim()) {
      throw new Error("Name and email are required.");
    }

    await accountService.updateProfile({
      name: account.name.trim(),
      email: account.email.trim(),
    });

    if (
      account.currentPassword ||
      account.newPassword ||
      account.confirmPassword
    ) {
      if (
        !account.currentPassword ||
        !account.newPassword ||
        !account.confirmPassword
      ) {
        throw new Error("Please complete all password fields.");
      }

      if (account.newPassword.length < 8) {
        throw new Error("New password must contain at least 8 characters.");
      }

      if (account.newPassword !== account.confirmPassword) {
        throw new Error("New passwords do not match.");
      }

      await accountService.changePassword({
        current_password: account.currentPassword,
        new_password: account.newPassword,
      });

      setAccount((previous) => ({
        ...previous,
        currentPassword: "",
        newPassword: "",
        confirmPassword: "",
      }));
    }
  };

  const saveAIPreferences = async () => {
    const payload = {
      recommendation_style: aiPreferences.recommendationStyle,
      technical_analysis: aiPreferences.technicalAnalysis,
      news_analysis: aiPreferences.newsAnalysis,
      explanation_level: aiPreferences.explanationLevel,
    };

    await aiPreferencesService.savePreferences(payload);
  };

  const handleSave = async () => {
    setSaving(true);
    setMessage("");

    try {
      if (activeSection === "trading") {
        await saveTradingPreferences();
        showMessage("Trading preferences saved successfully.");
      } else if (activeSection === "account") {
        await saveAccountSettings();
        showMessage("Account settings saved successfully.");
      } else if (activeSection === "ai") {
        await saveAIPreferences();
        showMessage("AI preferences saved successfully.");
      }
    } catch (error) {
      console.error("Settings save error:", error);

      const detail =
        error.response?.data?.detail ||
        error.message ||
        "Unable to save settings.";

      showMessage(detail, "error");
    } finally {
      setSaving(false);
    }
  };

  const renderTradingPreferences = () => (
    <div className="space-y-8">
      <div>
        <h2 className="text-xl font-semibold">Trading Preferences</h2>
        <p className="mt-1 text-sm text-slate-400">
          Customize your trading strategy and investment preferences.
        </p>
      </div>

      <div>
        <label className={labelClass}>Risk Tolerance</label>
        <div className="grid grid-cols-3 gap-3">
          {["Low", "Medium", "High"].map((risk) => (
            <button
              key={risk}
              onClick={() =>
                handleTradingChange("riskTolerance", risk)
              }
              className={`rounded-lg border p-3 transition ${
                tradingPreferences.riskTolerance === risk
                  ? "border-blue-500 bg-blue-500/10 text-blue-400"
                  : "border-slate-700 bg-slate-900 text-slate-400 hover:border-slate-500"
              }`}
            >
              {risk}
            </button>
          ))}
        </div>
      </div>

      <div>
        <label className={labelClass}>Investment Amount (₹)</label>
        <input
          type="number"
          min="1"
          className={inputClass}
          value={tradingPreferences.investmentAmount}
          onChange={(e) =>
            handleTradingChange("investmentAmount", e.target.value)
          }
        />
      </div>

      <div>
        <label className={labelClass}>Trading Style</label>
        <select
          className={inputClass}
          value={tradingPreferences.tradingStyle}
          onChange={(e) =>
            handleTradingChange("tradingStyle", e.target.value)
          }
        >
          <option>Intraday Trading</option>
          <option>Swing Trading</option>
          <option>Long-term Investing</option>
        </select>
      </div>

      <div>
        <label className={labelClass}>Preferred Sectors</label>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          {sectors.map((sector) => (
            <label
              key={sector}
              className="flex cursor-pointer items-center gap-2 rounded-lg border border-slate-700 bg-slate-900 p-3 text-sm text-slate-300"
            >
              <input
                type="checkbox"
                checked={tradingPreferences.sectors.includes(sector)}
                onChange={() => handleSectorChange(sector)}
                className="accent-blue-500"
              />
              {sector}
            </label>
          ))}
        </div>
      </div>
    </div>
  );

  const renderAccountSettings = () => (
    <div className="space-y-8">
      <div>
        <h2 className="text-xl font-semibold">Account Settings</h2>
        <p className="mt-1 text-sm text-slate-400">
          Manage your profile and account security.
        </p>
      </div>

      <div className="space-y-4">
        <h3 className="flex items-center gap-2 font-medium">
          <UserRound size={18} />
          Profile Information
        </h3>

        <div>
          <label className={labelClass}>Full Name</label>
          <input
            type="text"
            className={inputClass}
            value={account.name}
            onChange={(e) =>
              handleAccountChange("name", e.target.value)
            }
            placeholder="Enter your name"
          />
        </div>

        <div>
          <label className={labelClass}>Email Address</label>
          <input
            type="email"
            className={inputClass}
            value={account.email}
            onChange={(e) =>
              handleAccountChange("email", e.target.value)
            }
            placeholder="Enter your email"
          />
        </div>
      </div>

      <div className="border-t border-slate-700 pt-6">
        <h3 className="mb-4 flex items-center gap-2 font-medium">
          <ShieldCheck size={18} />
          Change Password
        </h3>

        <div className="space-y-4">
          <div>
            <label className={labelClass}>Current Password</label>
            <input
              type="password"
              className={inputClass}
              value={account.currentPassword}
              onChange={(e) =>
                handleAccountChange("currentPassword", e.target.value)
              }
              placeholder="Enter current password"
            />
          </div>

          <div>
            <label className={labelClass}>New Password</label>
            <input
              type="password"
              className={inputClass}
              value={account.newPassword}
              onChange={(e) =>
                handleAccountChange("newPassword", e.target.value)
              }
              placeholder="Enter new password"
            />
          </div>

          <div>
            <label className={labelClass}>Confirm New Password</label>
            <input
              type="password"
              className={inputClass}
              value={account.confirmPassword}
              onChange={(e) =>
                handleAccountChange("confirmPassword", e.target.value)
              }
              placeholder="Confirm new password"
            />
          </div>
        </div>
      </div>
    </div>
  );

  const renderAIPreferences = () => (
    <div className="space-y-8">
      <div>
        <h2 className="text-xl font-semibold">AI Preferences</h2>
        <p className="mt-1 text-sm text-slate-400">
          Customize how your AI trading assistant analyzes the market
          and presents recommendations.
        </p>
      </div>

      <div>
        <label className={labelClass}>Recommendation Style</label>
        <select
          className={inputClass}
          value={aiPreferences.recommendationStyle}
          onChange={(e) =>
            handleAIChange("recommendationStyle", e.target.value)
          }
        >
          <option>Conservative</option>
          <option>Balanced</option>
          <option>Aggressive</option>
        </select>
        <p className="mt-2 text-xs text-slate-500">
          Choose the risk approach used when generating recommendations.
        </p>
      </div>

      <div className="space-y-4">
        <label className={labelClass}>Analysis Sources</label>

        <label className="flex items-center justify-between rounded-lg border border-slate-700 bg-slate-900 p-4">
          <div>
            <p className="font-medium">Technical Analysis</p>
            <p className="mt-1 text-sm text-slate-400">
              Use indicators and price patterns in analysis.
            </p>
          </div>
          <input
            type="checkbox"
            checked={aiPreferences.technicalAnalysis}
            onChange={(e) =>
              handleAIChange("technicalAnalysis", e.target.checked)
            }
            className="h-5 w-5 accent-blue-500"
          />
        </label>

        <label className="flex items-center justify-between rounded-lg border border-slate-700 bg-slate-900 p-4">
          <div>
            <p className="font-medium">News Analysis</p>
            <p className="mt-1 text-sm text-slate-400">
              Include relevant financial news and market updates.
            </p>
          </div>
          <input
            type="checkbox"
            checked={aiPreferences.newsAnalysis}
            onChange={(e) =>
              handleAIChange("newsAnalysis", e.target.checked)
            }
            className="h-5 w-5 accent-blue-500"
          />
        </label>
      </div>

      <div>
        <label className={labelClass}>Explanation Detail</label>
        <select
          className={inputClass}
          value={aiPreferences.explanationLevel}
          onChange={(e) =>
            handleAIChange("explanationLevel", e.target.value)
          }
        >
          <option>Brief</option>
          <option>Detailed</option>
          <option>Advanced</option>
        </select>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen p-6 text-white">
      <div className="mb-8">
        <h1 className="text-2xl font-bold">Settings</h1>
        <p className="mt-2 text-sm text-slate-400">
          Manage your trading, account, and AI preferences.
        </p>
      </div>

      {message && (
        <div
          className={`mb-6 rounded-lg border p-4 text-sm ${
            messageType === "error"
              ? "border-red-500/30 bg-red-500/10 text-red-400"
              : "border-green-500/30 bg-green-500/10 text-green-400"
          }`}
        >
          {message}
        </div>
      )}

      {loading ? (
        <div className="rounded-xl border border-slate-800 bg-slate-900 p-8 text-center text-slate-400">
          Loading settings...
        </div>
      ) : (
        <div className="grid gap-6 lg:grid-cols-[250px_1fr]">
          <aside className="h-fit rounded-xl border border-slate-800 bg-slate-900 p-3">
            <nav className="space-y-2">
              {sections.map((section) => {
                const Icon = section.icon;

                return (
                  <button
                    key={section.id}
                    onClick={() => {
                      setActiveSection(section.id);
                      setMessage("");
                    }}
                    className={`flex w-full items-center gap-3 rounded-lg px-4 py-3 text-left text-sm transition ${
                      activeSection === section.id
                        ? "bg-blue-600/15 text-blue-400"
                        : "text-slate-400 hover:bg-slate-800 hover:text-white"
                    }`}
                  >
                    <Icon size={18} />
                    {section.label}
                  </button>
                );
              })}
            </nav>
          </aside>

          <main className="rounded-xl border border-slate-800 bg-slate-900 p-6">
            {activeSection === "trading" && renderTradingPreferences()}
            {activeSection === "account" && renderAccountSettings()}
            {activeSection === "ai" && renderAIPreferences()}

            <div className="mt-8 flex justify-end border-t border-slate-800 pt-6">
              <button
                onClick={handleSave}
                disabled={saving}
                className="flex items-center gap-2 rounded-lg bg-blue-600 px-6 py-3 font-medium text-white transition hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <Save size={18} />
                {saving ? "Saving..." : "Save Settings"}
              </button>
            </div>
          </main>
        </div>
      )}
    </div>
  );
}
