
import api from "./api";

const accountService = {
  // Get logged-in user's profile
  getProfile: async () => {
    const response = await api.get("/auth/me");
    return response.data;
  },

  // Update name and email
  updateProfile: async (profileData) => {
    const response = await api.put(
      "/auth/profile",
      profileData
    );
    return response.data;
  },

  // Change password
  changePassword: async (passwordData) => {
    const response = await api.put(
      "/auth/change-password",
      passwordData
    );
    return response.data;
  },
};

export default accountService;
