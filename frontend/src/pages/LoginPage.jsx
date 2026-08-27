import { useState } from "react";
import { useAuth } from "../hooks/useAuth.jsx";
import { useI18n } from "../hooks/useI18n.jsx";

export default function LoginPage() {
  const { login } = useAuth();
  const { t, lang, setLanguage } = useI18n();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      await login(email, password);
    } catch {
      setError(t("login.error"));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-riwi-ink px-4">
      <div className="w-full max-w-sm rounded-2xl bg-white p-8 shadow-xl">
        <div className="mb-6 text-center">
          <div className="mb-2 text-3xl font-bold">
            <span className="text-riwi-slateblue">&lt;/</span>
            <span className="text-riwi-spacecadet">Riwi</span>
            <span className="text-riwi-slateblue">&gt;</span>
          </div>
          <h1 className="text-lg font-semibold text-gray-800">{t("login.title")}</h1>
          <p className="text-sm text-gray-500">{t("login.subtitle")}</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="mb-1 block text-sm font-medium text-gray-700">
              {t("login.email")}
            </label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-riwi-purple focus:outline-none focus:ring-1 focus:ring-riwi-purple"
            />
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium text-gray-700">
              {t("login.password")}
            </label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-riwi-purple focus:outline-none focus:ring-1 focus:ring-riwi-purple"
            />
          </div>

          {error && <p className="text-sm text-riwi-coral">{error}</p>}

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg bg-riwi-purple py-2 font-medium text-white transition hover:opacity-90 disabled:opacity-50"
          >
            {loading ? t("login.loading") : t("login.submit")}
          </button>
        </form>

        <div className="mt-6 flex justify-center gap-2 text-sm">
          <button
            onClick={() => setLanguage("es")}
            className={lang === "es" ? "font-semibold text-riwi-purple" : "text-gray-400"}
          >
            ES
          </button>
          <span className="text-gray-300">|</span>
          <button
            onClick={() => setLanguage("en")}
            className={lang === "en" ? "font-semibold text-riwi-purple" : "text-gray-400"}
          >
            EN
          </button>
        </div>
      </div>
    </div>
  );
}
