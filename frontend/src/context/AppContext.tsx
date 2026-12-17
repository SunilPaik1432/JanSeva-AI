"use client";

import React, { createContext, useContext, useEffect, useState, useCallback } from "react";
import { apiFetch, setStoredToken, getStoredToken } from "@/lib/api";
import { getTextDirection, LangCode, SUPPORTED_LANG_CODES } from "@/lib/i18n";

export interface UserState {
  id: number;
  email: string;
  full_name: string;
  role: string;
  is_demo: boolean;
  profile: Record<string, any>;
  preferences: {
    language: LangCode;
    theme: "light" | "dark";
    email_notifications: boolean;
    in_app_notifications: boolean;
    save_chat_history: boolean;
  };
}

export interface A11yPrefs {
  largeText: boolean;
  highContrast: boolean;
  reducedMotion: boolean;
  simplifiedMode: boolean;
}

interface AppContextValue {
  user: UserState | null;
  loading: boolean;
  lang: LangCode;
  theme: "light" | "dark";
  a11y: A11yPrefs;
  setA11y: (next: Partial<A11yPrefs>) => void;
  setLang: (l: LangCode) => Promise<void>;
  setTheme: (th: "light" | "dark") => Promise<void>;
  refreshUser: () => Promise<void>;
  loginWithToken: (token: string, userData: UserState) => void;
  logout: () => Promise<void>;
  demoLogin: () => Promise<UserState>;
}

const DEFAULT_A11Y: A11yPrefs = {
  largeText: false,
  highContrast: false,
  reducedMotion: false,
  simplifiedMode: false,
};

const AppContext = createContext<AppContextValue | undefined>(undefined);

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserState | null>(null);
  const [loading, setLoading] = useState(true);
  const [lang, setLangState] = useState<LangCode>("en");
  const [theme, setThemeState] = useState<"light" | "dark">("light");
  const [a11y, setA11yState] = useState<A11yPrefs>(DEFAULT_A11Y);

  const applyRootClasses = (th: "light" | "dark", prefs: A11yPrefs, l?: LangCode) => {
    if (typeof document === "undefined") return;
    const el = document.documentElement;
    el.classList.toggle("dark", th === "dark");
    el.classList.toggle("a11y-large-text", prefs.largeText);
    el.classList.toggle("a11y-high-contrast", prefs.highContrast);
    el.classList.toggle("a11y-reduced-motion", prefs.reducedMotion);
    if (l) {
      el.lang = l;
      el.dir = getTextDirection(l);
    }
  };

  const refreshUser = useCallback(async () => {
    const token = getStoredToken();
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const data = await apiFetch<{ user: UserState }>("/api/auth/me");
      setUser(data.user);
      if (data.user.preferences?.language) {
        setLangState(data.user.preferences.language);
      }
      if (data.user.preferences?.theme) {
        setThemeState(data.user.preferences.theme);
      }
    } catch (err: any) {
      if (err?.status === 401 || err?.status === 403) {
        setStoredToken(null);
        setUser(null);
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const savedLang = typeof window !== "undefined" ? (localStorage.getItem("janseva_lang") as LangCode | null) : null;
    if (savedLang && SUPPORTED_LANG_CODES.includes(savedLang)) setLangState(savedLang);

    const savedTheme = typeof window !== "undefined" ? (localStorage.getItem("janseva_theme") as "light" | "dark" | null) : null;
    const initTheme = savedTheme && ["light", "dark"].includes(savedTheme) ? savedTheme : "light";
    setThemeState(initTheme);

    let initA11y = DEFAULT_A11Y;
    try {
      const rawA11y = typeof window !== "undefined" ? localStorage.getItem("janseva_a11y") : null;
      if (rawA11y) initA11y = { ...DEFAULT_A11Y, ...JSON.parse(rawA11y) };
    } catch {
      // ignore
    }
    setA11yState(initA11y);
    applyRootClasses(initTheme, initA11y, savedLang || "en");

    if (typeof window !== "undefined" && "serviceWorker" in navigator) {
      navigator.serviceWorker.register("/sw.js").catch(() => {});
    }

    refreshUser();
  }, [refreshUser]);

  const setA11y = (next: Partial<A11yPrefs>) => {
    const merged = { ...a11y, ...next };
    setA11yState(merged);
    if (typeof window !== "undefined") localStorage.setItem("janseva_a11y", JSON.stringify(merged));
    applyRootClasses(theme, merged);
  };

  const setLang = async (l: LangCode) => {
    setLangState(l);
    if (typeof window !== "undefined") localStorage.setItem("janseva_lang", l);
    applyRootClasses(theme, a11y, l);
    if (user) {
      try {
        await apiFetch("/api/preferences", { method: "PUT", body: JSON.stringify({ language: l }) });
      } catch {
        // non-blocking
      }
    }
  };

  const setTheme = async (th: "light" | "dark") => {
    setThemeState(th);
    applyRootClasses(th, a11y);
    if (typeof window !== "undefined") localStorage.setItem("janseva_theme", th);
    if (user) {
      try {
        await apiFetch("/api/preferences", { method: "PUT", body: JSON.stringify({ theme: th }) });
      } catch {
        // non-blocking
      }
    }
  };

  const loginWithToken = (token: string, userData: UserState) => {
    setStoredToken(token);
    setUser(userData);
    if (userData.preferences?.language) setLangState(userData.preferences.language);
    if (userData.preferences?.theme) {
      setThemeState(userData.preferences.theme);
      applyRootClasses(userData.preferences.theme, a11y);
    }
  };

  const logout = async () => {
    try {
      await apiFetch("/api/auth/logout", { method: "POST" });
    } catch {
      // ignore
    }
    setStoredToken(null);
    setUser(null);
  };

  const demoLogin = async () => {
    const res = await apiFetch<{ access_token: string; user: UserState }>("/api/auth/demo-login", {
      method: "POST",
    });
    loginWithToken(res.access_token, res.user);
    return res.user;
  };

  return (
    <AppContext.Provider
      value={{
        user,
        loading,
        lang,
        theme,
        a11y,
        setA11y,
        setLang,
        setTheme,
        refreshUser,
        loginWithToken,
        logout,
        demoLogin,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used inside AppProvider");
  return ctx;
}
