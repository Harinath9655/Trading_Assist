
import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api";
const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
});

const refreshClient = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
});

// Attach access token to normal API requests.
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("access_token");

    if (token) {
      config.headers = config.headers || {};
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error)
);

// Automatically refresh expired access tokens.
let refreshPromise = null;

api.interceptors.response.use(
  (response) => response,

  async (error) => {
    const originalRequest = error.config;

    if (!error.response || !originalRequest) {
      return Promise.reject(error);
    }

    const status = error.response.status;
    const requestUrl = originalRequest.url || "";

    const isAuthRequest = [
      "/auth/login",
      "/auth/register",
      "/auth/google",
      "/auth/refresh",
      "/auth/logout",
    ].some((endpoint) => requestUrl.includes(endpoint));

    if (
      status !== 401 ||
      originalRequest._retry ||
      isAuthRequest
    ) {
      return Promise.reject(error);
    }

    originalRequest._retry = true;

    try {
      // Share one refresh request across simultaneous failures.
      if (!refreshPromise) {
        refreshPromise = refreshClient
          .post("/auth/refresh")
          .then((response) => {
            const newToken = response.data.access_token;

            if (!newToken) {
              throw new Error("Access token missing");
            }

            localStorage.setItem("access_token", newToken);

            window.dispatchEvent(
              new CustomEvent("access-token-refreshed", {
                detail: newToken,
              })
            );

            return newToken;
          })
          .finally(() => {
            refreshPromise = null;
          });
      }

      const newToken = await refreshPromise;

      originalRequest.headers = originalRequest.headers || {};
      originalRequest.headers.Authorization = `Bearer ${newToken}`;

      return api(originalRequest);

    } catch (refreshError) {
      localStorage.removeItem("access_token");

      window.dispatchEvent(
        new Event("auth-session-expired")
      );

      return Promise.reject(refreshError);
    }
  }
);

export default api;
