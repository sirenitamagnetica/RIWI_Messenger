import { useState } from "react";
import { useI18n } from "../hooks/useI18n.jsx";
import { useUsers } from "../hooks/useUsers.js";
import { api } from "../services/api.js";
import Modal from "./Modal.jsx";

export default function AddMemberModal({ channelId, onClose, onAdded }) {
  const { t } = useI18n();
  const { users } = useUsers();
  const [selected, setSelected] = useState("");
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!selected) return;
    try {
      await api.post(`/channels/${channelId}/members`, { user_id: selected });
      onAdded();
      onClose();
    } catch {
      setError(t("channels.addMemberError"));
    }
  };

  return (
    <Modal title={t("channels.addMemberTitle")} onClose={onClose}>
      <form onSubmit={handleSubmit} className="space-y-3">
        <select
          value={selected}
          onChange={(e) => setSelected(e.target.value)}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm"
        >
          <option value="">{t("channels.selectUser")}</option>
          {users.map((u) => (
            <option key={u.id} value={u.id}>
              {u.full_name} ({u.email})
            </option>
          ))}
        </select>
        {error && <p className="text-sm text-riwi-coral">{error}</p>}
        <button
          type="submit"
          className="w-full rounded-lg bg-riwi-purple py-2 text-sm font-medium text-white transition hover:opacity-90"
        >
          {t("channels.addMember")}
        </button>
      </form>
    </Modal>
  );
}
