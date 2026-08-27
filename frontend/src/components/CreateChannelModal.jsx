import { useState } from "react";
import { useI18n } from "../hooks/useI18n.jsx";
import { api } from "../services/api.js";
import Modal from "./Modal.jsx";

export default function CreateChannelModal({ onClose, onCreated }) {
  const { t } = useI18n();
  const [name, setName] = useState("");
  const [isPrivate, setIsPrivate] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    setSaving(true);
    setError(null);
    try {
      await api.post("/channels", { name: name.trim(), is_private: isPrivate });
      onCreated();
      onClose();
    } catch {
      setError(t("channels.createError"));
    } finally {
      setSaving(false);
    }
  };

  return (
    <Modal title={t("channels.createTitle")} onClose={onClose}>
      <form onSubmit={handleSubmit} className="space-y-3">
        <input
          autoFocus
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder={t("channels.namePlaceholder")}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-riwi-purple focus:outline-none focus:ring-1 focus:ring-riwi-purple"
        />
        <label className="flex items-center gap-2 text-sm text-gray-600">
          <input
            type="checkbox"
            checked={isPrivate}
            onChange={(e) => setIsPrivate(e.target.checked)}
          />
          {t("channels.private")}
        </label>
        {error && <p className="text-sm text-riwi-coral">{error}</p>}
        <button
          type="submit"
          disabled={saving}
          className="w-full rounded-lg bg-riwi-purple py-2 text-sm font-medium text-white transition hover:opacity-90 disabled:opacity-50"
        >
          {t("channels.create")}
        </button>
      </form>
    </Modal>
  );
}
