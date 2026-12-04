
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { GoogleLogin } from "@react-oauth/google";

import { useAuth } from "../context/useAuth";
import api from "../services/api";

const Login = () => {
  const {
    login,
    setGoogleSession
  } = useAuth();

  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    email: "",
    password: ""
  });

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [googleLoading, setGoogleLoading] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  // Email/password login.
  const handleSubmit = async (e) => {
    e.preventDefault();

    setError("");
    setLoading(true);

    try {
      await login(formData);

      navigate("/", { replace: true });
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Login failed. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  // Google login.
  const handleGoogleSuccess = async (credentialResponse) => {
    setError("");
    setGoogleLoading(true);

    try {
      if (!credentialResponse.credential) {
        throw new Error("Google did not provide a credential.");
      }

      const response = await api.post("/auth/google", {
        credential: credentialResponse.credential
      });

      setGoogleSession(response.data);

      navigate("/", { replace: true });
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.message ||
        "Google login failed. Please try again."
      );
    } finally {
      setGoogleLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-950 px-4">

      <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl p-8 shadow-xl">

        {/* Header */}
        <div className="text-center mb-8">

          <h1 className="text-3xl font-bold text-white">
            Trade Assistant
          </h1>

          <p className="text-slate-400 mt-2">
            Welcome back! Sign in to continue.
          </p>

        </div>

        {/* Email Login */}
        <form onSubmit={handleSubmit} className="space-y-5">

          <div>

            <label className="block text-sm text-slate-300 mb-2">
              Email Address
            </label>

            <input
              type="email"
              name="email"
              value={formData.email}
              onChange={handleChange}
              placeholder="Enter your email"
              required
              className="w-full bg-slate-800 border border-slate-700 rounded-lg px-4 py-3 text-white outline-none focus:border-blue-500"
            />

          </div>

          <div>

            <label className="block text-sm text-slate-300 mb-2">
              Password
            </label>

            <input
              type="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              placeholder="Enter your password"
              required
              className="w-full bg-slate-800 border border-slate-700 rounded-lg px-4 py-3 text-white outline-none focus:border-blue-500"
            />

          </div>

          {error && (
            <p className="text-red-400 text-sm">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading || googleLoading}
            className="w-full bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-semibold py-3 rounded-lg transition"
          >
            {loading ? "Signing in..." : "Sign In"}
          </button>

        </form>

        {/* Divider */}
        <div className="flex items-center gap-3 my-6">

          <div className="flex-1 h-px bg-slate-700" />

          <span className="text-slate-500 text-sm">
            OR
          </span>

          <div className="flex-1 h-px bg-slate-700" />

        </div>

        {/* Google Login */}
        <div className="flex justify-center">

          {googleLoading ? (
            <p className="text-slate-300 text-sm">
              Connecting to Google...
            </p>
          ) : (
            <GoogleLogin
              onSuccess={handleGoogleSuccess}
              onError={() => {
                setError("Google Sign-In was unsuccessful.");
              }}
              theme="outline"
              size="large"
              text="continue_with"
              shape="rectangular"
              width="320"
            />
          )}

        </div>

        {/* Registration Link */}
        <p className="text-center text-slate-400 mt-6 text-sm">

          Don't have an account?{" "}

          <Link
            to="/register"
            className="text-blue-400 hover:text-blue-300"
          >
            Create Account
          </Link>

        </p>

      </div>

    </div>
  );
};

export default Login;
