
import { Routes, Route, Navigate } from "react-router-dom";

import MainLayout from "./layouts/MainLayout";
import { useAuth } from "./context/useAuth";

import Login from "./pages/Login";
import Register from "./pages/Register";

import Dashboard from "./pages/Dashboard";
import Analysis from "./pages/Analysis";
import AIChat from "./pages/AIChat";
import Portfolio from "./pages/Portfolio";
import News from "./pages/News";
import Settings from "./pages/Settings";
import Watchlist from "./pages/Watchlist";


function LoadingScreen() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-950">
      <div className="text-center">
        <div className="w-10 h-10 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto mb-4" />

        <p className="text-slate-300">
          Restoring your session...
        </p>
      </div>
    </div>
  );
}


function ProtectedLayout({ children }) {
  const { isAuthenticated, isInitializing } = useAuth();

  if (isInitializing) {
    return <LoadingScreen />;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <MainLayout>{children}</MainLayout>;
}


function PublicRoute({ children }) {
  const { isAuthenticated, isInitializing } = useAuth();

  if (isInitializing) {
    return <LoadingScreen />;
  }

  if (isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  return children;
}


function App() {
  const { isInitializing } = useAuth();

  if (isInitializing) {
    return <LoadingScreen />;
  }

  return (
    <Routes>

      {/* Public routes */}

      <Route
        path="/login"
        element={
          <PublicRoute>
            <Login />
          </PublicRoute>
        }
      />

      <Route
        path="/register"
        element={
          <PublicRoute>
            <Register />
          </PublicRoute>
        }
      />

      {/* Protected routes */}

      <Route
        path="/"
        element={
          <ProtectedLayout>
            <Dashboard />
          </ProtectedLayout>
        }
      />

      <Route
        path="/analysis"
        element={
          <ProtectedLayout>
            <Analysis />
          </ProtectedLayout>
        }
      />

      <Route
        path="/ai-chat"
        element={
          <ProtectedLayout>
            <AIChat />
          </ProtectedLayout>
        }
      />

      <Route
        path="/portfolio"
        element={
          <ProtectedLayout>
            <Portfolio />
          </ProtectedLayout>
        }
      />

      <Route
        path="/watchlist"
        element={
          <ProtectedLayout>
            <Watchlist />
          </ProtectedLayout>
        }
      />

      <Route
        path="/news"
        element={
          <ProtectedLayout>
            <News />
          </ProtectedLayout>
        }
      />

      <Route
        path="/settings"
        element={
          <ProtectedLayout>
            <Settings />
          </ProtectedLayout>
        }
      />

      {/* Unknown routes */}

      <Route
        path="*"
        element={<Navigate to="/" replace />}
      />

    </Routes>
  );
}

export default App;
