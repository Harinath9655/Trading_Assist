
import api from "./api";

const tradingPreferencesService = {
  // Retrieve saved preferences
  getPreferences: async () => {
    const response = await api.get("/trading-preferences/");
    return response.data;
  },

  // Save or update preferences
  savePreferences: async (preferences) => {
    const response = await api.post(
      "/trading-preferences/",
      preferences
    );
    return response.data;
  },

  // Update existing preferences
  updatePreferences: async (preferences) => {
    const response = await api.put(
      "/trading-preferences/",
      preferences
    );
    return response.data;
  },
};

export default tradingPreferencesService;
