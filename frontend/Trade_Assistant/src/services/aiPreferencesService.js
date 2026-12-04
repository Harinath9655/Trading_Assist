
import api from "./api";

const aiPreferencesService = {
  getPreferences: async () => {
    const response = await api.get("/ai-preferences/");
    return response.data;
  },

  savePreferences: async (preferences) => {
    const response = await api.post("/ai-preferences/", preferences);
    return response.data;
  },

  updatePreferences: async (preferences) => {
    const response = await api.put("/ai-preferences/", preferences);
    return response.data;
  },
};

export default aiPreferencesService;
