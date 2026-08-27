import { useState } from "react";
import { useAuth } from "../hooks/useAuth.jsx";
import { useI18n } from "../hooks/useI18n.jsx";
import { api } from "../services/api.js";

export default function ProfilePanel() {
  const { user, updateUser, logout } = useAuth();
  const { t, lang, setLanguage } = useI18n();
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [saved, setSaved] = useState(false);
  const [saving, setSaving] = useState(false);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setSaved(false);
    try {
      await api.patch(`/users/${user.id}`, { full_name: fullName });
      updateUser({ full_name: fullName });
      setSaved(true);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="flex max-h-[80vh] flex-col bg-white">
      <div className="border-b border-gray-100 px-4 py-3 font-semibold text-gray-800">
        {t("profile.title")}
      </div>
      <div className="space-y-4 overflow-y-auto p-4">
        <div className="flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-full bg-riwi-purple text-lg font-semibold text-white">
            {user?.full_name?.[0]?.toUpperCase()}
          </div>
          <div>
            <p className="font-semibold text-gray-800">{user?.full_name}</p>
            <p className="text-xs uppercase text-gray-400">{user?.role}</p>
          </div>
        </div>

        <form onSubmit={handleSave} className="space-y-3">
          <div>
            <label className="mb-1 block text-sm font-medium text-gray-700">
              {t("profile.name")}
            </label>
            <input
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-riwi-purple focus:outline-none focus:ring-1 focus:ring-riwi-purple"
            />
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium text-gray-700">
              {t("profile.email")}
            </label>
            <input
              disabled
              value={user?.email || ""}
              className="w-full rounded-lg border border-gray-200 bg-gray-50 px-3 py-2 text-sm text-gray-500"
            />
          </div>
          <button
            type="submit"
            disabled={saving}
            className="rounded-lg bg-riwi-purple px-4 py-2 text-sm font-medium text-white transition hover:opacity-90 disabled:opacity-50"
          >
            {t("profile.save")}
          </button>
          {saved && <p className="text-sm text-riwi-teal">{t("profile.saved")}</p>}
        </form>

        <div>
          <label className="mb-1 block text-sm font-medium text-gray-700">
            {t("profile.language")}
          </label>
          <div className="flex gap-2 text-sm">
            <button
              onClick={() => setLanguage("es")}
              className={`rounded-full border px-3 py-1 ${
                lang === "es" ? "border-riwi-purple text-riwi-purple" : "border-gray-300 text-gray-500"
              }`}
            >
              ES
            </button>
            <button
              onClick={() => setLanguage("en")}
              className={`rounded-full border px-3 py-1 ${
                lang === "en" ? "border-riwi-purple text-riwi-purple" : "border-gray-300 text-gray-500"
              }`}
            >
              EN
            </button>
          </div>
        </div>

        <button
          onClick={logout}
          className="w-full rounded-lg border border-riwi-coral py-2 text-sm font-medium text-riwi-coral transition hover:bg-riwi-coral/10"
        >
          {t("profile.logout")}
        </button>
      </div>
    </div>
  );
}
