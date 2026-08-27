import { createContext, useCallback, useContext, useMemo, useState } from "react";
import es from "../locales/es.json";
import en from "../locales/en.json";

const DICTS = { es, en };
const I18nContext = createContext(null);

export function I18nProvider({ children }) {
  const [lang, setLang] = useState(() => localStorage.getItem("riwi_lang") || "es");

  const setLanguage = useCallback((next) => {
    setLang(next);
    localStorage.setItem("riwi_lang", next);
  }, []);

  const t = useCallback(
    (key) => DICTS[lang]?.[key] ?? DICTS.es[key] ?? key,
    [lang]
  );

  const value = useMemo(() => ({ lang, setLanguage, t }), [lang, setLanguage, t]);

  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

export function useI18n() {
  const ctx = useContext(I18nContext);
  if (!ctx) throw new Error("useI18n debe usarse dentro de I18nProvider");
  return ctx;
}
