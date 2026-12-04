
import api from "./api";

const paperTradingService = {
  // Create a new paper trading session
  createSession: async (startingCapital) => {
    const response = await api.post("/paper-trading/sessions", {
      starting_capital: startingCapital,
    });
    return response.data;
  },

  // Get all sessions
  getSessions: async () => {
    const response = await api.get("/paper-trading/sessions");
    return response.data;
  },

  // Activate selected session for Milo
  activateSession: async (sessionId) => {
    const response = await api.post(
      `/paper-trading/sessions/${sessionId}/activate`
    );
    return response.data;
  },

  // Buy stocks
  buyStock: async (sessionId, symbol, quantity) => {
    const response = await api.post(
      `/paper-trading/sessions/${sessionId}/buy`,
      { symbol, quantity }
    );
    return response.data;
  },

  // Sell stocks
  sellStock: async (sessionId, symbol, quantity) => {
    const response = await api.post(
      `/paper-trading/sessions/${sessionId}/sell`,
      { symbol, quantity }
    );
    return response.data;
  },

  // Get portfolio
  getPortfolio: async (sessionId) => {
    const response = await api.get(
      `/paper-trading/sessions/${sessionId}/portfolio`
    );
    return response.data;
  },

  // Get transaction history
  getTransactions: async (sessionId) => {
    const response = await api.get(
      `/paper-trading/sessions/${sessionId}/transactions`
    );
    return response.data;
  },

  // Get performance history
  getPerformance: async (sessionId) => {
    const response = await api.get(
      `/paper-trading/sessions/${sessionId}/performance`
    );
    return response.data;
  },

  // Get trading statistics
  getStatistics: async (sessionId) => {
    const response = await api.get(
      `/paper-trading/sessions/${sessionId}/statistics`
    );
    return response.data;
  },

  // Save portfolio snapshot
  saveSnapshot: async (sessionId) => {
    const response = await api.post(
      `/paper-trading/sessions/${sessionId}/snapshot`
    );
    return response.data;
  },

  // Close trading session
  closeSession: async (sessionId) => {
    const response = await api.post(
      `/paper-trading/sessions/${sessionId}/close`
    );
    return response.data;
  },
};

export default paperTradingService;
