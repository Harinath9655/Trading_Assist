
import {
  createContext,
  useState,
  useEffect,
  useCallback
} from "react";

import {
  loginUser,
  registerUser,
  getToken,
  getStoredUser
} from "../services/authService";

import api from "../services/api";

export const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(() => getStoredUser());
  const [token, setToken] = useState(() => getToken());
  const [isInitializing, setIsInitializing] = useState(true);

  const isAuthenticated = Boolean(token);

  // Synchronize authentication state with Axios.
  useEffect(() => {
    const handleTokenRefresh = (event) => {
      setToken(event.detail);
    };

    const handleSessionExpired = () => {
      localStorage.removeItem("access_token");
      localStorage.removeItem("user");

      setToken(null);
      setUser(null);
    };

    window.addEventListener(
      "access-token-refreshed",
      handleTokenRefresh
    );

    window.addEventListener(
      "auth-session-expired",
      handleSessionExpired
    );

    return () => {
      window.removeEventListener(
        "access-token-refreshed",
        handleTokenRefresh
      );

      window.removeEventListener(
        "auth-session-expired",
        handleSessionExpired
      );
    };
  }, []);

  // Restore session after page reload.
  useEffect(() => {
    let mounted = true;

    const restoreSession = async () => {
      try {
        let currentToken = getToken();

        if (currentToken) {
          const profile = await api.get("/auth/me");

          if (!mounted) return;

          setUser(profile.data.user);
          setToken(getToken());
        } else {
          const response = await api.post("/auth/refresh");

          if (!mounted) return;

          currentToken = response.data.access_token;

          if (!currentToken) {
            throw new Error("Access token missing");
          }

          localStorage.setItem("access_token", currentToken);

          setToken(currentToken);

          window.dispatchEvent(
            new CustomEvent("access-token-refreshed", {
              detail: currentToken
            })
          );

          const profile = await api.get("/auth/me");

          if (!mounted) return;

          setUser(profile.data.user);
        }
      } catch (error) {
        if (mounted) {
          localStorage.removeItem("access_token");
          localStorage.removeItem("user");

          setToken(null);
          setUser(null);
        }
      } finally {
        if (mounted) {
          setIsInitializing(false);
        }
      }
    };

    restoreSession();

    return () => {
      mounted = false;
    };
  }, []);

  // Normal email/password login.
  const login = useCallback(async (credentials) => {
    const response = await loginUser(credentials);

    setUser(response.user);
    setToken(response.access_token);

    return response;
  }, []);

  // Google login session.
  const setGoogleSession = useCallback((response) => {
    localStorage.setItem(
      "access_token",
      response.access_token
    );

    localStorage.setItem(
      "user",
      JSON.stringify(response.user)
    );

    setToken(response.access_token);
    setUser(response.user);
  }, []);

  // Register account.
  const register = useCallback(async (userData) => {
    return registerUser(userData);
  }, []);

  // Logout.
  const logout = useCallback(async () => {
    try {
      await api.post("/auth/logout");
    } catch (error) {
      console.error("Logout request failed:", error);
    } finally {
      localStorage.removeItem("access_token");
      localStorage.removeItem("user");

      setToken(null);
      setUser(null);
    }
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated,
        isInitializing,
        login,
        register,
        logout,
        setGoogleSession
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};
