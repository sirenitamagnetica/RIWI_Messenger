import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api, clearTokens, getStoredTokens, storeTokens } from "../services/api.js";

const USER_KEY = "riwi_user";
const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const raw = localStorage.getItem(USER_KEY);
    return raw ? JSON.parse(raw) : null;
  });
  const [ready, setReady] = useState(false);

  useEffect(() => {
    setReady(true);
  }, []);

  const login = useCallback(async (email, password) => {
    const result = await api.post("/auth/login", { email, password }, { auth: false });
    storeTokens({ access_token: result.access_token, refresh_token: result.refresh_token });
    localStorage.setItem(USER_KEY, JSON.stringify(result.user));
    setUser(result.user);
    return result.user;
  }, []);

  const logout = useCallback(async () => {
    try {
      await api.post("/auth/logout", undefined, { retry: false });
    } catch {
      // Si el logout falla igual limpiamos la sesión local
    }
    clearTokens();
    localStorage.removeItem(USER_KEY);
    setUser(null);
  }, []);

  const updateUser = useCallback((patch) => {
    setUser((prev) => {
      const next = { ...prev, ...patch };
      localStorage.setItem(USER_KEY, JSON.stringify(next));
      return next;
    });
  }, []);

  const isAuthenticated = Boolean(user && getStoredTokens()?.access_token);

  return (
    <AuthContext.Provider value={{ user, login, logout, updateUser, isAuthenticated, ready }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth debe usarse dentro de AuthProvider");
  return ctx;
}
